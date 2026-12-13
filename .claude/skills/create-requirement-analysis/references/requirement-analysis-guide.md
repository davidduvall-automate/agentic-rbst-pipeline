# Requirement Analysis Guide

Extract requirements from Gherkin scenarios and map to test cases with hierarchical numbering.

> **JSON is the source of truth.** Author `RequirementAnalysis.json` following the schema in the next section; then run `render_requirement_analysis.py` to produce the `.txt`. Never hand-edit the rendered `.txt` — see `../SKILL.md` Step 4.

## JSON Schema (canonical)

Full schema: `.claude/lib/rbst/schemas/requirement-analysis.schema.json`.

**Top-level fields** (required unless marked optional):

| Field | Type | Description |
|---|---|---|
| `ticket` | string | Jira feature key, e.g. `"EAS-4121"`. Regex: `^[A-Z][A-Z0-9]*(-[0-9]+)?$` |
| `title` | string | Human-readable feature title. Renders as `# <title> Test Plan`. |
| `scenarios` *(optional)* | array | Top-level scenario lookup — one entry per Gherkin scenario with `scenario_id` (`SCN-N`) and `scenario_title`. Emit this so downstream tooling (dev-questions, manual-test-plan, traceability) can index scenarios without re-parsing `requirements[]`. |
| `requirements` | array | One entry per extracted requirement (`x.y`). See "requirements[]" below. |
| `detailed_test_cases` | array | One entry per test case (`x.y.z`). See "detailed_test_cases[]" below. |
| `edge_cases` *(optional)* | array | Pass 2 output — one entry per edge case. Uses a separate `EC-N.M` namespace. See "edge_cases[]" below. |
| `not_test_authored_requirements` *(optional; legacy tolerance)* | array | Requirements with no test case, each explaining why. The canonical home is `traceability.source.json`; RA JSONs that carry it are accepted for backward compatibility, but new authoring should keep this in traceability only. |
| `coverage_summary_notes` *(optional)* | array of strings | Free-text bullets rendered under the `**Notes:**` block. Use for combination decisions, assumptions, environment requirements, and anything a reader needs beyond the counts. |

**`requirements[]` — one per requirement (`x.y`):**

| Field | Type | Description |
|---|---|---|
| `scenario_id` | string | `SCN-N` — matches an entry in `scenarios[]` (when present). |
| `scenario_heading` | string | Full scenario heading, e.g. `"Scenario 1: PO Receipt Capture is available to an entitled user"`. |
| `requirement_id` | string | `x.y` — hierarchical (scenario.requirement). |
| `requirement` | string | The requirement statement. Uses **"should"**, not "must". Independent declarative statement (not a paraphrase of the Gherkin `Then`). |
| `test_case` | string | One-sentence description of the test that covers this requirement. |
| `requirement_test_case_ids` | array | One or more `x.y.z` IDs that map back to `detailed_test_cases[]`. When a single test covers multiple requirements, all cite the same TC ID. |

**`detailed_test_cases[]` — one per test case (`x.y.z`):**

| Field | Type | Description |
|---|---|---|
| `requirement_test_case_id` | string | `x.y.z` — matches an ID declared under some `requirements[].requirement_test_case_ids`. |
| `test_case_id` *(optional; legacy alias)* | string | Same value as `requirement_test_case_id`. Tolerated for backward compat; new artifacts SHOULD omit. When both are present the renderer uses `requirement_test_case_id`. |
| `test_scenario` | string | The action being performed — the "arrange + act" summary. |
| `expected_result` | string | The observable outcome that will be asserted. |
| `test_data` | string | Prerequisites or seeded data, or `""`/`"N/A"` when none required. Renders as `—` when empty. |

**`edge_cases[]` — one per edge case (`EC-N.M`):**

| Field | Type | Description |
|---|---|---|
| `edge_case_id` | string | `EC-N` — separate namespace from `x.y.z`. |
| `ec_scenario` | string | Description of the edge condition being probed. |
| `requirement` | string | The requirement statement for this edge case. |
| `test_case_id` | string | `EC-N.M` — the concrete test case ID rendered in the `## Edge Cases` table. |
| `test_scenario` | string | The action being performed. |
| `expected_result` | string | The observable outcome. |
| `test_data` | string | Prerequisites; `""` renders as `—`. |

**Which fields survive to the `.txt`:** `title`, all `requirements[]` (as the Requirements Analysis table), all `detailed_test_cases[]` (as the Detailed Test Cases table), all `edge_cases[]` (as the Edge Cases table when non-empty), all `coverage_summary_notes` (as the `**Notes:**` bullets). Counts in `## Test Coverage Summary` are derived by the renderer from the arrays — never state them explicitly in the JSON.

---

## 4-Step Analysis Process

### 1. Parse Gherkin Scenarios

- **Given**: Preconditions, **When**: Actions, **Then**: Expected outcomes, **And**: Additional steps
- Analyze if multiple "And" clauses = separate requirements or combined verification

### 2. Extract Requirements

- Specific and measurable
- Starts with what "should" happen
- Avoid vague language ("works correctly")
- One testable aspect per requirement

**Critical anti-pattern: do not paraphrase Gherkin — write independent declarative statements.**

A requirement that just rewrites the `Then` clause adds no analytical value. The requirement must be self-standing: readable without the Gherkin scenario, specific enough to test against in isolation.

```
❌ Gherkin paraphrase (bad):
  Then the field accepts the value
  And the form does not reject the entry solely because the quantity is negative
→ Requirement: "Form should not reject the entry solely because the quantity is negative"
  (This is just the And-clause copied verbatim. It says nothing about what "accepting" means.)

✅ Independent declarative statement (good):
→ Requirement: "The Quantity field should accept negative numeric values without triggering form-level validation rejection"
  (Self-standing, specific about the field, the input type, and the expected system response.)
```

**Negative / rejection scenarios require an observable signal.** If a scenario's `Then` only describes what the system *blocks*, the requirement must specify what the user *sees* — a validation message, a disabled button, a field highlight. If the pitch doesn't specify, flag it as an assumption in the Notes section rather than writing a vague requirement.

```
❌ "Form should not allow a zero-quantity transaction to post"
   (What does the tester observe? This cannot be executed.)

✅ "An inline validation message should appear below the Quantity field when zero is entered"
   OR, if the pitch is silent: document the assumption:
   "Assumed: form displays a field-level validation error when quantity is 0 — exact message text TBD"
```

### 2b. Backend-Only Requirements: API If Reachable, Otherwise Not RBST's to Author

RBST authors test cases for the QA-owned behavior layer and its adjacent interface layer only — `@functional`, `@ui`, `@e2e`, `@api` (v2.9). Unit (back-end/front-end), Component, Contract, Integration, and Database/Data-Integrity testing are developer-owned, build-time-layer concerns: written by the engineer who wrote the code, living in the codebase's own test suite. By the time a ticket reaches this pipeline, that layer is already the developer's responsibility — `@unit-be`/`@unit-fe` are retired from the closed set as of v2.9 and must never be reached for.

This changes how a requirement with no QA-facing UI is handled:

- **If a genuine API surface exists** for the boundary being verified (a REST/GraphQL endpoint, even one with no UI in front of it), keep it as a normal `requirements[]` entry with a normal `requirement_test_case_ids` mapping to a normal `detailed_test_cases[]` entry, and author it `@api` at the CSV stage. Annotate the `test_case` field and the test case's `test_scenario`/`expected_result` with why it isn't UI-reachable, e.g. `"(API-only; the card's controls can only submit a string, so this value is only reachable by calling the endpoint directly)"`.
- **If no QA-observable surface exists at all** — the boundary is only reachable via a dev-run script, a mocked unit harness, or a build-time/CI contract check — this is genuinely **not RBST's to author**. Record it via `not_test_authored_requirements` with a reason naming the actual owning layer (e.g. `"unit-level; only reproducible via a mocked settings-provider harness per dev confirmation — developer's own test suite, not RBST's"`), rather than forcing a `@unit-be`/`@unit-fe` test case that no longer has a home in the closed set. Do not cite the dev's existing unit spec as a substitute for RBST coverage — that spec is the developer's own regression guard, independent of this pipeline.

Historical precedent predating this policy (v2.8-era, when `@unit-be` was still valid): `docs/features/EAS-4086_Extensible_Agent_Settings_Items_and_LUI_Chat_Artifact_Order/RequirementAnalysis.json` requirements 8.1/8.2 and `docs/features/EAS-4137_LUI_Capabilities_View/RequirementAnalysis.json` requirements 4.2 and 12.1 both used `@unit-be` for backend-only requirements — under v2.9 these would instead route to `not_test_authored_requirements`, since neither has a QA-observable API surface. Not retroactively changed, but do not use them as a template for new tickets.

### 3. Identify Combination Opportunities

**✅ Combine:** Natural workflow, redundant setup if separate, multi-aspect verification of same interaction, maintainable  
**❌ Separate:** Different paths, different preconditions, independent failures, error vs success conditions

### 4. Map to Test Cases

Hierarchical numbering: `Scenario.Requirement.TestCase` (e.g., 1.1.1, 1.2.1, 2.1.1)

---

## Output Format

### Document Structure

The RequirementAnalysis.txt file must follow this exact structure:

```
# [Feature Name] Test Plan

## Requirements Analysis

[Requirements Analysis Table]

## Detailed Test Cases

[Detailed Test Cases Table]

## Edge Cases

[Edge Cases Table]

## Test Coverage Summary

[Summary Table]

**Notes:**
[Traceability notes]
```

---

### Requirements Analysis Table

**EXACT FORMAT - Follow precisely:**

```
| Scenario Name | Requirement | Test Case |
|---------------|-------------|-----------|
| Scenario 1: [Scenario Title]
|  | 1.1 [Requirement description] | 1.1.1 [Test case description] |
|  | 1.2 [Requirement description] | 1.2.1 [Test case description] |
|
| Scenario 2: [Scenario Title]
|  | 2.1 [Requirement description] | 2.1.1 [Test case description] |
|  | 2.2 [Requirement description] | 2.2.1 [Test case description] |
|
```

**Formatting Rules:**

1. **Scenario row:** Scenario name on its own row, no pipe separators after the name
2. **Requirement rows:** Start with `|  |` (empty first cell), then requirement, then test case
3. **Separator rows:** Single `|` on its own line between scenarios
4. **Numbering:** Hierarchical format - Scenario.Requirement.TestCase (1.1.1, 1.2.1, 2.1.1)

**Example (nested format — matches EAS-3234 and all live docs):**

```
| Scenario Name | Requirement | Test Case |
|---------------|-------------|-----------|
| Scenario 1: Create a new metric definition via the admin upsert endpoint
|  | 1.1 The admin API should persist a new metric definition when PUT /fss-metric-definitions/:pillar/:metric is called with a valid payload | 1.1.1 Verify the metric definition is saved when a valid PUT payload is submitted |
|  | 1.2 The response status should be 200 or 201 on successful creation | 1.2.1 Verify the response status is 200 or 201 |
|
| Scenario 2: Update an existing metric definition via the admin upsert endpoint
|  | 2.1 The admin API should overwrite an existing metric definition when PUT is called with the same pillar and metric key | 2.1.1 Verify the existing definition is overwritten with updated values |
|
```

---

### Detailed Test Cases Table

**⚠️ CRITICAL: One row per test case ID (x.y.z) from Requirements Analysis**

This table must have exactly the same number of rows as the "Total Test Cases" count in your Requirements Analysis table.

**Format:**

```
| Test Case ID | Test Scenario | Expected Result | Test Data |
|--------------|---------------|-----------------|-----------|
| 1.1.1 | [Action to test first requirement of scenario 1] | [Expected outcome] | [Data needed or N/A] |
| 1.2.1 | [Action to test second requirement of scenario 1] | [Expected outcome] | [Data needed or N/A] |
| 2.1.1 | [Action to test first requirement of scenario 2] | [Expected outcome] | [Data needed or N/A] |
| 2.2.1 | [Action to test second requirement of scenario 2] | [Expected outcome] | [Data needed or N/A] |
```

**Columns explained:**

- **Test Case ID:** Hierarchical ID from Requirements Analysis (x.y.z format)
- **Test Scenario:** Specific action or verification being performed
- **Expected Result:** What should happen when the test is executed
- **Test Data:** Prerequisites, test data needed, or "N/A" if none required

---

### Test Coverage Summary

**EXACT FORMAT - Use labelled table with Metric/Count columns:**

```
## Test Coverage Summary

| Metric | Count |
|--------|-------|
| Gherkin Scenarios | 17 |
| Requirements Extracted (x.y) | 24 |
| Requirement Test Case IDs (x.y.z) | 24 |
| Requirement CSV Rows (after combining) | 17 |
| Edge Case Rows (EC-N.M) | 6 |
| **Total CSV Rows** | **23** |
```

Row meanings:
- **Gherkin Scenarios** — number of scenarios in the GherkinBDD file
- **Requirements Extracted (x.y)** — distinct requirement statements derived from scenarios
- **Requirement Test Case IDs (x.y.z)** — unique test case IDs before combination
- **Requirement CSV Rows (after combining)** — actual CSV rows after related IDs are merged; always ≤ x.y.z count
- **Edge Case Rows (EC-N.M)** — Pass 2 additions; separate namespace
- **Total CSV Rows** — Requirement CSV Rows + Edge Case Rows; this is what the importer receives

---

## Complete Working Example

📁 **ALWAYS reference the example file in `../examples/` when generating requirement analysis:**

1. **`EAS-3282_Service_Pool_Reservation_Rates.RequirementAnalysis.{json,txt}`** — the paired canonical example
   - 10 scenarios → 12 requirements → 12 requirement test case IDs → 5 edge cases → 6 coverage summary notes
   - Demonstrates: the JSON-first workflow end-to-end (the `.txt` is byte-for-byte reproducible from the `.json` via `scripts/render_requirement_analysis.py`), the canonical top-level `scenarios[]` shape, requirements using "should" language, edge-case categories (boundary, state transition, day-period boundary, week boundary, graceful degradation), scenario-combination notes (9.1.1 + 10.1.1 combined into a single CSV row), and documented assumptions for pitch gaps (PitchFeedback issues 1 and 2)
   - **Examples are supplementary calibration — the schema (`.claude/lib/rbst/schemas/requirement-analysis.schema.json`) and this guide are the source of truth. Do not copy the example structure blindly if your feature demands a different shape.**

**The example shows:**
- Correct nested Requirements Analysis table format (scenario on own row, `|  |` requirement rows, `|` separator)
- Proper hierarchical numbering (x.y.z format)
- One row per test case ID in Detailed Test Cases table
- `## Edge Cases` section after `## Detailed Test Cases` with `EC-N.M` IDs
- Test Coverage Summary with labelled `| Metric | Count |` table
- Notes section with traceability and combination decisions

---

## Decision Guidelines

**Multiple "And" Clauses:**
- Same action/load verification? → Combine
- Independent features? → Separate
- Maintainable combined? → If yes, combine

**Conditional Scenarios:** Different preconditions (license types, roles, flags) → Separate

**Navigation:** Simple nav + destination → Combine | Complex multi-step → Break into checkpoints

---


## Edge Case Pass (Pass 2)

Pass 2 adds coverage beyond what the Gherkin ACs explicitly state. Full spec — when to run Pass 2 (main RA + PitchFeedback blockers resolved), the 7 edge case categories (idempotency / empty state / boundary values / state transition / graceful degradation / invalid input combinations / async), density guidance per feature type, output format with `EC-N.M` ID namespace, plus the downstream authoring rules — lives at [`../../create-test-cases/references/edge-case-instructions.md`](../../create-test-cases/references/edge-case-instructions.md).

That file is the single canonical spec for both generation (this RA-stage concern) and authoring (the CSV-stage concern) — one place to update when the team iterates on edge-case rules.


## Quality Checklist

### Pass 1 — Requirements
- [ ] Document starts with `# [Feature Name] Test Plan`
- [ ] `## Requirements Analysis` section with correct table format
- [ ] Scenario names on their own rows (no pipe separators after name)
- [ ] Requirement rows start with `|  |` (empty first cell)
- [ ] Single `|` separator rows between scenarios
- [ ] `## Detailed Test Cases` section with one row per test case ID
- [ ] `## Test Coverage Summary` with labelled `| Metric | Count |` table
- [ ] `**Notes:**` section with traceability information
- [ ] Hierarchical numbering throughout (x.y.z format)
- [ ] Total Test Cases count = Detailed Test Cases table rows
- [ ] All requirement text uses "should", not "must"


### Pass 2 — Edge Cases

See the [Pass 2 quality checklist in edge-case-instructions.md](../../create-test-cases/references/edge-case-instructions.md#quality-checklist-pass-2) for the canonical set of 8 checklist items.
