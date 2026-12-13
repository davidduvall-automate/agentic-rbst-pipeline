# Gherkin Syntax Template Guide — Functional Requirements

## For Writing Functional User Stories & Acceptance Criteria

---

## Purpose

This guide provides a **standardized template** for writing **functional** user stories and acceptance criteria using **Gherkin syntax**. A **functional requirement** describes *what the system does in response to a user action* — the observable behavior, state changes, and outcomes that deliver business value.

**This template focuses on functional requirements only.** For performance, reliability, rate-limiting, accessibility announcements, internal architecture, and other non-functional concerns, see [GherkinFormatTemplate.md](GherkinFormatTemplate.md) (which provides a complete syntax reference) and plan for a separate NFR template in the future.

Following this format ensures that:

- Acceptance criteria describe **user-observable, testable behavior**
- Every scenario has a user action (`When`) and a business outcome (`Then`)
- QA can write automated tests directly from the stories
- Developers understand exactly what functionality to implement
- Business, Dev, and QA all speak the same language

---

## Functional vs Non-Functional Requirements at a Glance

| Aspect | **Functional** | **Non-Functional** |
|--------|---|---|
| **What it answers** | What does the system *do* when a user acts? | How does the system *perform* or *behave internally*? |
| **User perspective** | ✅ Directly observable; user can see/verify the outcome | ❌ Often invisible to the user; verified by monitoring, testing, or code review |
| **Gherkin fit** | ✅ Natural fit: `When user clicks X, Then Y appears` | ⚠️ Awkward fit: forces implementation details into acceptance criteria |
| **Example** | `When the user clicks Save, Then the form closes and a success message displays` | `The system must handle 1000 requests per second without latency exceeding 200ms` |
| **Another example** | `Given a pending credit request, When the admin approves it, Then the credit balance updates immediately` | `Credits are reserved atomically before processing to prevent double-spending (internal transactional guarantee)` |
| **Another example** | `When the user leaves a session and returns 3 hours later, Then their chat history is loaded` | `The WebSocket connection automatically reconnects with exponential backoff (1s initial, 30s max, 0.5 randomization factor)` |
| **Another example** | `Given the user has no permission to view reports, When they navigate to the Reports page, Then they see a "Access Denied" message` | `The system must comply with WCAG 2.1 AA accessibility standards and all form inputs must announce their labels and required state to screen readers` |
| **Red flags (smuggled NFRs)** | • "feature flag is enabled" (deployment config, not user behavior) • "WebSocket reconnects automatically" (reliability detail) • "concurrent request cap enforced" (scalability) • "color palette hex codes" (design spec) • "JWT token authentication" (internal security mechanism) |

---

## Core Gherkin Keywords

| Keyword | Purpose | Example |
|---------|---------|---------|
| **Feature:** | High-level description of functionality | Feature: Shopping Cart Management |
| **Background:** | Shared setup steps that run before each scenario | Background: Given the user is logged in |
| **Scenario:** | A single test case (functional behavior) | Scenario: Add item to cart |
| **Given** | Preconditions / initial state | Given the user has items in their cart |
| **When** | User action / trigger | When the user clicks the Checkout button |
| **Then** | Expected outcome (user-observable) | Then the user is directed to the payment page |
| **And** | Additional steps (follows Given/When/Then) | And a confirmation email is sent |
| **But** | Negative alternative step | But the checkout button remains disabled |

*For full Gherkin syntax reference, step definitions, and complex patterns (Scenario Outline, Examples tables, etc.), see [GherkinFormatTemplate.md](GherkinFormatTemplate.md).*

---

## Functional Requirement Template Structure

```gherkin
Feature: [Feature Name]
  As a [user role]
  I want [capability]
  So that [business value]

Background:
  Given [shared precondition for all scenarios]
  And [another shared precondition]

Scenario 1: [Descriptive functional behavior — positive case]
  Given [precondition 1]
  And [precondition 2]
  When [user action]
  Then [observable outcome]
  And [additional observable outcome]

Scenario 2: [Descriptive functional behavior — alternative path]
  Given [precondition]
  When [different user action]
  Then [different observable outcome]
  And [side effect or state change]

Scenario 3: [Descriptive functional behavior — error/edge case]
  Given [precondition]
  When [user action that should trigger validation]
  Then [user-observable error message or feedback]
  And [system state is safe / form is reset]
```

**Critical rule: Every scenario must contain a user-initiated `When` and an observable `Then`.** If you find yourself describing internal mechanics, timing guarantees, or infrastructure behavior, that's an NFR — defer it to a separate specification.

---

## How to Spot (and Remove) a Smuggled Non-Functional Requirement

Scenarios often accidentally mix functional behavior with internal details, performance thresholds, or infrastructure concerns. Here's how to recognize and separate them.

### ❌ Smuggled NFR #1: Feature Flag / Deployment Configuration

**Bad (contains NFR):**
```gherkin
Scenario: AI chat icon is visible
  Given the user has the "AI_USE" permission
  And the AI chat feature flag is enabled for the tenant
  And the tenant's company configuration has AI enabled
  When the main application layout loads
  Then the AI chat icon is displayed
```

**Why it's problematic:** The feature-flag check and company config are **deployment/infrastructure decisions**, not user behavior.

**Rewritten (functional only):**
```gherkin
Scenario: AI chat icon is visible to authorized users
  Given the user has the "AI_USE" permission
  When the main application layout loads
  Then the AI chat icon is displayed in the toolbar
```

---

### ❌ Smuggled NFR #2: Internal Connection / Retry Logic

**Bad (contains NFR):**
```gherkin
Scenario: WebSocket connection is established
  Given the user has the "AI_USE" permission
  And the chat component is mounted
  When the component initializes
  Then a WebSocket connection is established to the "/ai/chat" namespace
  And the connection uses the user's JWT token for authentication
  And reconnection is enabled with a maximum of 10 attempts
```

**Why it's problematic:** Connection protocol details, JWT tokens, and retry counts are **internal reliability engineering**.

**Rewritten (functional only):**
```gherkin
Scenario: User sends a message and receives a response
  Given the AI chat window is open
  And the connection is ready
  When the user types a message and presses Send
  Then the message appears in the chat
  And the response appears in the chat
```

---

### ❌ Smuggled NFR #3: Atomic Transactional Guarantees

**Bad (contains NFR):**
```gherkin
Scenario: Credits are reserved atomically
  Given a credit request
  When the orchestrator processes it
  Then credits are reserved atomically before processing
  And double-spending is prevented
```

**Why it's problematic:** Atomic reservations and transactional semantics are **internal data-integrity guarantees**, not user-observable.

**Rewritten (functional only):**
```gherkin
Scenario: User's credit balance is accurate after a request
  Given the user has 100 credits
  When the user sends a message consuming 25 credits
  Then the response is generated
  And the user's balance updates to 75
```

---

## Best Practices & Rules for Functional Scenarios

### ✅ DO:

1. **Write from the user's perspective** — Focus on actions and observable outcomes, not implementation.
2. **Make every `Then` user-observable** — Outcomes should be verifiable by looking at the screen, checking data, or receiving feedback.
3. **Every scenario = one user action** — "User clicks X, then Y happens." Clear cause and effect. If the story describes two actions in sequence (search, then open a result), that's two scenarios, not one.
4. **Use concrete examples** — Real data, actual labels, specific messages. "Enter code 'SAVE10'" not "Enter a discount code."
5. **Keep scenarios independent** — Each should be runnable standalone; a `Given` may state a condition another scenario's action produces, but the scenario itself must not depend on that other scenario having actually run first.
6. **Number scenarios sequentially** — "Scenario 1:", "Scenario 2:", etc. for clear identification.
7. **Write third person, present tense, declaratively** — never "I", never past/future tense, never click-by-click mechanics. See `scenario-craft-and-style.md` in this skill's `references/` for the full rules and worked examples.

### ❌ DON'T:

1. **Don't describe internal architecture** — No "database query," "API endpoint," "namespace," "JWT token," "checkpointer."
2. **Don't specify performance thresholds** — "Response within 200ms" is an NFR.
3. **Don't mix in deployment/config concerns** — "Feature flag enabled," "tenant config set" are infrastructure.
4. **Don't use vague language** — Avoid "should," "might," "approximately," "eventually."
5. **Don't specify retry counts or timeouts** — Those are reliability NFRs.
6. **Don't assume transactional guarantees** — "Atomically reserve credits" is internal, not user-observable.
7. **Don't narrate click-by-click mechanics** — "clicks the field, types 'a', types 'b'..." belongs at the `@create-test-cases` step level, not in the Gherkin `When`.

---

## Real-World Functional Requirement Examples

### Example 1: Shopping Cart

```gherkin
Feature: Shopping Cart Management
  As a shopper
  I want to manage items in my cart
  So that I can purchase exactly what I need

Scenario 1: Add a single item to cart
  Given the user is viewing a product "Wireless Headphones" at $79.99
  When the user clicks "Add to Cart"
  Then the item is added to the cart
  And a success message is displayed
  And the cart total updates to $79.99

Scenario 2: Remove an item from cart
  Given the user's cart contains "Wireless Headphones" ($79.99)
  When the user clicks the delete icon
  Then the item is removed
  And the cart displays empty message
```

### Example 2: Password Reset

```gherkin
Feature: Password Reset
  As a user who forgot my password
  I want to reset it via email
  So that I can regain access

Scenario 1: Request reset link
  Given the user is on the login page
  When the user clicks "Forgot password?"
  Then the password reset page opens

Scenario 2: Reset link expires
  Given the user received a reset link 25 hours ago
  When the user clicks the link
  Then an error "Link expired" appears
```

### Example 3: Role-Based Access

```gherkin
Feature: Dashboard Access Control
  As a system with role-based permissions
  I want users to see only relevant data
  So that they work efficiently

Scenario 1: Manager sees full dashboard
  Given the user has the "Manager" role
  When the user navigates to Dashboard
  Then all dashboard sections are visible

Scenario 2: Analyst sees limited dashboard
  Given the user has the "Analyst" role
  When the user navigates to Dashboard
  Then only "Sales" and "Performance" sections are visible
```

---

## PM Checklist for Functional Requirements

Before submitting a user story:

- [ ] **Feature block** includes user role, capability, and business value.
- [ ] **Every scenario** is numbered sequentially (Scenario 1:, Scenario 2:, etc.).
- [ ] **Every scenario** follows Given/When/Then structure.
- [ ] **`When` clause** describes a user-initiated action.
- [ ] **`Then` clause** describes an observable outcome.
- [ ] **No bullets or narrative text** — only structured scenarios.
- [ ] **No implementation details** — no "database query," "API endpoint," "JWT token."
- [ ] **No smuggled NFRs** — no feature flags, rate limits, retry counts, accessibility announcements, design hex codes.
- [ ] **Examples use real, concrete data** — not placeholders.
- [ ] **Each scenario tests ONE behavior** — split complex scenarios.
- [ ] **Renumbering is sequential** — 1..N with no gaps.

---

## How to Tell if You Have an NFR

If your scenario mentions any of these, it's likely an NFR:

- **Infrastructure / Reliability:** WebSocket, reconnect, retry, timeout, connection loss
- **Performance:** "within X milliseconds", latency, throughput
- **Scalability:** rate limit, concurrent requests, "X per minute"
- **Security:** encryption, hashing, token, JWT, OAuth
- **Internal Architecture:** API endpoint, database, checkpointer, namespace, protocol details
- **Design / Visual:** hex color codes, font names, pixel measurements
- **Deployment / Ops:** feature flag, environment variable, configuration

---

## Need Help?

Ask these questions:

1. "Can a QA tester verify this by interacting with the UI alone?"
   - YES → likely functional
   - NO → likely NFR

2. "Is this an observable state change or message the user sees?"
   - YES → likely functional
   - NO → likely NFR

3. Share with QA and Product teams for feedback before finalizing.

---

## EAS `GherkinBDD.txt` Output Extensions

The Real-World Examples above (Shopping Cart, Password Reset, Role-Based Access) are pure Gherkin syntax teachers — they intentionally omit EAS-specific structure so they can serve as a general reference. A **real EAS `GherkinBDD.txt` file** extends the base template with five additional elements:

1. **Source header block** — `Source URL:`, `Title:`, `Page ID:` copied verbatim from the Confluence pitch.
2. **Gating metadata block** — three lists documenting every flag / permission / system switch the pitch mentions, each pairing the internal identifier with the user-observable scenario wording:

   ```
   Feature Flags:
     - <internal-flag-name> → "<user-observable scenario wording>"

   Permissions:
     - <permission-code> → "<user-observable scenario wording>"

   System Switches:
     - <SSM-code> (<purpose>) → "<scenario wording>"                                # active
     - <SSM-code> (<purpose>) → superseded by <modern-equivalent>; historical context only   # replaced
   ```

   Use `- None` (as a list bullet) for any block the pitch does not touch. Close the metadata section with `==================================================`.

3. **Section dividers** — `# ─── Section N: <Area Name> ───` comment lines that group scenarios into functional areas. Use only when the pitch has 2+ distinct functional areas AND 8+ total scenarios. Scenarios remain numbered sequentially across all sections (no per-section reset).
4. **`## Non-Functional Notes`** audit trail — a bulleted list at the very bottom of the file documenting every NFR that was stripped or softened, with the exact original wording and the reason (route guard, WebSocket transport, feature-flag idiom, etc.). Reviewers use this to verify every NFR strip was intentional.
5. **`## Out of Scope / Meta`** — non-testable review-only ACs or scope statements from the pitch that were moved out of the numbered-scenario list. Include only if you actually moved content here.

**Canonical example:** `../examples/EAS-3288_Reporting_Agent.GherkinBDD.txt` — 69 scenarios, 12 sections, full gating metadata block, `Scenario Outline` + `Examples` table (Scenario 34), a `## Non-Functional Notes` audit trail.

**Full authoring workflow, checklist, and output-structure contract:** see `../SKILL.md` § Output File Structure and § Validation Checklist.

**Feature-flag handling (when to strip vs when to soften + document in the gating header):** see `gherkin-methodology.md` § NFR Pattern 1.

**Scenario phrasing, one-behavior-per-scenario splitting, titles, outline sizing, independence:** see `scenario-craft-and-style.md`.

---

**Version:** 1.2 (adds cross-references to `scenario-craft-and-style.md` for phrasing/splitting/title rules)  
**Purpose:** Write clean, user-focused functional requirements using Gherkin.
