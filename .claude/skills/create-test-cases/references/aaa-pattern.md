# The Arrange-Act-Assert (AAA) Pattern (MANDATORY)

Every RBST test case is structured as **Arrange → Act → Assert** — the standard test design pattern that makes tests readable, maintainable, and automation-ready. This document is the single canonical spec for AAA in RBST. Every skill and doc that mentions the pattern links here instead of restating.

---

## Why AAA matters

- **Clarity** — each phase has one purpose (setup vs. execution vs. verification), so a reader can find the "what am I testing?" question answered in seconds.
- **Independence** — each test focuses on one observable behavior; no shared state leaks between tests.
- **Automation-ready** — AAA maps 1:1 to code in Pytest, Playwright, Cypress, and any other test runner. Manual test cases written in AAA convert cleanly to automated scripts.
- **BDD alignment** — the Gherkin `Given` / `When` / `Then` scenarios our RA pipeline produces map directly onto AAA:

    | Gherkin clause          | AAA phase   |
    |-------------------------|-------------|
    | `Given` / `And` / `But` | **Arrange** |
    | `When`                  | **Act**     |
    | `Then` / `And`          | **Assert**  |

---

## The three phases

### 1. Arrange — Setup

- **Step 1 is always a navigation step.** Action: `Navigate to <Module> > <Page>`; Expected: `<Screen> is displayed`. No login step is included — role context lives in `User Group`, not in steps.
- Additional arrange steps configure preconditions the test needs — enabling feature flags, opening records, configuring switches, seeding UI state, etc.
- Corresponds to Gherkin `Given` / `And` / `But` clauses.
- See [`preconditions.md`](./preconditions.md) for the decision rules on what belongs in the `Preconditions` field vs. an `arrange` step.

### 2. Act — Execution

- Trigger the **one** behavior under test.
- **Exactly one `act` step per test case.** Not two, not three — one. If you feel the need to write more, the test is doing too much and needs to be split.
- Corresponds to the Gherkin `When` clause.
- Documented exception: the [boundary pattern](#boundary-pattern-exception) below. This is the only sanctioned deviation from "one act per test."

### 3. Assert — Verification

- Verify observable outcomes against expected behavior.
- **One or more assertion steps**, each verifying one distinct observable aspect. The multi-assert pattern is not just allowed — it's often the right choice (see below).
- Corresponds to Gherkin `Then` / `And` clauses.
- Every `assert` step's `Step Action` **must begin with `Verify`** — see the [Verify rule](#the-verify-rule-mandatory) below.

---

## Gherkin → AAA → CSV mapping

| Gherkin clause | AAA phase | Step Action pattern | Step Expected Result pattern |
|---|---|---|---|
| `Given` / `And` / `But` (precondition) | **Arrange** | `Navigate to …`, `Ensure …`, `Open …`, `Configure …` | State description — **not** starting with `Verify` |
| `When` (trigger) | **Act** | Imperative verb: `Click …`, `Send …`, `Drag …`, `Submit …`, `Mount …` | State after the action — **not** starting with `Verify` |
| `Then` / `And` (outcome) | **Assert** | **`Verify …`** — describes what is being checked | Observable expected state (e.g., `"Chart is visible"`, `"Status is 200"`), optionally with `; await expect(…)` — **not** starting with `Verify` |

---

## The "Verify" rule (MANDATORY)

Every `assert` step's `Step Action` must begin with `Verify`. `Step Expected Result` must be **non-empty** and states the observable expected outcome — a concrete, testable fact.

The literal `"Verify"` is exported as [`ASSERT_ACTION_PREFIX`](../../../lib/rbst/scripts/rbst/enums.py) and imported by the validator. It's the same token as the one that appears in the [title convention](./title-convention.md) — titles and assert-step actions share the single canonical prefix.

**Correct — Verify in Step Action, observable state in Step Expected Result:**

```
Step Action:  Verify the AI Chat window opens as a right-side navigation drawer
Step Expected: AI Chat window is open as a right-side navigation drawer ; await expect(chatDrawer).toBeVisible()
```

**Wrong — Verify in Step Expected Result, generic "Observe" in Step Action:**

```
❌ Step Action:  Observe the AI Chat window
   Step Expected: Verify AI Chat window is open
```

**Wrong — Verify in Step Action but Step Expected Result is empty:**

```
❌ Step Action:  Verify AI Chat window opens
   Step Expected: (empty)
```

The Action names *what is being checked*; the Expected names *what value is expected*. Together they form one complete assertion; neither is optional.

### Playwright assertions on `assert` steps

Every `assert` step's `Step Expected Result` should end with a Playwright assertion — `; await expect(locator).<matcher>()` — appended after the observable-outcome text. This primes every RBST test for automation without waiting for a separate automation pass. Playwright assertions go **only** on `assert` rows — never on `arrange` or `act` rows.

Common matchers:

| What you're checking | Matcher |
|---|---|
| Element visible | `await expect(el).toBeVisible()` |
| Element absent | `await expect(el).not.toBeVisible()` |
| Text equals a value | `await expect(el).toHaveText('[VALUE]')` |
| Text contains a substring | `await expect(el).toContainText('substring')` |
| Field value equals | `await expect(field).toHaveValue('[VALUE]')` |
| Element disabled / enabled | `await expect(btn).toBeDisabled()` / `.toBeEnabled()` |
| Checkbox / radio checked | `await expect(box).toBeChecked()` |
| Collection size | `await expect(rows).toHaveCount(N)` |
| URL matches pattern | `await expect(page).toHaveURL(/pattern/)` |
| Element has attribute | `await expect(el).toHaveAttribute('title', '…')` |

For `@api` tests, Playwright assertions are **not** appended — those tests assert through a raw API/network response rather than the DOM. Playwright assertions are appended for `@functional`, `@ui`, and `@e2e` tests — all three drive a real browser, even though `@functional` describes the test's business-rule *intent* rather than its mechanism.

---

## Multi-assert pattern: one Act, multiple Verifies

When a single trigger produces **multiple distinct observable outcomes** that all need to be verified, the correct pattern is one `act` step followed by **multiple `assert` steps**, each verifying one aspect.

This is not a compromise or an exception — it's the natural shape of any test where "the action succeeds" is a composite claim about multiple observable facts.

### When to use multi-assert

Use multi-assert when the answer to "did the action work?" requires checking more than one thing, and those things are all observable outcomes of the *same* trigger. Common cases:

- **Navigation opens a page AND the page renders with specific tabs / sections / data.**
- **A permission-denied outcome hides an element AND suppresses its associated data / counts.**
- **A form submits AND the record is created AND the user is redirected AND a confirmation is shown.**
- **A feature flag disables a screen AND blocks its underlying data fetch.**

Each of these has one act (navigate, submit, toggle) and multiple observable outcomes.

### Real examples (multi-assert, from `testcase-example.csv`)

**Example 1 — Page opens AND tabs are shown**

Title: `Agent Operations - Access, Navigation & Scope - Verify Agent Operations Page Opens with Primary Tabs from Admin Navigation`

```
1 [arrange] Navigate to EAS > Admin
              → Admin navigation is displayed

2 [act]     Select Agent Operations under Admin
              → Agent Operations is selected

3 [assert]  Verify the Agent Operations page opens
              → Agent Operations page opens ; await expect(page).toHaveURL(/agent-operations/)

4 [assert]  Verify Exception Queue, Past Work, and Workflows are shown as the primary destinations
              → Exception Queue, Past Work, and Workflows tabs are visible
                ; await expect(page.getByRole('tab')).toHaveCount(3)
```

Two distinct facts about the same trigger (`Select Agent Operations`): the page opens (URL check) AND the correct tabs render (element count check). Neither alone is a complete verification — the URL could match a broken page, or the tabs could render on the wrong route.

**Example 2 — Element is hidden AND its data is not leaked**

Title: `Agent Operations - User Permissions - Verify Navigation Entry and Data Are Hidden Without View Permission`

```
1 [arrange] Navigate to EAS > Admin
              → Admin navigation is displayed

2 [act]     Open the Admin navigation menu
              → Admin navigation menu options are displayed

3 [assert]  Verify Agent Operations is not listed in the Admin navigation
              → Agent Operations is absent from the navigation
                ; await expect(page.getByRole('link', { name: 'Agent Operations' })).not.toBeVisible()

4 [assert]  Verify no Agent Operations counts or operation data appear anywhere in the navigation
              → No Agent Operations counts or operation data are visible
                ; await expect(page.getByTestId('agent-operations-badge')).not.toBeVisible()
```

Access-control tests almost always need multi-assert: hiding the entry point isn't enough; you must also verify no metadata / counts / badges leak through. This structure prevents the classic "we hid the link but the badge with the count still renders" security regression.

**Example 3 — Screen is unreachable AND its data isn't fetched**

Title: `Agent Operations - Feature Flags - Verify Agent Operations Is Unavailable when the Tenant Gate Is Disabled`

```
1 [arrange] Navigate to EAS > Home
              → EAS home page is displayed

2 [act]     Attempt to open Agent Operations under Admin navigation or its direct URL
              → Open attempt is registered

3 [assert]  Verify the user cannot enter the Agent Operations experience
              → Agent Operations experience does not open
                ; await expect(page.getByTestId('agent-operations-shell')).not.toBeVisible()

4 [assert]  Verify workflow data cannot be retrieved through the disabled experience
              → No workflow data loads or is displayed
                ; await expect(page.getByTestId('workflows-grid')).not.toBeVisible()
```

Feature-flag tests need the same discipline: verifying the screen doesn't render is different from verifying its data-fetching layer stays inactive. A screen that shows a "Not available" placeholder while still hitting the backend is a real regression class this pattern catches.

### Anti-patterns to avoid

### AP-1 — Multi-check-per-step (cramming multiple assertions into one row)

```
❌ 3 [assert] Verify the page opens and tabs are shown and no data leaks
              → Page opens, tabs are visible, no data leaks
```

**Why wrong:** The Step Action mixes three verifications; the Step Expected Result is a comma-list. This fails Trait 4 (Self-validating — no clear expected result per check) and violates the "one thing per step" principle. When it fails in automation, you can't tell *which* of the three assertions failed.

**Fix:** Split into three assert rows.

### AP-2 — Multi-act (splitting one trigger across multiple act rows)

```
❌ 2 [act]    Click the Admin menu
              → Admin menu is open
❌ 3 [act]    Click Agent Operations
              → Agent Operations is selected
```

**Why wrong:** Two `act` rows for what's conceptually one user action. Fails Trait 5 (Focused — one act per test) and makes the test look like it's testing multiple behaviors.

**Fix:** Collapse into one act step: `Select Agent Operations under Admin` with the interim `Admin menu is open` state either dropped or moved to Step Expected of Step 1 (arrange) if genuinely load-bearing.

The **exception** — where multi-act *is* correct — is the [boundary pattern](#boundary-pattern-exception) below.

### AP-3 — Padding with unnecessary asserts

```
2 [act]    Click Save
              → Save is clicked
3 [assert] Verify the Save button was clicked                      ← redundant
4 [assert] Verify the record is saved                              ← the real assert
```

**Why wrong:** Assert 3 verifies the act step's mechanics, not an observable outcome. Every `assert` step should verify something the *system* did in response to the act, not the act itself.

**Fix:** Drop the redundant row.

### AP-4 — Assertion without observable signal

```
3 [assert] Verify the record is saved
              → Record is saved                                    ← what does the tester see?
```

**Why wrong:** "Record is saved" is a claim, not an observable signal. The tester needs a UI cue (success toast, list refresh, URL change, list-item badge, etc.).

**Fix:** If the pitch doesn't specify the signal, note the assumption in the RA Notes and assert at the observable-level you can confirm — see [The missing-signal problem](#the-missing-signal-problem-in-negative-scenarios) below for the pattern.

### How many asserts is "too many"?

There's no hard cap — the guiding rule is **Trait 1 (Atomic)**. Each assert step must verify an observable outcome of the *same* trigger. If you find yourself writing an assert step for something the *act* didn't directly cause, that's a signal the test is straying from atomic. Split into two tests.

In practice, real EAS tests average 1-3 asserts per test. The 66-test EAS-3288 example set averages 1 assert per test (its scenarios are narrow); the EAS-3315 example set averages 1.7 (its scenarios cover access-control multi-facets, so multi-assert is the norm there). Both are correct for their subject matter.

---

## The missing-signal problem in negative scenarios

When a Gherkin `Then` describes what the system *blocks* rather than what the user *sees*, a naive translation gives you a test that can't be executed. The pitch may say "the form does not allow the transaction to post" without specifying whether the user sees a validation message, a disabled button, or a field highlight.

**When the pitch specifies the signal** — use it verbatim in the Step Action; Step Expected is a terse statement of the same:

```
3 [assert] Verify an inline validation message "Quantity must be greater than zero" appears below the Quantity field
             → Inline validation message "Quantity must be greater than zero" is visible below the Quantity field
               ; await expect(validationMessage).toBeVisible()
```

**When the pitch is silent** — do not fabricate a specific message. Assert at the observable level you *can* confirm, and document the assumption in `RequirementAnalysis.json`'s `coverage_summary_notes`:

```
3 [assert] Verify the transaction does not post and a validation error is visible on the form
             → Transaction is not posted and a validation error is visible on the form
               ; await expect(formValidationError).toBeVisible()
```

Then in `coverage_summary_notes` under the RA:

```
- Assumption: Scenario 4 (Zero Quantity) — exact validation message text not specified in source pitch.
  Asserted at "validation error visible" level. Confirm exact message copy with product before automation.
```

Never use `Step Action: "Observe…"` + `Step Expected: "Verify…"` — `Verify` belongs in Step Action, period.

---

## Why AAA maps cleanly to automation

Every AAA phase converts 1:1 to a block in an automated test script:

```python
def test_agent_operations_page_opens_with_primary_tabs(page):
    # --- ARRANGE ---
    login_as_role(page, "Materials Manager")
    ensure_feature_flag(tenant, "agent_operations", enabled=True)
    page.goto("/eas/admin")

    # --- ACT ---
    page.get_by_role("link", name="Agent Operations").click()

    # --- ASSERT (multi-assert — one per Verify step) ---
    expect(page).to_have_url(re.compile(r"/agent-operations"))
    expect(page.get_by_role("tab")).to_have_count(3)
```

Each `Verify …` Step Action + Step Expected Result pair corresponds to one `expect(...)` line. Each arrange step maps to setup helper calls. The single act step maps to the one UI interaction under test. **The multi-assert pattern is why a manual test case with 2 or 3 Verify rows becomes a small handful of `expect` lines in the automated script** — the shape carries over exactly.

---

## Boundary pattern exception

Boundary and limit-enforcement tests (see [Pattern 5 — Boundary / Limit Enforcement](./test-patterns.md#pattern-5-boundary--limit-enforcement)) pragmatically combine multiple related act+assert cycles into a single test case:

```
1 [arrange] Navigate to Service Pool > Rates > New Rate         → Rate form is displayed
2 [arrange] Configure a Usage Allotment rate with valid values → Rate form is populated
3 [act]     Save the rate                                       → Rate is saved with valid values
4 [assert]  Verify the rate is saved                            → Rate is saved ; await expect(rateRow).toBeVisible()
5 [act]     Edit the rate to set allotment amount to 0          → Rate is edited
6 [assert]  Verify saving is rejected with a validation error   → Save is blocked ; await expect(err).toBeVisible()
7 [act]     Edit the rate to set day-rate above the limit       → Rate is edited to exceed the upper bound
8 [assert]  Verify saving is rejected with an upper-bound error → Save is blocked ; await expect(err).toBeVisible()
```

This is a **deliberate, documented exception** to "one act per test" — justified by:

- **Shared setup cost.** Steps 1-2 are the same expensive Arrange for all three checks. Splitting into three tests triples the setup time with no gain.
- **Conceptual unity.** The three act/assert pairs verify one requirement — *"the enforcement is active on both bounds and the base case works."* Splitting into three tests fragments the requirement.
- **Documented in the title.** Titles for boundary tests should signal this: `Service Pool Rates - Verify Zero-Rate Definition Rejected when Both Day Rate and Usage Are Zero` (base + boundary check) is fine; if it's a full three-way boundary test, the title makes that explicit.

The exception is scoped narrowly. If you're tempted to use it outside of a genuine boundary/limit scenario, you're probably violating Trait 5 (Focused) — the test is doing too much and needs to be split.

---

## Cross-references

- **The Verify token itself** — same `ASSERT_ACTION_PREFIX = "Verify"` constant that governs the [title convention](./title-convention.md). One prefix, two contexts (titles + assert step actions).
- **12 Traits** — Traits 4 (Self-validating), 5 (Focused), and 8 (Reliable) all cite AAA rules from this document. See [`12-traits.md`](./12-traits.md).
- **Preconditions vs. Arrange steps** — the decision rules for what belongs in the `Preconditions` column vs. an `arrange` step: [`preconditions.md`](./preconditions.md).
- **Test patterns catalogue** — the 6 named RBST patterns (Component Verification, User Action Workflow, Negative / Access-Restricted, Error State / Recovery, Boundary / Limit Enforcement, Multi-Step Wizard) that use AAA as their skeleton. See [`test-patterns.md`](./test-patterns.md). Edge cases (Pattern 7) have their own generation and authoring rules — see [`edge-case-instructions.md`](./edge-case-instructions.md).
- **Machine-checkable enforcement** — validate.py imports `ASSERT_ACTION_PREFIX` from [`rbst.enums`](../../../lib/rbst/scripts/rbst/enums.py) and enforces:
  - Every `assert` Step Action starts with `Verify`.
  - Every `assert` Step Expected Result is non-empty.
  - `arrange` and `act` steps do NOT start with `Verify` in Step Action.
  - All three phases are present in every test case (Trait 4).
