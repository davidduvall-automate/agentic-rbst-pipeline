---
name: create-user-stories
description: Split an oversized, multi-section GherkinBDD.txt (2+ "# ─── Section Name ───" dividers) into self-contained per-section slices under docs/features/<FeatureKey_Name>/user-stories/<NN>_<Section>/GherkinBDD.txt, so @create-requirement-analysis and @create-test-cases can be run one section at a time instead of hitting context/size limits on a single huge document. Use this after @create-gherkin-requirements produces a GherkinBDD.txt with 2 or more section dividers (e.g. a large feature pitch with 15 sub-modules and 100+ scenarios). Skip entirely for small, single-section documents — this skill is a no-op when fewer than 2 dividers are found.
---

# Create User Stories

**Pipeline Stage 2b (conditional).** Shard a large `GherkinBDD.txt` at processing time so downstream authoring stages never have to load 100+ scenarios into context at once — while keeping the pipeline's 1:1 guarantee: **one feature ticket = one `docs/features/<FeatureKey_Name>/` folder = one Xray Test Set, always.** The `user-stories/` subfolder is an internal authoring convenience invisible to Jira/Xray.

This is the modern replacement for the old, fully-deleted `split-pitch` skill (removed to enforce that same 1:1 guarantee). It solves the real pain — oversized `GherkinBDD.txt` files — via processing-time sharding instead of output fragmentation: every section slice still funnels back into ONE Test Set at Stage 6/7.

```
Stage 1:  @export-confluence-pitch       →  docs/features/<FeatureKey_Name>/Pitch.txt
Stage 2:  @create-gherkin-requirements  →  docs/features/<FeatureKey_Name>/GherkinBDD.txt
Stage 2b: @create-user-stories          →  docs/features/<FeatureKey_Name>/user-stories/<NN>_<Section>/GherkinBDD.txt   ← YOU ARE HERE (conditional)
Stage 2c: @create-dev-questions         →  docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>.md  (send to dev, get answers)
Gate:      HUMAN APPROVAL — take the questions to Claude Code / Engineering, save Open-Questions-for-Dev-<TicketKey>-ANSWERED.md, then continue
Stage 2d: @create-gherkin-requirements revise  →  docs/features/<FeatureKey_Name>/functionalGherkinBDD.txt   (Phase 2 starts here; Revision 2 = Gherkin + dev answers)
Stage 3:  @create-requirement-analysis  →  …/user-stories/<NN>_<Section>/RequirementAnalysis.json/.txt  (once per folder, informed by dev answers)
Stage 4:  @create-test-cases            →  …/user-stories/<NN>_<Section>/TestCases.csv                  (once per folder)
Stage 5:  @validate-rbst-artifacts      →  run once per folder, or against the whole feature once all sections are done
```

---

## Trigger Rule

Count `# ─── <Section Name> ───` divider lines in the source `GherkinBDD.txt`:

| Dividers found | Action |
|---|---|
| 0–1 | **No-op.** Process `docs/features/<FeatureKey_Name>/GherkinBDD.txt` directly with `@create-requirement-analysis` — today's behavior, unchanged. |
| 2+ | **Split.** Write one self-contained slice per section to `docs/features/<FeatureKey_Name>/user-stories/<NN>_<Section>/GherkinBDD.txt`. |

No separate scenario-count threshold — the author already signaled the intended split points by adding section headers in Stage 2, so the header count alone decides.

---

## Quick Start

```
@create-user-stories EAS-3116
```

Or run the script directly:

```bash
python3 .claude/skills/create-user-stories/scripts/create_user_stories.py --base EAS-3116_LUI_Language_User_Interface_Pitch
```

`--base` accepts either the bare ticket key (`EAS-3116`, resolved by prefix match against `docs/features/`) or the full folder name. Run from the repo root, or pass `--root <path>`.

---

## Inputs & Outputs

| | Path | Content |
|---|---|---|
| **Input** | `docs/features/<FeatureKey_Name>/GherkinBDD.txt` | Full multi-section Gherkin document from Stage 2 |
| **Output** | `docs/features/<FeatureKey_Name>/user-stories/<NN>_<Section>/GherkinBDD.txt` | One self-contained slice per section |

**Hard rules:**
- The source `docs/features/<FeatureKey_Name>/GherkinBDD.txt` is **immutable** — never overwrite it.
- This skill writes **only** `GherkinBDD.txt` files inside `user-stories/<NN>_<Section>/`. It never creates or touches `RequirementAnalysis.*`, `TestCases.csv`, or any other file a later stage may have already written into that folder — safe to re-run any time the root `GherkinBDD.txt` changes.

---

## What Gets Copied Into Each Slice

**Repeated verbatim, from the source document:**
- The `Feature:` block (`As a` / `I want` / `So that`)
- The `Background:` block, if present
- That section's own `# ─── <Section Name> ───` divider line
- Only that section's scenarios, keeping the **original global scenario numbers** — never renumbered (e.g. the 2nd section keeps "Scenario 7…10", not "Scenario 1…4")

**Intentionally dropped from every slice** (stays as whole-document context in the root file only):
- Everything before `Feature:` — the `Source URL` / `Title` / `Page ID` lines, and any `Feature Flags:` / `Permissions:` / `System Switches:` gating blocks, plus the `====` divider
- The trailing `## Non-Functional Notes` and `## Out of Scope / Meta` sections

## Folder Naming

`<NN>_<slug>` — 2-digit zero-padded ordinal (order of appearance in the source doc) + sanitized section name: strip all punctuation except `&`, collapse whitespace, spaces → `_`.

| Section header text | Folder name |
|---|---|
| `Access & Visibility` | `01_Access_&_Visibility` |
| `Data Visualization — Tables` (em dash) | `07_Data_Visualization_Tables` |
| `Admin: Consumption & Credit Management` (colon) | `13_Admin_Consumption_&_Credit_Management` |

---

## Output File Structure (contract)

```
Feature: <concise feature name>
  As a <persona>
  I want <capability>
  So that <business value>

Background:
  Given <precondition that applies to every scenario>

# ─── <Section Name> ───

Scenario 7: <Title verbatim from the source document>
  Given <precondition>
  When <user action>
  Then <observable outcome>

Scenario 8: <next scenario in this section>
  …
```

No trailing blank lines; file ends with a single newline after the last scenario in the section.

---

## Workflow

1. **Run the script** (deterministic — no LLM judgment needed for the split itself):
   ```bash
   python3 .claude/skills/create-user-stories/scripts/create_user_stories.py --base <FeatureKey_Name>
   ```
2. **Read the printed summary table** — one row per section: folder name, scenario range, section name.
   - If it prints `N section divider(s) found (need 2+) — no split needed`, stop here and proceed straight to `@create-requirement-analysis` on the root `GherkinBDD.txt`.
3. **Hand off per folder** — for each `user-stories/<NN>_<Section>/` folder printed, invoke `@create-requirement-analysis` and then `@create-test-cases` with that folder in place of the top-level `<FeatureKey_Name>` folder (it is a fully self-contained mini feature-folder for Stage 3/4 purposes: `.../user-stories/<NN>_<Section>/GherkinBDD.txt` in, `RequirementAnalysis.*` + `TestCases.csv` out, same folder).
4. **Validate** each folder's output independently, or the whole feature once all sections are done (see `@validate-rbst-artifacts`).
5. **Downstream Xray steps operate on the union of all section CSVs** — `@check-xray-coverage` and `@import-xray-testset` still target exactly one Test Set for the whole feature ticket, regardless of how many `user-stories/` folders fed into it.

---

## Validation Checklist

- [ ] Printed summary shows one row per section with a real scenario range (not `?` — a `?` means a divider had zero scenarios under it, likely a malformed source document)
- [ ] Every `user-stories/<NN>_<Section>/GherkinBDD.txt` starts with `Feature:` — no `Source URL:`/`Title:`/`Page ID:` preamble, no gating blocks, no `====` divider
- [ ] Every slice contains the `Background:` block verbatim, if the source had one
- [ ] Scenario numbers are the original global numbers, not renumbered per slice
- [ ] No `## Non-Functional Notes` / `## Out of Scope / Meta` content in any slice
- [ ] Folder names match `<NN>_<Section>` convention — `&` preserved literally, other punctuation stripped, spaces → `_`
- [ ] Root `docs/features/<FeatureKey_Name>/GherkinBDD.txt` unchanged on disk
- [ ] Re-running is safe — any pre-existing `RequirementAnalysis.*` / `TestCases.csv` in a `user-stories/<NN>_<Section>/` folder are untouched

---

## Working Example

**EAS-3116 (LUI — Language User Interface)** is the canonical stress-test case: 142 scenarios across 15 sub-module sections in one `GherkinBDD.txt`. It is also the paired end-to-end example for `@create-requirement-analysis` and `@create-test-cases` when run in split mode — each of its 15 `user-stories/<NN>_<Section>/` folders carries a clean `RequirementAnalysis.txt` and RBST v2.6-compliant `TestCases.csv`.

```
Read .claude/skills/create-user-stories/examples/EAS-3116_LUI_Language_User_Interface_Pitch.GherkinBDD.txt
Read .claude/skills/create-user-stories/examples/01_Access_&_Visibility.GherkinBDD.txt
Read .claude/skills/create-user-stories/examples/02_WebSocket_Connection.GherkinBDD.txt
```

**What this example demonstrates:**
- A 15-section source document with no gating header blocks (predates that part of the Stage 2 contract) — confirms the split works whether or not that preamble is present
- `01_Access_&_Visibility.GherkinBDD.txt` — the first slice (ordinal `01`, scenarios 1–6), showing the baseline Feature/Background/divider/scenario shape
- `02_WebSocket_Connection.GherkinBDD.txt` — the second slice (scenarios 7–10), showing that scenario numbers continue from the source document rather than resetting to 1
- Both examples were verified byte-for-byte identical to `scripts/create_user_stories.py`'s actual output on the full source document before being committed here
- The source document was also brought into line with `.claude/skills/create-gherkin-requirements/references/scenario-craft-and-style.md`: 13 scenarios that narrated two or more behaviors in one `Given`/`When`/`Then` cycle were split (128 → 142 total scenarios), 14 bare `Given`→`Then` scenarios got an explicit `When` trigger, and Scenarios 1/3's raw feature-flag idiom was softened — see the file's own `## Non-Functional Notes` for the full list. None of this touches the two slice examples' own scenario ranges (1–6, 7–10), which is why they still verify byte-for-byte against the script.
