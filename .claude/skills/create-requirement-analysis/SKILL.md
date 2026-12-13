---
name: create-requirement-analysis
description: Generate a structured Requirement Analysis from a GherkinBDD file. Use this skill as Stage 3 in the RBST pipeline to separate requirement analysis from test case authoring. Produces *.RequirementAnalysis.json (Pass 1: requirements) and appends edge cases (Pass 2). The JSON is then consumed by @create-test-cases to write the CSV without re-deriving requirements.
---

# Create Requirement Analysis

**Pipeline Stage 3.** Translate Gherkin scenarios into a structured requirement map and edge case set. This is the **human checkpoint** between "what the pitch says" and "how the tests are written."

```
Stage 1:  @export-confluence-pitch       →  docs/features/<FeatureKey_Name>/Pitch.txt
Stage 2:  @create-gherkin-requirements  →  docs/features/<FeatureKey_Name>/GherkinBDD.txt
Stage 2b: @create-user-stories          →  docs/features/<FeatureKey_Name>/user-stories/<NN>_<Section>/GherkinBDD.txt
                                            (conditional — only if GherkinBDD.txt had 2+ section dividers)
Stage 2c: @create-dev-questions         →  docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>.md
                                            (send to dev, get answers — informs this stage)
Gate:      HUMAN APPROVAL — take the questions to Claude Code / Engineering, save Open-Questions-for-Dev-<TicketKey>-ANSWERED.md, then continue
Stage 2d: @create-gherkin-requirements revise  →  docs/features/<FeatureKey_Name>/functionalGherkinBDD.txt   (Phase 2 starts here; Revision 2 = Gherkin + dev answers)
Stage 3:  @create-requirement-analysis  →  docs/features/<FeatureKey_Name>/RequirementAnalysis.json/.txt   ← YOU ARE HERE
Stage 4:  @create-test-cases            →  docs/features/<FeatureKey_Name>/TestCases.csv
Stage 5:  @validate-rbst-artifacts      →  exit gate
```

> **When Stage 2b ran:** treat each `docs/features/<FeatureKey_Name>/user-stories/<NN>_<Section>/` folder as a self-contained `<FeatureKey_Name>` for this skill's purposes — read that folder's own `GherkinBDD.txt` and write `RequirementAnalysis.json/.txt` into that same folder. Run once per section folder.
>
> **"Self-contained" means the input/output paths, not the numbering.** `scenario_id` (`SCN-N`), `requirement_id` (`x.y`), and `requirement_test_case_id` (`x.y.z`) must **continue** across sections — section 02 starts its first scenario at whatever `SCN-N` section 01 left off at (e.g. `SCN-8`), never restarting at `SCN-1`. The same applies to `TC-NNN`/`EC-NNN` numbering in `@create-test-cases` (Stage 4) for the same reason. This is not cosmetic: the multi-section traceability combiner (`generate_traceability_source_multi_section.py`, invoked in `@create-test-cases` Step 4b) concatenates sections' scenarios/requirements/test cases directly and fails loudly on any id that collides across two sections — restarting the counter per section is exactly what causes that failure, and at least two real tickets have hit it. Before starting a new section, check the previous section's own `RequirementAnalysis.json` (`requirements[-1].requirement_id`) and `TestCases.csv` (its last `Local Test Case ID`) and continue from there.

---

> **Human approval gate (before this stage):** if `Open-Questions-for-Dev-<TicketKey>.md` exists in the feature folder, this stage does not start until the matching `-ANSWERED.md` file has been saved next to it. If it is missing, stop and tell the user to take the questions to Claude Code / Engineering (prompt in `@create-dev-questions`, section "Human Approval Gate"). Continue without it only if the user explicitly skips the gate for this feature.

---

## Quick Start

```
@create-requirement-analysis docs/features/EAS-3288_Reporting_Agent/GherkinBDD.txt
```

---

## Inputs

| Input | Required | Notes |
|---|---|---|
| `docs/features/<FeatureKey_Name>/functionalGherkinBDD.txt` | Yes, when it exists | Revision 2 Gherkin from Stage 2d. **Use this in preference to `GherkinBDD.txt`** and take scenario numbering from it |
| `docs/features/<FeatureKey_Name>/GherkinBDD.txt` | Yes, when there is no `functionalGherkinBDD.txt` | Source Gherkin scenarios (Revision 1) |
| `docs/features/<FeatureKey_Name>/PitchFeedback.md` | No | Read if it exists — may flag blockers that affect test assumptions |
| `docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>-ANSWERED.md` | Yes, when an `Open-Questions-for-Dev-<TicketKey>.md` exists | The dev's answers, saved after the Stage 2c human approval gate. Treat as authoritative for UI paths, selectors, test data and error wording; it never overrides what the Gherkin says the system should do. If the questions file exists but this file does not, stop and ask the user (see the gate below) |

## Outputs

| Output | Path |
|---|---|
| `RequirementAnalysis.json` | `docs/features/<FeatureKey_Name>/` |
| `RequirementAnalysis.txt` | `docs/features/<FeatureKey_Name>/` |

Schema: `.claude/lib/rbst/schemas/requirement-analysis.schema.json`

---

## Execution Workflow

### Step 1: Read References (MANDATORY)

```
Read .claude/skills/create-requirement-analysis/references/requirement-analysis-guide.md
Read .claude/skills/create-requirement-analysis/examples/EAS-3282_Service_Pool_Reservation_Rates.RequirementAnalysis.json
Read .claude/skills/create-requirement-analysis/examples/EAS-3282_Service_Pool_Reservation_Rates.RequirementAnalysis.txt
```

> **Examples are supplementary — the schema and the guide are the source of truth.** The paired `.json` + `.txt` above show the JSON-first workflow end-to-end: same JSON in → same `.txt` out via the deterministic renderer. Read them for calibration on canonical shape, `scenarios[]` usage, edge case patterns, and `coverage_summary_notes` — but do not treat them as templates to be matched byte-for-byte.

Check pitch feedback for blockers:
```
docs/features/<FeatureKey_Name>/PitchFeedback.md   ← read if it exists
```

### Step 2: Pass 1 — Requirements

For each `Scenario N` in the GherkinBDD file:

1. Assign `scenario_id`: `SCN-N` (1-based, sequential)
2. Extract 1–N requirements per scenario, each assigned a `requirement_id` in `x.y` notation
3. For each requirement, assign 1–N test case IDs (`x.y.z`)
4. Write a `test_case` string per requirement — one sentence, use "should" not "must"

**Hierarchical ID rules:** `x` = scenario, `y` = requirement within scenario, `z` = test case within requirement.

See `references/requirement-analysis-guide.md` for the full 4-step analysis process, combination rules, and worked example.

### Step 3: Pass 2 — Edge Cases

After completing Pass 1, apply the Edge Case Pass per [`edge-case-instructions.md`](../create-test-cases/references/edge-case-instructions.md) — the single canonical spec for both generation (this RA-stage concern) and authoring (the create-test-cases-stage concern). In brief:

1. Check `PitchFeedback.md` for unresolved 🔴 Must Fix items — document as inline assumptions rather than skipping.
2. Scan each functional area against the 7 categories (see [Edge case categories](../create-test-cases/references/edge-case-instructions.md#edge-case-categories-the-closed-set)): Idempotency, Empty/zero state, Boundary values, State transition, Graceful degradation, Invalid input combinations, Async/timing.
3. Generate 4–8 edge cases for mixed API+UI features; 2–4 for single-layer features (see [How many edge cases to add](../create-test-cases/references/edge-case-instructions.md#how-many-edge-cases-to-add)).
4. Assign `edge_case_id` as `EC-N` (from `EC-1`); `test_case_id` as `EC-N.M` (see [The EC-N.M ID convention](../create-test-cases/references/edge-case-instructions.md#the-ec-nm-id-convention)).
5. Flag async/cron-dependent edge cases in `test_data` rather than generating full tests (see [AP-5](../create-test-cases/references/edge-case-instructions.md#ap-5--full-test-case-generated-for-an-async--cron-dependent-edge-case)).

### Step 4: Emit Outputs (JSON-first — mechanical rendering)

> **JSON is the single source of truth.** The `.txt` is a **derived artifact**: never hand-author it, never edit it after render. If the `.txt` needs to change, change the JSON and re-render.

1. **Author `RequirementAnalysis.json`** in `docs/features/<FeatureKey_Name>/`. The schema is `.claude/lib/rbst/schemas/requirement-analysis.schema.json` — see the "JSON Schema" section in `references/requirement-analysis-guide.md` for the field-by-field walkthrough.

2. **Render `RequirementAnalysis.txt` from the JSON** with the deterministic renderer:
   ```bash
   python3 .claude/skills/create-requirement-analysis/scripts/render_requirement_analysis.py \
     --base <FeatureKey>
   ```
   The renderer is a pure transform: same JSON in → byte-identical `.txt` out. It fails loudly on schema violations before writing anything, so a green run doubles as a schema check.

3. **Never hand-edit the rendered `.txt`.** If content is wrong, fix the JSON and re-render. Post-render edits are drift and will be lost on the next render.

### Step 5: Validate (hard gate)

After Step 4, run the full validator — it must exit 0 before proceeding to `@create-test-cases`:

```bash
python3 .claude/skills/validate-rbst-artifacts/scripts/validate.py --base <FeatureKey>
```

The validator confirms all of the following (see `.claude/skills/validate-rbst-artifacts/SKILL.md` for the full list):

- [ ] `ticket` matches `^[A-Z][A-Z0-9]*(-[0-9]+)?$`
- [ ] Every `scenario_id` matches `^SCN-[0-9]+$`
- [ ] Every `requirement_id` matches `^[0-9]+\.[0-9]+$`
- [ ] Every `requirement_test_case_id` matches `^[0-9]+\.[0-9]+\.[0-9]+$`
- [ ] All IDs in `detailed_test_cases` appear in some `requirement_test_case_ids` array
- [ ] All requirement text uses "should" not "must"
- [ ] `edge_cases` present; every `edge_case_id` matches `^EC-[0-9]+$`; every `test_case_id` matches `^EC-[0-9]+\.[0-9]+$`
- [ ] `coverage_summary_notes` documents consolidation decisions and lists edge cases by ID and category
- [ ] **Do not generate TestCases.csv in this skill** — hand off to `@create-test-cases`

**Optional drift check** — before considering the RA done, run `--check` mode to confirm the rendered `.txt` is still in sync with the JSON:

```bash
python3 .claude/skills/create-requirement-analysis/scripts/render_requirement_analysis.py \
  --base <FeatureKey> --check
```

This catches the case where someone edited the `.txt` by hand between the initial render and now. Fix by re-running the renderer without `--check`.

---

## Handoff to @create-test-cases

After this skill completes, `@create-test-cases` will detect the pre-existing JSON and skip RA derivation, writing only the CSV:

```
@create-test-cases docs/features/<FeatureKey_Name>/RequirementAnalysis.json
```

---

## Scripts in this skill

| Script | Purpose |
|---|---|
| `scripts/render_requirement_analysis.py` | Deterministic renderer — reads `RequirementAnalysis.json`, writes canonical `RequirementAnalysis.txt`. No LLM, no external deps beyond `jsonschema`. Same JSON in → byte-identical `.txt` out. Supports `--base <FeatureKey>`, explicit `<input.json>` positional, and `--check` (CI drift detection). |

---

## References

| When you need | Read |
|---|---|
| JSON schema field-by-field walkthrough, .txt format spec, combination rules, Pass 1 quality checklist | `references/requirement-analysis-guide.md` |
| Edge case categories, density guidance, `EC-N.M` ID namespace, Pass 2 quality checklist, authoring rules | `../create-test-cases/references/edge-case-instructions.md` |
| The canonical schema (source of truth for JSON structure) | `.claude/lib/rbst/schemas/requirement-analysis.schema.json` |
| Paired reference example (small, JSON-first, renderable) — 10 scenarios, 12 requirements, 5 edge cases | `examples/EAS-3282_Service_Pool_Reservation_Rates.RequirementAnalysis.{json,txt}` |
