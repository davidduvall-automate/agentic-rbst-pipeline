---
name: validate-rbst-artifacts
description: Validates a complete set of RBST authoring artifacts (GherkinBDD.json, RequirementAnalysis.json, traceability.source.json, TestCases.source.json) plus the rendered TestCases.csv. Use this skill after authoring or after re-rendering .txt/.csv outputs from their JSON sources, and ALWAYS before presenting an approval packet. Checks JSON Schema conformance, cross-artifact ID consistency, CSV header + blank-line separators, mandatory "Verify" prefix on assert steps, closed RBST label set, valid user-group enum, AAA phase enum, and traceability mapping completeness.
---

# Validate RBST Artifacts

This skill runs the canonical RBST validator against the JSON-first sources
and any rendered outputs for a given artifact base name. It does not modify
files — it only reads and reports.

## When to invoke

- After authoring or editing any of the four JSON source files for an artifact.
- After re-rendering an artifact from its JSON source (e.g. running
  `create-requirement-analysis/scripts/render_requirement_analysis.py`
  to regenerate `RequirementAnalysis.txt`) to confirm the rendered file
  is well-formed and still schema-consistent.
- **Always** before presenting the approval packet (`*.RBST-Summary.md`) to the
  user. Validation failures are a hard gate; do not proceed to Xray import
  until validation passes cleanly.

## Inputs

| Input | Required | Notes |
|---|---|---|
| `--base <name>` | Yes | Either a Jira ticket key (e.g. `EAS-3310`) or a feature folder name (e.g. `EAS-3310_EAS_3116___Agent_Operations_Control_Plane`). For ticket keys, the resolver finds the matching `docs/features/<key>_*/` folder automatically. |
| `--root <path>` | No  | Repo root. Defaults to the current working directory. Use this to validate fixtures or scratch dirs (e.g. `--root /tmp/rbst-EAS-3158`). |
| `--docs <path>` | No  | Override the docs directory. Defaults to `<root>/docs`. |

## Expected file layout (EpicAISystems)

The validator auto-detects one of two layouts based on whether a matching
feature folder exists under `docs/features/`. All files below are optional
except where flagged — if a file is missing the validator skips the checks
that depend on it but does not fail outright, so you can validate partial
progress during authoring.

**Preferred — feature folder layout (current pipeline output):**

```
docs/features/<FeatureKey_Name>/Pitch.txt
docs/features/<FeatureKey_Name>/GherkinBDD.json          [optional; skips gherkin schema checks if absent]
docs/features/<FeatureKey_Name>/GherkinBDD.txt
docs/features/<FeatureKey_Name>/PitchFeedback.md
docs/features/<FeatureKey_Name>/RequirementAnalysis.json [JSON source]
docs/features/<FeatureKey_Name>/RequirementAnalysis.txt
docs/features/<FeatureKey_Name>/traceability.source.json [JSON source, optional]
docs/features/<FeatureKey_Name>/traceability.json        [rendered, optional]
docs/features/<FeatureKey_Name>/TestCases.source.json    [JSON source, optional]
docs/features/<FeatureKey_Name>/TestCases.csv
```

`<FeatureKey_Name>` is the Jira key + underscore-separated readable name
(e.g. `EAS-3310_EAS_3116___Agent_Operations_Control_Plane`). `--base` may be
either the full folder name **or** the bare ticket key — the resolver
discovers the folder by exact match first, then by ticket-key prefix.

**Legacy — per-kind directory layout (older artifacts):**

```
docs/gherkin-bdd/<base>.GherkinBDD.json          [optional; skips gherkin schema checks if absent]
docs/gherkin-bdd/<base>.GherkinBDD.txt           [rendered, optional]
docs/requirement-analysis/<base>.RequirementAnalysis.json   [JSON source]
docs/requirement-analysis/<base>.RequirementAnalysis.txt    [rendered, optional]
docs/traceability/<base>.traceability.source.json   [JSON source]
docs/traceability/<base>.traceability.json          [rendered, optional]
docs/test-cases/<base>.TestCases.source.json     [JSON source]
docs/test-cases/<base>.TestCases.csv             [rendered, optional]
```

The validator looks in the feature folder first; if no feature folder exists
for the requested `--base`, it falls back to the legacy layout.

## How to run

```bash
# Feature folder layout — pass either the ticket key or the folder name
python3 .claude/skills/validate-rbst-artifacts/scripts/validate.py \
  --base EAS-3310

python3 .claude/skills/validate-rbst-artifacts/scripts/validate.py \
  --base EAS-3310_EAS_3116___Agent_Operations_Control_Plane

# Legacy layout (or absent feature folder)
python3 .claude/skills/validate-rbst-artifacts/scripts/validate.py \
  --base EAS-3268_FleetBeat_Configurable_FSS_Metric_Ingestion
```

Or, validating a fixture under a custom root:

```bash
python3 .claude/skills/validate-rbst-artifacts/scripts/validate.py \
  --base EAS-3158 --root /tmp/rbst-EAS-3158
```

## What it checks

**Schema (via JSON Schema Draft 2020-12, from `.claude/lib/rbst/schemas/`):**
- All four source files validate against their respective schemas
- Ticket keys match `^[A-Z]+-[0-9]+$`
- Scenario IDs match `^SCN-[0-9]+$`
- Requirement IDs match `^N.M$`; requirement test case IDs match `^N.M.K$`
- Local test case IDs match `^(TC|EC)-[0-9]{3,}$`

**Cross-source consistency:**
- Every `requirement.scenario_id` exists in the Gherkin source
- Every `requirement_test_case_id` in `requirements` exists in `detailed_test_cases`
- Every Gherkin scenario, requirement, and TC ID is present in traceability
- Every `traceability.test_case_mappings[].local_case_id` exists in TestCases.source.json
- Test-cases source references only known scenarios, requirements, and req-TC IDs
- Every requirement is either mapped to a `requirement_test_case_id` or recorded
  in `not_test_authored_requirements` with a reason — never both, never neither

**Test-case content rules:**
- Title matches `<Module> - Verify <Outcome> when <Action>`, `<Module> - <Sub Module> - Verify <Outcome> when <Action>`, or `<Module> - <Sub Module> - <Sub Section> - Verify <Outcome> when <Action>` (Sub Section optional, only when Sub Module is also present — a correct 4-part title is not a violation) — NO product-code prefix (`EAS - `, `BP - `); outcome **must begin with `Verify`** followed by a capital letter. `when [Action/Scenario]` is optional when the outcome is self-describing.
- **Declarative voice** (heuristic warning): title outcome should be a declarative noun phrase, not an imperative command (e.g. `"Purchase Order Is Approved"` not `"Approve the purchase order"`). The validator flags titles whose outcome segment starts with a common imperative verb — see [Declarative Voice](../create-test-cases/references/title-convention.md#declarative-voice-mandatory) in the title convention.
- `xray_test_type` is one of `API`, `E2E`, `FUNCTIONAL`, `UI` (per v2.9 — retired v2.9: `UNIT-BE`, `UNIT-FE` — developer-owned, out of RBST's scope; retired v2.8 and never reinstated: `Functional` (old meaning), `Manual`, `Automated`, `Regression`, `Smoke/Sanity`, `Database`). Regression/smoke classification is expressed via the Priority-driven `@regression`/`@smoke` Labels, not this field.
- `xray_test_type` field ↔ Test Type label pairing (v2.6, still enforced): the case's `xray_test_type` value must equal `labels.TEST_TYPE_LABEL_TO_XRAY_FIELD[<its Test Type label>]` — e.g. `@ui` requires `xray_test_type: "UI"`, `@e2e` requires `"E2E"`. Checked bidirectionally on both the JSON source and the CSV.
- `linked_work_item` matches the ticket
- Labels from the **closed RBST set only** (v2.9 — 7 dimensions, plus the open Ticket pattern): `@requirement`, `@edge-case` (category, exactly 1); `@regression`, `@smoke` (Priority-driven, `@requirement` only, never with Test Type `@e2e`); `@functional`, `@ui`, `@e2e`, `@api` (Test Type, exactly 1 — retired v2.9: `@unit-be`, `@unit-fe`); `@system-switch`, `@enhancement-code`, `@feature-flag`, `@user-permission` (Gate, at most 1); one enhancement-code tag or `@EpicAISystemsCORE` (Module, exactly 1 — see `update-standards/enhancement-codes.md`); `@EAS-####`/`@HIVE-####` (Ticket, at least 1, pattern-validated rather than a closed enum); `@one-way-door`, `@destructive`, `@multi-user`, `@multi-tenant`, `@multi-facility` (Architectural, optional — `@e2e` moved to Test Type in v2.9). Role-as-actor labels (`@admin`, `@homeowner`, `@datacoordinator`, `@partsmanager`, etc.) are **invalid** — role-as-actor context lives in the `User Group` field.
- Every case has exactly one category label (`@requirement` or `@edge-case` — never both).
- `@requirement` cases carry the `@regression`/`@smoke` required by their `Priority` (Blocker/Critical → both; Major → `@regression` only; Minor/Trivial → neither) and no others. `@edge-case` cases never carry `@regression`/`@smoke`, regardless of priority.
- Every case carries exactly one Test Type label (`@functional`/`@ui`/`@e2e`/`@api`), exactly one Module label (one enhancement-code tag or `@EpicAISystemsCORE`), at least one Ticket label (`@EAS-####`/`@HIVE-####`), and at most one Gate label — all enforced by `rejected_combinations()` in `labels.py`. `@EpicAISystemsCORE` never combines with a Gate label; `@smoke` also requires the mechanically-checkable parts of the smoke admission criteria (no Gate label, no `@destructive`/`@one-way-door`/`@multi-user`, no Test Type `@e2e`, `@regression` present, Priority is Blocker/Critical).
- Every gating-type label present has its matching canonical Sub Module segment in the title, and vice versa (`GATING_LABEL_TITLE_SEGMENT` in `labels.py`, checked bidirectionally).
- `user_group` is in the closed user-group enum (Admin, Data Admin, Homeowner, Facility Admin, Data Coordinator, Lead Technician, Materials Manager, Materials Technician, Report Admin, Report User, On-Site Manager, Technician, User Admin); never prefixed with `@`. Default: `Admin`.
- Each case has ≥ 1 step; all three phases (`arrange`, `act`, `assert`) are present.
- Step 1 is always a navigation `arrange` step — `"Navigate to <Module> > <Page>"` → `"<Screen> is displayed"`. No login step.
- Assert step `Step Action` starts with `Verify`; assert step `Step Expected Result` is non-empty and does **not** start with `Verify`.

**CSV rules (if `TestCases.csv` exists):**
- Required columns present in the header
- Blank-line separator between logical test-case groups (exactly one)
- No blank lines inside a group
- Sequential `Step Number` starting at 1 per group
- Valid `Step Phase` values
- Assert rows' `Step Action` starts with `Verify`; `Step Expected Result` is non-empty and does **not** start with `Verify`
- All three AAA phases present per group
- CSV `Requirement Test Case IDs` align with traceability mappings
- Same Labels rules as the JSON test-case content rules above (category, Priority-driven, gating-type ↔ title pairing, `@ui`/`@api` presence) — applied per CSV group even when no `TestCases.source.json` exists

## Exit codes

- `0` — validation passed (warnings may be printed).
- `1` — one or more errors. Output lists every error line by line; CI / agents
  can pipe to `grep '^-'` to surface them.
