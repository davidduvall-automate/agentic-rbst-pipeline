---
name: create-gherkin-requirements
description: Write clean functional user stories in Gherkin BDD syntax. This skill separates functional requirements (user-observable behavior) from non-functional requirements (performance, reliability, internal architecture). Use when writing user stories, acceptance criteria, or converting requirements into testable Gherkin format.
---

# Create Gherkin BDD Requirements

**Pipeline Stage 2.** Convert a raw Confluence-exported pitch into a clean, BDD-formatted Gherkin requirements file that downstream skills consume.

**Functional requirement** = What the system does in response to a user action (observable).
**Non-functional requirement** = How the system performs internally (often invisible to users).

---

## Pipeline Position

```
Stage 1:  @export-confluence-pitch       →  docs/features/<FeatureKey_Name>/Pitch.txt
Stage 2:  @create-gherkin-requirements  →  docs/features/<FeatureKey_Name>/GherkinBDD.txt   ← YOU ARE HERE
                                            docs/features/<FeatureKey_Name>/PitchFeedback.md
Stage 2b: @create-user-stories          →  docs/features/<FeatureKey_Name>/user-stories/<NN>_<Section>/GherkinBDD.txt
                                            (conditional — only if GherkinBDD.txt has 2+ section dividers)
Stage 2c: @create-dev-questions         →  docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>.md
                                            (HUMAN APPROVAL GATE — dev answers saved as ...-ANSWERED.md; Phase 1 ends)
Stage 2d: @create-gherkin-requirements revise  →  docs/features/<FeatureKey_Name>/functionalGherkinBDD.txt   (Phase 2 starts here; Revision 2 = Gherkin + dev answers)
Stage 3:  @create-requirement-analysis  →  docs/features/<FeatureKey_Name>/RequirementAnalysis.json/.txt
Stage 4:  @create-test-cases            →  docs/features/<FeatureKey_Name>/TestCases.csv
```

> If the pitch is large enough that Stage 2 produces 2+ `# ─── Section Name ───` dividers, run `@create-user-stories` next to shard the document before requirement analysis begins — see `.claude/skills/create-user-stories/SKILL.md`.

---

## Quick Start

```
@create-gherkin-requirements docs/features/EAS-3124_Allow_Negative_Quantities_Quick_Fuel/Pitch.txt
```

---

## Inputs & Outputs

| | Path | Content |
|---|---|---|
| **Input** | `docs/features/<FeatureKey_Name>/Pitch.txt` | Raw pitch from Confluence — may mix functional ACs, clarifying notes, scope caveats, NFRs, and meta/review links |
| **Output** | `docs/features/<FeatureKey_Name>/GherkinBDD.txt` | Clean, numbered, functional-only Gherkin BDD scenarios |
| **Output** | `docs/features/<FeatureKey_Name>/PitchFeedback.md` | Letter-graded quality review: clarity gaps, NFRs stripped, ambiguities for product |

**Hard rules:**
- The raw `Pitch.txt` is **immutable** — never overwrite it.
- All outputs go in the **same folder** as the input `Pitch.txt` (i.e. `docs/features/<FeatureKey_Name>/`).
- Output filenames: `GherkinBDD.txt` and `PitchFeedback.md`.

---

## Workflow

> **⛔ No agent normalization.** Write Gherkin that faithfully reflects what the pitch **actually says**. Do not invent steps, fill in missing observable signals, or reinterpret ambiguous ACs. If an AC is incomplete: write the closest valid Gherkin from the words provided, then flag every gap in `PitchFeedback.md` with the original text quoted verbatim.
>
> This does **not** forbid mechanical Gherkin hygiene: splitting an AC's own narrated multi-behavior journey into multiple scenarios, converting a first-person or action-phrased `Given` to house style (third person, present tense), and stripping an assertion verb from a title are structural fixes, not content changes — every word of substance still comes from the pitch. See `references/scenario-craft-and-style.md`.

1. **Read the pitch** from `docs/features/<FeatureKey_Name>/Pitch.txt`.
2. **Preserve source metadata + gating** — copy `Source URL`, `Title`, `Page ID` verbatim from the pitch. Immediately below, author three gating blocks that document every flag / permission / system switch the pitch mentions **and** the softened Gherkin wording used inside scenarios:

   - `Feature Flags:` — list every named feature flag / toggle the pitch mentions. Format each entry as `  - <internal-flag-name> → "<user-observable scenario wording>"`. Combine enabled/disabled states with a slash (e.g. `"AI Reports is enabled/disabled for the tenant"`).
   - `Permissions:` — list every named permission code the pitch mentions. Format each entry as `  - <permission-code> → "<user-observable scenario wording>"`. Permission codes stay in scenario text (they are visible in the Permissions UI).
   - `System Switches:` — list every Classic System Switch (SSM) the pitch references. Active switches use `  - <SSM-code> (<purpose>) → "<scenario wording>"`. Historical/superseded switches use `  - <SSM-code> (<purpose>) → superseded by <modern-equivalent>; historical context only` (no quotes since the RHS is a migration note, not scenario text).

   Use `  - None` (list bullet, not inline) for any block the pitch does not touch — explicit `None` proves the author considered the question. Close the metadata section with the `==================================================` divider. This gives reviewers a single place to cross-check that gating requirements from the pitch are covered, and gives scenario authors the exact softened wording to use in `Given` clauses (avoiding deployment idioms like "feature flag" — see `references/gherkin-methodology.md` § NFR Pattern 1).
3. **Identify the Feature** — extract a concise `Feature:` line from the pitch's user-story / persona statement, followed by `As a / I want / So that` lines.
4. **Identify Background** — collect setup that applies to **every** scenario into a single `Background:` block. Omit if nothing applies to every scenario.
5. **Map Acceptance Criteria to Scenarios** — each `AC-N: <Title>` becomes one or more `Scenario N: <Title>` blocks. Preserve wording and terminology verbatim (field names, button labels, formula text) — but apply these two mechanical cleanups, neither of which invents or reinterprets content:
   - **Split, don't bundle.** If an AC narrates more than one behavior — a mini-journey with 2+ distinct trigger/outcome pairs, e.g. "the user searches X, sees results, opens the first result, sees its detail page" — split it into multiple sequentially-numbered scenarios, one discrete trigger per scenario. Do **not** split a single action just because it's narrated over two clauses (e.g. "types a value and submits it" stays one scenario). See `references/scenario-craft-and-style.md` § One Scenario, One Behavior for the worked example, the exact test for when to split, and the narrow standing-invariant exception.
   - **Clean the title, not the content.** Strip a leading assertion verb (`Verify`/`Assert`/`Should`) and un-merge a title that joins two different behaviors with "and"/"or"/"because" — these are formatting artifacts of the pitch author's habits, not requirement content. Lists and single-toggle actions in a title ("Expand and collapse folders") are not a violation. See `references/scenario-craft-and-style.md` § Scenario Titles.
6. **Rewrite each scenario as Given / When / Then** — exactly one user-initiated action (`When`), one or more observable outcomes (`Then` / `And`). Every step is **third person, present tense, and declarative** — never first person ("I"), never past/future tense, never click-by-click mechanics. See `references/scenario-craft-and-style.md` for the full craft rules (phrasing, fragments, outline sizing, independence) with before/after examples.
   - Default auth `Given`: `Given the user is authenticated as an Admin user`. If pitch names a specific role, use the exact name from the **closed user-group enum**: Admin · Data Admin · Homeowner · Facility Admin · Data Coordinator · Lead Technician · Materials Manager · Materials Technician · Report Admin · Report User · On-Site Manager · Technician · User Admin
   - Never use vague terms like "standard user" or "authenticated user" — and never first person (`Given I am...`).
   - See `references/gherkin-methodology.md` for full NFR methodology and before/after examples.
7. **Audit for smuggled NFRs** — strip retry logic, atomicity language, hex codes, internal API / namespace / data store names, and internal transport details (WebSocket, JWT, namespaces). Move stripped items to `## Non-Functional Notes` with the original wording quoted verbatim.
   - **Feature flags need a decision, not a blanket strip.** If no scenario tests the flag's toggle behavior, strip it (`references/gherkin-methodology.md` § NFR Pattern **1a**). If a scenario DOES test the toggle (e.g. "nav item hides when the flag is off"), **soften the wording** to a user-observable phrase AND document the internal identifier in the `Feature Flags:` header block from step 2 (Pattern **1b**). See `references/gherkin-methodology.md` § NFR Pattern 1 for the full decision guide and the canonical `useAiReports` → `AI Reports is enabled/disabled for the tenant` example.
   - See `references/gherkin-methodology.md` for the full NFR quick-decision tree covering Patterns 2–4 (retry logic, atomic guarantees, hex codes).
8. **Handle non-testable meta ACs** — scope statements, review-only criteria, and pure preview-env references go in `## Out of Scope / Meta`. **Apply this especially when the pitch is framed as an "acceptance authority" or "implementation spec" document** — those bundle real ACs alongside scope, test-evidence, and process sections that must NOT become numbered scenarios. Route the following pitch section types to `## Out of Scope / Meta` (quote the original wording verbatim):
   - **Out-of-scope / scope-boundary sections** (e.g. "Out of scope", "Not in this delivery", "Remains under <other ticket>") — these are "we did NOT build X" claims, not behavior. A negative-scope statement is not testable as a scenario.
   - **Validation-evidence / test-report sections** (e.g. "Validation evidence", "Test results", "Proof", "N suites passed") — these describe test runs that already happened, not user-observable behavior of the feature. They belong in a Definition-of-Done or test-plan doc, not as Gherkin.
   - **Process / release-activity sections** (e.g. "Preview, deployment, and production QA remain separate release activities", "Local proof is not production acceptance") — meta claims about what the evidence means, not feature behavior.
   - **Cross-ticket routing sections** (e.g. "EAS-4137 capability work remains separate", "Full command-plane parity belongs to EAS-4140") — these are scope-routing notes, not scenarios.
   - **Exception — genuine architectural contracts that happen to be phrased as boundaries.** A statement like "the framework does not expose generic REST/controller/SQL access" or "Agent Settings cannot execute LUI commands" is a real, mechanically verifiable contract on the delivered surface, not a scope-routing note. Keep these as numbered scenarios. The test: would a regression test in the delivered codebase fail if the contract were violated? If yes → scenario. If the only "test" is re-reading a diff or re-checking a roadmap page → meta.
9. **Number sequentially** — `Scenario 1`, `Scenario 2`, … with no gaps. Re-number contiguously if ACs were moved to a meta section.
10. **Write GherkinBDD output** to `docs/features/<FeatureKey_Name>/GherkinBDD.txt`.
11. **Write pitch feedback** to `docs/features/<FeatureKey_Name>/PitchFeedback.md`. Read `references/pitch-feedback-guide.md` for the output format template, grading rubric, and the 14 common anti-patterns to scan for.

---

## Output File Structure (contract)

```
Source URL: <confluence-url>
Title: <page-title>
Page ID: <page-id>

Feature Flags:
  - <internal-flag-name> → "<user-observable scenario wording>"
  # … or “  - None” if the pitch names no flags

Permissions:
  - <permission-code> → "<user-observable scenario wording>"
  # … or “  - None” if the pitch names no permissions

System Switches:
  - <SSM-code> (<purpose>) → "<scenario wording>"                                # active SSM
  - <SSM-code> (<purpose>) → superseded by <modern-equivalent>; historical context only   # replaced SSM
  # … or “  - None” if the pitch names no Classic switches

==================================================

Feature: <concise feature name>
  As a <persona>
  I want <capability>
  So that <business value>

Background:
  Given <precondition that applies to every scenario>

# ─── Section 1: <Area Name> ───        ← optional; see notes below

Scenario 1: <Title verbatim from AC-1>
  Given <precondition>
  When <user action>
  Then <observable outcome>
  And <additional outcome>

## Non-Functional Notes
- <NFR item stripped from a scenario>

## Out of Scope / Meta
- <scope statement, reviewer-only criterion, etc.>
```

- `Background:` — omit entirely if no shared preconditions.
- `## Non-Functional Notes` and `## Out of Scope / Meta` — include **only** if you moved content into them.
- **Keywords** (`Feature`, `Background`, `Scenario`, `Scenario Outline`, `Given`, `When`, `Then`, `And`, `But`) — capitalized exactly as shown.
- **Indentation contract:**
  - `Feature:` at column 0; `As a` / `I want` / `So that` at 2-space indent under it.
  - `Background:` at column 0; step keywords under it at 2-space indent.
  - `Scenario N:` / `Scenario Outline N:` at column 0 (blank-line separated); step keywords under them at 2-space indent.
  - `# ─── Section N: <Name> ───` divider comments at column 0.
  - For `Scenario Outline`: `Examples:` at 2-space indent; table rows at 4-space indent.
- **Section comment headers** — use only when pitch has **2+ distinct functional areas** AND **8+ total scenarios**. Format: `# ─── Section N: <Area Name> ───`. Scenarios remain numbered sequentially across sections (no per-section reset).

---

## Revision 2 mode (Stage 2d) — rewrite the Gherkin with the developer's answers

Runs once, at the start of Phase 2, after the Stage 2c human approval gate. It turns the first-pass Gherkin (Revision 1, written from the pitch alone) into the Gherkin that Requirement Analysis actually reads. This step formalizes what was done by hand for EAS-4086, 4137, 4138, 4212, 4214, 4368, 4369, 4370 and 4371.

| | Path | Content |
|---|---|---|
| **Input** | `docs/features/<FeatureKey_Name>/GherkinBDD.txt` | Revision 1. Never modified |
| **Input** | `docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>-ANSWERED.md` | The developer's answers, saved after the Stage 2c gate |
| **Input (optional)** | `Pitch.txt`, `PitchFeedback.md` | Source wording and the open gaps |
| **Output** | `docs/features/<FeatureKey_Name>/functionalGherkinBDD.txt` | Revision 2, a complete Gherkin document |

Invocation:

```
@create-gherkin-requirements revise docs/features/<FeatureKey_Name>/GherkinBDD.txt using docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>-ANSWERED.md
```

**Rules:**
- The output is a full document in the same contract as `GherkinBDD.txt` (see "Output File Structure"), not a diff. Scenarios may be corrected, split or added. Number them sequentially again: Revision 2 numbering is what `@create-requirement-analysis`, `@create-test-cases` and the traceability scripts use.
- Put this header above the `Feature:` line, after the carried-over `Source URL` / `Title` / `Page ID` lines:
  - `Source Gherkin (Revision 1): <path to GherkinBDD.txt>`
  - `Source Dev Answers: <path to the -ANSWERED.md file>`
  - `Scope of this file:` stating this is Revision 2, followed by `Corrections driven by the dev answers (not just enrichment):` with one bullet per scenario or block that changed, saying what the answer changed. Call out every place an answer **contradicts** Revision 1.
- The answers are authoritative for observable behavior, navigation, test data, exact wording, feature flags and permissions. Update the Feature Flags, Permissions and System Switches blocks to match.
- "No agent normalization" still applies. Add nothing that is in neither the pitch nor the answers. Where an answer is "unknown", or confirms behavior the pitch may not intend, keep the closest scenario and list the open question under a `## Needs a Product Decision` section.
- Keep the `## Out of Scope / Meta` section, updated for anything the answers moved out of scope.
- Never edit `Pitch.txt`, `GherkinBDD.txt` or the `-ANSWERED.md` file.
- If the gate was explicitly skipped (no questions needed), skip this stage. `GherkinBDD.txt` stays the input for Stage 3.

**Downstream:** `@create-requirement-analysis` and `@create-test-cases` read `functionalGherkinBDD.txt` when it exists. The traceability scripts record it as the Gherkin source, and `@import-xray-testset` attaches it to the Test Set.

---

## Validation Checklist

- [ ] Output is `docs/features/<FeatureKey_Name>/GherkinBDD.txt` (same folder as input `Pitch.txt`)
- [ ] `Source URL`, `Title`, `Page ID` header lines copied verbatim from the pitch
- [ ] `Feature Flags:` block present — every flag/toggle in the pitch listed with softened scenario wording, or `- None`
- [ ] `Permissions:` block present — every permission code in the pitch listed with softened scenario wording, or `- None`
- [ ] `System Switches:` block present — every Classic SSM in the pitch listed with `active` or `superseded` wording, or `- None`
- [ ] Every flag / permission / SSM in the header appears in at least one `Given` clause using its softened scenario wording (or is explicitly marked `historical context only`)
- [ ] Metadata section closed with the `==================================================` divider before the `Feature:` block
- [ ] One `Feature:` block with `As a / I want / So that`
- [ ] Scenarios numbered sequentially from 1 with no gaps
- [ ] Every scenario has exactly one `When` and at least one `Then` (or is a documented standing-invariant exception — see `references/scenario-craft-and-style.md` § One Scenario, One Behavior). ACs narrating 2+ behaviors were split into multiple sequentially-numbered scenarios rather than bundled into repeated `Given`→`When`→`Then` cycles
- [ ] Every step (`Given`/`When`/`Then`/`And`/`But`) is third person, present tense — no first person (`I`), no past/future tense, no click-by-click mechanics, no ambiguous fragments (see `references/scenario-craft-and-style.md`)
- [ ] Scenario titles have no leading `Verify`/`Assert`/`Should` and no behavior-merging conjunction ("and"/"or"/"because" joining two different flows — lists and single-toggle actions are fine)
- [ ] No `feature flag` deployment idiom, retry logic, atomicity language, hex codes, or internal API / data store names inside scenarios. (Softened user-observable toggle wording like `AI Reports is enabled/disabled for the tenant` IS allowed and MUST also appear in the `Feature Flags:` header block — see `references/gherkin-methodology.md` § NFR Pattern 1b.)
- [ ] Scope / review-only / preview-env / validation-evidence / cross-ticket-routing content in `## Out of Scope / Meta`, not as a numbered scenario. **No scenario whose only `Then` is "X is not introduced", "the test suites pass", "the diffs contain no Y", or "remains on the Out-of-Scope page"** — those are meta claims, not behavior. (Genuine architectural contracts that are mechanically verifiable in the delivered codebase ARE allowed as scenarios — see Step 8 exception.)
- [ ] Gherkin keyword capitalization correct; two-space indent under `Scenario N:`
- [ ] Section headers used only when 2+ areas AND 8+ scenarios; numbering does not reset per section
- [ ] Raw `Pitch.txt` untouched on disk
- [ ] Pitch feedback written to `docs/features/<FeatureKey_Name>/PitchFeedback.md` with a letter grade and categorized issues
- [ ] All auth `Given` steps use exact role from the closed enum (default: Admin), phrased third person (`Given the user is authenticated as an Admin user`) — never `Given I am...` and no vague role terms
- [ ] Pitch feedback includes original scenario text quoted verbatim for every issue raised
- [ ] Role & Gating Audit section in `PitchFeedback.md` completed (user group, feature flags, permissions, system switches, enhancement codes) — every gating identifier here should also appear in the corresponding block of the `GherkinBDD.txt` header

---

## References

| When you need | Read |
|---|---|
| Anti-patterns to flag in pitch feedback, output format template, grading rubric | `references/pitch-feedback-guide.md` |
| Core Gherkin methodology, before/after NFR examples, functional vs NFR decision tree | `references/gherkin-methodology.md` |
| Scenario craft: splitting multi-behavior ACs, declarative phrasing, third person/present tense, titles, outline sizing, independence | `references/scenario-craft-and-style.md` |
| Generic Gherkin syntax examples (Shopping Cart, Password Reset, Role-Based Access) — teach-Gherkin-basics only | `references/GherkinFormatTemplate-FunctionalRequirements.md` |

---

## Working Examples

Before writing a new `GherkinBDD.txt`, read the canonical EAS example to calibrate the required structure — header block, `Feature` / `Background`, section dividers, sequential numbering, `Scenario Outline` + `Examples` table, and the trailing `## Non-Functional Notes` audit trail:

```
Read .claude/skills/create-gherkin-requirements/examples/EAS-3288_Reporting_Agent.GherkinBDD.txt
```

**What this example demonstrates:**

- `Source URL`, `Title`, `Page ID` header lines copied verbatim from the source document
- **Gating metadata block** — `Feature Flags:` (one entry: `useAiReports`), `Permissions:` (four entries: `aiReports:view` and `aiReports:add` are gated by an explicit `Given` in a scenario; `aiReports:edit` and `aiReports:delete` are documented as historical/context-only since the pitch grants them but no scenario gates on them directly — ownership checks are used instead), and `System Switches:` (`- None`, since this is a modern feature with no Classic SSM history). Each entry pairs the internal identifier with the softened scenario wording used inside `Given` clauses.
- `Feature:` block with `As a` / `I want` / `So that`, followed by a minimal `Background:` (two `Given`s — authentication with the closed User Group enum + the softened flag-enabled precondition)
- 12 sub-module sections using the `# ─── Section N: <Name> ───` divider pattern
- 69 sequentially numbered scenarios, one behavior per scenario, every one third person / present tense (including the `Background` auth `Given` — no first-person `I` anywhere in the file) with exactly one `When` per scenario. A few scenarios needed a `When` promoted from an implicit, already-established trigger rather than left as an untriggered `Given`→`Then` (e.g. Scenario 6's "opens the AI Reports screen" becomes the `When` that Scenarios 7 and 9 then reuse) — see `references/scenario-craft-and-style.md` for the general pattern, and Scenario 48 for the one deliberate standing-invariant exception that keeps no `When` at all.
- `Scenario Outline:` + `Examples:` table (Scenario 34 — filter operators per data type)
- `## Non-Functional Notes` block with explicit NFR-strip and style-fix audit entries (permission enum codes, WebSocket transport, route guard, "aborted" → "cancelled", a corrupted Scenario Outline placeholder restored, Background tenant/facility scope, feature-flag idiom, plus the person/trigger cleanups above). This source document was already fairly clean going in, so most fixes are light-touch normalization rather than heavy rewrites — a useful contrast to a messier raw source.

The paired artifacts for the same feature live in each stage's own `examples/` folder so you can trace a scenario end-to-end through the pipeline:

- **Stage 1 Pitch** — `.claude/skills/export-confluence-pitch/examples/EAS-3288_Reporting_Agent.Pitch.txt`
- **Stage 3 RA** — `.claude/skills/create-requirement-analysis/examples/EAS-3282_Service_Pool_Reservation_Rates.RequirementAnalysis.{json,txt}` *(paired JSON-first example; different feature — the EAS-3288 RA example was retired when the JSON-first pipeline landed and has not yet been regenerated as a paired artifact)*
- **Stage 4 CSV** — `.claude/skills/create-test-cases/examples/EAS-3288_Reporting_Agent.TestCases.csv`

Each `examples/` folder holds artifacts for only its own pipeline stage (Pitch → Gherkin → RA → CSV). Examples are **supplementary calibration** — the schemas in `.claude/lib/rbst/schemas/` and each stage's SKILL.md are the source of truth for the shape of an artifact.
