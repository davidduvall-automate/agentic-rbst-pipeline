---
name: create-dev-questions
description: Generate a structured Open-Questions-for-Dev-<TicketKey>.md from GherkinBDD files (and optionally Pitch.txt + RequirementAnalysis.json). Use this skill as Stage 2c in the RBST pipeline, after @create-user-stories and before @create-requirement-analysis, to identify everything a tester needs that the Gherkin doesn't tell them — UI selectors, test data fixtures, permission/tenant setup, API endpoints, exact error wording, loading states, and UI behavior details. Produces a single consolidated document the developer can answer in one pass, so test cases can be written with concrete, actionable steps instead of vague placeholders.
---

# Create Dev Questions

**Pipeline Stage 2c.** Bridge the gap between "what the Gherkin says the system should do" and "what a tester needs to actually test it." The Gherkin defines scenarios; this skill identifies the missing details — UI selectors, test data, permissions setup, API endpoints, error wording, loading states — and compiles them into a single document the developer can answer in one pass.

```
Stage 1:  @export-confluence-pitch       →  docs/features/<FeatureKey_Name>/Pitch.txt
Stage 2:  @create-gherkin-requirements  →  docs/features/<FeatureKey_Name>/GherkinBDD.txt
Stage 2b: @create-user-stories          →  docs/features/<FeatureKey_Name>/user-stories/<NN>_<Section>/GherkinBDD.txt
Stage 2c: @create-dev-questions         →  docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>.md   ← YOU ARE HERE
Gate:      HUMAN APPROVAL — take the questions to Claude Code / Engineering, save Open-Questions-for-Dev-<TicketKey>-ANSWERED.md, then continue
Stage 2d: @create-gherkin-requirements revise  →  docs/features/<FeatureKey_Name>/functionalGherkinBDD.txt   (Phase 2 starts here; Revision 2 = Gherkin + dev answers)
Stage 3:  @create-requirement-analysis  →  …/user-stories/<NN>_<Section>/RequirementAnalysis.json/.txt  (informed by answers)
Stage 4:  @create-test-cases            →  …/user-stories/<NN>_<Section>/TestCases.csv                  (informed by answers)
Stage 5:  @validate-rbst-artifacts      →  exit gate
```

**Why this stage exists:** Without it, test cases end up with vague placeholder steps like "Navigate to the relevant step" and "Perform the action" because the test author doesn't know the specific navigation path, UI selectors, or test data. Getting answers from the dev *before* writing test cases eliminates this rework entirely.

---

## Quick Start

```
@create-dev-questions EAS-4121
```

Or with a specific section:

```
@create-dev-questions docs/features/EAS-4121_PO_Receipt_Capture/user-stories/07_Purchase_Order_Confirmation_Step/GherkinBDD.txt
```

---

## Inputs & Outputs

| | Path | Content |
|---|---|---|
| **Input (required)** | `docs/features/<FeatureKey_Name>/GherkinBDD.txt` **or** `docs/features/<FeatureKey_Name>/user-stories/<NN>_<Section>/GherkinBDD.txt` | Gherkin scenarios from Stage 2/2b |
| **Input (optional, enriches questions)** | `docs/features/<FeatureKey_Name>/Pitch.txt` | Feature pitch from Stage 1 — provides user groups, feature flags, permissions context |
| **Input (optional, enriches questions)** | `docs/features/<FeatureKey_Name>/RequirementAnalysis.json` **or** `…/user-stories/<NN>_<Section>/RequirementAnalysis.json` | Component breakdown from Stage 3 — if it exists, use component names and edge cases to generate more targeted questions |
| **Output** | `docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>.md` | Single consolidated questions document, named with the ticket key for self-identification outside the folder |

**File naming convention:**
- Questions file: `Open-Questions-for-Dev-<TicketKey>.md` (e.g., `Open-Questions-for-Dev-EAS-4121.md`)
- Answered file: `Open-Questions-for-Dev-<TicketKey>-ANSWERED.md` (e.g., `Open-Questions-for-Dev-EAS-4121-ANSWERED.md`)
- The ticket key in the filename makes the file self-identifying when referenced in Slack, Jira, or copied outside the feature folder.

**Hard rules:**
- The output file is always `Open-Questions-for-Dev-<TicketKey>.md` at the feature folder root, regardless of whether input was all-sections or a single section. This gives the developer one file to answer.
- If the file already exists, **append new sections** rather than overwriting — the dev may have already answered some questions. Use a timestamp header for the new section.
- When the dev returns answers, save them as `Open-Questions-for-Dev-<TicketKey>-ANSWERED.md` in the same folder — keep the original questions file intact for reference.
- Never modify any GherkinBDD, Pitch, or RequirementAnalysis files.

---

## Execution Modes

### Mode 1: All-sections (default)

When invoked with a feature key or feature folder path, scan ALL `user-stories/*/GherkinBDD.txt` files and produce one consolidated document.

```
@create-dev-questions EAS-4121
```

1. Resolve the feature folder from the ticket key (prefix match against `docs/features/`).
2. Read `Pitch.txt` if it exists.
3. Read `RequirementAnalysis.json` at the feature root if it exists.
4. Discover all `user-stories/*/GherkinBDD.txt` files (sorted by ordinal).
5. If no `user-stories/` folder exists, read the root `GherkinBDD.txt` directly.
6. For each section, generate questions following the taxonomy in `references/question-taxonomy.md`.
7. Compile into a single `Open-Questions-for-Dev-<TicketKey>.md` with sections A (general), B (per-section), C (summary).

### Mode 2: Single section

When invoked with a specific GherkinBDD.txt path, generate questions for just that section.

```
@create-dev-questions docs/features/EAS-4121_PO_Receipt_Capture/user-stories/07_Purchase_Order_Confirmation_Step/GherkinBDD.txt
```

1. Read the specified GherkinBDD.txt.
2. Read the feature root `Pitch.txt` if it exists.
3. Read the section's `RequirementAnalysis.json` if it exists.
4. Generate questions for that section only.
5. Write/append to `Open-Questions-for-Dev-<TicketKey>.md` at the feature folder root.

---

## Execution Workflow

### Step 1: Read References (MANDATORY)

```
Read .claude/skills/create-dev-questions/references/question-taxonomy.md
Read .claude/skills/create-dev-questions/examples/Open-Questions-for-Dev-EAS-4121.md
```

The taxonomy defines the 7 question categories and how to generate them. The example shows the target output format.

### Step 2: Read Inputs

Read in this order (skip any that don't exist):
1. `Pitch.txt` — for user groups, permissions, feature flags, system switches
2. All `GherkinBDD.txt` files (or the single specified one)
3. `RequirementAnalysis.json` files — for component breakdowns and edge cases

### Step 3: Generate Questions

For each Gherkin scenario, identify gaps using the 7-category taxonomy:

| Category | What to ask about | When to ask |
|---|---|---|
| **A. Test data fixtures** | Receipt files, PO numbers, vendors, materials, quantities, prices | Always — every test needs concrete data |
| **B. UI selectors / test IDs** | `data-testid` attributes for every interactive element | Always — needed for Playwright assertions |
| **C. Navigation** | How to reach each step, whether dev tools exist to jump to steps | Always — tests need specific setup paths |
| **D. Permissions & tenant config** | How to set up users with specific permissions, how to toggle tenant settings | When the Gherkin mentions permissions, approval, auto-close, tenant rules |
| **E. Server-side verification** | API endpoints, admin screens for verifying post-action state | When the Gherkin has outcomes not visible in the UI (e.g., "recorded against facility B") |
| **F. UI behavior & message wording** | Is it a modal, toast, banner, inline alert? Exact button labels? Loading states? | When the Gherkin says "a message displays" or "a warning is shown" without specifying how |
| **G. Processing & async behavior** | How long things take, polling vs webhooks, loading indicators | When the Gherkin involves processing, matching, or any async operation |

See `references/question-taxonomy.md` for the full checklist of sub-questions per category.

### Step 4: Compile the Document

Structure the output as:

```markdown
# Open Questions for the Developer — <Feature Name> (<Ticket Key>) Test Case Rewriting

**Purpose:** ...
**Test plan:** <key> | **Test set:** <key> | **Total tests:** <count>

---

## A. General / Cross-Cutting Questions
### A1. Test data fixtures
### A2. UI selectors / test IDs
### A3. Navigation
### A4. Permissions setup
### A5. Tenant configuration
### A6. Server-side verification / API
### A7. Processing / async behavior

---

## B. Section-Specific Questions
### Section NN — <Section Name> (<test case range>)
<numbered questions, each tagged with test case keys>

---

## C. Summary of What We Need
<concise checklist of deliverables needed from the dev>
```

### Step 5: Write Output

Write to `docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>.md`.

If the file already exists:
- Read the existing content
- Find the last question number
- Append new sections starting from the next number
- Add a timestamped header: `## Appended <YYYY-MM-DD> — <source>`

If the file doesn't exist, create it with the full structure above.

---

## Question Quality Rules

1. **Be specific.** Don't ask "What are the UI elements?" — ask "Is the 'Use This Purchase Order' button a `<button>` or `<a>` tag? What is its `data-testid`?"

2. **Tag with test case keys.** When the RequirementAnalysis or existing test cases exist, reference the specific test case keys each question affects (e.g., "QA-9555 / QA-9556: When a receipt is matched...").

3. **Ask about what's NOT in the Gherkin.** The Gherkin says "a message displays" — ask what kind of message, where it appears, and what the exact text is. The Gherkin says "the user selects" — ask what the UI element looks like and what its selector is.

4. **Group related questions.** If 5 scenarios all involve the approval dialog, ask one set of questions about the approval dialog and tag all 5 test case keys.

5. **Include a UI selector table.** Always include a table of UI elements that need `data-testid` attributes — this is the single most impactful deliverable for Playwright automation.

6. **Include a summary checklist.** End with a concise "what we need" section so the dev knows exactly what deliverables to provide.

---

## Human Approval Gate — get the questions answered (STOP here)

This skill ends the first half of the pipeline. After writing `Open-Questions-for-Dev-<TicketKey>.md` the agent **must stop**. It must not run `@create-requirement-analysis` or `@create-test-cases` in the same turn, and a chained or `--full` prompt does not change that. The questions need a person to get them answered first, so the pipeline is two phases with a gate between them.

**What the agent says when it stops:** the path of the questions file, that the pipeline is paused at the human approval gate, and the steps below.

**What the user does:**

1. Open `docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>.md`.
2. Give it to Claude Code / Engineering with this prompt, replacing `<TicketKey>` and pasting the file contents at the end:

```
Please answer these open questions regarding <TicketKey>, and consider the branch that it is built on. Please answer these open questions I have so I can test it, and return the document as "Open-Questions-for-Dev-<TicketKey>-ANSWERED.md".

Here are the questions:

<paste the full contents of Open-Questions-for-Dev-<TicketKey>.md here>
```

   Worked example for EAS-4086:

   ```
   Please answer these open questions regarding EAS-4086, and consider the branch that it is built on. Please answer these open questions I have so I can test it, and return the document as "Open-Questions-for-Dev-EAS-4086-ANSWERED.md".

   Here are the questions:

   <contents of Open-Questions-for-Dev-EAS-4086.md>
   ```

3. Read the answers. Correct or reject anything that contradicts the Gherkin or the pitch, and chase any answer that says "unknown" with the developer.
4. Save the returned document as `docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>-ANSWERED.md`, next to the original (keep the original untouched).
5. Tell the agent to continue. Phase 2 starts with Stage 2d (`@create-gherkin-requirements revise`), which rewrites the Gherkin as `functionalGherkinBDD.txt` using your answers, then Stage 3 (`@create-requirement-analysis`).

**Resume rule:** before Stage 2d starts, the agent checks for `Open-Questions-for-Dev-<TicketKey>-ANSWERED.md`. If it is missing, the agent stops and asks. It continues without it only if the user explicitly says to skip the gate for this feature (for example, there are no UI questions to answer).

---

## Relationship to Other Skills

| Skill | Relationship |
|---|---|
| `@create-gherkin-requirements` | **Predecessor.** Produces the GherkinBDD.txt that this skill reads. |
| `@create-user-stories` | **Predecessor.** Splits the GherkinBDD into sections; this skill reads those sections. |
| `@create-requirement-analysis` | **Successor, after the human approval gate.** Starts only once `-ANSWERED.md` exists (or the gate is explicitly skipped). The answers from the dev inform the requirement analysis — component breakdowns can reference specific UI elements, test data, and API endpoints. |
| `@create-test-cases` | **Successor.** The answers directly enable writing concrete test steps with specific data, selectors, and assertions instead of vague placeholders. |
| `@validate-rbst-artifacts` | **Unaffected.** Validation rules don't change, but the test cases that pass validation will be higher quality. |

---

## Common Errors

| Error | Cause | Fix |
|---|---|---|
| `Feature folder not found` | Wrong ticket key or folder doesn't exist | Verify the key in `docs/features/` |
| `No GherkinBDD.txt found` | Stage 2 hasn't been run yet | Run `@create-gherkin-requirements` first |
| `No user-stories/ folder` | Stage 2b didn't run (single-section Gherkin) | The skill falls back to the root `GherkinBDD.txt` automatically |
| `Output file already exists` | Skill was re-run | Append new questions instead of overwriting — check for existing question numbers |
