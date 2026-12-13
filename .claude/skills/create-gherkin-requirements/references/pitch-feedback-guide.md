# Pitch Feedback Guide

## Contents

1. [Overview](#overview)
2. [Common Anti-Patterns to Flag](#common-anti-patterns-to-flag)
3. [Output Format Template](#output-format-template)
4. [Grading Scale](#grading-scale)
5. [Category Definitions](#category-definitions)

---

## Overview

After generating the GherkinBDD file, write a `*.PitchFeedback.md` to `docs/pitch-feedback/`. This file gives the author and QA team immediate, specific, actionable feedback on where the pitch needs clarification before testing begins.

**Critical: always generate pitch feedback from the raw `*.Pitch.txt`, not from the GherkinBDD.** The GherkinBDD is a lossy transformation — specific strings (exact error messages, status message copy, UI label wording) present in the raw pitch may have been paraphrased or omitted. The raw pitch is the ground truth.

---

## Common Anti-Patterns to Flag

Scan every AC for these patterns during the feedback pass.

**1. Rejection scenario with no observable signal**
An AC describes what the system *blocks* or *prevents* but never says what the user *sees*.
```
❌ Then the form does not allow the transaction to post
❌ Then the existing positive-only behavior remains in place
✅ Then an inline validation message "Quantity must be greater than zero" is displayed below the field
```
Flag as 🔴 Must Fix. Ask product: what UI element appears, and what does it say?

**2. "Behavior unchanged" non-assertion**
An AC asserts that something is "unchanged" or "continues as before" without specifying what behavior to verify.
```
❌ And existing standard air conditioning entry behavior continues unchanged
✅ And a positive-quantity entry posts successfully and the form resets for a new entry
```
Flag as 🟡 Clarify. Ask product: what is the minimum set of behaviors to confirm are still intact?

**3. Weak or non-user `Given` clause**
A `Given` describes a system or release state rather than a user precondition.
```
❌ Given the enhancement is implemented
❌ Given the feature flag is enabled
✅ Given the user is on the Quick Air Conditioning air conditioning-entry screen
```
Flag as 🟢 Minor. Rewrite the `Given` to a user precondition in the GherkinBDD; note the issue in feedback.

**4. Trigger-ambiguous action**
A `When` clause describes a computation or auto-fill without specifying what user action triggers it.
```
❌ When the form resolves the unit price from those values
✅ When the user tabs out of the Total Cost field
```
Flag as 🟡 Clarify. Ask product: what user action or event triggers the computation?

**5. Success state gap**
An AC covers the happy-path action but omits what the user observes after success — form reset, confirmation message, navigation away.
```
❌ Then the system allows the transaction to submit
✅ Then a success message is displayed and the form clears for a new entry
```
Flag as 🟡 Clarify. Ask product: what does the user see immediately after the action succeeds?

**6. Redundant AC overlap**
Two ACs verify the same user-observable behavior — often one is the primary AC and a later one adds a scope-guard using the same precondition and action.
Flag as 🟢 Minor. Note the overlap and suggest consolidating into a single AC with an additional `And` clause.

**7. Detail present in raw pitch but absent from all ACs**
Narrative pitches often contain specific, testable strings — exact message copy, UI label names, numeric thresholds — embedded in prose that never made it into any AC.
During the feedback pass, scan the raw pitch's narrative sections for any concrete UI details not captured in any scenario's `Then` clause. Flag each one — these are the details most likely to produce vague `Step Expected` values in the final test cases.

**8. Ambiguous or missing user group / role definition**
```
❌ Given an authorized person opens the drawer
❌ Given I am logged in as a standard user
✅ Given the user is authenticated as an Admin user
✅ Given the user is authenticated as a Data Coordinator user
```
Flag as 🟡 Clarify when role language is vague, mixed, or missing. Resolve to the closest match from the closed user-group enum (defaulting to `Admin`), phrased third person — never `Given I am...`. Note the substitution in PitchFeedback.

**9. Internal data store or service name in a `Given` precondition**
```
❌ Given a pre-computed score exists in ElasticSearch for that metric
❌ Given the event was published to Kafka
✅ Given a score exists for that metric
✅ Given the event has been processed
```
Flag as 🟢 Minor. Rewrite to describe the business-level state. Note the substitution in PitchFeedback.

**10. Missing exact gating identifier (feature flag / enhancement code)**
```
❌ Then behavior is controlled by feature flag
✅ Then behavior is controlled by feature flag "useDvirFacilitySelection"
```
Flag as 🔴 Must Fix when gated behavior is required but the exact identifier is absent. Capture it verbatim in feedback if it exists.

**11. Async or pipeline-dependent test data in a `Given` precondition**
A `Given` requires data that can only exist after a background job, cron, or async pipeline has run.
```
❌ Given a pre-computed score exists for that metric (score produced by nightly cron)
✅ Given a score has been seeded for that metric in the test environment
```
Flag as 🟡 Clarify. The GherkinBDD precondition is acceptable as written, but note the dependency in PitchFeedback so QA knows setup requires a cron run or fixture.

**12. Multi-behavior AC narrated as one journey**
An AC walks a mini-journey with 2+ distinct trigger/outcome pairs instead of describing one behavior.
```
❌ AC-12: The user searches the materials catalog by SKU, then opens the first matching result to view its specification sheet
✅ Split into two scenarios: "Materials catalog search by SKU" and "Opening a material from search results" — see `references/scenario-craft-and-style.md` § One Scenario, One Behavior
```
Flag as 🟢 Minor — informational, since the GherkinBDD output should already reflect the split. Note it in PitchFeedback so product/reviewers understand why one AC produced two scenario numbers.

**13. Click-by-click mechanics narrated in prose**
An AC or its supporting narrative spells out individual UI mechanics (scroll, click, keystroke-by-keystroke) instead of the outcome-level action.
```
❌ The user clicks the search icon, types "billing" one letter at a time, and presses Enter to see results
✅ Given/When/Then written declaratively: "the agent searches the queue for 'billing'"
```
Flag as 🟢 Minor. Rewrite the corresponding `When` declaratively in the GherkinBDD; note in PitchFeedback that the literal click sequence was intentionally not preserved (it belongs at the `@create-test-cases` step level, not in Gherkin).

**14. Assertion language or merged behaviors in an AC title**
An AC title starts with `Verify`/`Assert`/`Should`, or joins two different behaviors with "and"/"or"/"because".
```
❌ AC-9: Verify that the user can rename or delete a saved report
✅ Scenario title becomes "Renaming a saved report" (split into a second scenario for deletion only if the two paths need materially different assertions)
```
Flag as 🟢 Minor. Strip the assertion-verb prefix and split the title only if the conjunction is genuinely hiding two behaviors — a list or a single toggle action ("Expand and collapse folders") is not a violation. See `references/scenario-craft-and-style.md` § Scenario Titles.

---

## Output Format Template

```markdown
# Pitch Feedback: <Feature Name>

**Source:** <Confluence URL>
**Reviewed:** <YYYY-MM-DD>
**Overall Grade:** <letter grade>

## Summary
<2–3 sentence summary: total ACs, how many converted to functional scenarios, how many deferred to NFR/Meta, biggest risk. Note whether the user group/role is explicit, required gating identifiers are named, and any specific UI detail strings in pitch prose not captured in any AC.>

---

## Issues

### 🔴 Must Fix — Blocks Testing

**[AC-N: Title]**
> **Original scenario:**
> Given ...
> When ...
> Then ...

  - **Gap:** <What is ambiguous or missing and why it blocks a tester>
  - **Ask Product:** <"...">

### 🟡 Clarify with Product

**[AC-N: Title]**
> **Original scenario:**
> Given ...
> When ...
> Then ...

  - **Gap:** <What is unclear>
  - **Ask Product:** <"...">

### 🟢 Minor / Low Priority

**[AC-N: Title]**
> **Original scenario:**
> ...

  - <What could be tightened>

---

## NFRs Stripped
- **[AC-N]** Stripped "<exact phrase>" — moved to `## Non-Functional Notes` in the GherkinBDD file.

## Out of Scope / Meta
- **[AC-N]** <Why it was excluded — reviewer-only, preview-env reference, etc.>

## Role & Gating Audit
- **User Group / Role:** <Explicit|Ambiguous|Missing> — <exact role/group wording from pitch or clarification needed>
- **Required Feature Flag(s):** <exact identifier list, e.g., `useDvirFacilitySelection`; or `None specified`>
- **Required Enhancement Code(s):** <exact identifier list, e.g., `EAS-3223`; or `None specified`>
- **Gating Risk:** <No risk|Clarify|Must Fix> — <what is missing or ambiguous and why it impacts testability>

---

## Grading Rubric

| Category | Grade | Notes |
|----------|-------|-------|
| Requirement Clarity | | Are ACs specific and unambiguous? |
| Testability | | Can QA write steps without guessing? |
| NFR Separation | | How much non-functional content leaked into functional ACs? |
| Completeness | | Are obvious paths (errors, edge cases, negative paths) covered? |
| **Overall** | **<letter>** | |
```

---

## Grading Scale

| Grade | Description |
|-------|-------------|
| **A** | Clean, specific, fully testable. No ambiguity. QA can start immediately. |
| **B** | Minor gaps or vague wording. A few questions for product, but test cases can proceed. |
| **C** | Notable ambiguity or missing rejection signals. Several items need product clarification before testing. |
| **D** | Major gaps, mostly unclear or untestable ACs. Requires a significant pitch revision. |
| **F** | Not actionable — almost all content is meta, NFR-only, or too vague to test. |

Use `+` / `-` to fine-tune within a grade (e.g., `B+`, `C-`). An overall grade of **C or below should be raised with the product team** before proceeding to test-case generation.

---

## Category Definitions

**Requirement Clarity** — Can every `Given / When / Then` clause be read without domain guesswork?
- A: Every clause is concrete (specific field names, button labels, exact messages)
- B: Minor vagueness in phrasing but intent is clear
- C: Multiple clauses use placeholder language ("the system responds", "appropriate error appears")
- D: ACs describe outcomes in abstract terms that require significant interpretation

**Testability** — Can a QA engineer write steps and expected results without talking to product first?
- A: 100% of scenarios translate directly to executable steps
- B: 1–2 scenarios have a minor open question
- C: Several scenarios lack rejection signals, edge-case bounds, or concrete expected values
- D: Most scenarios cannot be executed without substantial product input

**NFR Separation** — How clean is the pitch from internal implementation concerns?
- A: All ACs are user-observable; no NFRs in functional scenarios
- B: 1–2 NFR phrases appeared but were easily stripped
- C: Several ACs required significant surgery to extract the functional core
- D: Majority of ACs describe internal architecture rather than user behavior

**Completeness** — Does the pitch cover the expected behavior surface?
- A: Happy path, negative path, edge cases, and error states all present
- B: Happy path complete; minor edge cases implied but not explicit
- C: Some important paths missing (e.g., no error states, no boundary conditions)
- D: Only the happy path is described; negative and edge cases absent entirely
