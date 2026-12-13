"""RBST enums and constants.

Enums used throughout the RBST workflow. The standard is documented in
`update-standards/QA-TestCase-Process.md`.

When updating these, also update the schemas under
`.claude/lib/rbst/schemas/` and the validator tests.
"""

from __future__ import annotations

import re

# AAA phases (matches schema enum for test-case step.phase).
TEST_CASE_AAA_PHASES: tuple[str, ...] = ("arrange", "act", "assert")

# Seven RBST test-case patterns (v2.3 — used for classification + summary rendering).
# Pattern 7 "edge-case" was added in v2.3 for Pass 2 edge case coverage.
TEST_CASE_PATTERNS: tuple[str, ...] = (
    "component-verification",
    "user-action-workflow",
    "negative-access-restricted",
    "error-state-recovery",
    "boundary-limit",
    "multi-step-wizard-navigation",
    "edge-case",
)

# Coverage decisions in traceability.test_case_mappings[].coverage_decision.
COVERAGE_DECISIONS: tuple[str, ...] = (
    "existing-reuse",
    "existing-update",
    "new-create",
    "waived",
)

# Source-status values in GherkinBDD.json (scenarios[].source_status).
SCENARIO_SOURCE_STATUSES: tuple[str, ...] = (
    "Source-provided",
    "Agent-normalized",
    "Mixed",
)

# Source-status values in traceability.json (scenarios[].source_status) — note
# casing differs from GherkinBDD.json (lowercase here, title-case there). This
# matches the schemas in `.claude/lib/rbst/schemas/`.
TRACEABILITY_SCENARIO_SOURCE_STATUSES: tuple[str, ...] = (
    "source-provided",
    "agent-normalized",
    "mixed",
)

# Xray Test Type values (matches schema enum for cases[].xray_test_type).
# Rewritten in v2.9: RBST authors only the QA-owned behavior layer and its
# adjacent interface layer — API / E2E / FUNCTIONAL / UI — paired 1:1 with
# the @api / @e2e / @functional / @ui Test Type labels (see
# labels.TEST_TYPE_LABEL_TO_XRAY_FIELD for the mapping). "UNIT-BE" and
# "UNIT-FE" (v2.8) are retired v2.9 — that layer is developer-owned and out
# of this pipeline's scope (see create-requirement-analysis-guide.md §2b).
# "Functional" (pre-v2.8 meaning), "Regression", "Smoke/Sanity", "Manual"
# were retired v2.8 and stay retired under their old meaning; any test
# still carrying a retired value will fail validation.
XRAY_TEST_TYPES_LOCAL_AUTHORING: tuple[str, ...] = ("API", "E2E", "FUNCTIONAL", "UI")

# Priorities expected by the CSV "Priority" column.
JIRA_PRIORITIES: tuple[str, ...] = (
    "Blocker",
    "Critical",
    "Major",
    "Minor",
    "Trivial",
)

# Mandatory assert-step prefix for the Step Action column.
# "Verify" now lives in the Step Action (left column), not Step Expected Result.
ASSERT_ACTION_PREFIX: str = "Verify"

# --- Test case title regex --------------------------------------------------
#
# The RBST title convention. Full human spec, including the "descriptiveness
# bar" for requirement-based system testing, lives in
# ``.claude/skills/create-test-cases/references/title-convention.md``.
# This module owns the machine-checkable regex so validators and skills
# import the single canonical version rather than re-quoting it.
#
# Regex parts (2-, 3-, or 4-part titles, all requiring a "Verify <Outcome>"
# tail):
#
#     [[KEY] ]  Module   - [Sub Module - [Sub Section - ]] Verify <Outcome>
#     ^^^^^^^^   ^^^^^^     ^^^^^^^^^^^   ^^^^^^^^^^^^^     ^^^^^^^^^^^^^^^^
#     (\[.+\] )? [^-]+ -   ([^-]+ - )?    ([^-]+ - )?       Verify [A-Z]
#
# The leading `[HIVE-XXXXX] ` prefix is a legacy-only exception — new
# authoring never uses it (see title-convention.md "HIVE regression guards —
# no title prefix"), but older HIVE regression-guard titles still carry it
# and must still validate when re-scanned.
#
# The regex intentionally only checks *shape* — declarative voice and the
# descriptiveness bar are enforced elsewhere (validate.py warnings and
# reviewer judgment against title-convention.md).
TITLE_RE_PATTERN: str = (
    r"^(\[[^\]]+\] )?[^-]+ - ([^-]+ - )?([^-]+ - )?Verify [A-Z]"
)

# Pre-compiled version for consumers that check many titles per run. Import
# either the pattern (for citation in error messages) or this compiled
# object (for match/search) — no consumer should call re.compile itself.
TITLE_RE: re.Pattern[str] = re.compile(TITLE_RE_PATTERN, re.UNICODE)
