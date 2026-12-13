# Preconditions: Field vs. Arrange Steps (MANDATORY)

Every RBST test case needs some state to be true before its Act step runs. There are exactly two legitimate homes for that state — the `Preconditions` column, or an `arrange` step in the test body — and every fact goes in **exactly one** of them. Never both.

This document is the single canonical spec for classifying preconditions. Every skill that mentions the rule links here.

---

## Why this decision matters

Getting Preconditions vs. Arrange steps right is what makes RBST tests:

- **Independent** ([Trait 2](./12-traits.md)) — a test that establishes its own identity mid-run is asking for a race with other tests changing that identity concurrently. Identity facts must be true before the test starts.
- **Repeatable** ([Trait 3](./12-traits.md)) — a test that creates data in Arrange must tear it down. If it can't (e.g., "seeded work order with an approval history"), that state is a Precondition, not an Arrange step.
- **Reliable** ([Trait 8](./12-traits.md)) — no conditional steps. `Preconditions` are declared true; `arrange` steps establish state as a side effect of running through them. Mixing the two produces "if the switch is on, do X, otherwise …" style branching, which fails reliably.
- **Atomic** ([Trait 1](./12-traits.md)) — the test verifies one behavior. Every fact that isn't the behavior under test is either a Precondition (must be true beforehand) or an Arrange step (part of a bounded setup). Confusing the two smuggles multiple test surfaces into one test.

The rule below is what keeps the classification consistent.

---

## The rule

For every fact the test needs to be true before Act runs, ask exactly one question:

> **Can the test itself establish this state, through ordinary UI or API actions *within the workflow under test*, quickly and reliably?**

| Answer | Where the fact goes | How it's expressed |
|---|---|---|
| **Yes** — the test can set it up itself | **Arrange step** (Test Steps, step 2 onward) | `Ensure …` / `Navigate to …` / `Open …` / `Configure …` |
| **No** — external, uncontrollable, or must pre-exist | **Preconditions column** (col 10) | Full-sentence description |

Two hard exceptions where the answer is always Preconditions, even if technically the state could be established mid-test:

**Identity facts** — Who the test account is. Permissions held or missing, role/group membership. **Always Preconditions**, never an Arrange step, with no exceptions. Even if some unrelated part of the app (e.g., a Users & Roles admin screen) could change the fact, that screen is a different workflow from the one under test — the test account's identity must be correct before the test begins, not mid-test. The default persona's permissions are implied by the `User Group` column; only a *deviation* from that default needs an explicit Preconditions sentence.

**Seeded server records** — Any record whose existence has a lifecycle the test can't reasonably recreate (approvals, historical state, cross-facility relationships). Always Preconditions with a `[SEEDED_XXX]` placeholder. See [Rule 6 in gherkin-to-steps.md](./gherkin-to-steps.md#rule-6-three-types-of-test-data-require-different-handling) for the placeholder naming mechanics.

---

## Decision matrix

Real state facts and where each one lands:

| Fact | Preconditions | Arrange step | Why |
|---|---|---|---|
| User has permission `X` | ✅ | | Identity fact — always Preconditions |
| User lacks permission `Y` | ✅ | | Identity fact — always Preconditions (this is a *deviation* from the default persona) |
| User is member of role `Manager` | ✅ | | Identity fact — but if it matches `User Group`, no separate Preconditions sentence needed |
| Tenant has feature flag `Z` enabled (no in-app toggle) | ✅ | | Uncontrollable — no in-app screen the tester can use |
| Tenant company config has AI enabled (LaunchDarkly-only) | ✅ | | Uncontrollable — external toggle |
| `[SEEDED_WO_ID]` is an open work order with existing approvals | ✅ | | Seeded data — can't fabricate the approval history |
| `[SEEDED_ASSET_ID]` is a decommissioned home | ✅ | | Seeded data — decommission history matters |
| System Switch `X` is ON (in-app admin screen exists) | | ✅ | Test can set it via `Ensure …` on the admin screen and reset in teardown |
| Grid density is Comfortable at test start | | ✅ | UI-state; test can set it via the grid's density menu |
| AI chat window is closed | | ✅ | UI-state; test can close it via the close button |
| A draft record was created earlier in this same test | | (already covered in `act` / earlier `arrange`) | Test-created data (Type 3 in gherkin-to-steps.md Rule 6) — no placeholder |

If a fact appears in multiple rows, classify by the *most restrictive* row that applies. Identity always wins over UI-state. Seeded data always wins over "the test could technically build this."

---

## Examples grouped by state type

### 1. Identity facts (always Preconditions)

**Permission held:**

```
Title:         AI Chat - Verify AI Chat Icon Is Visible with Correct Tooltip when Toolbar Loads
Preconditions: User has the "aiChat:view" permission; AI chat feature flag is enabled for the tenant.
User Group:    Admin

Step 1 [arrange]  Navigate to EAS > Home
                  → EAS home page is displayed
Step 2 [assert]   Verify AI chat icon is displayed in the application toolbar
                  → AI chat icon is visible ; await expect(chatIcon).toBeVisible()
```

The `"aiChat:view"` permission is intentionally NOT restated as `Step 2: Ensure user has "aiChat:view" permission`. Permission facts are declared true at test start; they are never established by the test.

**Permission missing (negative test — real EAS pattern):**

```
Title:         AI Chat - Access & Visibility - Verify AI Chat Icon Is Not Displayed for Users Without the aiChat:view Permission
Preconditions: User lacks the "aiChat:view" permission.
User Group:    Admin

Step 1 [arrange]  Navigate to EAS > Home
                  → EAS home page is displayed
Step 2 [assert]   Verify AI chat icon is not displayed in the application toolbar
                  → AI chat icon is not visible ; await expect(chatIcon).not.toBeVisible()
```

The ABSENCE of a permission is part of the test account's identity, not an action the test performs. Writing `Step 2: Remove the "aiChat:view" permission from the user` would test permission-revocation, not access-restriction — a different requirement.

### 2. Seeded server records (always Preconditions with `[SEEDED_XXX]`)

```
Title:         Work Orders - Verify Work Order Details Are Displayed when Opened from the Work Orders List
Preconditions: [SEEDED_WO_ID] is an open work order assigned to [SEEDED_ASSET_ID].
User Group:    Materials Manager

Step 1 [arrange]  Navigate to Work Orders > Work Orders List
                  → Work Orders list is displayed
Step 2 [act]      Open [SEEDED_WO_ID] from the list
                  → Work order detail page loads
Step 3 [assert]   Verify work order details match [SEEDED_WO_ID] and [SEEDED_ASSET_ID]
                  → Displayed details match the seeded record ; await expect(workOrderDetail).toContainText('[SEEDED_WO_ID]')
```

The seeded work order implies a lifecycle (created, approved, assigned, possibly with existing line items) that would be slow and redundant to rebuild inside every test that needs one. Bracket-placeholder + Preconditions sentence is the standard mechanism.

### 3. Uncontrollable tenant / infra config (always Preconditions)

```
Title:         AI Chat - Verify AI Chat Icon Is Visible when Feature Flag Is Enabled for the Tenant
Preconditions: AI chat is enabled for the tenant via the LaunchDarkly "ai-chat-enabled" flag.
User Group:    Admin

Step 1 [arrange]  Navigate to EAS > Home
                  → EAS home page is displayed
Step 2 [assert]   Verify AI chat icon is displayed in the application toolbar
                  → AI chat icon is visible ; await expect(chatIcon).toBeVisible()
```

Flipping this flag requires backend/support/LaunchDarkly access. There's no in-app screen the tester's role can use to toggle it, so no `Ensure …` step is possible at all.

### 4. In-app UI state the test controls (Arrange step, with teardown)

```
Title:         Homes - Asset Search - Verify Compact Density Reduces Row Height in the Home Grid
Preconditions: [None]
User Group:    Admin

Step 1 [arrange]   Navigate to Homes > Asset Search
                   → Asset Search grid is displayed with default row height
Step 2 [arrange]   Ensure grid density is set to Comfortable via the grid's Density menu
                   → Grid density is set to Comfortable
Step 3 [act]       Select "Compact" from the grid's Density menu
                   → Grid re-renders with Compact density
Step 4 [assert]    Verify row height is reduced compared to Comfortable
                   → Row height is reduced ; await expect(row).toHaveCSS('height', '32px')
Step 5 [teardown]  Reset grid density to Comfortable
                   → Grid density is reset to Comfortable
```

The grid density setting lives on the same page as the workflow under test and is changed via a menu the tester's role can always reach — so the test sets it up itself in Step 2 and resets it in Step 5, instead of declaring it as a Precondition. The teardown step is mandatory whenever the test mutates state (Trait 3).

### 5. Mixed case — identity + seeded data + UI state in one test

Real scenarios often mix all three categories. Each fact is still classified independently:

```
Title:         AI Chat - Verify Full Message History Is Displayed when a Prior Conversation Is Resumed from Chat History
Preconditions: User has the "aiChat:view" permission. [SEEDED_CONVERSATION_ID] is a prior conversation that already exists in the user's chat history with prior messages.
User Group:    Admin

Step 1 [arrange]  Navigate to EAS > Home
                  → EAS home page is displayed
Step 2 [arrange]  Ensure the AI chat window is closed
                  → AI chat window is closed
Step 3 [act]      Open the AI chat window and select [SEEDED_CONVERSATION_ID] from chat history
                  → Conversation [SEEDED_CONVERSATION_ID] is selected
Step 4 [assert]   Verify the full message history of [SEEDED_CONVERSATION_ID] is displayed in the chat window
                  → Full message history for [SEEDED_CONVERSATION_ID] is displayed ; await expect(chatMessageList).toContainText('[SEEDED_CONVERSATION_ID]')
```

Why each fact landed where it did:

- `"aiChat:view"` permission → **identity fact**, always Preconditions.
- `[SEEDED_CONVERSATION_ID]` → **seeded data** (Type 2), Preconditions with a placeholder that reappears in Step Data wherever referenced.
- `AI chat window is closed` → **pure UI state** the test can establish itself with a close button on the same page — Arrange step (Step 2), deliberately not in Preconditions.

---

## Anti-patterns

Six named anti-patterns we've caught in real audits. Each is a rule violation; each has a specific fix.

### AP-1 — Restating an identity fact as an Arrange step

```
❌ Preconditions: [None]
   Step 2 [arrange]: Ensure user has the "aiChat:view" permission
                     → User has the aiChat:view permission
```

**Why wrong:** Identity facts are declared true at test start. Turning the permission into a step tests *"can we grant the permission?"* rather than *"can the user with the permission access the feature?"* — a different requirement.

**Fix:** Move to Preconditions.

```
✅ Preconditions: User has the "aiChat:view" permission.
```

### AP-2 — Duplicating the same fact in both places

```
❌ Preconditions: [SEEDED_WO_ID] is an open work order.
   Step 2 [arrange]: Ensure work order [SEEDED_WO_ID] is open
                     → Work order [SEEDED_WO_ID] is open
```

**Why wrong:** "Every fact goes in exactly one place, never both." Duplication creates drift — if you update one and forget the other, they disagree.

**Fix:** Delete the Arrange step. If the fact is in Preconditions, no matching Ensure step exists.

### AP-3 — Missing Preconditions entry for a `[SEEDED_XXX]` referenced in Step Data

```
❌ Preconditions: [None]
   Step 2: Open [SEEDED_WO_ID] from the list
   Step Data: [SEEDED_WO_ID]
```

**Why wrong:** The test references a seeded record but doesn't declare what it is. When another author or automation runs this, they have no idea what `[SEEDED_WO_ID]` should be.

**Fix:** Add a Preconditions sentence describing every `[SEEDED_XXX]` used anywhere in Step Data.

```
✅ Preconditions: [SEEDED_WO_ID] is an open work order assigned to any asset.
```

### AP-4 — Hand-writing `[None]` into the Preconditions cell

```
❌ Preconditions: "[None]"       ← literal text in the CSV cell
```

**Why wrong:** `@import-xray-testset` auto-renders empty cells as `Preconditions: [None]` in the Jira Description field. Writing `[None]` into the CSV produces `Preconditions: [None]` twice.

**Fix:** Leave the CSV cell as `""` (empty). Xray import handles the rest.

```
✅ Preconditions: ""             ← genuinely empty
```

### AP-5 — Over-restricting: putting UI-state that the test CAN set up into Preconditions

```
❌ Preconditions: The AI chat window is closed.
   Step 1: Navigate to EAS > Home  → EAS home page is displayed
   Step 2 [act]: Click the AI chat icon → AI chat window opens
```

**Why wrong:** "AI chat window is closed" is on-screen UI state the test can establish in an `Ensure …` step at zero cost. Putting it in Preconditions over-restricts the test (implies external setup is required when none is) and hides an opportunity to be self-contained.

**Fix:** Move to an Arrange step, add a teardown if the test opens it and leaves it open.

```
✅ Step 2 [arrange]: Ensure the AI chat window is closed → AI chat window is closed
```

### AP-6 — Arrange step without a matching teardown

```
❌ Step 2 [arrange]: Enable the "detailedReceiptCapture" feature flag → Feature flag is enabled
   Step 3 [act]:     Submit a receipt via detailed capture         → Receipt is submitted
   Step 4 [assert]:  Verify the receipt is captured                → Receipt appears in the list
   (no teardown — the feature flag stays enabled after the test)
```

**Why wrong:** Violates [Trait 3 (Repeatable)](./12-traits.md). The test mutates environment state and doesn't restore it, so the next test run (or any parallel test that reads the flag) sees a polluted starting state.

**Fix:** Add a numbered teardown step that reverses the mutation. If reversing isn't reliably possible, the state belongs in Preconditions instead.

```
✅ Step 5 [teardown]: Disable the "detailedReceiptCapture" feature flag → Feature flag is disabled
```

---

## The empty-cell convention

When a test genuinely has no Preconditions, leave column 10 as `""` in the CSV — do not type `[None]` into the cell. Rationale:

- `@import-xray-testset` reads empty cells and renders `Preconditions: [None]` in the Jira Description field automatically.
- Every imported test then visibly declares its precondition status (or lack of one) in Jira, making Jira filter searches ("tests with no preconditions") clean.
- Hand-writing `[None]` produces `Preconditions: [None]` twice in the rendered description — noise.

The validator flags `[None]` in the raw CSV cell.

---

## Cross-references

- **Rule 6 in gherkin-to-steps.md** — the `[SEEDED_XXX]` / `[PLACEHOLDER_NAME]` naming mechanics for the three kinds of test data: [`gherkin-to-steps.md`](./gherkin-to-steps.md#rule-6-three-types-of-test-data-require-different-handling).
- **AAA pattern** — the arrange step's role in the three-phase test structure: [`aaa-pattern.md`](./aaa-pattern.md#1-arrange--setup).
- **12 Traits** — Trait 2 (Independent), Trait 3 (Repeatable), Trait 8 (Reliable), and Trait 12 (Role-aware) all depend on correct Preconditions classification: [`12-traits.md`](./12-traits.md).
- **CSV schema for column 10** — Preconditions cell format: [`xray-csv-format.md`](./xray-csv-format.md).
- **Machine-checkable enforcement** — the validator refuses:
  - Any `[SEEDED_XXX]` in Step Data that's not declared in Preconditions.
  - Literal `[None]` in the raw Preconditions cell (must be `""`).
  - Identity clauses appearing in `arrange` step actions (heuristic warning).
