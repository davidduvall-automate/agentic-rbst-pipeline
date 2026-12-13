# Gherkin → Test Step Translation Rules

The six mechanical rules for turning a Gherkin scenario (declarative spec) into RBST CSV test-case rows (executable procedure). This document is the single canonical spec; every consumer links here.

---

## Why translation rules matter

Gherkin scenarios are **declarative** — they state *what* the system should do in `Given / When / Then` form. RBST CSV test rows are **procedural** — each row is one step a tester performs, with a Step Action, a Step Data cell, and a Step Expected Result.

The translation isn't 1:1. A single `Given` clause might collapse into a Precondition, a single `Then` might expand into three `Verify` steps. Without a consistent set of rules, each author converts differently, and the resulting test set becomes uneven — some tests have too many setup steps, some assert everything in one row, some fabricate data that should have been seeded.

The rules below are the **house style**. Apply them mechanically. Reviewer judgment is only needed for the edge cases each rule flags.

---

## The 6 Rules

### Rule 1: Navigation is ALWAYS Step 1

Every test case begins with `Navigate to <Module> > <Page>` as an `arrange` step, regardless of what the scenario's `Given` clauses say. No login step is included — role context lives in `User Group`, not in steps (see [Trait 12 — Role-aware](./12-traits.md)).

```
Step 1 [arrange]  Navigate to Service Pool > Rates
                  → Rates configuration screen is displayed
```

This keeps test cases focused on observable behavior of the feature under test, not on the mechanics of getting logged in.

### Rule 2: Collapse `Given` preconditions into ONE `Ensure …` step

Gherkin scenarios often have 2–4 `Given` / `And` / `But` clauses setting up state. Do **not** map each to its own test step. Consolidate the state-configuration clauses into a single `Ensure …` step right after the navigation step.

**Two facts that never go into an `Ensure …` step:**

- **Identity / permission clauses** (e.g., `Given the user is authenticated as an Admin user`, `Given the user has the "aiReports:view" permission`) — these are **always** in the `Preconditions` column or the `User Group` field, never a test step. See [`preconditions.md`](./preconditions.md).
- **Seeded server records** (e.g., `Given an open work order exists`) — these are `Preconditions` with a `[SEEDED_XXX]` placeholder, never established mid-test. See [Rule 6](#rule-6-three-types-of-test-data-require-different-handling) below.

**When to keep clauses as separate steps:**

- If a `Given` describes an **observable action** the tester performs (`Given the user navigates to X`, `Given the user selects Y`) — treat it as its own `arrange` step.
- Config/UI-state flags with no in-app toggle → collapse into `Ensure …`.
- Config/UI-state flags **with** an in-app toggle → separate steps that toggle them (and a matching teardown step per [Trait 3 — Repeatable](./12-traits.md)).

### Rule 3: `When` clause becomes one clear action step

The `When` clause describes the trigger. Map it to **exactly one** `act` step with an imperative verb.

```
Gherkin:  When the user clicks the AI chat icon
CSV:      Step N [act]  Click the AI chat icon
                        → AI chat icon is clicked
```

**One `act` per test.** If a Gherkin scenario has two `When` clauses, split it into two test cases — a single test with two act steps violates [Trait 5 — Focused](./12-traits.md) and the [AAA pattern](./aaa-pattern.md#the-three-phases).

**Exception:** The [boundary pattern](./aaa-pattern.md#boundary-pattern-exception) — the one sanctioned deviation, used only for limit/threshold enforcement tests that need to verify base + lower bound + upper bound in one test.

### Rule 4: `Then` and `And` outcomes become one `Verify` step per observable aspect

Each distinct observable outcome in the `Then` / `And` block becomes its own `assert` step. This is the [multi-assert pattern](./aaa-pattern.md#multi-assert-pattern-one-act-multiple-verifies) — one act, multiple `Verify` steps.

**When to keep them as separate steps:**

Almost always. Splitting lets automation report *which* verification failed rather than lumping everything into one composite assertion.

**When to combine into one step:**

Only when the outcomes verify **different attributes of the same visible state** after a single interaction. Example: a modal opens and the header, body, and footer all render together — you can write one `Verify` step with a comma-separated Expected Result covering all three, because the modal is a single unit. If any of the attributes would meaningfully fail independently, split into separate rows.

### Rule 5: Preserve exact Gherkin terminology verbatim

Permission names, config keys, CSS/icon identifiers, and user-facing strings must appear **verbatim** in the test steps — same casing, same quotes, same spelling. This is what makes RBST *traceable* end-to-end from Confluence pitch → Gherkin → CSV → automated tests.

**Preserve verbatim:**

- Permission strings: `"aiReports:view"`, `"importPurchaseOrderReceipts:manage"`
- Feature-flag names: `"useAiReports"`, `"useImportPoReceipt"`
- Icon / CSS identifiers: `"mdi-magic-staff"`, `"btn-primary"`, `".upload-zone"`
- Data-test-ids: `"epicaisystems-analytic-import-po-receipt-screen"`
- UI text: `"Build New Report"`, `"Connection Failed, please contact your system administrator"`
- Tooltip / aria-label values: `"aiAssistant"`

**CSV escaping** for embedded quotes: **double the inner quotes**. `"""mdi-magic-staff"""` renders as `"mdi-magic-staff"` in the imported Xray test.

### Rule 6: Three types of test data require different handling

Test data in the Step Data column must use bracketed `SCREAMING_SNAKE_CASE` placeholders — never hardcode environment-specific IDs or values. Which bracket convention (and whether Preconditions needs an entry) depends on where the data comes from:

| Type | What it is | Placeholder format | Preconditions entry? |
|---|---|---|---|
| **1 — Input data** | Data the tester types or selects during the test (quantities, text, dropdown values) | `[PLACEHOLDER_NAME]` | No |
| **2 — Seeded server data** | Records that must already exist in the environment before the test runs | `[SEEDED_XXX]` | **Yes — required** |
| **3 — Test-created data** | Data the test itself creates via UI steps | No placeholder — use `arrange` + teardown steps | No |

**Type 2 example — a seeded work order the test opens:**

```
Preconditions: "[SEEDED_WO_ID] is an open work order assigned to [SEEDED_ASSET_ID]."

Step Action:   "Open [SEEDED_WO_ID] from the Work Orders list"
Step Data:     "[SEEDED_WO_ID]"
Step Expected: "Work Order [SEEDED_WO_ID] detail page is displayed"
```

Every `[SEEDED_XXX]` reference used anywhere in Step Data must have a matching sentence in `Preconditions` describing what it is — the test cannot fabricate that record's history itself. `[PLACEHOLDER_NAME]` (Type 1) and test-created data (Type 3) never need a Preconditions entry.

See [`preconditions.md`](./preconditions.md) for the broader rule that decides between "state goes in Preconditions" vs. "state is set up by an `arrange` step."

---

## Worked example: applying all 6 rules end-to-end

The 6 rules together turn a Gherkin scenario into a complete RBST test case. Here's a real example from EAS-3282 (Service Pool Rates — Usage Allotment).

### Gherkin (Stage 2 output)

```gherkin
Scenario 3: Selecting Usage Allotment replaces the fixed-threshold field with allotment inputs
  Given the user is authenticated as an Admin user
  And a Reservation Rate has "Add Cost Per Mile" enabled
  When the user selects the "Usage Allotment" radio button on the rate configuration screen
  Then the "Start after X miles" field is replaced with an allotment amount input field and a period dropdown
  And the "$/mi overage rate" field remains visible
```

### Applying each rule

- **Rule 1** — Step 1 is `Navigate to Service Pool > Rates`. (Not "log in as Admin" — that's role context in `User Group`.)
- **Rule 2** — Of the two `Given`s:
  - `Given the user is authenticated as an Admin user` → **identity fact**, goes in `User Group = Admin`. Never a step.
  - `Given a Reservation Rate has "Add Cost Per Mile" enabled` → this is a **seeded record state**, not an in-app toggle done by the test. Goes in `Preconditions` with a `[SEEDED_RATE_ID]` reference (Type 2).
- **Rule 3** — The single `When the user selects the "Usage Allotment" radio button` → one `act` step with an imperative verb.
- **Rule 4** — Two `Then` outcomes → two separate `assert` steps. Each is an independently observable fact (a field being replaced vs. another field remaining visible), so combining them would hide *which* one failed.
- **Rule 5** — Preserve the exact strings: `"Add Cost Per Mile"`, `"Usage Allotment"`, `"Start after X miles"`, `"$/mi overage rate"` all appear verbatim.
- **Rule 6** — `[SEEDED_RATE_ID]` referenced in Step Data has a matching sentence in Preconditions.

### Resulting CSV test case

```
Title:         Service Pool Rates - Verify Usage Allotment Fields Replace the Fixed-Threshold Field when Allotment Radio Is Selected
Priority:      Major
User Group:    Admin
Preconditions: [SEEDED_RATE_ID] is a Reservation Rate with "Add Cost Per Mile" enabled.

Step 1 [arrange]  Navigate to Service Pool > Rates
                  Data:     ""
                  Expected: Rates configuration screen is displayed

Step 2 [arrange]  Open [SEEDED_RATE_ID] and view its configuration
                  Data:     [SEEDED_RATE_ID]
                  Expected: Rate configuration is displayed with "Add Cost Per Mile" enabled

Step 3 [act]      Select the "Usage Allotment" radio button on the rate configuration screen
                  Data:     ""
                  Expected: "Usage Allotment" is selected

Step 4 [assert]   Verify the "Start after X miles" field is replaced with an allotment amount input and a period dropdown
                  Data:     ""
                  Expected: Allotment amount input and period dropdown are visible; "Start after X miles" field is absent ; await expect(allotmentInput).toBeVisible()

Step 5 [assert]   Verify the "$/mi overage rate" field remains visible after selecting Usage Allotment
                  Data:     ""
                  Expected: "$/mi overage rate" field is visible ; await expect(overageRateInput).toBeVisible()
```

**What each rule bought us:**

- The test is procedural, not declarative — a tester can execute it top-to-bottom.
- The 2-clause `Given` collapsed to one Preconditions sentence + `User Group`. No noise.
- Exactly one `act` step. Trait 5 (Focused) satisfied.
- Two `Verify` steps for two observable outcomes. If Allotment gets shown but the overage-rate field is accidentally hidden, we know exactly which fact failed.
- Every user-facing string round-trips from the Gherkin → to the CSV → to whatever we assert against in automation.

---

## One test case per `Scenario`, by default

The default mapping is **1 Gherkin `Scenario` → 1 CSV test case.** This preserves the "one behavior per test" property that Traits 1 (Atomic) and 5 (Focused) require.

The combination / splitting rules for when to deviate live in the [Smart Combination Examples section of `test-patterns.md`](./test-patterns.md#smart-combination-examples). The short version:

- **Combine two scenarios into one test** only when they share the same act and their asserts are attributes of the same observable state (e.g., two `Then` outcomes about the same modal that opened).
- **Different preconditions = different test cases** — always. Even if the outcomes look similar, if the `Given` state differs, the test is testing a different requirement.
- **Different actions = different tests** — always. One act per test (except the boundary pattern).

---

## Cross-references

- **AAA pattern** — the arrange/act/assert structure the translation targets: [`aaa-pattern.md`](./aaa-pattern.md).
- **12 Traits** — the quality bar the translated test must clear: [`12-traits.md`](./12-traits.md).
- **Title convention** — how the scenario title becomes the CSV test title: [`title-convention.md`](./title-convention.md).
- **Preconditions rules** — the broader "field vs. arrange step" decision that governs where every `Given` fact lands: [`preconditions.md`](./preconditions.md).
- **Labels** — the closed-set labels every translated test must carry: [`labels.md`](./labels.md).
- **Combination / splitting rules** — when the default 1-Scenario-to-1-Test mapping should be deviated from: [Smart Combination Examples in test-patterns.md](./test-patterns.md#smart-combination-examples).
