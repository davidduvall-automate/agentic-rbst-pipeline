"""Deterministic generator: RequirementAnalysis.json + TestCases.source.json
+ TestCases.created-keys.txt -> traceability.source.json, for
SINGLE-SECTION (non-sharded) feature folders.

Why this script exists
-----------------------

Multi-section (sharded, docs/features/<Key>/user-stories/<NN_Section>/...)
tickets have a fully worked traceability.source.json authoring procedure
(create-test-cases SKILL.md Step 4). That procedure has no equivalent for
the single-section case, so every non-sharded ticket that reaches
@create-manual-test-plan hits a hard "traceability.source.json not found"
failure with no automated recovery -- the generator hard-requires the file
but nothing upstream produces it for this case. EAS-4137 hit exactly this
and the file was authored by hand; this script automates that by-hand
process so it doesn't have to be repeated for every future non-sharded
ticket. See docs/features/EAS-4137_LUI_Capabilities_View/traceability.source.json
for what a hand-authored one looks like.

When to run this
-----------------

**After** @import-xray-testset, not before -- it reads real Xray keys
positionally from TestCases.created-keys.txt (line N = the Nth case in
TestCases.source.json's cases[] array, matching that file's own
create-order convention). Running it before import is possible but every
xray_test_key will be empty; re-run after import to backfill them.

Design constraints (same as render_requirement_analysis.py):

- **No LLM calls.** Pure, mechanical transform. Same inputs in ->
  byte-identical traceability.source.json out on every run (see --check).
- **No external dependencies** beyond the stdlib and the local rbst-lib
  schema (loaded to fail-fast on drift).

Field derivation
-----------------

From RequirementAnalysis.json (requirement-analysis.schema.json):

- scenarios[]  -> traceability scenarios[]. ``source_status`` has no
  signal in RequirementAnalysis.json to derive from, so every scenario
  defaults to "agent-normalized" with empty assumption_notes -- a safe,
  always-true-enough starting point (every scenario went through the RBST
  rewrite pipeline), not a precise per-scenario classification. Refine by
  hand afterward if a scenario is genuinely verbatim ("source-provided")
  or a documented blend ("mixed").
- requirements[] -> traceability requirements[]. ``observable_signal`` is
  not a RequirementAnalysis.json field, so it is derived from the first
  matching detailed_test_cases[].expected_result for that requirement's
  requirement_test_case_ids.
- edge_cases[] -> traceability edge_cases[], mapped directly (both shapes
  already carry test_scenario/expected_result inline).
- not_test_authored_requirements[], if present, is passed through
  unchanged (same shape in both schemas).

From TestCases.source.json + TestCases.created-keys.txt:

- cases[] -> traceability test_case_mappings[]. requirement_test_case_ids
  copied from the case; xray_test_key assigned positionally from
  created-keys.txt; coverage_decision defaults to "new-create" (this
  script's job is bootstrapping the missing file, not reconciling a later
  @check-xray-coverage Case C cycle -- hand-edit specific rows afterward
  if this ticket's tests have since been marked existing-reuse /
  existing-update / waived).

Usage
-----

    python3 .claude/skills/create-test-cases/scripts/generate_traceability_source.py \\
        --base EAS-4137

    python3 .claude/skills/create-test-cases/scripts/generate_traceability_source.py \\
        --base EAS-4137 --check     # exit non-zero if on-disk file drifted

Exit codes
----------

- 0: success (generated, or --check confirms no drift).
- 1: missing required input file, or --check drift detected.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from datetime import datetime, timezone
from typing import Any

# Locate .claude/lib/rbst/scripts so we can import the shared helpers.
_HERE = pathlib.Path(__file__).resolve()
_LIB = _HERE.parents[3] / "lib" / "rbst" / "scripts"
sys.path.insert(0, str(_LIB))

try:
    from rbst.paths import resolve_paths  # type: ignore
except Exception as e:  # pragma: no cover
    print(f"error: cannot import rbst-lib helpers from {_LIB}: {e}", file=sys.stderr)
    sys.exit(1)


SCHEMA_PATH = _HERE.parents[3] / "lib" / "rbst" / "schemas" / "traceability.schema.json"

DEFAULT_SOURCE_STATUS = "agent-normalized"


# ---------------------------------------------------------------------------
# JSON schema check (fail-fast; the caller is expected to run
# @validate-rbst-artifacts for the full cross-artifact check).
# ---------------------------------------------------------------------------

def _validate_schema(data: dict[str, Any]) -> list[str]:
    """Return a list of schema error messages; empty list means valid."""
    try:
        import jsonschema  # type: ignore
    except ImportError:
        print(
            "warning: jsonschema not installed; skipping schema check "
            "(pip install jsonschema)",
            file=sys.stderr,
        )
        return []
    with open(SCHEMA_PATH) as f:
        schema = json.load(f)
    validator = jsonschema.Draft202012Validator(schema)
    return [
        f"{'/'.join(str(p) for p in e.absolute_path) or '<root>'}: {e.message}"
        for e in validator.iter_errors(data)
    ]


# ---------------------------------------------------------------------------
# Loaders.
# ---------------------------------------------------------------------------

def _load_json(path: pathlib.Path, label: str) -> dict[str, Any]:
    if not path.exists():
        print(f"error: {label} not found at {path}", file=sys.stderr)
        sys.exit(1)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _load_created_keys(path: pathlib.Path) -> list[str] | None:
    """Positional Xray keys: line N = the Nth case in TestCases.source.json's
    cases[] array (same convention gen_manual_test_plan.py already relies
    on for TestCases.csv row order -- cases[] and the CSV are authored
    together in the same order)."""
    if not path.exists():
        return None
    keys = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            key = line.strip()
            if key:
                keys.append(key)
    return keys


# ---------------------------------------------------------------------------
# RequirementAnalysis.json -> scenarios[] / requirements[] / edge_cases[].
# ---------------------------------------------------------------------------

def _build_scenarios(ra: dict[str, Any], source_slug: str) -> list[dict[str, Any]]:
    scenarios = ra.get("scenarios")
    if scenarios:
        return [
            {
                "scenario_id": s["scenario_id"],
                "title": s["scenario_title"],
                "source_slug": source_slug,
                "source_status": DEFAULT_SOURCE_STATUS,
                "assumption_notes": [],
            }
            for s in scenarios
        ]
    # Fallback: no top-level scenarios[] -- derive one entry per distinct
    # scenario_id from requirements[].scenario_heading (same fallback
    # render_requirement_analysis.py uses for rendering headings).
    seen: dict[str, str] = {}
    for req in ra["requirements"]:
        sid = req["scenario_id"]
        if sid in seen:
            continue
        heading = (req.get("scenario_heading") or "").strip()
        # Strip a leading "Scenario N: " prefix if present, to isolate the title.
        if ":" in heading:
            heading = heading.split(":", 1)[1].strip()
        seen[sid] = heading or sid
    return [
        {
            "scenario_id": sid,
            "title": title,
            "source_slug": source_slug,
            "source_status": DEFAULT_SOURCE_STATUS,
            "assumption_notes": [],
        }
        for sid, title in seen.items()
    ]


def _observable_signal_for(
    requirement_test_case_ids: list[str], dtc_by_id: dict[str, dict[str, Any]]
) -> str:
    for rcid in requirement_test_case_ids:
        dtc = dtc_by_id.get(rcid)
        if dtc and dtc.get("expected_result"):
            return dtc["expected_result"]
    return ""


def _build_requirements(ra: dict[str, Any]) -> list[dict[str, Any]]:
    dtc_by_id = {
        dtc["requirement_test_case_id"]: dtc for dtc in ra["detailed_test_cases"]
    }
    out = []
    for req in ra["requirements"]:
        rcids = req["requirement_test_case_ids"]
        out.append(
            {
                "requirement_id": req["requirement_id"],
                "scenario_id": req["scenario_id"],
                "statement": req["requirement"],
                "observable_signal": _observable_signal_for(rcids, dtc_by_id),
                "requirement_test_case_ids": rcids,
                "notes": [],
            }
        )
    return out


def _build_edge_cases(ra: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for ec in ra.get("edge_cases") or []:
        entry: dict[str, Any] = {
            "edge_case_id": ec["edge_case_id"],
            "statement": ec["requirement"],
            "observable_signal": ec.get("expected_result", ""),
            "test_case_ids": [ec["test_case_id"]],
            "notes": [],
        }
        # edge_cases[] in RequirementAnalysis.json has no scenario_id field;
        # leave scenario_id unset (optional in the traceability schema) --
        # hand-add it if a specific edge case genuinely maps to one scenario.
        out.append(entry)
    return out


# ---------------------------------------------------------------------------
# TestCases.source.json + created-keys.txt -> test_case_mappings[].
# ---------------------------------------------------------------------------

def _edge_case_test_case_id_by_local_id(
    ra: dict[str, Any], cases: list[dict[str, Any]]
) -> dict[str, str]:
    """Edge cases in TestCases.source.json reuse the NEAREST requirement's
    x.y.z id in their own requirement_test_case_ids field, because that
    file's schema has no EC-N.M pattern option (see
    requirement-analysis-guide.md's edge-case authoring notes). The real
    EC-N.M id a traceability mapping needs -- to cross-reference
    RequirementAnalysis.json's edge_cases[] -- has to come from there
    instead, matched positionally: both files author their edge cases in
    the same order (EC-001 is the first edge case authored, same as
    edge_cases[0], etc.)."""
    ec_cases_in_order = [c for c in cases if c["id"].startswith("EC-")]
    ra_edge_cases = ra.get("edge_cases") or []
    if len(ec_cases_in_order) != len(ra_edge_cases):
        print(
            f"warning: TestCases.source.json has {len(ec_cases_in_order)} edge-case "
            f"cases but RequirementAnalysis.json has {len(ra_edge_cases)} edge_cases -- "
            "positional matching between them may be wrong. Check the "
            "requirement_test_case_ids of EC- mappings by hand.",
            file=sys.stderr,
        )
    return {
        case["id"]: ra_ec["test_case_id"]
        for case, ra_ec in zip(ec_cases_in_order, ra_edge_cases)
    }


def _build_test_case_mappings(
    ra: dict[str, Any], test_cases: dict[str, Any], created_keys: list[str] | None
) -> list[dict[str, Any]]:
    cases = test_cases["cases"]
    if created_keys is not None and len(created_keys) != len(cases):
        print(
            f"warning: TestCases.created-keys.txt has {len(created_keys)} keys but "
            f"TestCases.source.json has {len(cases)} cases -- positions past the "
            "shorter list will be left without an Xray key. Re-run @import-xray-testset "
            "if this ticket has grown new test cases since the last import.",
            file=sys.stderr,
        )
    ec_real_id_by_local_id = _edge_case_test_case_id_by_local_id(ra, cases)

    out = []
    for i, case in enumerate(cases):
        xray_key = ""
        if created_keys is not None and i < len(created_keys):
            xray_key = created_keys[i]
        real_ec_id = ec_real_id_by_local_id.get(case["id"])
        rcids = [real_ec_id] if real_ec_id else case["requirement_test_case_ids"]
        out.append(
            {
                "local_case_id": case["id"],
                "xray_test_key": xray_key,
                "requirement_test_case_ids": rcids,
                "coverage_decision": "new-create",
                "coverage_notes": (
                    "Auto-generated by generate_traceability_source.py from "
                    "TestCases.source.json and TestCases.created-keys.txt."
                    if xray_key
                    else "Auto-generated by generate_traceability_source.py from "
                    "TestCases.source.json; no Xray key yet -- run "
                    "@import-xray-testset then re-run this script to backfill it."
                ),
            }
        )
    return out


# ---------------------------------------------------------------------------
# Top-level assembly.
# ---------------------------------------------------------------------------

def generate(
    ra: dict[str, Any],
    test_cases: dict[str, Any],
    created_keys: list[str] | None,
    source_slug: str,
    gherkin_bdd_path: str,
    requirement_analysis_path: str,
    test_cases_csv_path: str,
) -> dict[str, Any]:
    ticket = ra["ticket"]
    doc: dict[str, Any] = {
        "ticket": ticket,
        "version": 1,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "sources": [
            {
                "source_slug": source_slug,
                "source_type": "single-section",
                "source_path": f"docs/features/{pathlib.Path(requirement_analysis_path).parent.name}",
                "gherkin_bdd_path": gherkin_bdd_path,
                "requirement_analysis_path": requirement_analysis_path,
                "test_cases_csv_path": test_cases_csv_path,
            }
        ],
        "scenarios": _build_scenarios(ra, source_slug),
        "requirements": _build_requirements(ra),
        "test_case_mappings": _build_test_case_mappings(ra, test_cases, created_keys),
    }
    edge_cases = _build_edge_cases(ra)
    if edge_cases:
        doc["edge_cases"] = edge_cases
    if ra.get("not_test_authored_requirements"):
        doc["not_test_authored_requirements"] = ra["not_test_authored_requirements"]
    return doc


def _strip_generated_at(doc: dict[str, Any]) -> dict[str, Any]:
    """Copy of doc without the generated_at timestamp, for --check diffing
    (the field is expected to differ run-to-run and is not content drift)."""
    return {k: v for k, v in doc.items() if k != "generated_at"}


# ---------------------------------------------------------------------------
# CLI.
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="Feature key or folder name")
    parser.add_argument(
        "--root",
        default=None,
        help="Repo root (defaults to cwd) -- same convention as validate.py.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit non-zero if the on-disk traceability.source.json differs "
        "from a fresh generation (ignoring generated_at).",
    )
    args = parser.parse_args()

    paths = resolve_paths(args.base, root=args.root)
    if paths.feature_dir is None:
        print(
            f"error: no docs/features/{args.base}* folder found -- this script only "
            "supports the feature-folder layout, not the legacy per-kind layout.",
            file=sys.stderr,
        )
        sys.exit(1)

    ra = _load_json(paths.requirement_analysis_json, "RequirementAnalysis.json")
    test_cases = _load_json(paths.test_cases_source_json, "TestCases.source.json")

    created_keys_path = paths.feature_dir / "TestCases.created-keys.txt"
    created_keys = _load_created_keys(created_keys_path)
    if created_keys is None:
        print(
            f"warning: {created_keys_path} not found -- all xray_test_key values will "
            "be empty. Run @import-xray-testset first, then re-run this script to "
            "backfill the real keys.",
            file=sys.stderr,
        )

    source_slug = f"01_{paths.feature_dir.name.split('_', 1)[1]}" if "_" in paths.feature_dir.name else "01_Source"
    gherkin_path = paths.gherkin_bdd_txt
    # Prefer functionalGherkinBDD.txt when present (the RBST-rewritten
    # Gherkin used as the actual input to Requirement Analysis) over the
    # raw GherkinBDD.txt export.
    functional_gherkin = paths.feature_dir / "functionalGherkinBDD.txt"
    if functional_gherkin.exists():
        gherkin_path = functional_gherkin

    doc = generate(
        ra,
        test_cases,
        created_keys,
        source_slug=source_slug,
        gherkin_bdd_path=str(gherkin_path.relative_to(paths.root)),
        requirement_analysis_path=str(paths.requirement_analysis_json.relative_to(paths.root)),
        test_cases_csv_path=str(paths.test_cases_csv.relative_to(paths.root)),
    )

    schema_errors = _validate_schema(doc)
    if schema_errors:
        print("error: generated document fails traceability.schema.json:", file=sys.stderr)
        for err in schema_errors:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)

    out_path = paths.traceability_source_json

    if args.check:
        if not out_path.exists():
            print(f"CHECK FAILED: {out_path} does not exist.", file=sys.stderr)
            sys.exit(1)
        with open(out_path, encoding="utf-8") as f:
            on_disk = json.load(f)
        if _strip_generated_at(on_disk) != _strip_generated_at(doc):
            print(f"CHECK FAILED: {out_path} has drifted from its sources.", file=sys.stderr)
            sys.exit(1)
        print(f"CHECK OK: {out_path} matches its sources.")
        sys.exit(0)

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)
        f.write("\n")

    print(f"traceability.source.json written to: {out_path}")
    print(f"  Scenarios: {len(doc['scenarios'])}")
    print(f"  Requirements: {len(doc['requirements'])}")
    print(f"  Edge cases: {len(doc.get('edge_cases', []))}")
    print(f"  Test case mappings: {len(doc['test_case_mappings'])}")
    keyed = sum(1 for m in doc["test_case_mappings"] if m["xray_test_key"])
    print(f"  Mappings with an Xray key: {keyed}/{len(doc['test_case_mappings'])}")


if __name__ == "__main__":
    main()
