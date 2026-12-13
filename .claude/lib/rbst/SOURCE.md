# RBST Shared Assets — Source Notes

The files in this library (`.claude/lib/rbst/`) are the **runtime
source of truth** for the RBST workflow in this repo. The EpicAISystems template is
self-contained at runtime: nothing here imports from another repository.

## Where the schemas + constants originally came from

The canonical RBST standard (closed label set, AAA phase rules, user-group →
Jira option-ID map, Xray Test Type GUIDs, JSON Schemas) is maintained
upstream by the QA tooling team. The assets in this skill were initially
**imported** from that upstream standard and then ported to Python where the
upstream was JavaScript.

**At runtime, EpicAISystems does not depend on the upstream repo.** It only depends on:

- the files in this skill, and
- the `jsonschema` Python package.

## Last import

### Local edge-case source alignment (2026-09-09)

`test-cases.schema.json` now represents the existing EC-N.M namespace in
`TestCases.source.json`, matching RA, traceability, and CSV support. EC-prefixed
cases require `@edge-case`, empty `requirement_ids`, and EC-N.M test IDs;
TC-prefixed cases retain nonempty x.y requirements and x.y.z test IDs.
The validator checks edge test IDs against RA `edge_cases` rather than requiring
invented requirement mappings. Preserve this alignment when syncing upstream.

| Field | Value |
|---|---|
| Upstream standard version | `RBST 2026-05` |
| Imported on | 2026-05-12 |
| Imported by | Maintainer (out-of-band) |

## Local divergence from upstream (v2.3, 2026-07)

The runtime source of truth is this library. Since 2026-07 the local
`schemas/test-cases.schema.json`, `scripts/rbst/labels.py`, and
`scripts/rbst/enums.py` have been intentionally realigned to match
`update-standards/new-testcase-writing-standards.txt` v2.3, which has
diverged from the older `RBST 2026-05` upstream snapshot. Do NOT
overwrite these files from an older snapshot;
overwriting these files with an older snapshot would revert the following v2.3
changes:

| Asset | v2.3 value (local, correct) | Upstream `RBST 2026-05` value (stale) |
|---|---|---|
| `test-cases.schema.json` → `xray_test_type` enum | *(superseded by v2.8 — see [Local divergence from upstream (v2.8, 2026-08)](#local-divergence-from-upstream-v28-2026-08) below)* | `["Manual", "Automated"]` |
| `test-cases.schema.json` → `id` pattern | `^(TC\|EC)-[0-9]{3,}$` | `^TC-[0-9]{3,}$` |
| `traceability.schema.json` → `local_case_id` pattern | `^(TC\|EC)-[0-9]{3,}$` | `^TC-[0-9]{3,}$` |
| `traceability.schema.json` → `test_case_mappings[].requirement_test_case_ids[]` pattern | `^([0-9]+\.[0-9]+\.[0-9]+\|EC-[0-9]+\.[0-9]+)$` (2026-07-24 fix: the `local_case_id` pattern above was widened to accept `EC-NNN` but this sibling field was missed, leaving edge-case-only mappings unrepresentable) | `^[0-9]+\.[0-9]+\.[0-9]+$` |
| `traceability.schema.json` → top-level `edge_cases[]` array | Added 2026-07-24, optional, parallel to `requirements[]` (`edge_case_id` `^EC-[0-9]+$`, optional `scenario_id`, `test_case_ids[]` `^EC-[0-9]+\.[0-9]+$`) — declares the valid EC-N.M ids for `test_case_mappings[]` cross-checking | Not present |
| `scripts/validate.py` → `_validate_traceability` | Parses `edge_cases[]`, cross-checks its `test_case_ids` are each mapped by a `test_case_mappings[]` entry, and unions them into the `requirement_test_case_ids` set returned for downstream TestCases.source.json / CSV checks | Only knew about `requirements[]` |
| `labels.py` → `FIXED_RBST_LABELS` | *(superseded by v2.6/v2.8 — see [Local divergence from upstream (v2.6, 2026-08)](#local-divergence-from-upstream-v26-2026-08) and the v2.8 divergence below)* 12 labels across 4 dimensions: category, Priority-driven (`@regression`/`@smoke`, never hand-picked — see `PRIORITY_REQUIRED_LABELS`), gating-type (`@system-switches`/`@enhancement-codes`/`@feature-flags`/`@user-permissions`, paired with a title Sub Module segment — see `GATING_LABEL_TITLE_SEGMENT`), and assertion-kind (`@ui`/`@api`/`@functional`/`@non-functional`) | `@regression`/`@smoke` hand-picked (not Priority-driven); `@ui` present but unpaired with a title rule; also included 10 role labels; no gating-type or `@api`/`@functional`/`@non-functional` concept at all |
| `enums.py` → `TEST_CASE_PATTERNS` | 7 patterns (adds `edge-case`) | 6 patterns |

Re-syncing from an upstream that pre-dates v2.3 must be blocked; update
the upstream first, then reconcile here.

## Local divergence from upstream (v2.6, 2026-08)

`scripts/rbst/labels.py` diverged further in 2026-08, superseding the v2.3
label row in the table above. Do NOT re-sync `labels.py` from an upstream
that pre-dates v2.6; overwriting these files with an older snapshot would revert the
following v2.6 changes:

| Asset | v2.6 value (local, correct) | v2.3 value (stale) |
|---|---|---|
| `labels.py` → `FIXED_RBST_LABELS` | Seven independent dimensions plus one pattern-validated dimension, all stacking on the same test case: **Category** (exactly 1: `@requirement`/`@edge-case`); **Priority-driven** (0-2: `@regression`/`@smoke`); **Test Type** (exactly 1, mutually exclusive: *see v2.8 divergence below for the current enum*); **Gate** (0-1, singular naming: `@system-switch`/`@enhancement-code`/`@feature-flag`/`@user-permission` — renamed from plural); **Module** (exactly 1, new: one enhancement-code tag or `@EpicAISystemsCORE`); **Ticket** (1+, new, pattern-validated: `@EAS-####`/`@HIVE-####`); **Architectural** (0+, optional, new/reinstated: `@one-way-door`/`@destructive`/`@e2e`/`@multi-user`/`@multi-tenant`/`@multi-facility`) | 12 labels across 4 dimensions (category, Priority-driven, gating-type with plural naming, assertion-kind allowing `@ui`+`@functional`/`@non-functional` combinations) — no Module, Ticket, or Architectural dimension existed |
| `labels.py` → `rejected_combinations()` | New function centralizing cross-dimension cardinality checks (exactly-one Test Type, exactly-one Module, at-least-one Ticket, at-most-one Gate, smoke admission) | No equivalent — cardinality checks were scattered or absent |

Re-syncing `labels.py` from an upstream that pre-dates v2.6 must be blocked;
update the upstream first, then reconcile here.

## Local divergence from upstream (v2.8, 2026-08)

The Test Type dimension was rewritten in v2.8 to align with a new
QA-team-wide taxonomy that pairs the CSV Test Type field 1:1 with the
Test Type label. `scripts/rbst/labels.py`, `scripts/rbst/enums.py`,
`scripts/rbst/test_types.py`, and `schemas/test-cases.schema.json` all
diverged in 2026-08. Do NOT re-sync these from an upstream that
pre-dates v2.8; overwriting these files with an older snapshot would revert the
following v2.8 changes:

| Asset | v2.8 value (local, correct) | v2.7 value (stale) |
|---|---|---|
| `schemas/test-cases.schema.json` → `xray_test_type` enum | `["API", "UNIT-BE", "UNIT-FE", "UI"]` | `["Functional"]` |
| `enums.py` → `XRAY_TEST_TYPES_LOCAL_AUTHORING` | `("API", "UNIT-BE", "UNIT-FE", "UI")` | `("Functional",)` |
| `labels.py` → `TEST_TYPE_LABELS` | `{@api, @unit-be, @unit-fe, @ui}` — `@ui` retained, `@functional` retired (server-mutating UI tests are `@ui` in v2.8), `@database` retired (back-end DB tests are `@unit-be`), `@unit-fe` new (front-end unit tests) | `{@api, @functional, @ui, @database}` |
| `labels.py` → `TEST_TYPE_LABEL_TO_XRAY_FIELD` | New — canonical 1:1 map from Test Type label to Xray Test Type field value (`@api → API`, `@unit-be → UNIT-BE`, `@unit-fe → UNIT-FE`, `@ui → UI`) | Not present |
| `test_types.py` → `TEST_TYPE_IDS` | Four entries (API/UNIT-BE/UNIT-FE/UI), each with `id: "<discover-id>"` placeholder — real GUIDs pending Xray tenant configuration; `has_real_guid()` helper added for importer gating | Manual/Functional/Regression/Smoke/Sanity with real GUIDs |

Migration mapping for tests still carrying the pre-v2.8 labels:
`@functional → @ui`; `@database → @unit-be`; `@ui` and `@api` unchanged;
`@unit-fe` is new (no automatic migration). Any test still carrying
`@functional` or `@database` after this change will fail validation
until re-labeled.

Re-syncing these assets from an upstream that pre-dates v2.8 must be
blocked; update the upstream first, then reconcile here.

## Local divergence from upstream (RA schema widening, 2026-08-18)

`schemas/requirement-analysis.schema.json` was widened to accept three
optional shapes that emerged in real authoring but weren't in the upstream
schema. Do NOT re-sync this schema from any upstream that pre-dates 2026-08-18
without preserving the following:

| Field | v2026-08-18 value (local, correct) | Upstream value (stale) | Rationale |
|---|---|---|---|
| top-level `scenarios[]` | Optional array of `{scenario_id, scenario_title}` — a first-class scenario lookup emitted by the renderer so downstream tooling (dev-questions, manual-test-plan, traceability) can index scenarios without re-parsing `requirements[]` | Not present | Genuine schema improvement, canonical going forward |
| `detailed_test_cases[].test_case_id` | Optional; legacy alias for `requirement_test_case_id` (must equal it when both are present) | Not present | Backwards-compat tolerance; new artifacts SHOULD omit and use `requirement_test_case_id` only |
| top-level `not_test_authored_requirements[]` | Optional; shape mirrors the definition in `traceability.schema.json` (`{requirement_id, reason, missing_observable_signal?}`) | Not present | Backwards-compat tolerance; the canonical home is `traceability.source.json` and new artifacts SHOULD keep it there only |

The concurrent addition of a deterministic renderer at
`.claude/skills/create-requirement-analysis/scripts/render_requirement_analysis.py`
means the `.txt` is now a **derived artifact** from the JSON — hand-editing
the rendered `.txt` is drift and will be lost on the next render. The
renderer runs a schema check before writing, so a clean run doubles as a
schema check for the RA JSON.

Re-syncing the RA schema from an upstream that pre-dates 2026-08-18 must be
blocked; update the upstream first, then reconcile here.

## Local divergence from upstream (v2.9, 2026-09)

The Test Type dimension was trimmed in v2.9 to align with a QA-owned-layer
policy: RBST authors test cases for the business-requirement/behavior
layer and its adjacent interface layer only (Functional, UI, E2E, API).
Unit (back-end/front-end), Component, Contract, Integration, and
Database/Data-Integrity testing are developer-owned, build-time-layer
concerns and are never RBST's to author — by the time a ticket reaches
this pipeline, that layer is already the developer's responsibility.
`scripts/rbst/labels.py`, `scripts/rbst/enums.py`, `scripts/rbst/
test_types.py`, and `schemas/test-cases.schema.json` all diverged again in
2026-09. Do NOT re-sync these from an upstream that pre-dates v2.9;
overwriting these files with an older snapshot would revert the following v2.9
changes:

| Asset | v2.9 value (local, correct) | v2.8 value (stale) |
|---|---|---|
| `schemas/test-cases.schema.json` → `xray_test_type` enum | `["API", "E2E", "FUNCTIONAL", "UI"]` | `["API", "UNIT-BE", "UNIT-FE", "UI"]` |
| `enums.py` → `XRAY_TEST_TYPES_LOCAL_AUTHORING` | `("API", "E2E", "FUNCTIONAL", "UI")` | `("API", "UNIT-BE", "UNIT-FE", "UI")` |
| `labels.py` → `TEST_TYPE_LABELS` | `{@api, @e2e, @functional, @ui}` — `@unit-be`/`@unit-fe` retired (developer-owned, out of scope); `@functional` un-retired with a stricter definition (business rule from the acceptance criteria, regardless of manual-vs-Playwright mechanism — the new default); `@ui` narrowed to genuine presentation-layer subjects only; `@e2e` promoted from the Architectural dimension to a full Test Type with a stricter "small, curated, critical-journey" bar | `{@api, @unit-be, @unit-fe, @ui}` |
| `labels.py` → `TEST_TYPE_LABEL_TO_XRAY_FIELD` | `@api → API`, `@e2e → E2E`, `@functional → FUNCTIONAL`, `@ui → UI` | `@api → API`, `@unit-be → UNIT-BE`, `@unit-fe → UNIT-FE`, `@ui → UI` |
| `labels.py` → `ARCHITECTURAL_LABELS` | `{@one-way-door, @destructive, @multi-user, @multi-tenant, @multi-facility}` — `@e2e` removed (now a Test Type, not an additive tag) | Included `@e2e` |
| `labels.py` → `rejected_combinations()` | New check: `@smoke` + Test Type `@e2e` fails smoke admission (E2E tests are inherently too slow/fragile for the <30s bar) | No equivalent |
| `test_types.py` → `TEST_TYPE_IDS` | Four entries (API/E2E/FUNCTIONAL/UI), each with `id: "<discover-id>"` placeholder pending Xray tenant configuration | API/UNIT-BE/UNIT-FE/UI |

Migration mapping for tests still carrying the pre-v2.9 labels:
`@ui → @functional` (unless the test's own subject is genuinely
presentation/rendering — re-examine rather than blanket-convert);
`@unit-be`/`@unit-fe` have no automatic migration target — re-home as
`@api`/`@functional` if a QA-observable surface genuinely exists,
otherwise drop the RBST test case and record the requirement via
`not_test_authored_requirements` (developer's own unit-test
responsibility); a pre-v2.9 Architectural `@e2e` tag does not
automatically become the `@e2e` Test Type — promote only if the test
meets the stricter bar. Any test still carrying `@unit-be` or `@unit-fe`
after this change will fail validation until re-labeled or removed.

Re-syncing these assets from an upstream that pre-dates v2.9 must be
blocked; update the upstream first, then reconcile here.

## What was imported

| Asset | Local path | Notes |
|---|---|---|
| Gherkin BDD JSON Schema           | `schemas/gherkin-bdd.schema.json`             | Verbatim copy |
| Requirement Analysis JSON Schema  | `schemas/requirement-analysis.schema.json`    | Verbatim copy |
| Test Cases JSON Schema            | `schemas/test-cases.schema.json`              | Verbatim copy |
| Traceability JSON Schema          | `schemas/traceability.schema.json`            | Verbatim copy |
| Closed label allowlist            | `scripts/rbst/labels.py`                      | Hand-ported from upstream JS to Python |
| User-group → Jira option ID map   | `scripts/rbst/user_groups.py`                 | Hand-ported (customfield_14660) |
| Xray Test Type GUID map           | `scripts/rbst/test_types.py`                  | Hand-ported (entity-property GUIDs) |

## Changing these assets

There is no upstream sync in this repo. To change a schema or constant:

1. Edit the schema and the matching Python module together (`labels.py`,
   `user_groups.py`, `test_types.py`, `enums.py`).
2. Update `update-standards/` if the standard itself changes.
3. Run the validator and tests (`npm test`) before committing.

## Notes on the Python ports

The Xray import scripts are JavaScript and the validators are Python, so the
closed label set, user-group map, and Xray Test Type map exist in both. The
two copies must stay value-identical:

- `FIXED_RBST_LABELS` in `scripts/rbst/labels.py` ↔ upstream label allowlist.
- `USER_GROUP_IDS` in `scripts/rbst/user_groups.py` ↔ upstream user-group map.
- `TEST_TYPE_IDS` in `scripts/rbst/test_types.py` ↔ upstream Xray Test Type
  entity-property GUID map.

Silent drift in any of these causes Xray writes to fail or — worse — succeed
with the wrong field values.
