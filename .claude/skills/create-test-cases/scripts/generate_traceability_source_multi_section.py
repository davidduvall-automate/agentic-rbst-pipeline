"""Deterministic generator: per-section RequirementAnalysis.json +
TestCases.csv (+ TestCases.created-keys.txt) -> a combined
traceability.source.json, for MULTI-SECTION (sharded) feature folders.

Why this script exists
-----------------------

create-test-cases SKILL.md Step 4b documents the multi-section combination
by hand, with no generator -- the one that previously lived here was
hardcoded to a single one-off document (EAS-3158/LUI) and the legacy flat
docs/gherkin-bdd/ layout, so it was removed rather than kept as a
misleadingly-generic-looking step. generate_traceability_source.py (this
script's sibling) closed the equivalent gap for single-section tickets;
this closes it for multi-section ones.

The combination convention, confirmed against real multi-section tickets
(EAS-3315, EAS-4017, EAS-4121)
--------------------------------------------------------------------------

Every section's own RequirementAnalysis.json and TestCases.csv is already
authored with GLOBALLY-CONTINUING ids across the whole document, not ids
that restart at 1/TC-001 per section: section 02 of EAS-3315 starts at
scenario_id "SCN-8" and Local Test Case ID "TC-009" -- wherever section 01
left off -- not "SCN-1"/"TC-001". Combining sections is therefore
concatenation in section order, NOT renumbering. This script trusts that
convention but does not blindly assume it holds: it fails loudly on any
scenario_id / requirement_id / local_case_id collision across sections
instead of silently producing a document with duplicate ids (exactly the
kind of silent-wrongness the removed one-off script was a cautionary tale
about).

Also confirmed: none of the three real precedents have a
TestCases.source.json per section (that JSON-first convention was not yet
adopted when they were authored), so this script parses TestCases.csv
directly -- same convention gen_manual_test_plan.py already uses -- rather
than requiring TestCases.source.json like the single-section generator
does. It also confirmed none of the three have a top-level scenarios[] in
their per-section RequirementAnalysis.json, so the same
scenario-heading-fallback logic from the single-section generator is
needed here too.

Design constraints (same as render_requirement_analysis.py and
generate_traceability_source.py):

- **No LLM calls.** Pure, mechanical transform. Same inputs in ->
  byte-identical traceability.source.json out on every run (see --check).
- **No external dependencies** beyond the stdlib and the local rbst-lib
  schema (loaded to fail-fast on drift).
- Xray test keys are OPTIONAL per section: if a section's
  TestCases.created-keys.txt does not exist yet, that section's mappings
  get an empty xray_test_key -- re-run after import to backfill.

Usage
-----

    python3 .claude/skills/create-test-cases/scripts/generate_traceability_source_multi_section.py \\
        --base EAS-3315

    python3 .claude/skills/create-test-cases/scripts/generate_traceability_source_multi_section.py \\
        --base EAS-3315 --check     # exit non-zero if on-disk file drifted

Exit codes
----------

- 0: success (generated, or --check confirms no drift).
- 1: missing required input file, id collision across sections, or --check
  drift detected.
"""

from __future__ import annotations

import argparse
import csv
import json
import pathlib
import re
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
    """Positional Xray keys: line N = the Nth unique Local Test Case ID
    (in CSV row order) for this section."""
    if not path.exists():
        return None
    keys = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            key = line.strip()
            if key:
                keys.append(key)
    return keys


def _parse_csv_cases(csv_path: pathlib.Path) -> list[dict[str, Any]]:
    """Parse a TestCases.csv into unique cases (grouped by Local Test Case
    ID, preserving first-appearance order) with just the fields this
    generator needs: id and requirement_test_case_ids. Same grouping
    convention gen_manual_test_plan.py already uses for the same file."""
    if not csv_path.exists():
        print(f"error: TestCases.csv not found at {csv_path}", file=sys.stderr)
        sys.exit(1)
    cases: list[dict[str, Any]] = []
    seen: set[str] = set()
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            local_id = (row.get("Local Test Case ID") or "").strip()
            if not local_id or local_id in seen:
                continue
            seen.add(local_id)
            rcids = [
                r.strip()
                for r in (row.get("Requirement Test Case IDs") or "").split(";")
                if r.strip()
            ]
            cases.append({"id": local_id, "requirement_test_case_ids": rcids})
    return cases


# ---------------------------------------------------------------------------
# Per-section RequirementAnalysis.json -> scenarios[] / requirements[] /
# edge_cases[]. Same derivation rules as generate_traceability_source.py.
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
    # scenario_id from requirements[].scenario_heading, preserving
    # first-appearance order (confirmed necessary: none of the three real
    # multi-section precedents have a top-level scenarios[] array).
    seen: dict[str, str] = {}
    for req in ra["requirements"]:
        sid = req["scenario_id"]
        if sid in seen:
            continue
        heading = (req.get("scenario_heading") or "").strip()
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
        out.append(
            {
                "edge_case_id": ec["edge_case_id"],
                "statement": ec["requirement"],
                "observable_signal": ec.get("expected_result", ""),
                "test_case_ids": [ec["test_case_id"]],
                "notes": [],
            }
        )
    return out


def _edge_case_test_case_id_by_local_id(
    ra: dict[str, Any], cases: list[dict[str, Any]]
) -> dict[str, str]:
    """Same cross-reference fix as generate_traceability_source.py: edge
    cases in the CSV/TestCases.source.json reuse the nearest requirement's
    x.y.z id in their own Requirement Test Case IDs column, because that
    schema has no EC-N.M pattern option. The real EC-N.M id has to come
    from this section's own RequirementAnalysis.json edge_cases[] instead,
    matched positionally."""
    ec_cases_in_order = [c for c in cases if c["id"].startswith("EC-")]
    ra_edge_cases = ra.get("edge_cases") or []
    if len(ec_cases_in_order) != len(ra_edge_cases):
        print(
            f"warning: a section has {len(ec_cases_in_order)} edge-case cases but "
            f"{len(ra_edge_cases)} edge_cases in RequirementAnalysis.json -- positional "
            "matching between them may be wrong. Check the requirement_test_case_ids of "
            "EC- mappings by hand.",
            file=sys.stderr,
        )
    return {
        case["id"]: ra_ec["test_case_id"]
        for case, ra_ec in zip(ec_cases_in_order, ra_edge_cases)
    }


# ---------------------------------------------------------------------------
# Collision-safety: verify the "already globally unique" convention holds
# before trusting it, rather than silently producing duplicate ids.
# ---------------------------------------------------------------------------

def _check_no_collisions(label: str, ids_by_section: dict[str, list[str]]) -> list[str]:
    """Return error strings for any id that appears in more than one
    section's list (each section's own list may itself contain duplicates
    across scenario/requirement variants sharing an id on purpose, e.g. a
    combined requirement's rcids -- only CROSS-section repeats are errors)."""
    errors = []
    seen_in: dict[str, str] = {}
    for slug, ids in ids_by_section.items():
        for _id in set(ids):
            if _id in seen_in and seen_in[_id] != slug:
                errors.append(
                    f"{label} {_id!r} appears in both section {seen_in[_id]!r} and "
                    f"section {slug!r} -- the sections were not authored with "
                    "globally-continuing ids as expected. Resolve the collision by "
                    "hand before combining."
                )
            else:
                seen_in[_id] = slug
    return errors


# ---------------------------------------------------------------------------
# Top-level assembly.
# ---------------------------------------------------------------------------

def generate(feature_dir: pathlib.Path, repo_root: pathlib.Path) -> dict[str, Any]:
    section_dirs = sorted(
        p for p in (feature_dir / "user-stories").iterdir() if p.is_dir()
    )
    if not section_dirs:
        print(
            f"error: no section folders found under {feature_dir / 'user-stories'} -- "
            "this script is for multi-section (sharded) tickets. For a single-section "
            "ticket, use generate_traceability_source.py instead.",
            file=sys.stderr,
        )
        sys.exit(1)

    ticket = None
    sources: list[dict[str, Any]] = []
    all_scenarios: list[dict[str, Any]] = []
    all_requirements: list[dict[str, Any]] = []
    all_edge_cases: list[dict[str, Any]] = []
    all_mappings: list[dict[str, Any]] = []

    scenario_ids_by_section: dict[str, list[str]] = {}
    requirement_ids_by_section: dict[str, list[str]] = {}
    local_case_ids_by_section: dict[str, list[str]] = {}

    for section_dir in section_dirs:
        slug = section_dir.name
        ra = _load_json(section_dir / "RequirementAnalysis.json", f"{slug}/RequirementAnalysis.json")
        if ticket is None:
            ticket = ra["ticket"]

        gherkin_path = section_dir / "functionalGherkinBDD.txt"
        if not gherkin_path.exists():
            gherkin_path = section_dir / "GherkinBDD.txt"
        sources.append(
            {
                "source_slug": slug,
                "source_type": "gherkin-user-story-slice",
                "source_path": str((feature_dir / "Pitch.txt").relative_to(repo_root)),
                "gherkin_bdd_path": str(gherkin_path.relative_to(repo_root)),
                "requirement_analysis_path": str(
                    (section_dir / "RequirementAnalysis.json").relative_to(repo_root)
                ),
                "test_cases_csv_path": str(
                    (section_dir / "TestCases.csv").relative_to(repo_root)
                ),
            }
        )

        section_scenarios = _build_scenarios(ra, slug)
        section_requirements = _build_requirements(ra)
        section_edge_cases = _build_edge_cases(ra)
        cases = _parse_csv_cases(section_dir / "TestCases.csv")
        created_keys = _load_created_keys(section_dir / "TestCases.created-keys.txt")
        if created_keys is None:
            print(
                f"warning: {slug}/TestCases.created-keys.txt not found -- this "
                "section's xray_test_key values will be empty.",
                file=sys.stderr,
            )
        elif len(created_keys) != len(cases):
            print(
                f"warning: {slug} has {len(created_keys)} created keys but "
                f"{len(cases)} CSV cases -- positions past the shorter list will be "
                "left without an Xray key.",
                file=sys.stderr,
            )

        ec_real_id_by_local_id = _edge_case_test_case_id_by_local_id(ra, cases)
        for i, case in enumerate(cases):
            xray_key = ""
            if created_keys is not None and i < len(created_keys):
                xray_key = created_keys[i]
            real_ec_id = ec_real_id_by_local_id.get(case["id"])
            rcids = [real_ec_id] if real_ec_id else case["requirement_test_case_ids"]
            all_mappings.append(
                {
                    "local_case_id": case["id"],
                    "xray_test_key": xray_key,
                    "requirement_test_case_ids": rcids,
                    "coverage_decision": "new-create",
                    "coverage_notes": (
                        f"Auto-generated by generate_traceability_source_multi_section.py "
                        f"from {slug}/TestCases.csv"
                        + (
                            " and TestCases.created-keys.txt."
                            if xray_key
                            else "; no Xray key yet -- run @import-xray-testset then "
                            "re-run this script to backfill it."
                        )
                    ),
                }
            )

        scenario_ids_by_section[slug] = [s["scenario_id"] for s in section_scenarios]
        requirement_ids_by_section[slug] = [r["requirement_id"] for r in section_requirements]
        local_case_ids_by_section[slug] = [c["id"] for c in cases]

        all_scenarios.extend(section_scenarios)
        all_requirements.extend(section_requirements)
        all_edge_cases.extend(section_edge_cases)

    collision_errors = (
        _check_no_collisions("scenario_id", scenario_ids_by_section)
        + _check_no_collisions("requirement_id", requirement_ids_by_section)
        + _check_no_collisions("local_case_id", local_case_ids_by_section)
    )
    if collision_errors:
        print("error: id collisions across sections:", file=sys.stderr)
        for err in collision_errors:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)

    doc: dict[str, Any] = {
        "ticket": ticket,
        "version": 1,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "sources": sources,
        "scenarios": all_scenarios,
        "requirements": all_requirements,
        "test_case_mappings": all_mappings,
    }
    if all_edge_cases:
        doc["edge_cases"] = all_edge_cases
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

    doc = generate(paths.feature_dir, paths.root)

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
    print(f"  Sections combined: {len(doc['sources'])}")
    print(f"  Scenarios: {len(doc['scenarios'])}")
    print(f"  Requirements: {len(doc['requirements'])}")
    print(f"  Edge cases: {len(doc.get('edge_cases', []))}")
    print(f"  Test case mappings: {len(doc['test_case_mappings'])}")
    keyed = sum(1 for m in doc["test_case_mappings"] if m["xray_test_key"])
    print(f"  Mappings with an Xray key: {keyed}/{len(doc['test_case_mappings'])}")


if __name__ == "__main__":
    main()
