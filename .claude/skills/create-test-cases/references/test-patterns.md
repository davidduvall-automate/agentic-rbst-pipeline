# Common RBST Test Case Patterns

The six canonical shapes an RBST test case takes. Every requirement-based test (`@requirement`) fits one of these six patterns. Naming and standardizing them gives authors a template to reach for and reviewers a checklist to compare against.

Edge-case tests (`@edge-case`, Pass 2 of the RA) follow the same AAA structure but have their own generation rules and category labels — those live at [`edge-case-instructions.md`](./edge-case-instructions.md).

---

## Why patterns matter

Six years of EpicAISystems test authoring converged on these six shapes. Every test that isn't obviously one of them either:

- Is an edge case (belongs in the edge-case authoring flow), or
- Is doing too much and needs to be split (violates [Trait 1 — Atomic](./12-traits.md) and Trait 5 — Focused).

Named patterns give authors:

- **A template to start from.** Copy the structure, fill in the specifics — no need to re-invent the AAA layout for every test.
- **Consistent granularity across a Test Set.** All access-restricted tests use Pattern 3, so a reviewer can scan and spot the outlier that's really a Pattern 2 in disguise.
- **A clear default answer to "what shape should this test take?"** — pick the pattern; the pattern picks the shape.

All patterns use the mandatory [RBST title convention](./title-convention.md) and start with a [navigation `arrange` step](./gherkin-to-steps.md#rule-1-navigation-is-always-step-1) — never a login step.

---

## Pattern picker (decision matrix)

Read the scenario's `Then` and `When` clauses, then pick the pattern:

| The scenario's shape | Pattern |
|---|---|
| Verifies that multiple UI elements are present/visible with correct attributes, no user action | **[Pattern 1: Component Verification](#pattern-1-component-verification)** |
| Verifies observable outcomes of a single user action (click, submit, drag) | **[Pattern 2: User Action Workflow](#pattern-2-user-action-workflow)** |
| Verifies that something is **NOT** visible or **NOT** accessible under a specific condition | **[Pattern 3: Negative / Access-Restricted](#pattern-3-negative--access-restricted)** |
| Verifies that an error is surfaced and state recovers correctly after a failure | **[Pattern 4: Error State / Recovery](#pattern-4-error-state--recovery)** |
| Verifies that an enforced threshold (min, max, retry count) holds at both bounds | **[Pattern 5: Boundary / Limit Enforcement](#pattern-5-boundary--limit-enforcement)** |
| Verifies that navigation between wizard/multi-step flow steps preserves prior answers | **[Pattern 6: Multi-Step Wizard / Navigation Preservation](#pattern-6-multi-step-wizard--navigation-preservation)** |
| Any of the above but generated from Pass 2 (idempotency, empty state, boundary values, etc.) | See [`edge-case-instructions.md`](./edge-case-instructions.md) |

If none of these fit, the scenario is probably testing more than one requirement — split it into two scenarios before writing the test.

---

## Pattern 1: Component Verification

**When:** Multiple related UI elements need static verification without a user action.

**Structure:**

```
Step 1 [arrange]  Navigate to <Module> > <Page>
Step 2 [arrange]  Ensure any required feature flags / preconditions are enabled
Step 3-N [assert] Verify each component exists / renders correctly
```

**Example** — `AI Chat - Access & Visibility - Verify AI Chat Icon Is Visible with Correct Appearance and Tooltip when Main Application Layout Loads`:

```
Description:   Verifies that the AI chat icon is visible in the application toolbar with the correct icon glyph and tooltip text.
Preconditions: User has the "aiChat:view" permission; AI chat feature flag is enabled for the tenant.

Step 1 [arrange]  Navigate to EAS > Home
                  → EAS home page is displayed
Step 2 [arrange]  Observe the application toolbar
                  → Application toolbar is rendered and visible
Step 3 [assert]   Verify AI chat icon is displayed in the application toolbar
                  → AI chat icon is visible in the application toolbar ; await expect(chatIcon).toBeVisible()
Step 4 [assert]   Verify icon renders the "mdi-magic-staff" glyph
                  → Icon renders the "mdi-magic-staff" glyph ; await expect(chatIcon.locator('.mdi-magic-staff')).toBeVisible()
Step 5 [act]      Hover the cursor over the AI chat icon
                  → Cursor is hovering over the AI chat icon
Step 6 [assert]   Verify the tooltip displays "aiAssistant"
                  → Tooltip "aiAssistant" is displayed ; await expect(chatIcon).toHaveAttribute('title', 'aiAssistant')
```

Note the single `act` step (Step 5 — Hover) is present because a tooltip requires an interaction to appear. When the pattern really has zero user interactions (pure static verification), omit the `act` step entirely.

## Pattern 2: User Action Workflow

**When:** A user performs a single action and the test verifies one or more resulting outcomes. The most common pattern by far.

**Structure:**

```
Step 1 [arrange]  Navigate to <Module> > <Page>
Step 2 [arrange]  Ensure starting state
Step 3 [act]      Perform the single action under test
Step 4-N [assert] Verify each resulting outcome (see multi-assert pattern)
```

**Example** — `AI Chat - Verify Chat Window Opens with Header and Input Area when Icon Is Clicked`:

```
Description:   Verifies that clicking the AI chat icon opens the chat window as a right-side drawer with the expected header and input area.
Preconditions: [None]

Step 1 [arrange]  Navigate to EAS > Home
                  → EAS home page is displayed
Step 2 [arrange]  Ensure the AI chat window is closed
                  → AI chat window is closed
Step 3 [act]      Click the AI chat icon in the toolbar
                  → AI chat icon is clicked
Step 4 [assert]   Verify AI chat window opens as a right-side navigation drawer
                  → AI chat window is open as a right-side navigation drawer ; await expect(chatDrawer).toBeVisible()
Step 5 [assert]   Verify drawer header displays the title "New Chat"
                  → Drawer header displays "New Chat" ; await expect(drawerHeader).toHaveText('New Chat')
Step 6 [assert]   Verify message input area is displayed at the bottom of the drawer
                  → Message input area is visible at the bottom of the drawer ; await expect(messageInput).toBeVisible()
```

See [Multi-assert pattern in aaa-pattern.md](./aaa-pattern.md#multi-assert-pattern-one-act-multiple-verifies) for the full guidance on when to use multiple `Verify` steps vs. combining outcomes.

## Pattern 3: Negative / Access-Restricted

**When:** Testing that a feature or element is **NOT** visible, **NOT** accessible, or **NOT** operable under a specific condition — most commonly missing permission, disabled feature flag, or missing subscription.

**Structure:**

```
Step 1 [arrange]  Navigate to <Module> > <Page>
Step 2 [assert]   Verify the element/feature is not visible or not accessible
Step 3 [assert]   (optional) Verify no associated data / counts / metadata leak either
```

The optional Step 3 is critical for permission tests — hiding the entry point isn't sufficient; you also need to verify that badges, counts, and secondary indicators don't disclose the gated data. See [Multi-assert Example 2 in aaa-pattern.md](./aaa-pattern.md#multi-assert-pattern-one-act-multiple-verifies) for the pattern of asserting on both the element AND its data leakage.

**Example** — `AI Chat - Access & Visibility - Verify AI Chat Icon Is Not Displayed in the Toolbar for Users Without the aiChat:view Permission`:

```
Description:   Verifies that the AI chat icon is hidden from the application toolbar for a user without the aiChat:view permission.
Preconditions: User lacks the "aiChat:view" permission.

Step 1 [arrange]  Navigate to EAS > Home
                  → EAS home page is displayed
Step 2 [assert]   Verify AI chat icon is not displayed in the application toolbar
                  → AI chat icon is not visible in the application toolbar ; await expect(chatIcon).not.toBeVisible()
```

## Pattern 4: Error State / Recovery

**When:** Testing that an error condition surfaces the correct user-facing signal and that in-progress state (loading indicators, streaming buffers, form state) is cleared or restored correctly.

**Structure:**

```
Step 1 [arrange]  Navigate to <Module> > <Page>
Step 2 [arrange]  Establish the state that precedes the error
Step 3 [act]      Trigger the error condition
Step 4 [assert]   Verify the error signal is displayed
Step 5-N [assert] Verify in-progress state is cleared / recovered
```

**Example** — `AI Chat - Verify Connection Failure Error Message Is Displayed and Loading State Is Cleared when WebSocket Disconnects Mid-Request`:

```
Description:   Verifies that a WebSocket disconnect during an active AI chat request shows a connection-lost error and clears all in-progress loading state.
Preconditions: [None]

Step 1 [arrange]  Navigate to EAS > Home
                  → EAS home page is displayed
Step 2 [arrange]  Open the AI chat window
                  → AI chat window is open
Step 3 [arrange]  Send a message to the AI assistant
                  → Message is sent; client enters loading/streaming state
Step 4 [act]      While the response is in flight, simulate a WebSocket disconnect via browser dev tools
                  → WebSocket connection is lost during the active request
Step 5 [assert]   Verify error message "Connection lost" is displayed in the chat window
                  → Error message "Connection lost" is visible ; await expect(errorBanner).toBeVisible()
Step 6 [assert]   Verify loading state is cleared (spinner is no longer visible)
                  → Loading indicator is not visible ; await expect(loadingSpinner).not.toBeVisible()
```

Two asserts because "the error is shown" and "the leftover state is cleared" are independently verifiable — a bug that shows the error but leaves the spinner spinning is a real regression class this catches.

## Pattern 5: Boundary / Limit Enforcement

**When:** A requirement specifies a minimum, maximum, retry count, or other enforced threshold. Combines base behavior + lower bound + upper bound into one test — the [documented boundary-pattern exception](./aaa-pattern.md#boundary-pattern-exception) to the "one act per test" rule.

**Structure:**

```
Step 1 [arrange]  Navigate to <Module> > <Page>
Step 2 [arrange]  Establish starting state
Step 3 [act]      Perform the base action within the allowed range
Step 4 [assert]   Verify expected behavior occurs
Step 5 [act]      Attempt to exceed the lower bound
Step 6 [assert]   Verify enforcement kicks in at the lower bound
Step 7 [act]      Attempt to exceed the upper bound
Step 8 [assert]   Verify enforcement kicks in at the upper bound
```

**Example** — `AI Chat - Verify Chat Window Width Is Clamped at Min and Max Boundaries when Resize Handle Is Dragged`:

```
Description:   Verifies that dragging the AI chat drawer's resize handle clamps its width at the configured minimum and maximum boundaries.
Preconditions: [None]

Step 1 [arrange]  Navigate to EAS > Home
                  → EAS home page is displayed
Step 2 [arrange]  Open the AI chat window
                  → AI chat window is open as a right-side navigation drawer
Step 3 [act]      Drag the left-edge resize handle inward and outward within the allowed range
                  → Resize handle drag completes within the allowed range
Step 4 [assert]   Verify drawer width adjusts based on the drag distance
                  → Drawer width changes in proportion to the drag distance ; await expect(chatDrawer).toHaveCSS('width', '420px')
Step 5 [act]      Drag the resize handle beyond the minimum allowed width
                  → Resize handle drag exceeds the minimum boundary
Step 6 [assert]   Verify drawer width stops at the enforced minimum
                  → Drawer width is clamped at the enforced minimum ; await expect(chatDrawer).toHaveCSS('width', '320px')
Step 7 [act]      Drag the resize handle beyond the maximum allowed width
                  → Resize handle drag exceeds the maximum boundary
Step 8 [assert]   Verify drawer width stops at the enforced maximum
                  → Drawer width is clamped at the enforced maximum ; await expect(chatDrawer).toHaveCSS('width', '640px')
```

**Rationale:** Combines the happy-path resize + both boundary conditions into one executable test. The base action proves the feature works; the min/max attempts prove enforcement is active on both bounds. Keeping them together cuts setup cost vs. three separate tests, and the conceptual unity is real — the requirement is *"limits are enforced,"* not three separate requirements. Each boundary verification starts with `Verify` to make it unambiguous which steps are the assertions.

## Pattern 6: Multi-Step Wizard / Navigation Preservation

**When:** Testing that a sequential wizard, stepper, or multi-page form preserves prior answers when the user navigates backward and forward.

**Structure:**

```
Step 1 [arrange]  Navigate to <Module> > <Page>
Step 2 [arrange]  Establish the wizard mid-flow with some steps already answered
Step 3 [act]      Navigate backward or forward within the wizard
Step 4-N [assert] Verify the correct step is shown and prior answers are preserved
```

**Example** — `AI Chat - Onboarding - Verify Step Answers Are Preserved when Navigating Back and Forward Between Steps`:

```
Description:   Verifies that previously selected onboarding answers are preserved when navigating back and forward between onboarding steps.
Preconditions: [None]

Step 1 [arrange]  Navigate to EAS > Home
                  → EAS home page is displayed
Step 2 [arrange]  Open the AI chat window and ensure the onboarding panel is on step 2 of 4 with answers provided for step 1 and step 2
                  → Onboarding is on step 2 of 4 with previously selected answers
Step 3 [act]      Click "Back" on the onboarding panel
                  → Panel navigates from step 2 to step 1
Step 4 [assert]   Verify panel shows step 1
                  → Onboarding panel displays "Step 1 of 4" ; await expect(onboardingPanel).toContainText('Step 1 of 4')
Step 5 [assert]   Verify previously selected answers for step 1 are preserved
                  → Step 1 answers are populated with the previously selected values ; await expect(step1AnswerField).toHaveValue('[PREVIOUS_ANSWER]')
```

Pattern 6 is subtly different from Pattern 2 (User Action Workflow) — the *action* (clicking Back) is the same, but the *requirement* being tested is state preservation, not the navigation itself. Naming this as its own pattern signals to reviewers "watch for state-preservation asserts, not just the navigation."

---

## Smart Combination Examples

An RA (Requirement Analysis) test case ID like `1.1.1` maps to one CSV test case *by default*, but often 2–6 related test case IDs from the same scenario should collapse into one CSV test case. Combine when:

- The test case IDs verify **different attributes of the same visible state** after a single user interaction.
- The setup/navigation cost is high and duplicating it across separate tests adds no value.
- The combined test still passes [Trait 1 (Atomic)](./12-traits.md) and [Trait 5 (Focused)](./12-traits.md) — it verifies one behavior with multiple observable aspects, not multiple behaviors.

The four examples below show real combinations from RA to CSV. All four map to Pattern 1 (Component Verification) or Pattern 2 (User Action Workflow) with multi-assert.

### Example 1: Icon Verification (2 test case IDs → 1 CSV test case)

**RA:**

```
Scenario 1: Screen Share Button
- 1.1.1  Verify screen share icon is visible
- 1.2.1  Verify icon position in bottom right corner
```

**CSV** (Pattern 1):

```
Title: Workspace - Verify Screen Share Icon Is Visible and Positioned in the Bottom Right Corner
Preconditions: [None]

Step 1 [arrange]  Navigate to EAS > Workspace
                  → Workspace page is displayed
Step 2 [assert]   Verify screen share icon is visible on the workspace page
                  → Screen share icon is visible on the workspace page ; await expect(screenShareIcon).toBeVisible()
Step 3 [assert]   Verify icon position is in the bottom right corner
                  → Icon is located in the bottom right corner ; await expect(screenShareIcon).toHaveClass(/bottom-right/)
```

Two attributes (existence + position) of the same visible state → one CSV test with two asserts.

### Example 2: Modal Loading (3 test case IDs → 1 CSV test case)

**RA:**

```
Scenario 3: User selects Screen Share button, loading functionality
- 3.1.1  Verify loading spinner displays
- 3.2.1  Verify "Loading ..." text displays
- 3.3.1  Verify loading UI matches Figma design
```

**CSV** (Pattern 2):

```
Title: Workspace - Verify Screen Share Modal Displays Loading State Matching Design when Screen Share Icon Is Clicked
Preconditions: [None]

Step 1 [arrange]  Navigate to EAS > Workspace
                  → Workspace page is displayed
Step 2 [act]      Click the screen share icon
                  → Modal begins to open
Step 3 [assert]   Verify loading spinner is displayed
                  → Loading spinner is displayed ; await expect(loadingSpinner).toBeVisible()
Step 4 [assert]   Verify "Loading ..." text is displayed
                  → "Loading ..." text is displayed ; await expect(loadingModal).toContainText('Loading ...')
Step 5 [assert]   Verify loading UI matches the Figma design
                  → Loading UI matches the design specifications ; await expect(loadingModal).toHaveScreenshot('loading-state.png')
```

Three attributes of the same loading-modal state after a single click → one CSV test with one act and three asserts.

### Example 3: Participant Display (6 test case IDs → 1 CSV test case)

**RA:**

```
Scenario 3: User on call with 1+ other users
- 3.1.1  Verify current user avatar displays
- 3.2.1  Verify current user name displays
- 3.3.1  Verify current user role displays
- 3.4.1  Verify other users' avatars display
- 3.5.1  Verify other users' names display
- 3.6.1  Verify other users' roles display
```

**CSV** (Pattern 1):

```
Title: Workspace - Verify Participants Tab Displays Current User and All Other Participants when On an Active Call
Preconditions: [None]

Step 1 [arrange]  Navigate to EAS > Workspace
                  → Workspace page is displayed
Step 2 [act]      Join or start a call with 1+ participants
                  → User is on an active call
Step 3 [act]      Open the Participants tab
                  → Participants tab opens
Step 4 [assert]   Verify current user's avatar, name, and role are displayed
                  → Current user's avatar, name, and role are displayed ; await expect(currentUserCard).toBeVisible()
Step 5 [assert]   Verify all other participants' avatars are displayed
                  → All other users' avatars are displayed ; await expect(otherParticipantAvatars.first()).toBeVisible()
Step 6 [assert]   Verify all other participants' names and roles are displayed
                  → All other users' names and roles are displayed ; await expect(otherParticipantCards.first()).toContainText(/./)
```

Six test case IDs collapse to three assert steps because "current user's avatar, name, and role" are three attributes of one card element — reasonable to combine per [Rule 4](./gherkin-to-steps.md#rule-4-then-and-and-outcomes-become-one-verify-step-per-observable-aspect). Same rationale for the "other participants" attributes.

### Example 4: Complete Workflow (5 test case IDs → 1 CSV test case)

**RA:**

```
Scenario 7: User selects screen
- 7.1.1  Verify user can select screen
- 7.2.1  Verify Share button available after selection
- 7.3.1  Verify screen shared when Share clicked
- 7.4.1  Verify shared screen displays as video feed
- 7.5.1  Verify shared screen visible to all users
```

**CSV** (Pattern 2):

```
Title: Workspace - Verify Screen Is Shared and Visible to All Participants when Share Is Clicked
Preconditions: [None]

Step 1 [arrange]  Navigate to EAS > Workspace
                  → Workspace page is displayed
Step 2 [arrange]  Open the screen share modal
                  → Modal displays with available screens
Step 3 [act]      Select a screen and click Share
                  → Screen is selected and Share is clicked
Step 4 [assert]   Verify the screen is shared for the sharing user
                  → Screen displays as a video feed locally ; await expect(localVideoFeed).toBeVisible()
Step 5 [assert]   Verify the shared screen is visible to all participants on the call
                  → Shared screen is visible to all users on the call ; await expect(remoteScreenShareFeed).toBeVisible()
```

The RA had 5 IDs describing every step of the flow (select, Share button visible, click Share, video feed appears, visible to all). The CSV collapses to one act ("select + Share") and two asserts — local video visible, remote video visible. The intermediate mechanics ("Share button appears after selection") are covered by the fact that Step 3 was able to complete successfully. Same behavior, one test.

**When NOT to combine:**

- Different preconditions → always different test cases. Same behavior with a different starting state is a different requirement.
- Different act steps → always different test cases (except the boundary pattern).
- Independently-failing behaviors → keep separate so automation reports pinpoint which requirement broke.

---

## Cross-references

- **AAA pattern** — every pattern above uses AAA as its skeleton, and the multi-assert pattern in AAA is what makes Patterns 1, 2, 4 pragmatic to combine cases into: [`aaa-pattern.md`](./aaa-pattern.md).
- **Gherkin translation rules** — the six rules that produce the raw CSV rows each pattern arranges: [`gherkin-to-steps.md`](./gherkin-to-steps.md).
- **Title convention** — the naming shape every pattern's title follows: [`title-convention.md`](./title-convention.md).
- **12 Traits** — the quality bar every pattern must clear: [`12-traits.md`](./12-traits.md).
- **Edge case pattern (Pattern 7)** — Pass 2 edge cases follow the same six-pattern structural options but carry `@edge-case` labels and are generated via the edge-case categories: [`edge-case-instructions.md`](./edge-case-instructions.md) — the single canonical home for both generation and authoring rules.
- **Labels** — the closed-set labels every pattern must carry: [`labels.md`](./labels.md).
