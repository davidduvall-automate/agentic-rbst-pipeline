---
name: create-test-cases
description: Generate RBST-aligned, requirement-based test cases in the 16-column Xray import format (15 validator-enforced columns + col 16 Gherkin Scenario), plus JSON-first sources and a traceability map. Reads a *.RequirementAnalysis.json from @create-requirement-analysis (two-pass mode) or derives requirements inline from a GherkinBDD file (single-pass mode). Use this skill after @create-requirement-analysis completes, or directly from a GherkinBDD file when skipping the separate RA step.
---

# Test Case Creator

Transform Gherkin user stories into comprehensive, requirements-based test cases through systematic requirement analysis.

## Input

**Primary input:**
- `docs/features/<FeatureKey_Name>/functionalGherkinBDD.txt` — the Revision 2 Gherkin from Stage 2d. When it exists, use it instead of `GherkinBDD.txt`; it is the Gherkin the Requirement Analysis was derived from
- `docs/features/<FeatureKey_Name>/GherkinBDD.txt` — full Gherkin BDD document (may contain multiple sections separated by `# ─── Section Name ───` headers)

**Optional pre-existing RA (two-pass mode):**
- `docs/features/<FeatureKey_Name>/RequirementAnalysis.json` — if present, skip RA derivation and use this as the structural framework (produced by `@create-requirement-analysis`)

**Optional dev answers (enriches test steps):**
- `docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>-ANSWERED.md` — if present, use the dev's answers to write concrete test data, specific navigation paths, exact `data-test-id` selectors, and precise Playwright assertions instead of vague placeholders. Produced by `@create-dev-questions`, answered through the Stage 2c human approval gate (the user takes the questions to Claude Code / Engineering and saves the reply). If `Open-Questions-for-Dev-<TicketKey>.md` exists but this file does not, stop and ask the user before writing test cases; skip only if they explicitly say so.

> **Two-pass detection:** Before starting, check `docs/features/<FeatureKey_Name>/RequirementAnalysis.json`. If it exists and is valid, run in **two-pass mode** (CSV only). If it does not exist, run in **single-pass mode** (RA + CSV, current behavior).

## Output

Three files with consistent naming:

1. **Requirement Analysis:** `docs/features/<FeatureKey_Name>/RequirementAnalysis.txt`
   - Requirements Analysis table (Scenario → Requirement → Test Case mapping)
   - Detailed Test Cases table (one row per test case ID, hierarchical numbering x.y.z)
   - Test Coverage Summary

2. **Test Cases CSV:** `docs/features/<FeatureKey_Name>/TestCases.csv`
   - Xray import format (RBST-aligned, v2.6)
   - Columns (16): `Local Test Case ID,Requirement Test Case IDs,Gherkin Scenario IDs,Summary,Priority,Test Type,Labels,User Group,Linked Work Item,Preconditions,Step Number,Step Phase,Step Action,Step Data,Step Expected Result,Gherkin Scenario`
   - Col 16 `Gherkin Scenario` is **required on every row**. For `@requirement` rows: pipe-joined Gherkin scenario text (`Scenario N: ... | Given ... | When ... | Then ...`). For `@edge-case` rows: rationale text explaining why the case was added. All step rows in the same test case share the same col 16 value.
   - One row per step; repeat all 15 metadata columns on each step row
   - Local Test Case ID format: `TC-NNN` (zero-padded, sequential)
   - `Priority`: one of `Blocker`, `Critical`, `Major` (default), `Minor`, `Trivial` — see [Priority Assignment Guide](references/xray-csv-format.md#priority-assignment-guide).
   - `Labels`: closed set — one category label (`@requirement` or `@edge-case`); for `@requirement` cases, `@regression`/`@smoke` driven by `Priority` (+ smoke admission criteria, never with Test Type `@e2e`); exactly one Test Type label (`@functional`/`@ui`/`@e2e`/`@api` — v2.9; retired `@unit-be`, `@unit-fe` — developer-owned, out of RBST's scope), paired 1:1 with the CSV `Test Type` field (`FUNCTIONAL`/`UI`/`E2E`/`API`); exactly one Module label (an enhancement-code tag or `@EpicAISystemsCORE`); at least one Ticket label (`@EAS-####`/`@HIVE-####`); when applicable, one Gate label (`@system-switch`/`@enhancement-code`/`@feature-flag`/`@user-permission`) paired with a matching Sub Module in the title; plus any number of optional Architectural labels (`@one-way-door`/`@destructive`/`@multi-user`/`@multi-tenant`/`@multi-facility` — `@e2e` moved to Test Type in v2.9). No other labels. See [`labels.md`](references/labels.md).
   - Every `assert` row's `Step Action` must start with `Verify`; `Step Expected Result` must be non-empty (observable expected outcome) and should end with a Playwright assertion (`; await expect(locator).<matcher>()`) — see [Playwright Assertions](references/xray-csv-format.md#playwright-assertions-should-be-included-on-assert-rows). Never on `arrange`/`act` rows.
   - Exactly one blank row between test cases; none inside a group.
   - Run [`validate-rbst-artifacts`](../validate-rbst-artifacts/SKILL.md) on output before approval.

3. **Traceability JSON:** `docs/features/<FeatureKey_Name>/traceability.json`
   - Links ticket → Gherkin scenarios → requirements → TC IDs → Xray test keys
   - Schema defined in `references/xray-csv-format.md`; generate with Step 4a (single-section) or Step 4b (multi-section) below — both scripted

## Documentation

📚 **Comprehensive guides:**

- `.claude/skills/create-requirement-analysis/references/requirement-analysis-guide.md` — RA output format spec, edge case categories, quality checklist (authoritative)
- `.claude/skills/create-test-cases/references/testcase-instructions.md` — Test case writing methodology (AAA pattern, step writing, how to combine test case IDs)
- `.claude/skills/create-test-cases/references/xray-csv-format.md` — **Xray CSV formatting specifications** (columns, naming convention, AAA rules, examples)

📁 **Working examples** — each end-to-end example lives across the three stage-specific folders (one artifact per stage; each folder holds only its own artifact type):

| Stage | Artifact | Path |
|---|---|---|
| 2 | `<FeatureKey_Name>.GherkinBDD.txt`               | `.claude/skills/create-gherkin-requirements/examples/`   |
| 3 | `<FeatureKey_Name>.RequirementAnalysis.txt/.json`| `.claude/skills/create-requirement-analysis/examples/`   |
| 4 | `<FeatureKey_Name>.TestCases.csv`                | `.claude/skills/create-test-cases/examples/` **(this skill)** |

**Canonical set (EAS-3288_Reporting_Agent)** — 69 scenarios, 66 test cases; UI-focused; demonstrates the full range of arrange/act/assert step patterns, Playwright assertions in Expected Result cells, the closed-set Labels (category + Priority-driven `@regression`/`@smoke` + Test Type + Module + Ticket), and col-16 Gherkin Scenario cross-references. See `.claude/skills/create-test-cases/examples/EAS-3288_Reporting_Agent.TestCases.csv` for the CSV and cross-link to the paired Gherkin and RA in their respective folders. For a smaller, real-world example sourced from EAS-3315 (Agent Operations) that also demonstrates Gate labels (`@user-permission`, `@feature-flag`) paired with a gating Sub Module, the mandatory Module/Ticket tags (`@EpicAISystemsAI`/`@EAS-3315`), a Blocker/Critical `@smoke` case, and `@edge-case` rows, see `references/testcase-example.csv`.

## Execution Workflow

### Step 1: Detect Mode and Read References (MANDATORY)

**Check for pre-existing RA:**
```
Check docs/features/<FeatureKey_Name>/RequirementAnalysis.json
```

- **If found → two-pass mode:** Load the JSON. Skip RA derivation. Proceed to Step 2b.
- **If not found → single-pass mode:** Proceed to Step 2a.

**Always read (both modes):**
```
# Read Xray CSV format guide (primary reference for CSV output)
Read .claude/skills/create-test-cases/references/xray-csv-format.md

# Read requirement analysis guide (single-pass: to generate RA; two-pass: to verify input structure)
Read .claude/skills/create-requirement-analysis/references/requirement-analysis-guide.md

# Read RA example to calibrate structure — EAS-3282 is the paired JSON-first canonical example (10 scenarios, 5 edge cases)
Read .claude/skills/create-requirement-analysis/examples/EAS-3282_Service_Pool_Reservation_Rates.RequirementAnalysis.json
Read .claude/skills/create-requirement-analysis/examples/EAS-3282_Service_Pool_Reservation_Rates.RequirementAnalysis.txt

# Read compact test case example (EAS-3315, 6 TCs) to calibrate correct CSV format, labels, and step patterns
Read .claude/skills/create-test-cases/references/testcase-example.csv
```

Check for pitch feedback that may affect test case assumptions:
```
docs/features/<FeatureKey_Name>/PitchFeedback.md   ← read if it exists
```

### Step 2a: Single-Pass Mode — Generate RA + CSV

*(Skip this step in two-pass mode — go to Step 2b.)*

1. Read GherkinBDD from `docs/features/<FeatureKey_Name>/`
2. Extract requirements and map to test case IDs (hierarchical numbering x.y.z)
3. Generate RequirementAnalysis.json + RequirementAnalysis.txt (follow `references/requirement-analysis-guide.md`)
4. Generate TestCases.csv in **Xray format** (follow `references/xray-csv-format.md`)
5. Generate traceability.json and write it to `docs/features/<FeatureKey_Name>/traceability.json`
   - Schema: ticket key, version, generated_at, sources array, scenarios array, requirements array, test_case_mappings array
   - For single-section documents: run Step 4a's `generate_traceability_source.py` below (after import) instead of hand-authoring this

### Step 2b: Two-Pass Mode — CSV Only (from pre-existing RA)

*(Only used when `*.RequirementAnalysis.json` was found in Step 1.)*

1. Load `docs/features/<FeatureKey_Name>/RequirementAnalysis.json`
2. For each `detailed_test_case` in the JSON, write the AAA steps:
   - `requirement_test_case_id` → maps to `Requirement Test Case IDs` column
   - `test_scenario` → informs the `Summary` title (use naming template `<Module> - [<Section / Sub Module> -] <Outcome> when <Action/Scenario>`)
   - `expected_result` → informs the `assert` step's `Step Expected Result`
3. Generate TestCases.csv in **Xray format** (follow `references/xray-csv-format.md`)
4. Do **not** regenerate or overwrite the `*.RequirementAnalysis.json` or `.txt` files
5. Write `*.TestCases.source.json` to `docs/features/<FeatureKey_Name>/`

### Step 3: Validation (MANDATORY)

After creating both files, validate format compliance:

**RequirementAnalysis.txt validation:**

- [ ] Document starts with `# [Feature Name] Test Plan`
- [ ] `## Requirements Analysis` section with three-column table
- [ ] Scenario names on their own rows (no pipe separators after name)
- [ ] Requirement rows start with `|  |` (empty first cell)
- [ ] Single `|` separator rows between scenarios
- [ ] Hierarchical test case IDs (1.1.1, 1.2.1, 2.1.1, etc.)
- [ ] `## Detailed Test Cases` section (one row per test case ID)
- [ ] `## Test Coverage Summary` with `| Metric | Count |` table format
- [ ] `**Notes:**` section with traceability bullets
- [ ] If a PitchFeedback file exists with 🔴 Must Fix blockers, document any assumptions made for those blockers in the `**Notes:**` section (e.g., "Assumption: exact validation message text for Scenario 4 not specified in pitch — asserted at observable level only")

**TestCases.csv validation (Xray format — RBST-aligned):**

- [ ] Read the generated CSV file back
- [ ] Header exactly: `Local Test Case ID,Requirement Test Case IDs,Gherkin Scenario IDs,Summary,Priority,Test Type,Labels,User Group,Linked Work Item,Preconditions,Step Number,Step Phase,Step Action,Step Data,Step Expected Result,Gherkin Scenario` (16 columns)
- [ ] Every cell is quoted
- [ ] Each unique test case has one row per step; **all 10 metadata columns (1–10) repeat on every step row**
- [ ] `Local Test Case ID` is `TC-NNN` (zero-padded, sequential starting at `TC-001`)
- [ ] Step numbers are sequential 1-based integers, restart at 1 per test case
- [ ] Step phases are `arrange`, `act`, or `assert` only — all three phases present per case
- [ ] Assert step `Step Action` starts with `Verify`; `Step Expected Result` is non-empty (observable expected outcome, does NOT start with `Verify`) and should end with a Playwright assertion (`; await expect(locator).<matcher>()`) — never on `arrange`/`act` steps. For `@api` tests, Playwright assertions are **not** appended — those tests assert through raw API responses instead of the DOM. Playwright assertions are appended for `@functional`, `@ui`, and `@e2e` tests — all three drive a real browser, even though `@functional`'s label describes intent (a business rule) rather than mechanism.
- [ ] Arrange/Act step expected results describe state (do NOT start with `Verify`)
- [ ] Act step expected results are **specific** — never a generic placeholder like "The action is performed and the resulting state is available for inspection." State the concrete observable outcome.
- [ ] Act steps describe an **actionable user/tester operation**, not a system behavior description. "The Data transaction rolls back" is a system behavior; "Submit an Apply request that triggers a service validation failure" is an actionable step. System behavior goes in the Step Expected Result.
- [ ] **No meta-statements as assert steps** — instructions, commentary, or methodology notes (e.g. "Use the Workflow grid filter for Ron360 Actions", "Verified through backend fault injection") are not verifiable system behaviors. Move them to the act step's Step Data or Preconditions, and remove the assert step entirely.
- [ ] Assert step actions use **sentence case after "Verify"** — write "Verify the operation is completed" not "Verify The Operation Is Completed." Proper nouns (Material Metadata, Ron360, Agent Operations, PRs) retain their capitalization.
- [ ] Exactly one blank row between test cases; none inside a group
   - [ ] Test case titles follow `<Module> - Verify <Outcome> when <Action>`, `<Module> - <Sub Module> - Verify <Outcome> when <Action>`, or `<Module> - <Sub Module> - <Sub Section> - Verify <Outcome> when <Action>` format (Sub Section is optional, only when Sub Module itself has a further distinct sub-area — a correct 4-part title is not a violation) — **no product-code prefix** (`EAS - `, `BP - `); outcome **must begin with `Verify`** to make the test assertion explicit
   - [ ] Test case titles use **declarative voice** — the Expected Outcome segment (after `Verify`) is a noun phrase describing the observable end state (e.g. `"Verify Purchase Order Is Approved Without Leaving the Capture Flow"`), not an imperative command (e.g. ~~`"Verify Approve the purchase order without leaving the capture flow"`~~). See [Declarative Voice](references/title-convention.md#declarative-voice-mandatory) in the title convention.
- [ ] Labels are from the **closed RBST set** only: one category label (`@requirement` or `@edge-case`); for `@requirement` cases, `@regression`/`@smoke` per the Priority matrix and smoke admission criteria (never with Test Type `@e2e`); exactly one Test Type label (`@functional`/`@ui`/`@e2e`/`@api` — v2.9; retired `@unit-be`, `@unit-fe` — developer-owned, out of RBST's scope), paired 1:1 with the CSV `Test Type` field value; exactly one Module label (an enhancement-code tag or `@EpicAISystemsCORE`); at least one Ticket label; and, when applicable, one Gate label. Role labels are **invalid**; `@destructive` is a valid Architectural label (v2.6) — `@e2e` moved to Test Type in v2.9.
- [ ] Every RBST-authored test has `@requirement`; every edge case has `@edge-case` (never both). Edge cases never carry `@regression`/`@smoke` regardless of priority, but still carry a Test Type, Module, and Ticket label, plus a Gate label when applicable.
- [ ] Every Gate label (`@system-switch`/`@enhancement-code`/`@feature-flag`/`@user-permission`) has its matching Sub Module segment present in the title, and vice versa.
- [ ] `User Group` is a plain name from the closed enum (Admin, On-Site Manager, …) — never prefixed with `@`
- [ ] `Linked Work Item` matches the ticket key (regex `^[A-Z]+-[0-9]+$`)
- [ ] `Preconditions` (col 10) contains every identity fact (permission held/missing, role) and every `[SEEDED_XXX]` reference from Step Data — never restated as an Arrange/`Ensure` step. Leave the cell as `""` when genuinely empty (never hand-write `[None]`). See [`preconditions.md`](references/preconditions.md).
- [ ] Run [`validate-rbst-artifacts`](../validate-rbst-artifacts/SKILL.md) — it must pass before presenting to user

**If validation fails:** Read `xray-csv-format.md` again and regenerate with corrections.

---

### Step 3b: Edge Cases

**Two-pass mode:** Edge cases are already in `edge_cases[]` of the pre-existing `*.RequirementAnalysis.json` (generated by `@create-requirement-analysis` Pass 2). Read them from the JSON and write them directly to the CSV using the same AAA rules as RBST tests. Assign `EC-NNN` IDs (sequential from EC-001).

**Single-pass mode:** After RBST test cases pass validation, generate 3–6 edge cases from the 7 categories (idempotency, empty state, boundary values, state transition, graceful degradation, invalid input combos, async/timing). Present to the user for review before appending to the CSV:
- `Local Test Case ID`: `EC-NNN` (zero-padded, sequential from EC-001)
- `Labels`: `@edge-case` as the category label (never `@regression`/`@smoke`, regardless of priority), plus exactly one Test Type label, exactly one Module label, at least one Ticket label, and a Gate label if applicable — same rules as `@requirement` cases minus the priority-driven labels
- Column 16 `Gherkin Scenario`: fill in rationale text explaining why this edge case was added
- All AAA rules apply (mandatory navigation step 1, assert steps start with `Verify`)

---

### Step 4a: Traceability Source JSON — single-section (non-sharded) documents

Run the generator **after** `@import-xray-testset` (it reads real Xray keys positionally from `TestCases.created-keys.txt`):

```bash
python3 .claude/skills/create-test-cases/scripts/generate_traceability_source.py --base <FeatureKey>
```

Deterministically assembles `docs/features/<FeatureKey_Name>/traceability.source.json` from `RequirementAnalysis.json` + `TestCases.source.json` + `TestCases.created-keys.txt` — no LLM calls, same inputs in → byte-identical output out (see `--check` to detect drift). This closes a real gap: `@create-manual-test-plan` hard-requires this file unconditionally, but nothing upstream produced it for the single-section case before this script existed — see the script's own module docstring for full field-derivation rules, and its `--check`/`--root` flags.

The mechanical defaults (`source_status: "agent-normalized"`, generic `coverage_notes`) are a safe starting point, not a precise classification — hand-refine specific `scenarios[]`/`assumption_notes` entries afterward if you know a scenario was genuinely verbatim (`source-provided`) or a documented blend (`mixed`), and hand-correct `coverage_decision` on specific `test_case_mappings[]` rows if `@check-xray-coverage` has since run a Case C cycle with `existing-reuse`/`existing-update`/`waived` decisions.

### Step 4b: Traceability Source JSON — multi-section (sharded) documents

When all sections of a **multi-section document** have been generated and validated, run:

```bash
python3 .claude/skills/create-test-cases/scripts/generate_traceability_source_multi_section.py --base <FeatureKey>
```

Discovers every `docs/features/<FeatureKey_Name>/user-stories/<NN_Section>/` folder, reads each section's own `RequirementAnalysis.json` + `TestCases.csv` (+ `TestCases.created-keys.txt` if `@import-xray-testset` has already run for that section), and **concatenates** them in section order into `docs/features/<FeatureKey_Name>/traceability.source.json` — no LLM calls, deterministic, `--check` detects drift, same as Step 4a's single-section generator.

**This only works if every section's own `scenario_id`/`requirement_id`/`requirement_test_case_id`/`Local Test Case ID` numbering continues from where the previous section left off**, per the note in `@create-requirement-analysis`'s `SKILL.md` — concatenation is only correct because ids are already globally unique across sections; the script does not renumber anything. If two sections were authored with independently-restarting numbering (confirmed to have actually happened on at least two real tickets), the script **fails loudly** listing every colliding id rather than silently producing a document with duplicates — that failure means the fix belongs in the sections' own `RequirementAnalysis.json`/`TestCases.csv` (renumber them to be globally unique), not in this script.

(There was previously no generator script for this case at all — the one that lived here before was hardcoded to a single one-off document, EAS-3158/LUI, and to the legacy flat `docs/gherkin-bdd/` / `docs/requirement-analysis/` / `docs/test-cases/` layout it read from, both superseded by the current `docs/features/<FeatureKey_Name>/` layout, so it was removed rather than kept as a misleadingly-generic-looking step.)

**Note:** `docs/` is gitignored — the generated JSON is a local/attachment artifact only.

---

## Format Reference

**Current format: Xray (validated May 2026)**

The Xray CSV format is fully described in `.claude/skills/create-test-cases/references/xray-csv-format.md`.

**Deprecated format: Azure DevOps (do not use)**

The old 9-column Azure DevOps format (`ID,Work Item Type,Title,Test Step,Step Action,Step Expected,Area Path,Assigned To,State`) is no longer used and has been removed. Do not use it for new output.
