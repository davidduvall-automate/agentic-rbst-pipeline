# Xray Test Case CSV Format Guide

This guide defines the exact CSV format required for importing RBST test cases
into Xray for Jira. It is the canonical, runtime source of truth for the CSV
layout in this repo and is enforced by
[`validate-rbst-artifacts`](../../validate-rbst-artifacts/SKILL.md).

The legacy CSV examples under `docs/test-cases/` and in this skill's
`examples/` folder predate the RBST format and are **outdated**. Treat them
as reference for tone only, not for column layout.

**Related guides:**
- [requirement-analysis-guide.md](../../create-requirement-analysis/references/requirement-analysis-guide.md) — How to create the RequirementAnalysis.txt
- [testcase-instructions.md](testcase-instructions.md) — Test case writing methodology

---

## Header Row (Required)

```csv
Local Test Case ID,Requirement Test Case IDs,Gherkin Scenario IDs,Summary,Priority,Test Type,Labels,User Group,Linked Work Item,Preconditions,Step Number,Step Phase,Step Action,Step Data,Step Expected Result,Gherkin Scenario
```

**Must be exact. 16 columns total** (the first 15 are validator-enforced; column 16 `Gherkin Scenario` is required for every row and is checked by `@check-xray-coverage` / `@import-xray-testset`). All values are double-quoted on data rows.

---

## Column Reference

| # | Column | Required | Notes |
|---|--------|----------|-------|
| 1  | Local Test Case ID         | Yes | `"TC-001"`, `"TC-002"`, ... — sequential, three-digit zero-padded. Used to group rows into one logical test case. |
| 2  | Requirement Test Case IDs  | Yes | Semicolon-separated hierarchical IDs, e.g. `"1.1.1;1.2.1"` |
| 3  | Gherkin Scenario IDs       | Yes | e.g. `"SCN-1"` or `"SCN-1;SCN-3"` |
| 4  | Summary                    | Yes | Test case title — see [Title format](#title-format) below |
| 5  | Priority                   | Yes | One of `"Blocker"`, `"Critical"`, `"Major"` (default), `"Minor"`, `"Trivial"` — see [Priority Assignment Guide](#priority-assignment-guide) |
| 6  | Test Type                  | Yes | One of `"API"`, `"E2E"`, `"FUNCTIONAL"`, `"UI"` (v2.9). Paired 1:1 with the case's Test Type **Label** in column 7 — the field must equal `labels.TEST_TYPE_LABEL_TO_XRAY_FIELD[<label>]` (`@api → API`, `@e2e → E2E`, `@functional → FUNCTIONAL`, `@ui → UI`), enforced bidirectionally by the validator. Retired in v2.9: `"UNIT-BE"`, `"UNIT-FE"` (developer-owned, out of RBST's scope). Retired in v2.8 and never reinstated: `"Manual"`, `"Automated"`, `"Regression"`, `"Smoke/Sanity"`, `"Cucumber"`, `"Database"`. Regression/smoke classification is expressed via the Priority-driven `@regression`/`@smoke` **Labels** (column 7), not this field. |
| 7  | Labels                     | Yes | Space-separated labels from the [closed RBST set](#labels-closed-set) — one category label; for `@requirement` cases, Priority-driven `@regression`/`@smoke`; exactly one Test Type label; exactly one Module label; at least one Ticket label; when applicable, one Gate label paired with a matching Sub Module in the title; plus optional Architectural labels |
| 8  | User Group                 | Yes | **Default: `Admin`.** If the pitch explicitly names a more restrictive role for the specific workflow, put that role here instead — which persona is running the test lives **only** in this field, never restated in Labels. A permission the persona *deviates* from its default (a permission the role would normally have but shouldn't for this test, or vice versa) is a **Preconditions** fact, not a Labels fact — see [`preconditions.md`](preconditions.md). Must be a plain name from the [user-group enum](#user-group-enum), **not** prefixed with `@`. |
| 9  | Linked Work Item           | Yes | Jira ticket key, e.g. `"EAS-3158"` or `"BP-212"` |
| 10 | Preconditions              | Optional | Full precondition text, or `""` if genuinely none — **never** hand-write the literal `[None]` into the cell; `@import-xray-testset` renders empty cells as `Preconditions: [None]` in the Jira Description automatically. Any identity fact (permission held/missing, role) and any `[SEEDED_XXX]` reference from Step Data **must** be declared here, never only in an Arrange step. See [`preconditions.md`](preconditions.md). |
| 11 | Step Number                | Yes | `"1"`, `"2"`, … — sequential per test case, starting at 1 |
| 12 | Step Phase                 | Yes | `"arrange"`, `"act"`, or `"assert"` |
| 13 | Step Action                | Yes | What the tester does |
| 14 | Step Data                  | Optional | Test data or inputs (`""` if none) |
| 15 | Step Expected Result       | Yes | What should happen. For `assert` rows: non-empty observable expected outcome (e.g. `"Response status is 200"`, `"Chart is visible"`). Must NOT start with `Verify` — that belongs in Step Action. **Should also end with a Playwright assertion** — `; await expect(locator).<matcher>()` — e.g. `"Chart is visible ; await expect(chart).toBeVisible()"`. See [Playwright Assertions](#playwright-assertions-should-be-included-on-assert-rows) below. |
| 16 | Gherkin Scenario           | **All rows (required)** | For `@requirement` rows: pipe-joined Gherkin scenario text (`Scenario N: ... | Given ... | When ... | Then ...`). For `@edge-case` rows: rationale text explaining why the case was added. All step rows in the same test case share the same value. **This CSV has no separate Description column** — `@import-xray-testset` builds the Jira Description automatically at import time; for `@requirement` tests this column's value becomes a standalone `Scenario N: ...` paragraph in the description (v2.8: the `Gherkin Scenario:` prefix was dropped — the scenario body is self-labelled). For `@edge-case` tests it becomes the `Rationale: ...` paragraph. Never leave this column blank — the original scenario/rationale must always be traceable from the Jira issue. |

---

## Test Case Structure

All 16 columns are repeated on **every** step row of a test case. There is no
separate metadata row.

```csv
"TC-001","<ReqIDs>","<SCN-N>","<Summary>","Major","UI","<labels>","<UserGroup>","<TicketKey>","<Preconditions>","1","arrange","<action>","<data>","<expected>","<gherkin_scenario>"
"TC-001","<ReqIDs>","<SCN-N>","<Summary>","Major","UI","<labels>","<UserGroup>","<TicketKey>","<Preconditions>","2","act","<action>","<data>","<expected>","<gherkin_scenario>"
"TC-001","<ReqIDs>","<SCN-N>","<Summary>","Major","UI","<labels>","<UserGroup>","<TicketKey>","<Preconditions>","3","assert","Verify <what is being checked>","<data>","<observable expected outcome>","<gherkin_scenario>"
```

The `Test Type` value shown above (`UI`) is illustrative — the actual value must match the case's Test Type label per the [Column Reference](#column-reference) row 6.

**Hard rules** (enforced by [`validate-rbst-artifacts`](../../validate-rbst-artifacts/SKILL.md)):

- Every value is wrapped in double quotes.
- All 16 columns appear on every row (use `""` for any optional empty value).
- **Exactly one blank line** between test-case groups. No blank lines inside a group.
- Step Numbers are sequential per group, starting at `"1"`.
- **Step 1 must always be a navigation `arrange` step** — Action: `"Navigate to <Module> > <Page>"`; Expected: `"<Screen> is displayed"`. No login step is included. All subsequent steps continue from 2 onward.
- Each test case must contain at least one `arrange`, one `act`, and one `assert` step.
- Every `assert` row's `Step Action` **must start with `Verify`**. `Step Expected Result` must be **non-empty** — state the observable expected outcome (e.g. `"Response status is 200"`, `"Error message is visible"`, `"Button is disabled"`). Do NOT start the expected with `Verify`.
- Every `assert` row's `Step Expected Result` **should also end with a Playwright assertion** — `; await expect(locator).<matcher>()` — appended after the observable-outcome text. Playwright assertions go **only** on `assert` rows, **never** on `arrange`/`act` rows.
- Embedded double quotes are escaped by doubling: `""like this""`.

---

## Title Format

Three patterns are accepted by the validator:

**Standard (single user story, no sub-hierarchy):**
`[Module Name] - [Expected Outcome] when [Action/Scenario]`

**Sub-module-scoped:**
`[Module Name] - [Sub Module] - [Expected Outcome] when [Action/Scenario]`

**Sub-section-scoped (Sub Module has a further distinct sub-area):**
`[Module Name] - [Sub Module] - [Sub Section] - [Expected Outcome] when [Action/Scenario]`

The `when [Action/Scenario]` suffix is optional when the outcome is already self-describing.

Use the **Sub Module tier** when the source user story was split into multiple sections/documents (e.g., `# ─── Section Name ───` headers) **or** when the feature covers multiple distinct functional sub-modules (e.g., `Work Orders`, `Material Requests`). The value is taken directly from the section heading or sub-module name — spaces and `&` are preserved exactly.

Use the **Sub Section tier** ONLY when the Sub Module itself splits into a further distinct, named sub-area (e.g., `Work Orders` → `Planned Work Maintenance`; `Materials` → `Centralized Material`). It's optional and not always applicable — most tests stop at Sub Module. Never invent one just to fill the slot, and never strip an existing, genuinely-distinguishing Sub Section just to force a shorter title — a correct 4-part title is not a naming violation.

**Gating Sub Module:** when a test carries a Gate label (`@system-switch`, `@enhancement-code`, `@feature-flag`, or `@user-permission` — see [Labels](#labels-closed-set)), the Sub Module tier is the matching canonical string (`System Switches`, `Enhancement Codes`, `Feature Flags`, or `User Permissions`), nested under the test's own natural Module Name — e.g. `Air Conditioning Entry - System Switches - Verify Facility Field Is Enabled When Switch Is ON`. This replaces a more specific sub-module name so all tests governed by the same mechanism group together regardless of feature. Only applies when the mechanism's state is the primary variable the test is organized around, not when merely mentioned in passing.

**Do NOT prepend a product code** (`EAS - `, `BP - `, etc.). The Jira project key already lives in the `Linked Work Item` column; putting it in the title just adds noise.

Examples:
```
Language User Interface - Verify Chat Launcher Icon Visible for Authorized User
Language User Interface - Access & Visibility - Verify AI Chat Icon Is Visible and Styled for Authorized User
Language User Interface - Session Management - Verify Session Is Cleared When User Logs Out
Reason Code Administration - Verify Three Separate Reason Catalogs Are Accessible in Billing Settings
Negative Quantity Quick Air Conditioning - Verify Negative Air Conditioning Quantity Is Persisted with Correct Sign
Repair - Repair Maintenance - Cost Estimates - Verify Estimated Labor Cost Is Displayed and Included in the Repair Total
Material Management - Parts - Centralized Material - Verify Renumbering a Material in a Non-Master Facility Succeeds When the New Number Is Unique Across All Facilities
```

The validator regex is `^(\[[^\]]+\] )?[^-]+ - ([^-]+ - )?([^-]+ - )?Verify [A-Z]` (2-, 3-, or 4-part; the leading `[KEY]` group is a legacy-only exception, see [title-convention.md](title-convention.md#hive-regression-guards--no-title-prefix)). Use spaces around the dashes. The outcome segment **must begin with `Verify`** to make the test assertion explicit.
Do **not** put the ticket key or a product-code prefix in the title. `Verify` in the title outcome is required — it also appears in each `assert` Step Action.

> **Declarative voice (mandatory):** The Expected Outcome segment (after `Verify`) must be written in **declarative voice** — a noun phrase describing the observable end state, not an imperative command. Write `"Verify Purchase Order Is Approved Without Leaving the Capture Flow"`, not `"Verify Approve the purchase order without leaving the capture flow"`. Write `"Verify The Scanned Quantity Is Received"`, not `"Verify Receive the scanned quantity"`. See [Declarative Voice](title-convention.md#declarative-voice-mandatory) in the title convention for the full rule with examples.

> **When to use the Sub Module tier:** If the user story contains section headers (e.g., `_1_Access_&_Visibility`) or the feature covers multiple distinct sub-modules (e.g., `Work Orders`, `Material Requests`), include the section title or sub-module name as the third tier. For single-focus user stories with no section split and no sub-module breakdown, omit this tier.
>
> **When to use the Sub Section tier:** Only when the Sub Module itself has a further distinct, named sub-area (e.g., `Work Orders` → `Planned Work Maintenance`). This is rare — most tests stop at Sub Module — but when it's genuinely present, keep or include it rather than collapsing the title to 3-part.

---

## Step Phases (AAA Pattern)

| Phase | Meaning |
|-------|---------|
| `arrange` | Set up preconditions, navigate, confirm state |
| `act`     | Perform the action under test |
| `assert`  | Verify the observable outcome — **Step Action must start with `Verify`**; **Step Expected Result must be non-empty** (observable expected state, must NOT start with `Verify`) |

Multiple of each phase are allowed and all three must be present per case.
Patterns like `arrange → act → assert → act → assert` are valid.

---

## Playwright Assertions (should be included on assert rows)

Every `assert` row's `Step Expected Result` should end with a Playwright assertion, appended after the observable-outcome text with ` ; `: `"<observable outcome> ; await expect(locator).<matcher>()"`. This primes every test case for automation without a separate pass. Never put a Playwright assertion on an `arrange` or `act` row.

The observable-outcome text comes first and must stand on its own for a manual tester with no automation knowledge — the assertion is a labeled addendum, not a replacement. If an assertion is included, it must actually verify what the observable-outcome text says (e.g. don't pair "is disabled" text with `toBeVisible()`); a mismatched assertion is worse than none. `@upgrade-test-cases`'s `step_transform.mjs` (`checkAssertionMatchesExpected`) enforces this heuristically on every push.

| Scenario | Assertion |
|---|---|
| Element is visible | `await expect(element).toBeVisible()` |
| Element is absent | `await expect(element).not.toBeVisible()` |
| Text matches a value | `await expect(element).toHaveText('[VALUE]')` |
| Text contains a substring | `await expect(element).toContainText('substring')` |
| Field value matches | `await expect(field).toHaveValue('[VALUE]')` |
| Element is disabled / enabled | `await expect(button).toBeDisabled()` / `.toBeEnabled()` |
| Input is checked | `await expect(checkbox).toBeChecked()` |
| Count is N | `await expect(rows).toHaveCount(N)` |
| List is sorted | `await expect(list).toBeSorted()` |
| API response status | `await expect(responseStatus).toHaveText('200')` |
| New tab/URL opened | `await expect(newPage).toHaveURL(/expected-path/)` |

```
✅ "3","assert","Verify the error banner is displayed","","Error banner is visible ; await expect(errorBanner).toBeVisible()","..."
❌ "3","assert","Verify the error banner is displayed","","Error banner is visible","..."                                          (missing the Playwright assertion)
```

**Attribute-selector locators need single-quoted values, not double.** `page.locator('[data-test="foo"]')` contains literal `"` characters that must be doubled (`""`) to survive inside a quoted CSV cell — easy to get wrong when hand-authoring the CSV directly. CSS attribute selectors accept single quotes too, so write the value as `[data-test='foo']` instead (i.e. `page.locator('[data-test=\'foo\']')` in the actual JS) — zero double quotes, zero CSV escaping to get wrong. Prefer `getByTestId('...')` / `getByRole('...', { name: '...' })` / `getByText('...')` whenever possible (all single-quoted, as in every example in this doc); reach for a raw attribute-selector `.locator()` only when there's no `data-test-id` to target.

---

## Priority Assignment Guide

Use the following criteria when assigning the `Priority` column. When uncertain, **default to `Major`**.

| Priority | Release impact | When to use | Example |
|----------|---------------|-------------|--------|
| **Blocker** | Must fix before release | Test that, if failing, prevents **all further testing from beginning**. The entire feature or application cannot be tested without it passing. | Login — if login is broken, no other testing can proceed. |
| **Critical** | Must fix before release | Test that, if failing, **blocks testing of dependent areas** but allows other unrelated areas to continue. Core create/update flows that downstream tests depend on. | Create Work Order — failure blocks order-dependent tests but other modules can still be tested. |
| **Major** | Blocks release | Test covering a **main feature area** that does not block further testing if failing. The feature is important enough that bugs here prevent release. | Filtering assets by status returns no results — filtering is core but its failure doesn't cascade to other tests. |
| **Minor** | May or may not block release | Test that **further validates** the application but is not required for every release. Release impact is evaluated per bug. | A report CSV export has incorrect column ordering — data is still accessible; release impact is case by case. |
| **Trivial** | Rarely blocks release | **Extra validation** not required for every release. Bugs found here rarely block a release. | A tooltip displays slightly outside its expected position — functionality is unaffected. |

---

## Labels (closed set)

The RBST closed label set — 7 dimensions plus a pattern-validated Ticket dimension — lives at [`labels.md`](./labels.md). That file is the single canonical spec: full label table, Priority → Labels matrix, Test Type decision tree, Gate label pairing rules, and 8 named anti-patterns.

**In one paragraph:** every test's `Labels` column carries exactly one Category label (`@requirement` or `@edge-case`); for `@requirement` cases, `@regression`/`@smoke` driven by Priority (never hand-picked); exactly one Test Type label (`@functional`/`@ui`/`@e2e`/`@api` — v2.9; retired `@unit-be` and `@unit-fe`, developer-owned and out of RBST's scope), paired 1:1 with the CSV `Test Type` field value (`FUNCTIONAL`/`UI`/`E2E`/`API`); exactly one Module label (an enhancement-code tag or `@EpicAISystemsCORE`); at least one Ticket label (`@EAS-####`/`@HIVE-####`); when applicable, one Gate label (`@system-switch`/`@enhancement-code`/`@feature-flag`/`@user-permission`) paired with a matching Sub Module in the title; plus any number of optional Architectural labels (`@one-way-door`/`@destructive`/`@multi-user`/`@multi-tenant`/`@multi-facility` — `@e2e` moved to Test Type in v2.9). No other labels; role labels are invalid.

**Enforcement** lives in [`rbst.labels`](../../../lib/rbst/scripts/rbst/labels.py); `validate.py` imports and checks every rule.

---

## User Group enum

Column 8 must be one of (plain name, no `@`):

```
Admin
Data Admin
Homeowner
Facility Admin
Data Coordinator
Lead Technician
Materials Manager
Materials Technician
Report Admin
Report User
On-Site Manager
Technician
User Admin
```

---

## Test Type

One of `"API"`, `"E2E"`, `"FUNCTIONAL"`, `"UI"` (v2.9). Paired 1:1 with the case's Test Type Label in column 7:

| Test Type field | Paired Label | When it applies |
|---|---|---|
| `"FUNCTIONAL"` | `@functional` | Verifies a business requirement/acceptance criterion — happy path, a business rule alone or combined, field-level validation, a permission variant, a negative path, or a state transition — regardless of manual-vs-Playwright mechanism. **The default.** |
| `"UI"`         | `@ui`         | Verifies the presentation layer itself — cross-browser layout, responsive design, DOM structure, focus order, content-length survival — not a business rule that happens to run in a browser. |
| `"E2E"`        | `@e2e`        | A complete, multi-system user journey, deliberately kept to a small, curated, revenue-/compliance-critical suite. Never combines with `@smoke`. |
| `"API"`        | `@api`        | Assertions on a raw API/network response (status code, JSON body, HTTP header), treating the service as a black box — no UI involved. |

The pairing is enforced bidirectionally by the validator via `labels.TEST_TYPE_LABEL_TO_XRAY_FIELD`. See the full decision tree at [Test Type — the decision tree](labels.md#test-type--the-decision-tree) in `labels.md`.

**Retired v2.9:** `"UNIT-BE"`, `"UNIT-FE"` — that layer (unit/component/contract/integration/database testing) is developer-owned and out of RBST's scope; see [`requirement-analysis-guide.md` §2b](../../create-requirement-analysis/references/requirement-analysis-guide.md) for how a requirement with no QA-observable surface gets routed instead. **Retired v2.8, never reinstated:** `"Functional"` (old meaning), `"Manual"`, `"Automated"`, `"Regression"`, `"Smoke/Sanity"`, `"Cucumber"`, `"Database"`. Regression and smoke classification is never expressed through this field — it's expressed through the Priority-driven `@regression`/`@smoke` [Labels](#labels-closed-set) instead. The `Automated` field (a separate boolean checkbox in Xray) is set only after a test has been added to CI. Leave it unchecked on all new test cases.

---

## Working Example

```csv
Local Test Case ID,Requirement Test Case IDs,Gherkin Scenario IDs,Summary,Priority,Test Type,Labels,User Group,Linked Work Item,Preconditions,Step Number,Step Phase,Step Action,Step Data,Step Expected Result,Gherkin Scenario
"TC-001","1.1.1","SCN-1","Admin - System Switches - Verify Cross Facility HVAC Switch Is Toggleable by Admin User","Major","FUNCTIONAL","@requirement @regression @system-switch @functional @EpicAISystemsFUE @EAS-180","Admin","EAS-180","","1","arrange","Navigate to Admin > System Switches > Air Conditioning","","Admin System Switches Air Conditioning page is displayed","Scenario 1: Admin user can toggle the Cross Facility HVAC system switch | Given the user is on the Admin > System Switches > Air Conditioning page | When the user locates the switch, toggles it, and clicks Save | Then the switch status is updated and new state is reflected"
"TC-001","1.1.1","SCN-1","Admin - System Switches - Verify Cross Facility HVAC Switch Is Toggleable by Admin User","Major","FUNCTIONAL","@requirement @regression @system-switch @functional @EpicAISystemsFUE @EAS-180","Admin","EAS-180","","2","act","Toggle the Cross Facility HVAC switch to the opposite state and click Save","","Save action completes without error","Scenario 1: Admin user can toggle the Cross Facility HVAC system switch | Given the user is on the Admin > System Switches > Air Conditioning page | When the user locates the switch, toggles it, and clicks Save | Then the switch status is updated and new state is reflected"
"TC-001","1.1.1","SCN-1","Admin - System Switches - Verify Cross Facility HVAC Switch Is Toggleable by Admin User","Major","FUNCTIONAL","@requirement @regression @system-switch @functional @EpicAISystemsFUE @EAS-180","Admin","EAS-180","","3","assert","Verify the Cross Facility HVAC switch displays the updated state on the page","","Switch shows the new ON or OFF state ; await expect(crossFacilityFuelingSwitch).toHaveAttribute('aria-checked', /true|false/)","Scenario 1: Admin user can toggle the Cross Facility HVAC system switch | Given the user is on the Admin > System Switches > Air Conditioning page | When the user locates the switch, toggles it, and clicks Save | Then the switch status is updated and new state is reflected"

"TC-002","1.2.1","SCN-2","Admin - System Switches - Verify Cross Facility HVAC Switch Is Not Accessible to Non-Admin Users","Minor","FUNCTIONAL","@requirement @functional @EpicAISystemsFUE @EAS-180","Homeowner","EAS-180","","1","arrange","Navigate to the EAS application and open the main navigation menu","","Main navigation menu is displayed","Scenario 2: Non-admin user cannot access the System Switches menu | Given the user is authenticated as a Homeowner user | When the user opens the main navigation menu | Then the Admin option is not accessible or is disabled"
"TC-002","1.2.1","SCN-2","Admin - System Switches - Verify Cross Facility HVAC Switch Is Not Accessible to Non-Admin Users","Minor","FUNCTIONAL","@requirement @functional @EpicAISystemsFUE @EAS-180","Homeowner","EAS-180","","2","act","Attempt to click or navigate to Admin > System Switches","","Click or navigation attempt is registered","Scenario 2: Non-admin user cannot access the System Switches menu | Given the user is authenticated as a Homeowner user | When the user opens the main navigation menu | Then the Admin option is not accessible or is disabled"
"TC-002","1.2.1","SCN-2","Admin - System Switches - Verify Cross Facility HVAC Switch Is Not Accessible to Non-Admin Users","Minor","FUNCTIONAL","@requirement @functional @EpicAISystemsFUE @EAS-180","Homeowner","EAS-180","","3","assert","Verify the Admin menu option is not accessible for the Homeowner user","","Admin menu item is absent from the navigation or is visually disabled ; await expect(adminMenuItem).not.toBeVisible()","Scenario 2: Non-admin user cannot access the System Switches menu | Given the user is authenticated as a Homeowner user | When the user opens the main navigation menu | Then the Admin option is not accessible or is disabled"
```

Note both tests are `@functional` (not `@ui`), even though every step drives a real browser — their subject is a business rule (does the switch persist its new state; is the Admin menu correctly hidden from a Homeowner), not the presentation layer itself. See the [Test Type decision tree](labels.md#test-type--the-decision-tree).

Note: the `examples/` and `references/` CSVs referenced by this skill are
kept current with this label set — copy their Labels patterns freely. Files
under `docs/features/*.csv`, however, are real historical output and may
predate this label set — pre-v2.9 CSVs (`Test Type` value `UI` with a
`@ui` Test Type label on what is actually a business-rule test; `UNIT-BE`/
`UNIT-FE` with `@unit-be`/`@unit-fe`), pre-v2.8 CSVs (`Test Type` value
`Functional` with `@functional`/`@database` Test Type labels — a
different, now-retired meaning of `@functional` than the v2.9 one),
pre-v2.6 CSVs (plural Gate names `@system-switches` etc., `@ui`/
`@functional` combined freely, no Module or Ticket label), the flat
two-label scheme (`@requirement`/`@edge-case` only), the four-label scheme
(adds `@regression`/`@smoke` but no gating-type or assertion-kind labels),
or the oldest role-label scheme (`@ui` as a bare label, role labels like
`@admin`/`@homeowner`). Do not copy Labels from `docs/features/*.csv`.
Re-derive any CSV from the columns + rules above.

---

## Common Mistakes to Avoid

| Mistake | Problem | Correct Approach |
|---------|---------|-----------------|
| Missing `Local Test Case ID` column | Header mismatch; validator fails | First column is `"TC-NNN"` |
| Using role labels (`@admin`, `@homeowner`, etc.) | Not in closed label set | Role context belongs in the User Group column, not Labels |
| `@smoke` or `@regression` that don't match Priority (e.g. `@smoke` on a Major test) | Fails validation | Follow the [Priority → Labels matrix](labels.md#priority--labels-matrix) exactly |
| `@regression`/`@smoke` on an `@edge-case` test | Fails validation | Edge cases never carry priority-driven labels |
| `@functional` and `@api` both present (or any two Test Type labels) | Fails validation — exactly one Test Type is required | Apply the [Test Type decision tree](labels.md#test-type--the-decision-tree) and pick one of `@functional`/`@ui`/`@e2e`/`@api` |
| `@unit-be` or `@unit-fe` used at all | Retired in v2.9 — fails validation. That layer is developer-owned and out of RBST's scope | Re-home as `@api`/`@functional` if a QA-observable surface exists, otherwise drop the test case and record via `not_test_authored_requirements` |
| `Test Type` field set to `"UNIT-BE"`/`"UNIT-FE"` (or the older `Functional`/`Manual`/`Automated`/`Regression`/`Smoke/Sanity`/`Database`) | Retired — fails validation | Use one of `"API"`/`"E2E"`/`"FUNCTIONAL"`/`"UI"` matching the case's Test Type label |
| `Test Type` field does not match the paired Test Type label | Fails validation | The field and label pair 1:1 per `TEST_TYPE_LABEL_TO_XRAY_FIELD` — `@ui` requires `"UI"`, `@api` requires `"API"`, etc. |
| Missing a Module label, or two Module labels present | Fails validation | Exactly one enhancement-code tag (or `@EpicAISystemsCORE`) per test |
| Missing a Ticket label (`@EAS-####`/`@HIVE-####`) | Fails validation | Add at least one Ticket label alongside `Linked Work Item` |
| Gate label (`@system-switch`, etc.) without the matching Sub Module in the title, or vice versa | Fails validation | The label and the title's Sub Module segment must always travel together |
| `@smoke` combined with a Gate label or `@destructive`/`@one-way-door`/`@multi-user` | Fails smoke admission criteria | Keep `@regression` alone instead |
| Putting the ticket key inside the title | Title regex breaks or intent is wrong | The ticket key lives in `Linked Work Item` — not the title. `Verify` in the title outcome is **required** |
| `assert` Step Action not starting with `Verify` | Validator fails | Begin every assert **Step Action** with `Verify`; Step Expected Result must be non-empty (the observable expected state) |
| Separate metadata row per test case | Not how Xray import works | Repeat all 16 columns on every step row |
| Missing quotes on any cell | Import fails | Always quote every value |
| Step numbers starting at 0 | Wrong | Start at `"1"` |
| Unescaped quotes in cell text | CSV breaks | Double them: `""like this""` |
| Blank Step Data column omitted | Wrong column count | Use `""` for empty Step Data |
| Missing blank line between test cases | Test cases merge | Exactly one blank line between groups |
| Two+ blank lines between test cases | Validator fails | Exactly one blank line — no more |
| Blank line inside a group | Validator fails | No blank lines until the group ends |

---

## See also

- [`/.claude/lib/rbst/schemas/test-cases.schema.json`](../../../lib/rbst/schemas/test-cases.schema.json) — JSON Schema for the upstream JSON source that drives this CSV
- [`/.claude/skills/validate-rbst-artifacts/SKILL.md`](../../validate-rbst-artifacts/SKILL.md) — the validator that enforces every rule above
- [`/.claude/lib/rbst/SOURCE.md`](../../../lib/rbst/SOURCE.md) — history of local divergence from the original RBST import
