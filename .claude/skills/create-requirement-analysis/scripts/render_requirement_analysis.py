"""Deterministic renderer: RequirementAnalysis.json -> RequirementAnalysis.txt.

This is Phase 1 of the RBST pipeline JSON-first fix. The RA author writes a
schema-conformant *.RequirementAnalysis.json (Passes 1 + 2); this script
renders the human-readable .txt in canonical format.

Design constraints:

- **No LLM calls.** Pure, mechanical transform. Same JSON in -> byte-identical
  .txt out on every run.
- **No external dependencies** beyond the stdlib and the local rbst-lib
  schema (loaded to fail-fast on drift).
- **Two invocation modes:**
    1. ``--base <FeatureKey_or_FolderName>`` -- uses ``rbst.paths.resolve_paths``
       to locate both the input JSON and the output .txt inside
       ``docs/features/<FeatureKey_Name>/``.
    2. Explicit ``<input.json>`` positional + optional ``--out <output.txt>``.
       When ``--out`` is omitted, writes next to the input file
       (``<name>.txt``).

Format spec follows ``references/requirement-analysis-guide.md`` exactly:

    # <title> Test Plan

    ## Requirements Analysis

    | Scenario Name | Requirement | Test Case |
    |---|---|---|
    | Scenario N: <heading>
    |  | N.M <requirement> | N.M.K <test_case> |
    |
    | Scenario N+1: ...

    ## Detailed Test Cases

    | Test Case ID | Test Scenario | Expected Result | Test Data |
    |---|---|---|---|
    | N.M.K | <test_scenario> | <expected_result> | <test_data or dash> |

    ## Edge Cases        (only when edge_cases[] is non-empty)

    | Test Case ID | Test Scenario | Expected Result | Test Data |
    |---|---|---|---|
    | EC-N.M | ... | ... | ... |

    ## Test Coverage Summary

    | Metric | Count |
    |---|---|
    | Gherkin Scenarios | N |
    | Requirements Extracted (x.y) | N |
    | Requirement Test Case IDs (x.y.z) | N |
    | Requirement CSV Rows (after combining) | N |
    | Edge Case Rows (EC-N.M) | N |
    | **Total CSV Rows** | **N** |

    **Notes:**
    - <note 1>
    - <note 2>

Usage
-----

    python3 .claude/skills/create-requirement-analysis/scripts/render_requirement_analysis.py \\
        --base EAS-4121

    python3 .claude/skills/create-requirement-analysis/scripts/render_requirement_analysis.py \\
        docs/features/EAS-4121_PO_Receipt_Capture_Pitch_Document/RequirementAnalysis.json

    python3 .claude/skills/create-requirement-analysis/scripts/render_requirement_analysis.py \\
        --base EAS-4121 --check     # exit non-zero if on-disk .txt drifted

Exit codes
----------

- 0: success (rendered, or --check confirms no drift).
- 1: schema violation, missing input file, or --check drift detected.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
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


SCHEMA_PATH = _HERE.parents[3] / "lib" / "rbst" / "schemas" / "requirement-analysis.schema.json"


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
# Renderer.
# ---------------------------------------------------------------------------

def _scenario_heading(req: dict[str, Any], scenarios_by_id: dict[str, str]) -> str:
    """Prefer requirement.scenario_heading; fall back to scenarios[] lookup."""
    heading = (req.get("scenario_heading") or "").strip()
    if heading:
        # Some authoring flows already prefix the ID+colon ("Scenario 1: ..."),
        # others just have the title. Normalize on the "Scenario N: ..." form.
        sid = req["scenario_id"]
        n = sid.split("-", 1)[1]
        if heading.startswith(f"Scenario {n}:"):
            return heading
        return f"Scenario {n}: {heading}"
    sid = req["scenario_id"]
    n = sid.split("-", 1)[1]
    title = scenarios_by_id.get(sid, "").strip()
    if title:
        return f"Scenario {n}: {title}"
    return f"Scenario {n}"


def _render_requirements_analysis(data: dict[str, Any]) -> list[str]:
    """Render the '## Requirements Analysis' section."""
    lines: list[str] = ["## Requirements Analysis", ""]
    lines.append("| Scenario Name | Requirement | Test Case |")
    lines.append("|---|---|---|")

    scenarios_by_id = {
        s["scenario_id"]: s["scenario_title"]
        for s in data.get("scenarios") or []
    }

    # Group requirements by scenario_id, preserving first-appearance order.
    groups: list[tuple[str, list[dict[str, Any]]]] = []
    seen: dict[str, list[dict[str, Any]]] = {}
    for req in data["requirements"]:
        sid = req["scenario_id"]
        if sid not in seen:
            seen[sid] = []
            groups.append((sid, seen[sid]))
        seen[sid].append(req)

    for idx, (_sid, reqs) in enumerate(groups):
        heading = _scenario_heading(reqs[0], scenarios_by_id)
        lines.append(f"| {heading}")
        for req in reqs:
            rid = req["requirement_id"]
            statement = (req.get("requirement") or "").strip()
            tc_ids = req.get("requirement_test_case_ids") or []
            tc_text = (req.get("test_case") or "").strip()
            # A requirement can be covered by one or several x.y.z IDs. When
            # multiple, the first is the "primary" for display and the rest
            # are noted as "(covered by same test)".
            if len(tc_ids) == 1:
                tc_display = f"{tc_ids[0]} {tc_text}"
            elif len(tc_ids) > 1:
                primary = tc_ids[0]
                covered = ", ".join(tc_ids[1:])
                tc_display = f"{primary} {tc_text} (also covers {covered})"
            else:
                tc_display = tc_text
            lines.append(f"|  | {rid} {statement} | {tc_display} |")
        lines.append("|")
    return lines


def _render_table(header: list[str], rows: list[list[str]]) -> list[str]:
    """Render a simple pipe-table."""
    out = ["| " + " | ".join(header) + " |", "|" + "|".join(["---"] * len(header)) + "|"]
    for row in rows:
        out.append("| " + " | ".join(row) + " |")
    return out


def _dash_if_empty(s: str | None) -> str:
    s = (s or "").strip()
    return s if s else "—"


def _render_detailed_test_cases(data: dict[str, Any]) -> list[str]:
    lines: list[str] = ["## Detailed Test Cases", ""]
    rows = []
    for tc in data["detailed_test_cases"]:
        tid = tc["requirement_test_case_id"]
        rows.append([
            tid,
            (tc.get("test_scenario") or "").strip(),
            (tc.get("expected_result") or "").strip(),
            _dash_if_empty(tc.get("test_data")),
        ])
    lines.extend(_render_table(
        ["Test Case ID", "Test Scenario", "Expected Result", "Test Data"],
        rows,
    ))
    return lines


def _render_edge_cases(data: dict[str, Any]) -> list[str]:
    ec = data.get("edge_cases") or []
    if not ec:
        return []
    lines: list[str] = ["", "## Edge Cases", ""]
    rows = []
    for e in ec:
        rows.append([
            e["test_case_id"],
            (e.get("test_scenario") or "").strip(),
            (e.get("expected_result") or "").strip(),
            _dash_if_empty(e.get("test_data")),
        ])
    lines.extend(_render_table(
        ["Test Case ID", "Test Scenario", "Expected Result", "Test Data"],
        rows,
    ))
    return lines


def _render_coverage_summary(data: dict[str, Any]) -> list[str]:
    # Compute derivable metrics from the JSON.
    unique_scenarios = {r["scenario_id"] for r in data["requirements"]}
    if data.get("scenarios"):
        unique_scenarios |= {s["scenario_id"] for s in data["scenarios"]}
    unique_reqs = {r["requirement_id"] for r in data["requirements"]}
    unique_req_tcs: set[str] = set()
    for r in data["requirements"]:
        for t in r.get("requirement_test_case_ids") or []:
            unique_req_tcs.add(t)
    edge_cases = data.get("edge_cases") or []

    # "Requirement CSV Rows (after combining)" is not derivable from the RA
    # JSON alone — it depends on combination decisions made by the CSV
    # author. At the RA stage we honestly report it as == the requirement
    # TC ID count. If the CSV combines rows, the CSV author can update
    # coverage_summary_notes; we don't lie about it here.
    req_csv_rows = len(unique_req_tcs)
    edge_case_rows = len(edge_cases)
    total_csv_rows = req_csv_rows + edge_case_rows

    lines: list[str] = ["", "## Test Coverage Summary", ""]
    lines.append("| Metric | Count |")
    lines.append("|---|---|")
    lines.append(f"| Gherkin Scenarios | {len(unique_scenarios)} |")
    lines.append(f"| Requirements Extracted (x.y) | {len(unique_reqs)} |")
    lines.append(f"| Requirement Test Case IDs (x.y.z) | {len(unique_req_tcs)} |")
    lines.append(f"| Requirement CSV Rows (after combining) | {req_csv_rows} |")
    lines.append(f"| Edge Case Rows (EC-N.M) | {edge_case_rows} |")
    lines.append(f"| **Total CSV Rows** | **{total_csv_rows}** |")
    return lines


def _render_notes(data: dict[str, Any]) -> list[str]:
    notes = data.get("coverage_summary_notes") or []
    if not notes:
        return []
    lines: list[str] = ["", "**Notes:**"]
    for n in notes:
        text = str(n).strip()
        if text:
            lines.append(f"- {text}")
    return lines


def render(data: dict[str, Any]) -> str:
    """Render a full RequirementAnalysis JSON into the canonical .txt string."""
    lines: list[str] = []
    lines.append(f"# {data['title']} Test Plan")
    lines.append("")
    lines.extend(_render_requirements_analysis(data))
    lines.append("")
    lines.extend(_render_detailed_test_cases(data))
    lines.extend(_render_edge_cases(data))
    lines.extend(_render_coverage_summary(data))
    lines.extend(_render_notes(data))
    lines.append("")  # trailing newline
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI.
# ---------------------------------------------------------------------------

def _resolve_input_output(
    args: argparse.Namespace,
) -> tuple[pathlib.Path, pathlib.Path]:
    if args.base:
        paths = resolve_paths(args.base)
        in_path = paths.requirement_analysis_json
        out_path = (
            pathlib.Path(args.out).resolve()
            if args.out
            else paths.requirement_analysis_txt
        )
        return in_path, out_path
    if not args.input:
        raise SystemExit(
            "error: pass either --base <FeatureKey> or an explicit "
            "<input.json> positional path."
        )
    in_path = pathlib.Path(args.input).resolve()
    if args.out:
        return in_path, pathlib.Path(args.out).resolve()
    if in_path.name.endswith(".RequirementAnalysis.json"):
        out_name = in_path.name[: -len(".RequirementAnalysis.json")] + ".RequirementAnalysis.txt"
    elif in_path.name == "RequirementAnalysis.json":
        out_name = "RequirementAnalysis.txt"
    else:
        out_name = in_path.stem + ".txt"
    return in_path, in_path.parent / out_name


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Deterministic renderer: RequirementAnalysis.json -> "
            "RequirementAnalysis.txt. Pure transform, no LLM. Same JSON "
            "in -> byte-identical .txt out."
        )
    )
    parser.add_argument(
        "input",
        nargs="?",
        help=(
            "Explicit path to RequirementAnalysis.json. Optional when --base "
            "is given."
        ),
    )
    parser.add_argument(
        "--base",
        help=(
            "Jira feature key (e.g. EAS-4121) or feature folder name. Uses "
            "rbst-lib path resolution to locate input/output inside "
            "docs/features/<FeatureKey_Name>/."
        ),
    )
    parser.add_argument(
        "--out",
        help="Explicit output path (overrides the default).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help=(
            "Exit non-zero if the on-disk .txt differs from what the renderer "
            "would produce (useful in CI)."
        ),
    )
    args = parser.parse_args(argv)

    in_path, out_path = _resolve_input_output(args)
    if not in_path.exists():
        print(f"error: input JSON does not exist: {in_path}", file=sys.stderr)
        return 1

    with in_path.open() as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError as e:
            print(f"error: {in_path} is not valid JSON: {e}", file=sys.stderr)
            return 1

    schema_errors = _validate_schema(data)
    if schema_errors:
        print(f"error: {in_path} fails RequirementAnalysis schema:", file=sys.stderr)
        for err in schema_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    rendered = render(data)

    if args.check:
        if not out_path.exists():
            print(f"error: {out_path} does not exist; cannot --check", file=sys.stderr)
            return 1
        current = out_path.read_text()
        if current == rendered:
            print(f"ok: {out_path.name} is in sync with {in_path.name}")
            return 0
        print(
            f"error: {out_path} has drifted from what the renderer would "
            f"produce from {in_path.name}. Re-run without --check to "
            "regenerate.",
            file=sys.stderr,
        )
        return 1

    out_path.write_text(rendered)
    print(f"wrote {out_path} ({len(rendered)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
