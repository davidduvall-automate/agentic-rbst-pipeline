# QA Test Case Process

**Version 2.9 — September 2026**

EpicAISystems QA performs Requirement-Based System Testing (RBST). Every test case must trace directly back to a documented requirement expressed as a BDD Gherkin scenario. Test cases are not written from intuition or exploratory observation — they are derived from formal requirement analysis.

---

## Overview

The RBST pipeline flows from business requirement to importable test cases in four traceable layers:

```
Confluence Pitch
    ↓
Gherkin BDD Scenarios   (.GherkinBDD.txt)
    ↓
Requirement Analysis    (.RequirementAnalysis.txt / .json)
    ↓
Test Cases              (.TestCases.csv  →  imported into Xray)
```

A test case with no Gherkin scenario and no Requirement Analysis entry does not meet these standards.

---

## Part 1: Test Case Creation Process

### Phase 1 — Start from Gherkin BDD Scenarios

The authoritative input to test design is a Gherkin BDD scenario. Each scenario describes exactly one user-observable behavior in structured natural language:

```
Scenario N: <Title>
  Given <precondition>
  And   <additional precondition>
  When  <trigger>
  Then  <expected outcome>
  And   <additional expected outcome>
```

Gherkin clauses map directly to the AAA phases used in test steps:

| Gherkin Clause | AAA Phase | Step Action Verbs | Step Expected Result |
|---|---|---|---|
| Given / And / But | **Arrange** | Navigate to, Ensure, Open, Configure, Select | Observable state — do NOT use "Verify" |
| When | **Act** | Click, Send, Drag, Simulate, Mount | State after action — do NOT use "Verify" |
| Then / And (outcome) | **Assert** | **MUST start with "Verify"** | Observable expected state — MUST NOT start with "Verify" |

> Do not write test cases for behaviors that do not have a corresponding Gherkin scenario. If a behavior worth testing is missing from the Gherkin file, add the scenario to the source document first, then derive the test case from it.

---

### Phase 2 — Produce the Requirement Analysis

Before writing test steps, produce a Requirement Analysis that breaks each Gherkin scenario into atomic, testable requirements and assigns each a Test Case ID.

**Structure:**
```
Scenario Name
├── 1.1  Requirement (observable behavior from Then/And clause)
│       └── 1.1.1  Test Case: "Verify <outcome>"
├── 1.2  Requirement
│       └── 1.2.1  Test Case: "Verify <outcome>"
```

**Example** (from `LUI_Language_User_Interface_1_Access_&_Visibility`):
```
Scenario 1: AI chat icon is visible for authorized users
├── 1.1  AI chat icon must be visible in the application toolbar
│       └── 1.1.1  Verify AI chat icon is visible in toolbar
├── 1.2  Icon must render the "mdi-magic-staff" glyph
│       └── 1.2.1  Verify icon renders "mdi-magic-staff"
├── 1.3  Icon tooltip must read "aiAssistant"
│       └── 1.3.1  Verify tooltip "aiAssistant" on hover
```

The Requirement Analysis is produced in **two passes**:

- **Pass 1 — Requirements:** maps each Gherkin scenario to structured requirements (`x.y`) and test case IDs (`x.y.z`). This is the main requirement-based set, labeled `@requirement`.
- **Pass 2 — Edge Cases:** applies the 7 edge case categories (see Phase 3) to generate `EC-N.M` IDs. These extend coverage into failure modes, boundary conditions, and unusual states that the Gherkin scenarios imply but do not explicitly describe. Labeled `@edge-case`.

Both passes are stored in `*.RequirementAnalysis.json` and `*.RequirementAnalysis.txt`. Every test case in the CSV must reference at least one ID from the analysis. Every ID must appear in the CSV.

---

### Phase 3 — Identify Edge Cases

Edge cases are generated during Pass 2 of the Requirement Analysis. They use a separate ID namespace: `EC-N` for a top-level edge case and `EC-N.M` for a sub-case (e.g., EC-1, EC-1.1, EC-1.2, EC-2).

#### 7 Edge Case Categories

| # | Category | What to test |
|---|---|---|
| 1 | **Idempotency** | The same action performed twice produces the same result and does not double-apply side effects |
| 2 | **Empty / Zero State** | The feature behaves correctly when the dataset is empty or a count is zero |
| 3 | **Boundary Values** | Input fields or thresholds tested at minimum, maximum, and just-over/just-under values |
| 4 | **State Transition** | The feature responds correctly when an object transitions between states (active → inactive, etc.) |
| 5 | **Graceful Degradation** | The feature fails safely when a dependency is unavailable, without crashing or showing raw errors |
| 6 | **Invalid Input Combinations** | Multiple fields submitted in combinations that individually pass validation but are invalid together |
| 7 | **Async / Timing** | Race conditions, delayed responses, or concurrent operations that could produce inconsistent state |

#### Writing Edge Case Test Cases

Edge case tests follow the same AAA format, naming convention, and step rules as requirement-based tests. The differences are:

- **ID format:** `EC-N.M` instead of `x.y.z`
- **Category label:** `@edge-case` — never combined with `@requirement`, and never combined with `@regression`/`@smoke` at any priority. Still carries `@functional`/`@ui`/`@e2e`/`@api` (Test Type, exactly one) as normal, and a gating-type label if applicable.
- **Priority:** typically Major or Minor (rarely Critical)
- **Title:** describes the edge condition, not the happy path

```
✅ Service Pool Rates - Verify Idempotent PUT Request Does Not Change State when Called a Second Time
✅ Service Pool Rates - Verify Zero-Rate Definition Rejected when Both Day Rate and Usage Are Zero
✅ Maint. & Repair - Work Orders - Verify Duplicate Work Order Not Created when Submit Is Triggered Twice
❌ Service Pool Rates - Verify Rate Is Created              (happy path — use @requirement)
❌ EAS - Service Pool Rates - Verify Idempotent PUT Request...  (no product-code prefix — belongs in Linked Work Item)
```

---

### Phase 4 — Design the Test Cases

**Default rule:** one Gherkin Scenario → one CSV test case.

Deviate from this default only when the rules below apply.

#### COMBINE when:
- Test Case IDs verify different attributes of the same element in the same state after a single action (e.g., icon visibility + glyph + tooltip)
- Test Case IDs verify sequential UI steps in an uninterrupted workflow
- A boundary/limit test verifies base behavior + min + max — these three act-assert pairs share setup cost and conceptually belong together (Pattern 5, boundary exception to one-Act rule)

#### KEEP SEPARATE when:
- Different user workflows or navigation paths lead to the same outcome
- Different starting states or preconditions (different Given setup = different test case)
- Independent error conditions for separate fields or triggers
- Timing-based or performance scenarios with different durations/thresholds

---

### Phase 5 — Write the Test Steps

Every test case follows the **Arrange-Act-Assert (AAA)** pattern mapped from Gherkin. Apply the six translation rules below when converting scenarios to steps.

#### Rule 1: Navigation is ALWAYS Step 1 and Always Its Own Step

Every test case begins with an `arrange` step that navigates to the module and page under test. Navigation must NEVER be combined with a form action or assertion. If navigating to multiple pages, each navigation is its own step.

```
Template:
  Step 1 (arrange): "Navigate to <Module> > <Page>"
                  → "<Screen> is displayed"

Examples:
  Step 1: "Navigate to Air Conditioning > Air Conditioning Entry"  →  "Air Conditioning Entry screen is displayed"
  Step 1: "Navigate to Admin > System Switches > Air Conditioning"  →  "Admin System Switches Air Conditioning page is displayed"
```

Do NOT include a login step — session context is expressed via the User Group field (default "Admin"), not a step.

#### Rule 2: Collapse multiple Given/And/But preconditions into ONE "Ensure..." step

Do not create a separate test step for each Gherkin Given/And clause. Consolidate all non-navigation, non-identity setup into a single precondition step.

*Example — LUI - AI Chat Icon Is Visible in the Application Toolbar when Main Application Layout Loads:*
```
Gherkin:
  Given the user has the "AI_USE" permission
  And the AI chat feature flag is enabled for the tenant
  And the tenant's company configuration has AI enabled
  When the main application layout loads
  Then the AI chat icon is visible in the application toolbar

Description: "Verifies that the AI chat icon is visible in the application toolbar when the main application layout loads."
Preconditions: "User has the 'AI_USE' permission."

Test steps:
  Step 1: "Navigate to EAS > Home"  →  "EAS home page is displayed"
  Step 2: "Ensure AI chat feature flag is enabled for the tenant and tenant
           company configuration has AI enabled"
          →  "Feature flag and tenant AI configuration are enabled"
  Step 3: "Load the main application layout"
          →  "Main application layout loads successfully"
  Step 4: "Verify AI chat icon is displayed in the application toolbar"
          →  "AI chat icon is visible in the application toolbar ; await expect(chatIcon).toBeVisible()"
```

> The `"AI_USE"` permission clause is **intentionally absent** from Step 2 — permission/identity clauses are never a step, collapsed or otherwise. See [Preconditions: Field vs. Arrange Steps](#preconditions-field-vs-arrange-steps) below for the full rule.

> **Exception:** If preconditions are independently observable actions (navigate to X, select Y), keep them as separate steps. Config/UI-state flags = collapse into an Ensure step. Permission/identity clauses = NEVER a step, under any circumstance (see below). Navigation/selection actions = keep separate.

#### Rule 3: When clause → exactly ONE action step

The When clause maps to one step with an imperative verb.

```
"Click the AI chat icon in the toolbar"  →  "AI chat icon is clicked"
```

#### Rule 4: Then/And outcomes → one observation step per verifiable aspect

Each distinct observable outcome becomes its own step to allow individual pass/fail marking per assertion.

```
Full Gherkin Scenario:
  Scenario 2: AI chat window opens and displays drawer components
    Given the user is on the EAS home page
    And the AI chat window is closed
    When the user clicks the AI chat icon in the toolbar
    Then the AI chat window opens as a right-side navigation drawer
    And the drawer header shows "New Chat"
    And a message input area is displayed at the bottom

Full step mapping:
  Step 1 (Arrange): "Navigate to EAS > Home"
                    →  "EAS home page is displayed"
  Step 2 (Arrange): "Ensure the AI chat window is closed"
                    →  "AI chat window is closed"
  Step 3 (Act):     "Click the AI chat icon in the toolbar"
                    →  "AI chat icon is clicked"
  Step 4 (Assert):  "Verify AI chat window opens as a right-side navigation drawer"
                    →  "AI chat window is open as a right-side navigation drawer ; await expect(chatDrawer).toBeVisible()"
  Step 5 (Assert):  'Verify drawer header displays the title "New Chat"'
                    →  'Drawer header displays "New Chat" ; await expect(drawerHeader).toHaveText("New Chat")'
  Step 6 (Assert):  "Verify message input area is displayed at the bottom of the drawer"
                    →  "Message input area is visible at the bottom of the drawer ; await expect(messageInput).toBeVisible()"
```

#### Rule 5: Preserve exact Gherkin terminology verbatim

Permission strings, icon identifiers, UI text, and config keys must appear word-for-word in test steps. This preserves traceability from requirement to test execution and future automation.

> Preserve: `"AI_USE"`, `"mdi-magic-staff"`, `"New Chat"`, `"aiAssistant"`, `"reconnectionAttempts"`, `"Connection lost"`

#### Rule 6: Three types of test data require different handling

All test data values go in the Step Data column as bracketed `SCREAMING_SNAKE_CASE` placeholders. Never hardcode IDs or values. But the two categories have different rules:

**Type 1 — Input data** (entered or selected by the tester during execution):
Data the tester provides: form field values, quantities, text, dropdown selections. Use a plain `[PLACEHOLDER_NAME]`. No Preconditions entry needed.

```
✅ Step Action: "Enter [FUEL_QUANTITY] in the Quantity field"
   Step Data:   "[FUEL_QUANTITY]"
✅ Step Action: "Select [ASSET_ID] from the dropdown"
   Step Data:   "[ASSET_ID]"
```

**Type 2 — Seeded server data** (records that must pre-exist in the environment):
Records that the test cannot create itself and must already be in the database (e.g., an open work order, a seeded asset, a pre-configured billing rule). Use the `[SEEDED_XXX]` naming prefix in Step Data AND declare the dependency in the Preconditions field.

```
✅ Preconditions: "[SEEDED_WO_ID] is an open work order in the system."
   Step Action:   "Open [SEEDED_WO_ID] from the Work Orders list"
   Step Data:     "[SEEDED_WO_ID]"

❌ Preconditions: (empty) — seeded data with no precondition declaration
   Step Action:   "Open Work Order WO-1234" ← hardcoded; missing seed declaration
```

**Type 3 — Test-created data** (created via UI during the test itself):
If the required data CAN be set up via UI actions, create it in numbered Arrange steps at the start of the test. Add a teardown step at the end to delete or reset it. Do NOT put this in Preconditions — Preconditions is for external/uncontrollable dependencies and identity facts (permissions/role) only.

---

#### Test Case Patterns

Use the pattern that matches the scenario being tested.

---

**Pattern 1: Component Verification**
Use when multiple related UI elements need static verification.

*Example — LUI - AI Chat Icon Is Visible with Correct Appearance and Tooltip when Main Application Layout Loads:*
```
Description: "Verifies that the AI chat icon is visible in the application toolbar with the correct icon glyph and tooltip text."
Preconditions: "User has the 'AI_USE' permission; AI chat feature flag is enabled for
                 the tenant; tenant's company configuration has AI enabled."

Step 1: Navigate to EAS > Home              →  EAS home page is displayed
Step 2: Observe the application toolbar          →  Application toolbar is rendered and visible
Step 3: Verify AI chat icon is displayed         →  AI chat icon is visible in the
        in the application toolbar                   application toolbar ; await expect(chatIcon).toBeVisible()
Step 4: Verify icon renders the magic-staff      →  Icon renders the "mdi-magic-staff" glyph
        ("mdi-magic-staff") icon                      ; await expect(chatIcon.locator('.mdi-magic-staff')).toBeVisible()
Step 5: Hover cursor over the AI chat icon       →  Cursor is hovering over the AI chat icon
Step 6: Verify the tooltip displays              →  Tooltip "aiAssistant" is displayed
        "aiAssistant"                                  ; await expect(chatIcon).toHaveAttribute('title', 'aiAssistant')
```

---

**Pattern 2: User Action Workflow**
Use when a user performs an action with one or more expected outcomes.

*Example — LUI - AI Chat Window Opens and Displays Drawer Components when Icon Is Clicked:*
```
Description: "Verifies that clicking the AI chat icon opens the chat window as a right-side drawer with the expected header, prompts, and input area."
Preconditions: [None]

Step 1: Navigate to EAS > Home              →  EAS home page is displayed
Step 2: Ensure the AI chat window is closed      →  AI chat window is closed
Step 3: Click the AI chat icon in the toolbar    →  AI chat icon is clicked
Step 4: Verify AI chat window opens as a         →  AI chat window is open as a right-side
        right-side navigation drawer                 navigation drawer ; await expect(chatDrawer).toBeVisible()
Step 5: Verify drawer header displays "New Chat" →  Drawer header displays "New Chat" ; await expect(drawerHeader).toHaveText('New Chat')
Step 6: Verify suggested prompt buttons are      →  Suggested prompt buttons are visible
        displayed in the empty state                 in the empty state ; await expect(promptButtons).toBeVisible()
Step 7: Verify message input area is displayed   →  Message input area is visible at the
        at the bottom of the drawer                  bottom of the drawer ; await expect(messageInput).toBeVisible()
```

---

**Pattern 3: Negative / Access-Restricted**
Use when testing that a feature or element is NOT visible or NOT accessible.

*Example — LUI - AI Chat Icon Is Not Visible when Main Application Layout Loads:*
```
Description: "Verifies that the AI chat icon is hidden from the application toolbar for a user without the AI_USE permission."
Preconditions: "User lacks the 'AI_USE' permission."

Step 1: Navigate to EAS > Home              →  EAS home page is displayed
Step 2: Verify AI chat icon is not displayed     →  AI chat icon is not visible in the
        in the application toolbar                   application toolbar ; await expect(chatIcon).not.toBeVisible()
```

---

**Pattern 4: Error State / Recovery**
Use when testing error conditions or validation behavior.

*Example — LUI - Connection Lost Error Is Shown and State Is Cleared when WebSocket Disconnects Mid-Request:*
```
Description: "Verifies that a WebSocket disconnect during an active AI chat request shows a connection-lost error and clears all in-progress loading/streaming state."
Preconditions: [None]

Step 1: Navigate to EAS > Home              →  EAS home page is displayed
Step 2: Open the AI chat window                  →  AI chat window is open
Step 3: Send a message to the AI assistant       →  Message is sent and the client enters
                                                     the loading/streaming state
Step 4: While the response is in flight,         →  WebSocket connection is lost during
        simulate a WebSocket disconnect               the active request
        via browser dev tools
Step 5: Verify error message "Connection lost"   →  Error message "Connection lost" is visible ; await expect(errorBanner).toBeVisible()
        is displayed in the chat window
Step 6: Verify loading state is cleared          →  Loading indicator is not visible ; await expect(loadingSpinner).not.toBeVisible()
        (spinner/loading UI no longer visible)
Step 7: Verify streaming content is cleared      →  Streaming content area is empty ; await expect(streamingContent).toBeEmpty()
Step 8: Verify thinking narrative is cleared     →  Thinking narrative area is empty ; await expect(thinkingNarrative).toBeEmpty()
```

---

**Pattern 5: Boundary / Limit Enforcement**
Use when a requirement specifies a minimum, maximum, retry count, or enforced threshold. Combines base behavior + lower bound + upper bound into one test. This is a **documented exception to the one-Act rule**.

*Example — LUI - AI Chat Window Width Is Clamped at Min and Max Boundaries when Resize Handle Is Dragged:*
```
Description: "Verifies that dragging the AI chat drawer's resize handle clamps its width at the configured minimum and maximum boundaries."
Preconditions: [None]

Step 1: Navigate to EAS > Home              →  EAS home page is displayed
Step 2: Open the AI chat window                  →  AI chat window is open as a right-side
                                                     navigation drawer
Step 3: Drag the left edge resize handle         →  Resize handle drag completes within
        inward and outward within the                the allowed range
        allowed range
Step 4: Verify drawer width adjusts based        →  Drawer width changes in proportion to
        on the drag distance                         the drag distance ; await expect(chatDrawer).toHaveCSS('width', '420px')
Step 5: Drag the resize handle beyond the        →  Resize handle drag exceeds the
        minimum allowed width                        minimum boundary
Step 6: Verify drawer width stops at the         →  Drawer width is clamped at the
        enforced minimum                             enforced minimum ; await expect(chatDrawer).toHaveCSS('width', '320px')
Step 7: Drag the resize handle beyond the        →  Resize handle drag exceeds the
        maximum allowed width                        maximum boundary
Step 8: Verify drawer width stops at the         →  Drawer width is clamped at the
        enforced maximum                             enforced maximum ; await expect(chatDrawer).toHaveCSS('width', '640px')
```

---

**Pattern 6: Multi-Step Wizard / Navigation Preservation**
Use when testing sequential wizard flows where each step must preserve state.

*Example — LUI - Onboarding Step Answers Are Preserved when Navigating Back and Forward Between Steps:*
```
Description: "Verifies that previously selected onboarding answers are preserved when navigating back and forward between onboarding steps."
Preconditions: [None]

Step 1: Navigate to EAS > Home              →  EAS home page is displayed
Step 2: Open the AI chat window and ensure       →  Onboarding is on step 2 of 4 with
        the onboarding panel is on step 2 of 4       previously selected answers
        with answers provided for steps 1 and 2
Step 3: Click "Back" on the onboarding panel     →  Panel navigates from step 2 to step 1
Step 4: Verify panel shows step 1                →  Onboarding panel displays step 1 ; await expect(onboardingPanel).toContainText('Step 1 of 4')
Step 5: Verify previously selected answers       →  Step 1 answers are populated with the
        for step 1 are preserved                     previously selected values ; await expect(step1AnswerField).toHaveValue('[PREVIOUS_ANSWER]')
Step 6: Click "Continue" to return to step 2     →  Panel navigates from step 1 back to step 2
Step 7: Verify panel shows step 2                →  Onboarding panel displays step 2 ; await expect(onboardingPanel).toContainText('Step 2 of 4')
Step 8: Verify previously selected answers       →  Step 2 answers are populated with the
        for step 2 are preserved                     previously selected values ; await expect(step2AnswerField).toHaveValue('[PREVIOUS_ANSWER]')
```

---

**Pattern 7: Edge Case**
Use for any test case derived from Pass 2 of the Requirement Analysis (`EC-N.M` IDs). Follows the same AAA structure as requirement-based tests but labels `@edge-case` instead of `@requirement`.

*Example — DataBeat FSS Metric Ingestion - Verify Metric Definition State Is Unchanged when Same PUT Request Is Sent Twice:*
```
Description: "Verifies that sending an identical PUT request twice does not change the metric definition's state (idempotency)."
Preconditions: "[SEEDED_METRIC_DEF] is a valid metric definition already created via PUT."

Step 1: Navigate to Admin > DataBeat FSS        →  FSS Metrics admin page is displayed
        Metrics
Step 2: Send the identical PUT request a         →  Second PUT request is sent
        second time with the same payload
        Data: [SEEDED_METRIC_DEF]
Step 3: Verify the response status is            →  Response status is 200 or 201 ; await expect(responseStatus).toHaveText('200')
        200 or 201
Step 4: Verify the metric definition state       →  Metric definition fields are identical
        is unchanged after the second call           to the state after the first PUT ; await expect(metricDefinitionResponse).toEqual(firstPutResponse)
```

---

#### Handling Ambiguous Rejection Signals

When a Gherkin `Then` clause describes a system block ("the form does not allow the transaction to post") without specifying the observable signal (toast, inline message, disabled button), do not fabricate a specific message.

**If the pitch specifies the signal** — use it verbatim:
```
→ "Verify inline validation message 'Quantity must be greater than zero' appears below the Quantity field"
```

**If the pitch is silent** — assert at the level you can observe and note the gap:
```
→ "Verify the transaction does not post and a validation error is visible"
```
Then add to `RequirementAnalysis` Notes:
```
"Assumption: exact validation message text not specified in source pitch.
 Asserted at 'validation error visible' level. Confirm message copy with
 product before automation."
```

> Never write "Verify the form does not allow the transaction to post" — this describes internal system logic, not anything a tester can observe.

---

### Phase 6 — Populate Xray Fields

The following fields are required on every Xray test case. Fields marked `*` are mandatory and will be rejected at review if missing or inaccurate.

#### Summary `*`
The test case title. See [Naming Convention](#naming-convention-mandatory) for the mandatory format.

```
✅ LUI - Verify Chat Launcher Icon Hidden for User Without AI_USE Permission
✅ LUI - Access & Visibility - Verify Chat Launcher Icon Hidden for User Without AI_USE Permission
❌ EAS - LUI - Verify Chat Launcher Icon Hidden    (product-code prefix must NOT appear)
❌ LUI - Chat Launcher Icon Hidden                   (missing "Verify" prefix in outcome)
❌ Verify WebSocket Connection                       (missing Module Name)
❌ LUI WebSocket Test                                (missing separator)
```

#### Description `*`
1–2 sentences stating what the test verifies and any regression context (e.g. the ticket or defect this test guards against).

Do NOT use Description as a preconditions dump. Required state that can be set up via UI actions belongs in the Arrange steps or the Preconditions field — not here. Use Preconditions only for truly external or uncontrollable state (e.g. a licensed module being enabled, a third-party integration being live).

#### Preconditions
Declare ONLY external or uncontrollable state that cannot be set up via UI steps. Two valid use cases:
- Seeded server records: `"[SEEDED_XXX] is <required state>."`
- Licensed module / third-party integration being enabled

```
✅ "[SEEDED_WO_ID] is an open work order assigned to [SEEDED_ASSET_ID]."
✅ "AI chat feature flag is enabled for the tenant."
✅ "User lacks the 'AI_USE' permission."
❌ "Create a new home" — this can be done via UI; belongs in Arrange steps
```

#### Steps `*`
Written following the AAA pattern and translation rules above. Every step has a Step Action and a Step Expected Result. Every assert Step Action begins with "Verify". Every assert Step Expected Result is a non-empty observable state (must NOT begin with "Verify").

#### Priority `*`

| Value | When to use |
|---|---|
| **Blocker** | Would prevent testing from beginning if failing |
| **Critical** | Blocks further QA if failing; blocks the release |
| **Major** | Core feature failure; blocks the release but doesn't prevent testing other areas |
| **Minor** | Fails in isolation; release impact evaluated case by case |
| **Trivial** | Edge case; rarely blocks a release |

#### Test Type `*`
One of **`API`**, **`E2E`**, **`FUNCTIONAL`**, **`UI`** (v2.9), paired 1:1 with the case's Test Type label (`@api` / `@e2e` / `@functional` / `@ui` — see [Label Conventions](#label-conventions)). `@functional` (CSV `FUNCTIONAL`) is the **default** — it covers a business rule from the acceptance criteria regardless of whether the test is driven manually or via Playwright. The pairing is enforced by `@validate-rbst-artifacts` — a mismatch between the field and the label is a hard error.

Retired v2.9: `UNIT-BE`, `UNIT-FE` — that layer (unit/component/contract/integration/database testing) is developer-owned and out of RBST's scope. Retired v2.8 and never reinstated: `Manual`, `Automated`, `Regression`, `Smoke/Sanity`, `Cucumber`, `Database`. This field never encodes regression/smoke status — that classification is expressed instead via the Priority-driven `@regression`/`@smoke` [Labels](#label-conventions).

#### Linked Work Item
Test case → feature ticket traceability is established at the Test Set and Test Execution level (see [Traceability](#material-4-traceability-and-jira-links)), not per individual test case. Do not add a separate issue link from each test case to the feature ticket — it is redundant and creates noise.

#### Labels
Use the closed RBST label set (see [Label Conventions](#label-conventions)). One category label (`@requirement` or `@edge-case`) plus, for `@requirement` cases, `@regression`/`@smoke` driven by Priority; plus exactly one Test Type label (`@functional`/`@ui`/`@e2e`/`@api` — v2.9; retired `@unit-be`, `@unit-fe`) paired 1:1 with the CSV `Test Type` field value; plus exactly one Module label (an enhancement-code tag or `@EpicAISystemsCORE`); plus at least one Ticket label (`@EAS-####`/`@HIVE-####`); plus, when applicable, one Gate label paired with a matching Sub Module in the title. No other labels allowed.

#### Automated
Check this field **only after** the test has been fully automated in the test automation suite and added to CI Pipeline. When creating test cases, leave this field blank.

---

## Part 2: Test Case Conventions

### Naming Convention (Mandatory)

All test case titles follow one of three templates (2-, 3-, or 4-part). The Jira project key (`EAS-XXXX`) lives in the Linked Work Item column, NOT in the title.

```
Standard (single user story, no sub-hierarchy):
  [Module Name] - [Expected Outcome] when [Action/Scenario]

Sub-module-scoped (GherkinBDD has section headers or distinct sub-modules):
  [Module Name] - [Sub Module] - [Expected Outcome] when [Action/Scenario]

Sub-section-scoped (the Sub Module has a further distinct sub-area):
  [Module Name] - [Sub Module] - [Sub Section] - [Expected Outcome] when [Action/Scenario]
```

| Component | Description | Example |
|---|---|---|
| **Module Name** | Functional area from pitch filename or the full module slug | `LUI`, `Work Orders`, `DataBeat FSS Metric Ingestion` |
| **Sub Module** | *(optional)* A GherkinBDD section heading or a functional sub-module. Preserve spaces and `&` exactly. | `Access & Visibility`, `Session Management`, `Work Orders`, `Material Requests`, `Repair Maintenance` |
| **Sub Section** | *(optional, only when Sub Module is also present)* A further distinct sub-area within the Sub Module. NOT always applicable — most tests stop at Sub Module. Preserve spaces and `&` exactly. | `Cost Estimates`, `Centralized Material`, `Customer`, `Planned Work Maintenance` |
| **Expected Outcome** | The observable result. **Must begin with `Verify`** followed by a capital letter and a declarative noun phrase. | `Verify AI Chat Icon Hidden for Unauthorized User`, `Verify New Metric Definition Is Saved via Upsert` |
| **Action / Scenario** | *(optional)* The specific condition or trigger. Omit when the outcome is already self-describing. | `when Feature Flag Is Disabled`, `when Mandatory Fields Are Empty` |

**Derivation rules:**
- Module Name is derived from the source pitch filename prefix. e.g., `LUI_Language_User_Interface.Pitch.txt` → module name `"LUI"`
- Sub Module is included when the GherkinBDD contains named section headings (`# ─── Section Name ───`) OR when the feature covers distinct functional sub-modules. For single-focus pitches with no section split, omit this tier (use the 2-part template).
- Sub Section is included ONLY when the Sub Module itself splits into a further distinct, named sub-area (e.g., Work Orders → Planned Work Maintenance; Materials → Centralized Material). It is optional and NOT always applicable — do not invent one just to fill the slot. But if a genuinely distinguishing Sub Section already exists, do NOT strip it out just to force a shorter title — a correct 4-part title is not a naming violation.
- **Gating Sub Module:** when a test carries a Gate label (`@system-switch`, `@enhancement-code`, `@feature-flag`, or `@user-permission` — see [Label Conventions](#label-conventions)), the Sub Module tier is the matching canonical string (`System Switches`, `Enhancement Codes`, `Feature Flags`, or `User Permissions`), nested under the feature's own Module Name — e.g. `Air Conditioning Entry - System Switches - <Outcome>` — replacing a more specific sub-module name so all tests governed by that switch/code/flag/permission group together regardless of feature.
- The `when [Action/Scenario]` suffix is optional when the outcome is already self-describing.
- Validator regex: `^(\[[^\]]+\] )?[^-]+ - ([^-]+ - )?([^-]+ - )?Verify [A-Z]` (2-, 3-, or 4-part; the outcome segment MUST begin with the literal `Verify` followed by a capital letter; the leading `[KEY]` group is a legacy-only exception for HIVE regression guards). Canonical source: `rbst.enums.TITLE_RE_PATTERN` — import it, never re-quote it.
- **NEVER** include a product-code prefix (`EAS - `, `BP - `, etc.)

**Examples:**
```
✅ LUI - Verify AI Chat Icon Visibility, Appearance, and Tooltip for Authorized User
✅ LUI - Verify AI Chat Icon Hidden When Feature Flag Is Disabled
✅ LUI - Access & Visibility - Verify AI Chat Icon Is Visible and Styled for Authorized User   (3-part, Sub Module)
✅ LUI - Session Management - Verify Session Is Cleared When User Logs Out             (3-part, Sub Module)
✅ Maint. & Repair - Work Orders - Verify Work Order Created with Required Fields       (3-part, Sub Module)
✅ Repair - Repair Maintenance - Cost Estimates - Verify Estimated Labor Cost Is Displayed and Included in the Repair Total   (4-part, Sub Module + Sub Section)
✅ Air Conditioning Entry - System Switches - Verify Cross Facility HVAC Switch Is Toggleable by Admin User   (Sub Module = @system-switch Gate label)
✅ Material Management - Parts - Centralized Material - Verify Renumbering a Material in a Non-Master Facility Succeeds When the New Number Is Unique Across All Facilities   (4-part)
✅ Material Management - Part Requests - Verify Pending Request Visible After Submission from WO Line
✅ DataBeat FSS Metric Ingestion - Verify New Metric Definition Is Saved via Admin Upsert Endpoint

❌ Verify AI Chat Icon Visibility                      (missing Module Name)
❌ EAS - LUI - Verify AI Chat Icon Visibility         (product-code prefix must NOT appear)
❌ LUI Verify AI Chat Icon Visibility                  (missing separator)
❌ LUI - AI Chat Icon Visibility                       (missing "Verify" prefix in outcome)
❌ lui - Verify AI Chat Icon Visibility                (Module Name must be TitleCase)
```

---

### Step Writing Rules (Mandatory)

These rules apply to every step in every test case.

1. Every assert **Step Action** MUST begin with `"Verify"`.
2. Every assert **Step Expected Result** MUST be a non-empty, observable state. It must NOT begin with `"Verify"`.
3. **Navigation is ALWAYS its own step** — never combine a Navigate action with a form action or assertion in the same step.
4. **Playwright assertions** (`` `; await expect(...)` ``) go ONLY on Verify steps — never on navigate or action/arrange steps. They apply to `@functional`, `@ui`, and `@e2e` tests — all three drive a real browser, even though `@functional` describes the test's business-rule *intent* rather than its mechanism. For `@api` tests, Playwright assertions are **not** appended — those tests assert through a raw API/network response instead of the DOM.
5. Assert-step results **SHOULD** end with `` `; await expect(locator).<matcher>()` `` to prime the test for future automation — on `@functional`, `@ui`, and `@e2e` tests. For `@api` tests, the expected result is the natural-language observable state only (e.g. "HTTP 400 is returned").
6. Test data values in Step Data MUST use bracketed `SCREAMING_SNAKE_CASE` placeholders. Three categories — use the correct one:
   - Input data (entered/selected during the test): `[PLACEHOLDER_NAME]` — no Preconditions entry needed
   - Seeded server data (must pre-exist in the environment): `[SEEDED_XXX]` — MUST be declared in Preconditions
7. **No conditional steps** ("if X exists, do Y") — use the Preconditions field or an Arrange step to guarantee the required state before the test begins.
8. **If the test creates data**, include a teardown step to delete or reset it — this keeps the test Repeatable and Independent across runs.
9. **Act step expected results MUST be specific** — never use a generic placeholder like "The action is performed and the resulting state is available for inspection." State the concrete observable outcome of the act (e.g. "The Inventory action catalog is compiled with inventory.parts.update_metadata present", "The Data transaction rolls back after a later operation fails").
10. **Act steps MUST describe an actionable user/tester operation** — not a system behavior description. "The Data transaction rolls back" is a system behavior; "Submit an Apply request that triggers a service validation failure" is an actionable step. The system behavior belongs in the Step Expected Result.
11. **Meta-statements and commentary are NOT assert steps** — instructions like "Use the Workflow grid filter for Ron360 Actions to isolate LUI operations" or "Verified through backend fault injection, not by disconnecting SQL" are not verifiable system behaviors. Move them to the act step's Step Data (as a semicolon-separated note) or to Preconditions, and remove the assert step entirely. An assert step must verify an observable system state, not instruct the tester.
12. **Assert step actions should use sentence case after "Verify"** — write "Verify the operation is completed" not "Verify The Operation Is Completed" or "Verify Operation is completed." Proper nouns (Material Metadata, Ron360, Agent Operations, PRs) retain their capitalization.

**Verify step examples:**
```
✅ Step Action:          "Verify the response status is 200 or 201"
   Step Expected Result: "Response status is 200 or 201 ; await expect(responseStatus).toHaveText('200')"

✅ Step Action:          "Verify error message 'Connection lost' is displayed"
   Step Expected Result: "Error message 'Connection lost' is visible ; await expect(errorBanner).toBeVisible()"

❌ Step Action:   "Observe the chat window"              ← old format, wrong
   Step Expected: "Verify AI chat window opens..."       ← Verify must be in Step Action

✅ Step Action:   "Verify AI chat window opens as a right-side navigation drawer"
   Step Expected: "AI chat window is open as a right-side navigation drawer ; await expect(chatDrawer).toBeVisible()"
```

---

### Preconditions: Field vs. Arrange Steps

Every test case needs certain state to be true before its Act step runs. There are exactly two legitimate homes for that state, and every fact goes in **exactly one** of them — **never** the Description field, and **never both at once**. This is the decision framework for choosing between them. (See [Rule 6](#rule-6-three-types-of-test-data-require-different-handling) above for the `[SEEDED_XXX]` / `[PLACEHOLDER_NAME]` data-naming mechanics — this section covers the broader question of *any* precondition, not just test data.)

**The rule:** Can the test establish this state itself, through ordinary UI/API actions *within the workflow under test*, quickly and reliably?
- **Yes** → **Arrange step** (Test Steps, step 2 onward)
- **No** (external, uncontrollable, or must pre-exist) → **Preconditions field**

**No exceptions for identity facts:** Any fact about *who the test account is* — permissions held or missing, role/group membership — is **always** Preconditions, **never** an Arrange step, with no exceptions. This holds even if some other, unrelated part of the app (e.g. a Users & Roles admin screen) could technically change it — that screen is a different workflow from the one under test, and the test account's identity must already be correct before the test begins, not established mid-test. The default persona's permissions are implied by the User Group field; only a *deviation* from that default (a permission the role would normally have but shouldn't for this test, or vice versa) needs an explicit Preconditions sentence. See [User Group Conventions](#user-group-conventions) below.

| | Preconditions field | Arrange step |
|---|---|---|
| Use when | State the test cannot create itself, OR any identity fact (permissions/role) | State the test CAN create itself via UI/API within the workflow under test |
| Examples | Seeded server records, missing/held permissions, tenant config with no in-app toggle | Creating a record, opening/closing a panel, toggling an in-app config switch |
| Placement | CSV column 10 (`Preconditions`) / Xray Preconditions field | Step 2+ of Test Steps, after the mandatory Navigate step |
| Cleanup | N/A — nothing was created | MUST add a teardown step if data was created or a switch was toggled (Trait #3 Repeatable) |

> Description is **never** used for either of these — it stays 1–2 sentences on what the test verifies.

**Examples — belongs in Preconditions field:**

**1. Seeded data** — the test cannot fabricate this history itself. An "open work order" implies a lifecycle (created, approved, assigned, possibly with existing line items) that's slow and redundant to rebuild inside every test that needs one.

*Example — Work Orders - Work Order Details Are Displayed When Opened from the List:*
```
Description: "Verifies that opening an existing work order from the Work Orders list displays its correct details, including the assigned asset."
Preconditions: "[SEEDED_WO_ID] is an open work order assigned to [SEEDED_ASSET_ID]."

Step 1: Navigate to Work Orders > Work Orders List      →  Work Orders list is displayed
Step 2: Open [SEEDED_WO_ID] from the list                →  Work order detail page loads
Step 3: Verify work order details match [SEEDED_WO_ID]   →  Displayed details match the
        and [SEEDED_ASSET_ID]                                 seeded record ; await expect(workOrderDetail).toContainText('[SEEDED_WO_ID]')
```

**2. Negative permission state** — the ABSENCE of a permission is part of the test account's identity, not an action the test performs. Removing the permission as a step would test permission-*revocation*, not access-restriction.

*Example — LUI - AI Chat Icon Is Not Visible when Main Application Layout Loads:*
```
Description: "Verifies that the AI chat icon is hidden from the application toolbar for a user without the AI_USE permission."
Preconditions: "User lacks the 'AI_USE' permission."

Step 1: Navigate to EAS > Home               →  EAS home page is displayed
Step 2: Verify AI chat icon is not displayed      →  AI chat icon is not visible in the
        in the application toolbar                    application toolbar ; await expect(chatIcon).not.toBeVisible()
```

**3. Uncontrollable tenant/infra config** — flipping this flag requires backend/support/LaunchDarkly access; there's no in-app screen the tester's role can use to toggle it, so no Ensure step is possible at all.

*Example — LUI - AI Chat Icon Is Visible with Correct Appearance and Tooltip when Main Application Layout Loads:*
```
Description: "Verifies that the AI chat icon is visible in the application toolbar when AI chat is already enabled for the tenant via LaunchDarkly."
Preconditions: "AI chat is enabled for the tenant via the LaunchDarkly 'ai-chat-enabled' flag."

Step 1: Navigate to EAS > Home               →  EAS home page is displayed
Step 2: Verify AI chat icon is displayed in the   →  AI chat icon is visible in the
        application toolbar                            application toolbar ; await expect(chatIcon).toBeVisible()
```

**Examples — belongs in an Arrange step:**

**1. Test-created data, buildable via normal UI actions** — an empty New Work Order form is reachable through a normal in-app action, so the test builds the record itself and tears it down at the end, instead of declaring it as a Precondition.

*Example — Maint. & Repair - Work Orders - Work Order Created with Required Fields:*
```
Description: "Verifies that a new work order is created successfully when all required fields are completed and submitted."
Preconditions: [None]

Step 1 (arrange):  Navigate to Work Orders > New Work Order     →  New Work Order screen is displayed
Step 2 (arrange):  Ensure required fields are empty             →  Required fields are empty
Step 3 (act):      Fill required fields and submit              →  Work order is submitted
Step 4 (assert):   Verify work order is created                 →  Work order appears in the list ; await expect(workOrderRow).toBeVisible()
Step 5 (teardown): Delete the created work order                →  Work order no longer exists in the list
```

**2. In-app config, changeable within the same workflow under test** — the grid density setting lives on the same page as the workflow under test and is changed via a menu the tester's role can always reach, so the test sets it up itself and resets it afterward, instead of declaring it as a Precondition. *(Constructed for this doc, not pulled from a real test case — see the checklist below for why identity facts like TC-005's permission state can never use this pattern.)*

*Example — Homes - Asset Search - Compact Density Reduces Row Height in the Home Grid:*
```
Description: "Verifies that selecting Compact density reduces row height in the Asset Search grid."
Preconditions: [None]

Step 1 (arrange):  Navigate to Homes > Asset Search                     →  Asset Search grid is displayed with Comfortable row height
Step 2 (arrange):  Ensure grid density is set to Comfortable in the        →  Grid density is set to Comfortable
                    grid's Density menu
Step 3 (act):      Select "Compact" from the grid's Density menu           →  Grid re-renders with Compact density
Step 4 (assert):   Verify row height is reduced compared to Comfortable    →  Row height is reduced ; await expect(row).toHaveCSS('height', '32px')
Step 5 (teardown): Reset grid density to Comfortable                       →  Grid density is reset to Comfortable
```

**No overlap, by design:** every fact belongs in exactly one place, never both. A permission/identity fact never also gets a matching Ensure step (Preconditions list, Example 2 above). An in-app-toggleable config fact never also gets a Preconditions sentence declaring it (Preconditions stays `[None]` above). If you find a real test case declaring the same fact in both places — like `EAS-3814` `TC-005`'s permission check — that's an authoring inconsistency to fix in the test case, not a pattern to copy.

**Example — mixed case: Preconditions and Arrange together.** Every example above is "pure" — either everything belongs in Preconditions or everything belongs in Arrange. Real scenarios often mix both; each fact is still classified independently, and mixing them in one test case does not change the rule for any individual fact.

*Example — LUI - Full Message History Is Displayed when a Prior Conversation Is Resumed from Chat History:*
```
Gherkin:
  Given the user has the "AI_USE" permission
  And a prior conversation "[SEEDED_CONVERSATION_ID]" exists in the user's chat history with prior messages
  And the AI chat window is closed
  When the user opens the AI chat window and selects "[SEEDED_CONVERSATION_ID]" from chat history
  Then the full message history of that conversation is displayed in the chat window

Description: "Verifies that selecting a prior conversation from chat history reopens it with its full message history displayed in the AI chat window."
Preconditions: "User has the 'AI_USE' permission. [SEEDED_CONVERSATION_ID] is a prior conversation that already exists in the user's chat history with prior messages."

Step 1 (arrange): Navigate to EAS > Home                                  →  EAS home page is displayed
Step 2 (arrange): Ensure the AI chat window is closed                          →  AI chat window is closed
Step 3 (act):     Open the AI chat window and select [SEEDED_CONVERSATION_ID]  →  Conversation [SEEDED_CONVERSATION_ID] is selected
                   from chat history
Step 4 (assert):  Verify the full message history of                         →  Full message history for [SEEDED_CONVERSATION_ID] is displayed ; await expect(chatMessageList).toContainText('[SEEDED_CONVERSATION_ID]')
                   [SEEDED_CONVERSATION_ID] is displayed in the chat window
```

**Why each fact landed where it did:**
- `"AI_USE"` permission — identity fact, always Preconditions, never a step, even though two other facts in this same test DO become steps.
- `[SEEDED_CONVERSATION_ID]` — Type 2 seeded data (Rule 6) → Preconditions and Step Data wherever referenced; cannot be built fresh mid-test.
- `"AI chat window is closed"` — pure UI state, one click to establish → Arrange step, deliberately not in Preconditions.

**Checklist:**
- [ ] Description field contains zero setup/state language
- [ ] Preconditions field lists only state the test cannot create — seeded `[SEEDED_XXX]` records, external/tenant config, AND any permission/role/identity fact, with no exceptions for the latter
- [ ] No permission/role/identity fact is ever restated as an Arrange/Ensure step
- [ ] Anything the test CAN create within the workflow under test is an Arrange step, with a teardown step if it creates data or toggles a switch
- [ ] No conditional steps ("if X exists...") papering over a missing precondition decision

---

### Label Conventions

Labels are set on every test case in the Xray Labels field. The label set is **CLOSED (v2.9)** — seven dimensions in total: six fully-enumerable ones, plus one pattern-validated dimension (Ticket), all stacking on the same test case: Category (exactly one), Priority-driven (0-2), Test Type (exactly one), Gate (0-1), Module (exactly one), Ticket (1+), and Architectural (0+, optional).

| Label | Dimension | When to use |
|---|---|---|
| `@requirement` | Category | Every RBST-authored test case. Shows the test traces to a specific Acceptance Criterion / Gherkin scenario from the Requirement Analysis. |
| `@edge-case` | Category | Every edge-case test case. Shows the test was added as extra coverage beyond the ACs (Pass 2 of Requirement Analysis). Edge cases do NOT also get `@requirement`, and NEVER get `@regression`/`@smoke`, regardless of priority. |
| `@regression` | Priority-driven | `@requirement` cases only, driven by Priority — never hand-picked. Required on `Blocker`, `Critical`, and `Major`. |
| `@smoke` | Priority-driven | `@requirement` cases only, driven by Priority *and* the smoke admission criteria below. Required on `Blocker` and `Critical` only. |
| `@functional` / `@ui` / `@e2e` / `@api` | Test Type (exactly one) | Describes what the assert steps verify AND drives the paired CSV `Test Type` field value (`FUNCTIONAL` / `UI` / `E2E` / `API`) — see the decision rule below. `@functional` is the **default** Test Type for RBST-authored cases (un-retired in v2.9 with a stricter, business-rule-only definition). `@e2e` is promoted from an Architectural tag to a full Test Type in v2.9, reserved for a small, curated, revenue-/compliance-critical multi-system journey suite. Retired v2.9: `@unit-be`, `@unit-fe` — unit/component/contract/integration/database testing is developer-owned and out of RBST's scope entirely. |
| `@system-switch` / `@enhancement-code` / `@feature-flag` / `@user-permission` | Gate (0-1) | The test's core subject is that mechanism's on/off state (either direction) — see `update-standards/system-switches.md`, `enhancement-codes.md`, `feature-flags.md`, `user-permissions.md`. Singular naming (v2.6). |
| One enhancement-code tag (e.g. `@EpicAISystemsWOR`) or `@EpicAISystemsCORE` | Module (exactly one) | Names the licensed module the test's terminal outcome belongs to; `@EpicAISystemsCORE` for ungated platform behavior. New in v2.6. |
| `@EAS-####` / `@HIVE-####` | Ticket (1+) | The ticket(s) this test traces to, as a Label — in addition to the `Linked Work Item` field. New in v2.6. |
| `@one-way-door` / `@destructive` / `@multi-user` / `@multi-tenant` / `@multi-facility` | Architectural (0+, optional) | Free-standing suite-organization tags. `@destructive` reinstated in v2.6; the other three are new in v2.6. `@e2e` moved out of this dimension into Test Type in v2.9 — the two meanings ("spans multiple screens" vs. "a complete, curated, critical-journey test") are not the same bar and must not coexist under one name. |

**Priority → Labels matrix:**

| Priority (requirement tests) | Labels |
|---|---|
| Blocker / Critical | `@requirement @regression @smoke`* |
| Major | `@requirement @regression` |
| Minor / Trivial | `@requirement` |
| Edge case (any priority) | `@edge-case` |

\* subject to the **smoke admission criteria**: a Blocker/Critical test only keeps `@smoke` if it is non-destructive, needs no teardown, is independent of execution order, runs in well under 30 seconds, and exercises the default-ON gate baseline (no Gate label). Test Type `@e2e` never qualifies — E2E tests are inherently the slowest, most expensive, most fragile layer and cannot meet the <30s/no-teardown bar. A test that fails admission keeps `@regression` alone — accept the gap rather than forcing `@smoke` or splitting the test solely to preserve smoke coverage.

**Test Type decision rule (v2.9):** is it a business rule from the acceptance criteria — happy path, a business rule alone or in combination, field-level validation, a permission variant, a negative path, or a state transition — regardless of whether it's driven manually or via Playwright? → `@functional` (CSV Test Type: `FUNCTIONAL`) — the default. If no, does it genuinely require a rendered browser to verify presentation/layout/interaction mechanics with no distinct business-rule assertion (cross-browser layout, responsive design, DOM structure, focus order)? → `@ui` (CSV Test Type: `UI`). If no, does it assert on a raw API/network response (status code, JSON body, HTTP header), treating the service as a black box? → `@api` (CSV Test Type: `API`). If no, is it a hand-picked, deliberately small, revenue- or compliance-critical, multi-system customer journey? → `@e2e` (CSV Test Type: `E2E`). Exactly one applies. If none of the above apply, the requirement is not RBST's to author at all — it belongs to the developer's own unit/component/contract/integration/database suite (see `create-requirement-analysis-guide.md` §2b) or to a different QA artifact entirely; do not reach for a retired `@unit-be`/`@unit-fe` label to make it fit. Note: a test that uses SQL for Arrange/teardown but still **asserts** through the UI or API stays `@functional`/`@ui`/`@api` — none of the four RBST Test Types cover a test whose assert steps verify by querying the back end directly (that shape moved out of scope in v2.9). Automation stage does not change the label: a `@functional` case may start manual and move to Playwright automation later without ever becoming `@ui` — `@ui` is reserved for tests whose own subject is the rendering/presentation layer.

**Gate labels** apply when a System Switch / Enhancement Code / Feature Flag / permission's state (ON or OFF, held or missing — either direction qualifies) is the *primary variable* the test is organized around (whether set via a literal step or via Preconditions — see [Preconditions: Field vs. Arrange Steps](#preconditions-field-vs-arrange-steps)), not when merely mentioned in passing. At most one is expected per test (the Atomic trait discourages testing two gating mechanisms in one test). **Mandatory pairing:** when a Gate label applies, the title's Sub Module segment must be the matching canonical string — see the Gating Sub Module rule in [Naming Convention](#naming-convention-mandatory). The validator checks this pairing in both directions.

**Module labels** are mandatory on every test case, independent of Gate — Module names *what* the test's terminal outcome belongs to; Gate only fires when a mechanism's on/off state is itself under test. A test may carry both (e.g. an `@enhancement-code`-gated test inside the `@EpicAISystemsTIR` module), except `@EpicAISystemsCORE`, which never combines with a Gate label. A test spanning multiple modules (e.g. `@e2e`) tags only its terminal outcome's module.

**Rejected combinations** (fails validation): `@smoke` + any Gate label; `@smoke` + `@destructive`/`@one-way-door`/`@multi-user`; `@smoke` + Test Type `@e2e`; `@smoke` without `@regression`; `@smoke`/`@regression` that don't match the Priority matrix; either priority-driven label on an `@edge-case` test; `@requirement` + `@edge-case` together; two or more Gate, Test Type, or Module labels; `@EpicAISystemsCORE` + any Gate label; a missing Category, Test Type, Module, or Ticket label; a Gate label whose canonical Sub Module segment is missing from the title (or vice versa); role-as-actor labels (`@admin`, `@homeowner`, `@datacoordinator`, `@partsmanager`, etc.); or any other free-form label.

> Role/permission-as-**actor** context (which user runs the test) is expressed via the User Group column — not through a label. `@user-permission` is about the permission being the **subject** under test, a different thing, and can combine with any User Group value.

```
✅ Labels: @requirement @ui @EpicAISystemsFUE @EAS-180                                              (Minor/Trivial, presentation-only check; Test Type field: UI)
✅ Labels: @requirement @regression @functional @EpicAISystemsFUE @EAS-180                          (Major, business rule verified through the UI; Test Type field: FUNCTIONAL)
✅ Labels: @requirement @regression @smoke @functional @EpicAISystemsFUE @EAS-180                   (Blocker/Critical, meets smoke admission; Test Type field: FUNCTIONAL)
✅ Labels: @requirement @regression @system-switch @functional @EpicAISystemsFUE @EAS-180            (Blocker, no @smoke — Gate label fails admission; title: "... - System Switches - ..."; Test Type field: FUNCTIONAL)
✅ Labels: @requirement @regression @api @EpicAISystemsFUE @EAS-180                                 (Major, API response check; Test Type field: API)
✅ Labels: @requirement @regression @e2e @EpicAISystemsWOR @EAS-2211                                (Major, curated critical-journey suite; Test Type field: E2E — never @smoke)
✅ Labels: @edge-case @functional @EpicAISystemsCORE @EAS-180                                        (Test Type field: FUNCTIONAL)
❌ Labels: @requirement @smoke @functional @EpicAISystemsFUE @EAS-180                                (Major — @smoke needs Blocker/Critical)
❌ Labels: @requirement @functional @EpicAISystemsFUE @EAS-180                                       (Blocker — missing required @regression @smoke)
❌ Labels: @edge-case @regression @functional @EpicAISystemsFUE @EAS-180                             (edge cases never get @regression/@smoke)
❌ Labels: @requirement @edge-case @functional @EpicAISystemsFUE @EAS-180                            (never both category labels — pick one)
❌ Labels: @requirement @regression @functional @api @EpicAISystemsFUE @EAS-180                      (two Test Type labels — pick one)
❌ Labels: @requirement @regression @unit-be @EpicAISystemsAST @EAS-180                              (retired v2.9 — @unit-be not in the closed set; developer-owned, out of RBST's scope)
❌ Labels: @requirement @regression @unit-fe @EpicAISystemsAI @EAS-180                               (retired v2.9 — @unit-fe not in the closed set; same as above)
❌ Labels: @requirement @regression @database @EpicAISystemsAST @EAS-180                             (retired v2.7/v2.8, never reinstated — @database not in the closed set)
❌ Labels: @requirement @regression @smoke @e2e @EpicAISystemsWOR @EAS-180                           (Test Type E2E fails smoke admission — inherently too slow/fragile)
❌ Labels: @requirement @regression @functional @admin @EpicAISystemsFUE @EAS-180                    (role-as-actor label invalid — use User Group)
❌ Labels: @requirement @regression @functional @system-switch @EpicAISystemsFUE @EAS-180            (title lacks "System Switches" Sub Module segment)
❌ Labels: @requirement @regression @functional @EAS-180                                   (missing Module label)
❌ Labels: @requirement @regression @functional @EpicAISystemsFUE                                     (missing Ticket label)
❌ Labels: (empty)                                                                          (must have a category, Test Type, Module, and Ticket label at minimum)
```

---

### User Group Conventions

The User Group column specifies the user-permission context required to execute the test. It is a plain string from the closed enum below — never prefixed with `@`, never expressed as a Labels entry.

**DEFAULT RULE:** User Group is `"Admin"` unless the pitch explicitly names a more restrictive role for the specific workflow.

**Closed enum** (plain text — no `@` prefix):

> Admin · Data Admin · Homeowner · Facility Admin · Data Coordinator · Lead Technician · Materials Manager · Materials Technician · Report Admin · Report User · On-Site Manager · Technician · User Admin

```
✅ Labels: @requirement    User Group: Admin
✅ Labels: @requirement    User Group: Homeowner
✅ Labels: @edge-case      User Group: On-Site Manager
❌ Labels: @requirement @admin     (role label invalid — role belongs in User Group column)
❌ User Group: @admin               (must be plain "Admin", no @ prefix)
❌ User Group: SuperUser            (not in the closed enum)
```

---

## Part 3: Quality Standards

### 12 Traits of Highly Effective Tests

Every test case must satisfy all 12 traits. Use this as a quality gate before submitting or approving any test case.

| # | Trait | What to check |
|---|---|---|
| 1 | **Atomic** | Tests exactly one behavior or scenario — not an umbrella for multiple features |
| 2 | **Independent** | Does not depend on other tests, shared mutable state, or hardcoded pre-existing data |
| 3 | **Repeatable** | Produces the same result every run; includes a teardown/cleanup step if data is created |
| 4 | **Self-validating** | Every step has a clear expected result — no ambiguous "check the page" outcomes |
| 5 | **Focused** | Single responsibility; split if two distinct behaviors are being tested |
| 6 | **Clear** | Title and steps convey intent to someone unfamiliar with the code |
| 7 | **Complete** | Covers the full user-observable scenario end-to-end |
| 8 | **Reliable** | No conditional steps ("if X exists, do Y") — use preconditions to guarantee state |
| 9 | **Fast** | No unnecessary waits or polling; assertions are direct |
| 10 | **Maintainable** | Uses stable selectors / locator hints; avoids implementation details in steps |
| 11 | **Traceable** | Title, description, and/or labels link back to a requirement, ticket, or user story |
| 12 | **Role-aware** | User Group field expresses the actor; no login step in the steps body |

**Common violations to watch for:**

| Violation | Trait violated |
|---|---|
| Missing teardown when test creates data | Repeatable |
| Hardcoded data that must pre-exist | Independent + Repeatable |
| Conditional steps like "if a dialog appears…" | Reliable |
| Playwright assertions on non-Verify steps | Self-validating |
| Step 1 is a login step | Role-aware |

---

### Coverage Goals

- Every Gherkin Scenario produces at least one test case.
- Every Test Case ID in the Requirement Analysis appears in the CSV.
- Minimize test case count without sacrificing coverage: combine related verifications, keep separate tests for separate user paths.
- All test case titles follow the naming template (`Module - [Section / Sub Module - ] Verify Outcome when Action/Scenario`): outcome must begin with "Verify", no product-code prefix.
- All assert Step Actions begin with "Verify"; all assert Step Expected Results are non-empty observable states that do NOT begin with "Verify".
- All test cases are automation-ready: AAA structure maps cleanly to automated test code (Playwright, Cypress, Pytest, etc.).

---

## Part 4: Traceability and Jira Links

Every test asset must be traceable back to its source feature ticket via a specific chain of Jira issue links. The link direction is critical — it controls what each asset "says" on its own Jira page.

### Link Model

```
Test Case ──── (member of) ────► Test Set
  "tests"                           "is tested by"
  [established by @import-xray-testset via Xray membership API]

Test Set ──── "tests" ────────► Feature Ticket (EAS-XXXX)
  Test Set page shows: "tests EAS-XXXX"
  Feature Ticket page shows: "is tested by QA-XXXX"

Test Execution ── "tests" ───► Feature Ticket (EAS-XXXX)
  Test Execution page shows: "tests EAS-XXXX"
  Feature Ticket page shows: "is tested by EAS-YYYY (Test Execution)"
```

**Full chain from the feature ticket's perspective:**
```
EAS-XXXX (feature)
  ← is tested by QA-YYYY (Test Set)
      ← contains QA-ZZZ1, QA-ZZZ2, ... (Test Cases, via Xray membership)
  ← is tested by EAS-YYYY (Test Execution)
      ← runs QA-ZZZ1, QA-ZZZ2, ... (same Test Cases, via Xray membership)
```

### Implementation

| Link | How it's established |
|---|---|
| Test Case → Test Set membership | Automatically by `@import-xray-testset` when test cases are created or updated |
| Test Set → Feature Ticket (`"tests"` link) | Automatically by `@import-xray-testset` after import, and by `@check-xray-coverage` when the Test Set is created |
| Test Execution → Feature Ticket (`"tests"` link) | Automatically by `@import-xray-testset` (auto-creates Test Execution if none is linked) or manually via `@create-xray-testexecution` |

---

## Reference Files

| Area | File | Contents |
|---|---|---|
| Gherkin authoring | `.claude/skills/create-gherkin-requirements/references/gherkin-methodology.md` | Core Gherkin BDD rules, NFR detection patterns, Given/When/Then grammar |
| Gherkin authoring | `.claude/skills/create-gherkin-requirements/references/pitch-feedback-guide.md` | Grading rubric for pitch quality, common anti-patterns, feedback format |
| Gherkin authoring | `.claude/skills/create-gherkin-requirements/references/GherkinFormatTemplate-FunctionalRequirements.md` | Full worked examples with annotated Gherkin scenarios |
| Requirement Analysis | `.claude/skills/create-requirement-analysis/references/requirement-analysis-guide.md` | How to produce the RequirementAnalysis.json/.txt — output format, scenario-to-requirement-to-test-case hierarchy, edge case categories, quality checklist |
| Test Case authoring | `.claude/skills/create-test-cases/references/testcase-instructions.md` | Full AAA methodology, Gherkin translation rules, combination strategies, step writing principles, all patterns in detail |
| Test Case authoring | `.claude/skills/create-test-cases/references/xray-csv-format.md` | 16-column CSV spec — column definitions (15 validator-enforced + col 16 `Gherkin Scenario` required on every row), quote escaping, blank-row separation, import field mapping for Xray |
| Gating labels | `update-standards/system-switches.md` | Reference list of System Switches (74) — pairs with the `@system-switch` label |
| Gating + Module labels | `update-standards/enhancement-codes.md` | Reference list of Enhancement Codes (96, incl. `@EpicAISystemsAI`) — pairs with the `@enhancement-code` Gate label and doubles as the source of truth for the mandatory Module label |
| Gating labels | `update-standards/feature-flags.md` | Unleash runtime flags — pairs with the `@feature-flag` label |
| Gating labels | `update-standards/user-permissions.md` | No fixed enum — permissions are pitch-specific; see the pitch's Gating Register — pairs with the `@user-permission` label |
| Master standard | `update-standards/new-testcase-writing-standards.txt` | Full plaintext source this document is derived from — same rules and examples, plus the version history changelog |
