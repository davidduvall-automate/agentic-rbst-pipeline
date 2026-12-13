#!/usr/bin/env python3
"""RBST artifact validator.

Validates the four JSON source files and any rendered TestCases.csv for a
single artifact base name against the canonical RBST rules. See the sibling
SKILL.md for the full contract.

Usage:
    python3 validate.py --base <name> [--root <path>] [--docs <path>]

Exit codes:
    0  validation passed (warnings may still be printed)
    1  one or more errors
    2  invocation error (bad args)
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import pathlib
import re
import sys
from typing import Any

# --- Make the rbst lib package importable -----------------------------------
_HERE = pathlib.Path(__file__).resolve()
_RBST_SHARED_SCRIPTS = _HERE.parents[3] / "lib" / "rbst" / "scripts"
sys.path.insert(0, str(_RBST_SHARED_SCRIPTS))

from rbst.enums import (  # noqa: E402  # type: ignore[import]
    ASSERT_ACTION_PREFIX,
    COVERAGE_DECISIONS,
    TEST_CASE_AAA_PHASES,
    TITLE_RE,
    XRAY_TEST_TYPES_LOCAL_AUTHORING,
)
from rbst.labels import (  # noqa: E402  # type: ignore[import]
    PRIORITY_DRIVEN_LABELS,
    REQUIRED_RBST_CATEGORY_LABELS,
    TEST_TYPE_LABEL_TO_XRAY_FIELD,
    TEST_TYPE_LABELS,
    UnsupportedLabelError,
    gating_label_title_mismatches,
    normalize_rbst_labels,
    rejected_combinations,
    required_labels_for_priority,
)
from rbst.paths import (  # noqa: E402  # type: ignore[import]
    resolve_paths,
)
from rbst.user_groups import (  # noqa: E402  # type: ignore[import]
    VALID_USER_GROUPS,
)

try:
    from jsonschema import Draft202012Validator
except ImportError:  # pragma: no cover
    print(
        "error: jsonschema is not installed. Run "
        "`python3 -m pip install -r requirements.txt` first.",
        file=sys.stderr,
    )
    raise

# --- Constants ---------------------------------------------------------------
SCHEMA_DIR = _HERE.parents[3] / "lib" / "rbst" / "schemas"
SCHEMA_PATHS = {
    "gherkin": SCHEMA_DIR / "gherkin-bdd.schema.json",
    "requirement_analysis": SCHEMA_DIR / "requirement-analysis.schema.json",
    "test_cases": SCHEMA_DIR / "test-cases.schema.json",
    "traceability": SCHEMA_DIR / "traceability.schema.json",
}

REQUIRED_CSV_COLUMNS = [
    "Local Test Case ID",
    "Requirement Test Case IDs",
    "Gherkin Scenario IDs",
    "Summary",
    "Priority",
    "Test Type",
    "Labels",
    "User Group",
    "Linked Work Item",
    "Preconditions",
    "Step Number",
    "Step Phase",
    "Step Action",
    "Step Data",
    "Step Expected Result",
]

TICKET_RE = re.compile(r"^[A-Z][A-Z0-9]*(-[0-9]+)?$")

# TITLE_RE is imported from rbst.enums (single canonical regex — see
# rbst/enums.py TITLE_RE_PATTERN and title-convention.md for the spec).

# Common imperative verbs that signal a non-declarative title outcome.
# These are checked heuristically — a warning, not a hard error — because
# some nouns happen to coincide with verb forms (e.g. "Receive date", "Cancel
# at boundary"). The warning prompts manual review rather than blocking.
_IMPERATIVE_STARTERS = {
    "confirm", "open", "search", "choose", "select", "approve", "deny",
    "cancel", "create", "add", "receive", "change", "edit", "submit",
    "adjust", "exclude", "pair", "re-pair", "clear", "go", "capture",
    "offer", "load", "delete", "remove", "update", "set", "toggle",
    "enable", "disable", "check", "uncheck", "pick", "download",
    "upload", "navigate", "click", "enter", "type", "fill", "save",
    "send", "request", "review", "process", "match", "scan", "print",
}


# --- Helpers -----------------------------------------------------------------
def _load_json(
    path: pathlib.Path, label: str, errors: list[str]
) -> Any | None:
    if not path.exists():
        return None
    try:
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)
    except json.JSONDecodeError as exc:
        errors.append(f"{label}: invalid JSON at {path}: {exc}")
        return None


def _validate_schema(
    payload: Any, schema_key: str, label: str, errors: list[str]
) -> None:
    if payload is None:
        return
    schema_path = SCHEMA_PATHS[schema_key]
    with schema_path.open("r", encoding="utf-8") as fh:
        schema = json.load(fh)
    validator = Draft202012Validator(schema)
    schema_errors = sorted(
        validator.iter_errors(payload), key=lambda e: e.path
    )
    for err in schema_errors:
        loc = "/".join(str(p) for p in err.absolute_path) or "<root>"
        errors.append(f"{label} schema: {loc}: {err.message}")


def _splitlist(value: str | None) -> list[str]:
    if not value:
        return []
    seen: set[str] = set()
    out: list[str] = []
    for token in str(value).split(";"):
        t = token.strip()
        if t and t not in seen:
            seen.add(t)
            out.append(t)
    return out


# --- Cross-source consistency ------------------------------------------------
def _validate_cross_source(
    gherkin: dict | None,
    req: dict | None,
    trace: dict | None,
    test_cases: dict | None,
    errors: list[str],
) -> None:
    scenario_ids: set[str] = set()
    if gherkin:
        for scen in gherkin.get("scenarios") or []:
            sid = str(scen.get("scenario_id") or "").strip()
            if sid:
                scenario_ids.add(sid)

    requirement_ids: set[str] = set()
    requirement_test_case_ids: set[str] = set()
    edge_test_case_ids: set[str] = set()
    detailed_case_ids: set[str] = set()
    if req:
        edge_test_case_ids = {
            str(e.get("test_case_id") or "").strip()
            for e in req.get("edge_cases") or []
            if e.get("test_case_id")
        }
        for r in req.get("requirements") or []:
            rid = str(r.get("requirement_id") or "").strip()
            sid = str(r.get("scenario_id") or "").strip()
            if rid:
                requirement_ids.add(rid)
            if sid and gherkin and sid not in scenario_ids:
                errors.append(
                    f"requirement {rid or '<unknown>'} references missing "
                    f"scenario {sid}."
                )
            for rcid in r.get("requirement_test_case_ids") or []:
                requirement_test_case_ids.add(str(rcid).strip())
        for entry in req.get("detailed_test_cases") or []:
            cid = str(entry.get("requirement_test_case_id") or "").strip()
            if cid:
                detailed_case_ids.add(cid)
        for rcid in requirement_test_case_ids:
            if rcid not in detailed_case_ids:
                errors.append(
                    f"requirement test case id {rcid} is missing from "
                    "detailed_test_cases."
                )

    trace_req_ids: set[str] = set()
    trace_scen_ids: set[str] = set()
    if trace:
        for r in trace.get("requirements") or []:
            rid = str(r.get("requirement_id") or "").strip()
            if rid:
                trace_req_ids.add(rid)
        for s in trace.get("scenarios") or []:
            sid = str(s.get("scenario_id") or "").strip()
            if sid:
                trace_scen_ids.add(sid)
        for rid in requirement_ids:
            if rid not in trace_req_ids:
                errors.append(f"traceability is missing requirement {rid}.")
        for sid in scenario_ids:
            if sid not in trace_scen_ids:
                errors.append(f"traceability is missing scenario {sid}.")

    local_case_ids: set[str] = set()
    if test_cases:
        for tc in test_cases.get("cases") or []:
            cid = str(tc.get("id") or "").strip()
            if cid:
                local_case_ids.add(cid)
        if trace:
            for mapping in trace.get("test_case_mappings") or []:
                lid = str(mapping.get("local_case_id") or "").strip()
                if lid and lid not in local_case_ids:
                    errors.append(
                        f"traceability mapping local_case_id {lid} is missing "
                        "from test-cases source."
                    )
        for tc in test_cases.get("cases") or []:
            tid = tc.get("id") or "<unknown>"
            for sid in tc.get("gherkin_scenario_ids") or []:
                if scenario_ids and str(sid).strip() not in scenario_ids:
                    errors.append(
                        f"test-cases case {tid} references missing "
                        f"scenario {sid}."
                    )
            for rid in tc.get("requirement_ids") or []:
                if requirement_ids and str(rid).strip() not in requirement_ids:
                    errors.append(
                        f"test-cases case {tid} references missing "
                        f"requirement {rid}."
                    )
            for rcid in tc.get("requirement_test_case_ids") or []:
                if (
                    req is not None
                    and str(rcid).strip() not in (requirement_test_case_ids | edge_test_case_ids)
                ):
                    errors.append(
                        f"test-cases case {tid} references missing "
                        f"requirement_test_case_id {rcid}."
                    )


# --- Traceability content rules ---------------------------------------------
def _validate_traceability(
    trace: dict | None, errors: list[str]
) -> dict[str, Any] | None:
    if not trace:
        return None

    scenarios = trace.get("scenarios") or []
    requirements = trace.get("requirements") or []
    edge_cases = trace.get("edge_cases") or []
    mappings = trace.get("test_case_mappings") or []
    not_authored = trace.get("not_test_authored_requirements") or []

    if not scenarios:
        errors.append("traceability must contain at least one scenario.")
    if not requirements:
        errors.append("traceability must contain at least one requirement.")
    if not mappings:
        errors.append(
            "traceability must contain at least one test_case_mapping."
        )

    not_authored_ids: set[str] = set()
    for entry in not_authored:
        rid = str(entry.get("requirement_id") or "").strip()
        if not rid:
            errors.append(
                "not_test_authored_requirements entry is missing "
                "requirement_id."
            )
            continue
        if not str(entry.get("reason") or "").strip():
            errors.append(
                f"not_test_authored_requirements entry {rid} is "
                "missing a reason."
            )
        not_authored_ids.add(rid)

    scenario_ids: set[str] = set()
    for scen in scenarios:
        sid = str(scen.get("scenario_id") or "").strip()
        if sid:
            scenario_ids.add(sid)

    req_ids: set[str] = set()
    req_test_case_ids: set[str] = set()
    requirements_by_scenario: dict[str, list[str]] = {}

    for r in requirements:
        rid = str(r.get("requirement_id") or "").strip()
        sid = str(r.get("scenario_id") or "").strip()
        case_ids = _splitlist(
            ";".join(r.get("requirement_test_case_ids") or [])
        )
        if not rid:
            errors.append(
                "traceability requirement is missing requirement_id."
            )
            continue
        req_ids.add(rid)
        if not sid or sid not in scenario_ids:
            errors.append(
                f"traceability requirement {rid} references unknown "
                f'scenario_id "{sid}".'
            )
        else:
            requirements_by_scenario.setdefault(sid, []).append(rid)
        if not case_ids:
            if rid not in not_authored_ids:
                errors.append(
                    f"traceability requirement {rid} must include at "
                    "least one requirement_test_case_id, or be listed in "
                    "not_test_authored_requirements with a reason."
                )
        elif rid in not_authored_ids:
            errors.append(
                f"traceability requirement {rid} appears in both requirements "
                "(with test case IDs) and not_test_authored_requirements — "
                "remove it from one."
            )
        req_test_case_ids.update(case_ids)

    for sid in scenario_ids:
        if not requirements_by_scenario.get(sid):
            errors.append(
                f"traceability scenario {sid} is not mapped to any "
                "requirement."
            )

    ec_ids: set[str] = set()
    ec_test_case_ids: set[str] = set()
    for ec in edge_cases:
        ecid = str(ec.get("edge_case_id") or "").strip()
        sid = str(ec.get("scenario_id") or "").strip()
        case_ids = _splitlist(";".join(ec.get("test_case_ids") or []))
        if not ecid:
            errors.append(
                "traceability edge_case is missing edge_case_id."
            )
            continue
        ec_ids.add(ecid)
        if sid and sid not in scenario_ids:
            errors.append(
                f"traceability edge_case {ecid} references unknown "
                f'scenario_id "{sid}".'
            )
        if not case_ids:
            errors.append(
                f"traceability edge_case {ecid} must include at least one "
                "test_case_id."
            )
        ec_test_case_ids.update(case_ids)

    all_known_case_ids = req_test_case_ids | ec_test_case_ids

    mapped_req_case_ids: set[str] = set()
    mappings_by_local: dict[str, dict[str, Any]] = {}

    for m in mappings:
        lid = str(m.get("local_case_id") or "").strip()
        decision = str(m.get("coverage_decision") or "").strip()
        xray_key = str(m.get("xray_test_key") or "").strip()
        coverage_notes = str(m.get("coverage_notes") or "").strip()
        waiver_reason = str(m.get("waiver_reason") or "").strip()
        case_ids = _splitlist(
            ";".join(m.get("requirement_test_case_ids") or [])
        )

        if not lid:
            errors.append("traceability mapping is missing local_case_id.")
            continue
        if lid in mappings_by_local:
            errors.append(
                f"traceability has duplicate test_case_mapping "
                f'local_case_id "{lid}".',
            )

        if decision not in COVERAGE_DECISIONS:
            errors.append(
                f"traceability mapping {lid} has invalid "
                f'coverage_decision "{decision}".',
            )

        if not case_ids:
            errors.append(
                f"traceability mapping {lid} must include at least one "
                "requirement_test_case_id."
            )
        for rcid in case_ids:
            mapped_req_case_ids.add(rcid)
            if rcid not in all_known_case_ids:
                errors.append(
                    f"traceability mapping {lid} references unknown "
                    f'requirement_test_case_id "{rcid}".'
                )

        if decision in {"existing-reuse", "existing-update"}:
            if not xray_key:
                errors.append(
                    f"traceability mapping {lid} requires xray_test_key for "
                    f"coverage_decision {decision}."
                )
            if not coverage_notes:
                errors.append(
                    f"traceability mapping {lid} requires evidence notes in "
                    f"coverage_notes for coverage_decision {decision}."
                )
        if decision == "waived" and not waiver_reason and not coverage_notes:
            errors.append(
                f"traceability mapping {lid} requires waiver_reason or "
                "coverage_notes when coverage_decision is waived."
            )

        mappings_by_local[lid] = {
            "local_case_id": lid,
            "decision": decision,
            "test_case_ids": set(case_ids),
        }

    for rcid in req_test_case_ids:
        if rcid not in mapped_req_case_ids:
            errors.append(
                f"traceability requirement_test_case_id {rcid} is not mapped "
                "by any test_case_mapping."
            )

    for ecid in ec_test_case_ids:
        if ecid not in mapped_req_case_ids:
            errors.append(
                f"traceability edge_case test_case_id {ecid} is not mapped "
                "by any test_case_mapping."
            )

    return {
        "scenario_ids": scenario_ids,
        "requirement_ids": req_ids,
        "requirement_test_case_ids": all_known_case_ids,
        "edge_case_ids": ec_ids,
        "mappings_by_local": mappings_by_local,
    }


# --- Test cases source rules -------------------------------------------------
def _validate_test_cases(
    tc_payload: dict | None,
    ticket: str | None,
    trace_state: dict | None,
    errors: list[str],
    warnings: list[str] | None = None,
) -> dict[str, Any] | None:
    if not tc_payload:
        return None

    cases = tc_payload.get("cases") or []
    if not cases:
        errors.append(
            "test-cases source must contain a non-empty cases array."
        )
        return {"by_id": {}}

    case_by_id: dict[str, dict[str, Any]] = {}

    for tc in cases:
        cid = str(tc.get("id") or "").strip()
        if not cid:
            errors.append("test-cases source contains a case without id.")
            continue
        if cid in case_by_id:
            errors.append(
                f"test-cases source contains duplicate case id {cid}."
            )
            continue

        title = str(tc.get("title") or "").strip()
        priority = str(tc.get("priority") or "").strip()
        xray_type = str(tc.get("xray_test_type") or "").strip()
        linked = str(tc.get("linked_work_item") or "").strip()
        user_group = str(tc.get("user_group") or "").strip()
        labels = [
            str(v).strip()
            for v in (tc.get("labels") or [])
            if str(v).strip()
        ]
        gherkin_scen_ids = [
            str(v).strip()
            for v in (tc.get("gherkin_scenario_ids") or [])
            if str(v).strip()
        ]
        req_ids = [
            str(v).strip()
            for v in (tc.get("requirement_ids") or [])
            if str(v).strip()
        ]
        req_tc_ids = [
            str(v).strip()
            for v in (tc.get("requirement_test_case_ids") or [])
            if str(v).strip()
        ]
        steps = tc.get("steps") or []

        for field, value in (
            ("title", title),
            ("xray_test_type", xray_type),
            ("linked_work_item", linked),
            ("user_group", user_group),
        ):
            if not value:
                errors.append(f"test-cases case {cid} is missing {field}.")

        if title and not TITLE_RE.match(title):
            errors.append(
                f"test-cases case {cid} title must follow "
                "'<Module> - Verify <Outcome>', '<Module> - <Sub Module> - Verify <Outcome>', or "
                "'<Module> - <Sub Module> - <Sub Section> - Verify <Outcome>' (Sub Section optional, only "
                "when Sub Module is also present) — do NOT include a product-code prefix "
                "('EAS - ', 'BP - ') and the outcome MUST begin with 'Verify' "
                "(e.g. 'Billing Settings General (BP214) - Verify Non-IANA Time Zone Values Are Rejected with HTTP 400')."
            )

        # Declarative voice check (heuristic warning, not a hard error)
        if title:
            parts = title.split(" - ")
            if len(parts) >= 2:
                outcome = parts[-1].strip()
                words = outcome.split(" ")
                # Skip "Verify" prefix (now required) to check the actual outcome word
                if words and words[0].lower().strip('"') == "verify":
                    words = words[1:]
                first_word = words[0].lower().strip('"') if words else ""
                if first_word in _IMPERATIVE_STARTERS:
                    warnings.append(
                        f"test-cases case {cid} title outcome starts with an imperative verb "
                        f"('{outcome.split(' ')[0]}') — use declarative voice instead "
                        f"(e.g. 'Purchase Order Is Approved' not 'Approve the purchase order'). "
                        f"See title-convention.md#declarative-voice-mandatory."
                    )
        if xray_type and xray_type not in XRAY_TEST_TYPES_LOCAL_AUTHORING:
            allowed = ", ".join(f'"{v}"' for v in XRAY_TEST_TYPES_LOCAL_AUTHORING)
            errors.append(
                f'test-cases case {cid} has invalid xray_test_type '
                f'"{xray_type}" '
                f'(must be one of {allowed} per v2.9; '
                'retired v2.9: "UNIT-BE", "UNIT-FE" (developer-owned, out of '
                'RBST\'s scope); retired v2.8 and never reinstated: "Functional" '
                '(old meaning), "Manual", "Automated", "Regression", '
                '"Smoke/Sanity", "Database". Regression/smoke classification '
                'lives in the Priority-driven @regression/@smoke Labels, not '
                'this field).'
            )

        normalized_labels: list[str] = []
        try:
            normalized_labels = normalize_rbst_labels(labels)
        except UnsupportedLabelError as exc:
            errors.append(f"test-cases case {cid}: {exc}")

        if normalized_labels and not any(
            lab in REQUIRED_RBST_CATEGORY_LABELS for lab in normalized_labels
        ):
            errors.append(
                f"test-cases case {cid} must include at least one "
                "allowed RBST category label (@requirement or @edge-case)."
            )

        label_set = set(normalized_labels)

        # v2.8: Test Type label ↔ xray_test_type field pairing. If the case
        # carries exactly one Test Type label, its paired Xray field value
        # (per labels.TEST_TYPE_LABEL_TO_XRAY_FIELD) must match the case's
        # xray_test_type. Cardinality (missing / multiple Test Type labels)
        # is caught separately by rejected_combinations() below.
        test_type_label_hits = label_set & TEST_TYPE_LABELS
        if xray_type and len(test_type_label_hits) == 1:
            (tt_label,) = test_type_label_hits
            expected_field = TEST_TYPE_LABEL_TO_XRAY_FIELD[tt_label]
            if xray_type != expected_field:
                errors.append(
                    f'test-cases case {cid} has xray_test_type '
                    f'"{xray_type}" but Test Type label {tt_label} '
                    f'requires xray_test_type "{expected_field}" '
                    "(per labels.TEST_TYPE_LABEL_TO_XRAY_FIELD)."
                )
        if "@edge-case" in label_set:
            forbidden = label_set & PRIORITY_DRIVEN_LABELS
            if forbidden:
                errors.append(
                    f"test-cases case {cid} is an @edge-case test but "
                    f"carries {', '.join(sorted(forbidden))} — edge cases "
                    "never get @regression or @smoke, regardless of priority."
                )
        elif "@requirement" in label_set:
            required_extra = required_labels_for_priority(
                priority, label_set
            )
            missing = required_extra - label_set
            if missing:
                errors.append(
                    f'test-cases case {cid} has priority "{priority}" and '
                    f"must also carry {', '.join(sorted(missing))} in Labels."
                )
            not_allowed = (label_set & PRIORITY_DRIVEN_LABELS) - required_extra
            if not_allowed:
                errors.append(
                    f'test-cases case {cid} has priority "{priority}" and '
                    f"must NOT carry {', '.join(sorted(not_allowed))} in "
                    "Labels (reserved for higher-priority tests)."
                )

        if normalized_labels:
            for issue in rejected_combinations(label_set, priority=priority):
                errors.append(f"test-cases case {cid} {issue}.")

        if title:
            for issue in gating_label_title_mismatches(title, label_set):
                errors.append(f"test-cases case {cid} {issue}.")

        if user_group.startswith("@"):
            errors.append(
                f"test-cases case {cid} user_group must be a plain "
                "group name, "
                "not a label."
            )
        if user_group and user_group not in VALID_USER_GROUPS:
            errors.append(
                f'test-cases case {cid} has unknown user_group "{user_group}".'
            )
        if ticket and linked and linked != ticket:
            errors.append(
                f"test-cases case {cid} linked_work_item must match ticket "
                f"{ticket} (found {linked})."
            )

        if not gherkin_scen_ids:
            errors.append(
                f"test-cases case {cid} must include at least one "
                "gherkin_scenario_id."
            )
        if not req_ids and "@edge-case" not in label_set:
            errors.append(
                f"test-cases case {cid} must include at least one "
                "requirement_id."
            )
        if not req_tc_ids:
            errors.append(
                f"test-cases case {cid} must include at least one "
                "requirement_test_case_id."
            )

        if not steps:
            errors.append(
                f"test-cases case {cid} must include at least one step."
            )

        phases_seen: set[str] = set()
        for step in steps:
            phase = str(step.get("phase") or "").strip().lower()
            expected = str(step.get("expected_result") or "").strip()
            if phase not in TEST_CASE_AAA_PHASES:
                errors.append(
                    f"test-cases case {cid} has invalid step phase "
                    f'"{step.get("phase")}".'
                )
            else:
                phases_seen.add(phase)
            action = str(step.get("action") or "").strip()
            if phase == "assert" and not action.startswith(
                ASSERT_ACTION_PREFIX
            ):
                errors.append(
                    f"test-cases case {cid} assert step action must "
                    f'start with "{ASSERT_ACTION_PREFIX}" (Verify moves to Step Action, not Expected Result).'
                )
            if phase == "assert" and not expected:
                errors.append(
                    f"test-cases case {cid} assert step expected_result must be non-empty "
                    f"(state the observable expected outcome, e.g. 'Response status is 200', 'Chart is visible')."
                )
        for required_phase in TEST_CASE_AAA_PHASES:
            if steps and required_phase not in phases_seen:
                errors.append(
                    f"test-cases case {cid} is missing "
                    f"{required_phase.upper()} phase step(s)."
                )

        if trace_state is not None:
            for sid in gherkin_scen_ids:
                if sid not in trace_state["scenario_ids"]:
                    errors.append(
                        f"test-cases case {cid} references unknown "
                        f"gherkin_scenario_id {sid}."
                    )
            for rid in req_ids:
                if rid not in trace_state["requirement_ids"]:
                    errors.append(
                        f"test-cases case {cid} references unknown "
                        f"requirement_id {rid}."
                    )
            for rcid in req_tc_ids:
                if rcid not in trace_state["requirement_test_case_ids"]:
                    errors.append(
                        f"test-cases case {cid} references unknown "
                        f"requirement_test_case_id {rcid}."
                    )
            if cid not in trace_state["mappings_by_local"]:
                errors.append(
                    f"test-cases case {cid} has no matching traceability "
                    "test_case_mapping.local_case_id."
                )

        case_by_id[cid] = {
            "id": cid,
            "summary": title,
            "requirement_test_case_ids": set(req_tc_ids),
        }

    if trace_state is not None:
        for lid in trace_state["mappings_by_local"].keys():
            if lid not in case_by_id:
                errors.append(
                    f"traceability mapping {lid} has no matching test-cases "
                    "source case id."
                )

    return {"by_id": case_by_id}


# --- CSV rules ---------------------------------------------------------------
def _validate_csv(
    csv_text: str,
    trace_state: dict | None,
    errors: list[str],
    warnings: list[str],
) -> dict[str, Any] | None:
    rows = list(csv.reader(io.StringIO(csv_text)))
    if not rows:
        errors.append("TestCases.csv is empty.")
        return None

    header_idx = -1
    headers: list[str] = []
    for i, row in enumerate(rows):
        stripped = [c.strip() for c in row]
        if all(col in stripped for col in REQUIRED_CSV_COLUMNS):
            header_idx = i
            headers = stripped
            break
    if header_idx < 0:
        errors.append(
            "TestCases.csv is missing a header row with all 15 "
            "required RBST columns."
        )
        return None

    groups: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    blank_lines_between = 0
    saw_data = False

    # Re-read with a line-aware view so we can detect blank lines accurately.
    raw_lines = csv_text.splitlines()
    # Find the same header position in raw_lines (rows index = line index when
    # there are no embedded newlines, which RBST CSV does not use).
    for line_no in range(header_idx + 1, len(raw_lines)):
        line = raw_lines[line_no]
        if not line.strip():
            if saw_data:
                blank_lines_between += 1
            continue
        # Parse this one line as CSV.
        try:
            values = next(csv.reader(io.StringIO(line)))
        except StopIteration:
            continue
        row = {
            h: (values[i] if i < len(values) else "")
            for i, h in enumerate(headers)
        }
        local_id = (row.get("Local Test Case ID") or "").strip()
        summary = (row.get("Summary") or "").strip()
        key = local_id or summary
        if not key:
            errors.append(
                f"CSV line {line_no + 1} is missing both Local Test Case ID "
                "and Summary."
            )
            continue
        if current is None:
            current = {
                "key": key, "local_id": local_id,
                "summary": summary, "rows": [],
            }
            groups.append(current)
        elif key != current["key"]:
            if blank_lines_between != 1:
                errors.append(
                    f"CSV transition from {current['key']} to {key} must have "
                    f"exactly one blank separator line "
                    f"(found {blank_lines_between})."
                )
            current = {
                "key": key, "local_id": local_id,
                "summary": summary, "rows": [],
            }
            groups.append(current)
        elif blank_lines_between > 0:
            errors.append(
                f"CSV group {key} contains blank separator line(s) inside the "
                "same logical test case."
            )
        blank_lines_between = 0
        saw_data = True
        row["__line"] = line_no + 1
        current["rows"].append(row)
        if current["summary"] and summary and current["summary"] != summary:
            errors.append(
                f"CSV group {key} has inconsistent Summary values "
                f"(line {line_no + 1})."
            )

    for group in groups:
        phases: set[str] = set()
        expected_step = 1
        for row in group["rows"]:
            line = row["__line"]
            phase = (row.get("Step Phase") or "").strip().lower()
            step_raw = (row.get("Step Number") or "").strip()
            try:
                step_num = int(step_raw)
            except ValueError:
                step_num = -1
            if step_num <= 0:
                errors.append(
                    f'CSV row {line} has invalid Step Number "{step_raw}".'
                )
            elif step_num != expected_step:
                errors.append(
                    f"CSV group {group['key']} must have sequential Step "
                    f"Number values starting at 1 (line {line}, expected "
                    f"{expected_step}, found {step_num})."
                )
                expected_step = step_num
            expected_step += 1

            if phase not in TEST_CASE_AAA_PHASES:
                errors.append(
                    f'CSV row {line} has invalid Step Phase '
                    f'"{row.get("Step Phase")}".'
                )
            else:
                phases.add(phase)

            step_action = (row.get("Step Action") or "").strip()
            step_expected = (row.get("Step Expected Result") or "").strip()
            if phase == "assert" and not step_action.startswith(
                ASSERT_ACTION_PREFIX
            ):
                errors.append(
                    f"CSV row {line} assert Step Action must start with "
                    f'"{ASSERT_ACTION_PREFIX}" (Verify belongs in Step Action, not Step Expected Result).'
                )
            if phase == "assert" and not step_expected:
                errors.append(
                    f"CSV row {line} assert Step Expected Result must be non-empty "
                    f"(state the observable expected outcome, e.g. 'Response status is 200', 'Chart is visible')."
                )

        for required_phase in TEST_CASE_AAA_PHASES:
            if required_phase not in phases:
                errors.append(
                    f"CSV group {group['key']} is missing "
                    f"{required_phase.upper()} phase step(s)."
                )

    for group in groups:
        group_key = group["key"]
        first_row = group["rows"][0] if group["rows"] else {}
        priority = (first_row.get("Priority") or "").strip()
        labels_raw = (first_row.get("Labels") or "").strip()
        test_type_field = (first_row.get("Test Type") or "").strip()

        normalized_labels: list[str] = []
        try:
            normalized_labels = normalize_rbst_labels(labels_raw)
        except UnsupportedLabelError as exc:
            errors.append(f"CSV group {group_key}: {exc}")
        label_set = set(normalized_labels)

        # v2.9: Test Type field must be one of API/E2E/FUNCTIONAL/UI.
        if test_type_field and test_type_field not in XRAY_TEST_TYPES_LOCAL_AUTHORING:
            allowed = ", ".join(f'"{v}"' for v in XRAY_TEST_TYPES_LOCAL_AUTHORING)
            errors.append(
                f'CSV group {group_key} has invalid Test Type '
                f'"{test_type_field}" (must be one of {allowed} per v2.9; '
                'retired v2.9: "UNIT-BE", "UNIT-FE" (developer-owned, out of '
                'RBST\'s scope); retired v2.8 and never reinstated: '
                '"Functional" (old meaning), "Manual", "Automated", '
                '"Regression", "Smoke/Sanity", "Database").'
            )

        # v2.9: Test Type label ↔ Test Type field pairing. If the group
        # carries exactly one Test Type label, its paired Xray field value
        # (per labels.TEST_TYPE_LABEL_TO_XRAY_FIELD) must match the CSV
        # Test Type cell.
        test_type_label_hits = label_set & TEST_TYPE_LABELS
        if test_type_field and len(test_type_label_hits) == 1:
            (tt_label,) = test_type_label_hits
            expected_field = TEST_TYPE_LABEL_TO_XRAY_FIELD[tt_label]
            if test_type_field != expected_field:
                errors.append(
                    f'CSV group {group_key} has Test Type '
                    f'"{test_type_field}" but Test Type label {tt_label} '
                    f'requires Test Type "{expected_field}" '
                    "(per labels.TEST_TYPE_LABEL_TO_XRAY_FIELD)."
                )

        if normalized_labels and not any(
            lab in REQUIRED_RBST_CATEGORY_LABELS for lab in normalized_labels
        ):
            errors.append(
                f"CSV group {group_key} must include at least one allowed "
                "RBST category label (@requirement or @edge-case)."
            )

        if "@edge-case" in label_set:
            forbidden = label_set & PRIORITY_DRIVEN_LABELS
            if forbidden:
                errors.append(
                    f"CSV group {group_key} is an @edge-case test but "
                    f"carries {', '.join(sorted(forbidden))} — edge cases "
                    "never get @regression or @smoke, regardless of priority."
                )
        elif "@requirement" in label_set:
            required_extra = required_labels_for_priority(
                priority, label_set
            )
            missing = required_extra - label_set
            if missing:
                errors.append(
                    f'CSV group {group_key} has priority "{priority}" and '
                    f"must also carry {', '.join(sorted(missing))} in Labels."
                )
            not_allowed = (label_set & PRIORITY_DRIVEN_LABELS) - required_extra
            if not_allowed:
                errors.append(
                    f'CSV group {group_key} has priority "{priority}" and '
                    f"must NOT carry {', '.join(sorted(not_allowed))} in "
                    "Labels (reserved for higher-priority tests)."
                )

        if normalized_labels:
            for issue in rejected_combinations(label_set, priority=priority):
                errors.append(f"CSV group {group_key} {issue}.")

        if group["summary"]:
            for issue in gating_label_title_mismatches(
                group["summary"], label_set
            ):
                errors.append(f"CSV group {group_key} {issue}.")

            # Declarative voice check (heuristic warning)
            parts = group["summary"].split(" - ")
            if len(parts) >= 2:
                outcome = parts[-1].strip()
                words = outcome.split(" ")
                # Skip "Verify" prefix (now required) to check the actual outcome word
                if words and words[0].lower().strip('"') == "verify":
                    words = words[1:]
                first_word = words[0].lower().strip('"') if words else ""
                if first_word in _IMPERATIVE_STARTERS:
                    warnings.append(
                        f"CSV group {group_key} title outcome starts with an "
                        f"imperative verb ('{outcome.split(' ')[0]}') — use "
                        f"declarative voice instead (e.g. 'Verify Purchase Order Is "
                        f"Approved' not 'Verify Approve the purchase order'). "
                        f"See title-convention.md#declarative-voice-mandatory."
                    )

    # Cross-check CSV requirement_test_case_ids against traceability mappings.
    if trace_state is not None:
        for group in groups:
            lid = group["local_id"]
            if not lid:
                continue
            mapping = trace_state["mappings_by_local"].get(lid)
            if not mapping:
                errors.append(
                    f"CSV group {lid} has no matching traceability mapping."
                )
                continue
            csv_ids = set(
                _splitlist(
                    (
                        group["rows"][0].get(
                            "Requirement Test Case IDs"
                        ) or ""
                    ).strip()
                )
            )
            for rcid in csv_ids:
                if rcid not in mapping["test_case_ids"]:
                    errors.append(
                        f"CSV group {lid} requirement_test_case_id {rcid} is "
                        "missing from traceability mapping."
                    )

    return {"groups": groups, "headers": headers}


# --- Main --------------------------------------------------------------------
def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="validate-rbst-artifacts",
        description=(
            "Validate the JSON-first RBST artifact set for a base name."
        ),
    )
    parser.add_argument(
        "--base",
        required=True,
        help="Artifact base name (e.g. EAS-3158 or LUI_Pitch_1_Access).",
    )
    parser.add_argument(
        "--root",
        default=None,
        help="Repo root (defaults to cwd).",
    )
    parser.add_argument(
        "--docs",
        default=None,
        help="docs directory (defaults to <root>/docs).",
    )
    args = parser.parse_args(argv)

    paths = resolve_paths(args.base, root=args.root, docs_dir=args.docs)

    errors: list[str] = []
    warnings: list[str] = []

    gherkin = _load_json(paths.gherkin_bdd_json, "GherkinBDD.json", errors)
    req = _load_json(
        paths.requirement_analysis_json, "RequirementAnalysis.json", errors
    )
    trace_src = _load_json(
        paths.traceability_source_json, "traceability.source.json", errors
    )
    if trace_src is None:
        trace_src = _load_json(
            paths.traceability_json, "traceability.json", errors
        )
    test_cases = _load_json(
        paths.test_cases_source_json, "TestCases.source.json", errors
    )

    if not any(
        (gherkin, req, trace_src, test_cases, paths.test_cases_csv.exists())
    ):
        print(
            f"RBST validation failed: no artifacts found for base={args.base} "
            f"under {paths.docs_dir}",
            file=sys.stderr,
        )
        print(
            "- Expected at least one of: "
            f"{paths.gherkin_bdd_json.relative_to(paths.root)}, "
            f"{paths.requirement_analysis_json.relative_to(paths.root)}, "
            f"{paths.traceability_source_json.relative_to(paths.root)}, "
            f"{paths.test_cases_source_json.relative_to(paths.root)}, "
            f"{paths.test_cases_csv.relative_to(paths.root)}",
            file=sys.stderr,
        )
        return 1

    _validate_schema(gherkin, "gherkin", "GherkinBDD.json", errors)
    _validate_schema(
        req, "requirement_analysis", "RequirementAnalysis.json", errors
    )
    _validate_schema(
        trace_src, "traceability", "traceability.source.json", errors
    )
    _validate_schema(test_cases, "test_cases", "TestCases.source.json", errors)

    ticket = None
    for payload in (test_cases, req, gherkin, trace_src):
        if not payload:
            continue
        t = payload.get("ticket") or payload.get("ticket_key")
        if t and TICKET_RE.match(str(t)):
            ticket = str(t)
            break

    if ticket is None:
        warnings.append(
            "could not determine ticket key from any source payload; "
            "linked_work_item cross-check skipped."
        )

    trace_state = _validate_traceability(trace_src, errors)
    _validate_test_cases(test_cases, ticket, trace_state, errors, warnings)
    _validate_cross_source(gherkin, req, trace_src, test_cases, errors)

    csv_state = None
    if paths.test_cases_csv.exists():
        csv_text = paths.test_cases_csv.read_text(encoding="utf-8")
        csv_state = _validate_csv(csv_text, trace_state, errors, warnings)
    else:
        warnings.append(
            f"TestCases.csv not found at {paths.test_cases_csv} "
            "\u2014 CSV checks skipped."
        )

    # Report.
    if warnings:
        print("RBST validation warnings:")
        for w in warnings:
            print(f"- {w}")

    if errors:
        print("RBST validation failed:", file=sys.stderr)
        for e in errors:
            print(f"- {e}", file=sys.stderr)
        return 1

    print(f"RBST validation passed for base={args.base} at {paths.docs_dir}")
    if gherkin and isinstance(gherkin.get("scenarios"), list):
        print(f"- Scenarios: {len(gherkin['scenarios'])}")
    if trace_src and isinstance(trace_src.get("requirements"), list):
        print(f"- Traceability requirements: {len(trace_src['requirements'])}")
    if test_cases and isinstance(test_cases.get("cases"), list):
        print(f"- Local test cases: {len(test_cases['cases'])}")
    if csv_state:
        print(f"- CSV groups: {len(csv_state['groups'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
