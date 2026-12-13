# Gherkin Methodology Reference

This document covers the **functional-vs-NFR decision** — whether a clause belongs in a scenario at all, and if not, where it goes instead. For **how to phrase and size a scenario once you know it's functional** (declarative steps, one-behavior-per-scenario splitting, third person/present tense, titles, `Scenario Outline` sizing, independence), see [`scenario-craft-and-style.md`](./scenario-craft-and-style.md) — a distinct axis of quality, covered there instead of duplicated here.

## Contents

1. [Core Principles](#core-principles)
2. [Writing a Functional User Story — Step-by-Step](#writing-a-functional-user-story--step-by-step)
3. [Practical Example: Before and After](#practical-example-before-and-after)
4. [NFR Pattern Examples](#nfr-pattern-examples)
5. [Quick Decision Tree: Functional vs NFR?](#quick-decision-tree-functional-vs-nfr)
6. [When NOT to Use This Skill](#when-not-to-use-this-skill)

---

## Core Principles

### 1. User-Observable Outcomes Only

Every scenario must have:
- A user-initiated action (`When`)
- An observable outcome (`Then`)

```gherkin
✅ GOOD: When the user clicks Save, Then the form closes and a success message displays
❌ BAD:  When the user clicks Save, Then the form is persisted to the database atomically
```

The bad example leaks internal implementation (database atomicity).

### 2. Reject Smuggled NFRs

Common NFRs that sneak into functional requirements:

| Smuggled NFR | Flag | Functional Alternative |
|---|---|---|
| "Feature flag is enabled" | Deployment config | Remove; assume feature is enabled |
| "WebSocket reconnects with retry logic" | Reliability | "User reconnects automatically" (observable outcome) |
| "Credits reserved atomically" | Internal guarantee | "User's balance updates correctly" (observable) |
| "#3b82f6" (hex color) | Design spec | "Distinct colors are applied" (observable) |
| "Rate limit cap = 10 per minute" | Scalability | If user-visible: "User sees 'Too many requests' message" |
| "record exists in ElasticSearch / MongoDB / Redis / Kafka / PostgreSQL" | Internal data store | "data exists for that [entity]" (business state, no store name) |

**`Given` preconditions are just as susceptible to NFR smuggling as `When`/`Then`.** A `Given` should describe a user-visible or business-level state — not which service, database, or cache is holding the data:

```gherkin
❌ Given a pre-computed score exists in ElasticSearch for that metric
❌ Given the record is cached in Redis
✅ Given a score exists for that metric
✅ Given the data is available
```

### 3. Gherkin Format: Given/When/Then

```gherkin
Scenario 1: [Clear, specific description of one behavior]
  Given [precondition 1]
  And [precondition 2]
  When [user action]
  Then [observable outcome]
  And [additional outcome]
```

**Critical**: Number scenarios sequentially (1, 2, 3, …) for traceability.

---

## Writing a Functional User Story — Step-by-Step

### Step 1: Identify Your Feature

```gherkin
Feature: Shopping Cart Management
  As a shopper
  I want to add and remove items from my cart
  So that I can manage my purchases before checkout
```

### Step 2: Write Scenarios (One Behavior Per Scenario)

```gherkin
Scenario 1: Add a product to cart
  Given the user is viewing a product page
  When the user clicks "Add to Cart"
  Then the item is added to the cart
  And the cart count increases
  And a success message displays

Scenario 2: Remove a product from cart
  Given the user's cart contains one item
  When the user clicks the delete icon
  Then the item is removed
  And the cart displays empty message
```

Each `Then` must be observable in the UI.

### Step 3: Audit for Smuggled NFRs

Ask about each clause — **applies to `Given`, `When`, and `Then` equally:**

- Does it mention feature flags, config, or deployment? → **NFR**
- Does it mention WebSocket, reconnect, retry, or timeout? → **NFR (reliability)**
- Does it mention rate limits, concurrent caps, or thresholds? → **NFR (scalability)**
- Does it mention internal APIs, database names, or services? → **NFR (architecture)**
- Does it mention a specific data store (ElasticSearch, MongoDB, Redis, Kafka, PostgreSQL, S3)? → **NFR (infrastructure)** — rewrite as a business-state precondition
- Does it mention hex codes, fonts, or pixel measurements? → **Design spec, not functional**

**Rewrite or defer** any NFR-flagged clause.

### Step 4: Number Sequentially, Document Traceability

If combining multiple user stories or splitting one story:

```gherkin
Scenario 1: Add item to cart
  # Source: Product Feature #451

Scenario 2: Remove item from cart
  # Source: Product Feature #451

Scenario 3: Apply discount code
  # Source: Checkout Feature #789
```

This traceability helps teams track changes and map back to requirements.

---

## Practical Example: Before and After

### ❌ Before: Mixed Functional + NFR

```gherkin
Feature: AI Chat

Scenario: User sends a message
  Given the AI chat window is open
  And a WebSocket connection established to the "/ai/chat" namespace
  And the connection uses JWT token authentication
  When the user clicks send
  Then the message appears in the chat
  And a WebSocket reconnects automatically with 10 retry attempts
  And credits are reserved atomically before processing
```

**Problems:** namespace routing, JWT token, reconnect logic, atomic reservation — all internal NFRs.

### ✅ After: Functional Only

```gherkin
Feature: AI Chat – User Messaging

Scenario: User sends a message and receives a response
  Given the AI chat window is open
  When the user types "Show my data" and presses Send
  Then the message appears in the chat as a blue bubble
  And a loading indicator displays
  And the AI response appears in the chat
  And the user's session consumption updates

Scenario: User receives error on connection loss
  Given the user has sent a message and is waiting for response
  When the network connection drops
  Then an error message "Connection lost" displays
  And the loading indicator clears
```

---

## NFR Pattern Examples

### Pattern 1: Feature Flags

Two valid handling paths depending on whether the flag has user-observable toggle behavior in the feature under test.

#### 1a. Pure deployment gate → strip

If the flag is a hidden deployment/tenant-config gate that no scenario tests directly, strip it. Assume the feature is enabled and lean on the permission-based Given instead.

```gherkin
❌ Given the AI chat feature flag is enabled for the tenant
   And the tenant's company configuration has AI enabled
✅ Given the user has the "AI_USE" permission
```

Deployment flags → removed. Permission-based visibility → kept (user-observable).

#### 1b. User-observable toggle → soften and document in the gating header

If the pitch describes a scenario that tests the flag's user-observable toggle behavior (e.g. "the nav item hides when the flag is off"), you need to preserve the flag's semantics — but the wording `feature flag is enabled/disabled` is still a deployment idiom. **Soften the wording to what a tenant admin would say** (they toggle "AI Reports" on for their org; they don't "enable the useAiReports feature flag"), and **document the mapping in the gating metadata header block** at the top of the `GherkinBDD.txt` file so the internal identifier is preserved for reviewers.

Header (top of file):

```
Feature Flags:
  - useAiReports → "AI Reports is enabled/disabled for the tenant"
```

Scenarios (softened, user-observable):

```gherkin
❌ Background:
     Given the 'useAiReports' feature flag is enabled for the tenant

❌ Scenario: Nav item hidden when the feature flag is off
     Given the 'useAiReports' feature flag is disabled for the tenant

✅ Background:
     Given AI Reports is enabled for the tenant

✅ Scenario: Nav item hidden when AI Reports is disabled for the tenant
     Given AI Reports is disabled for the tenant
```

**How to decide 1a vs 1b:**

- Does any scenario explicitly test the flag toggling on/off? → **1b** (soften + document).
- Is the flag purely a hidden config that never appears in a `When`/`Then`? → **1a** (strip).
- Ambiguous? → Prefer **1b**, since the gating header block preserves the internal identifier at zero scenario cost. See `../examples/EAS-3288_Reporting_Agent.GherkinBDD.txt` for the canonical implementation (header block + Scenario 2 testing the disabled state).

---

### Pattern 2: Internal Retry / Connection Logic

```gherkin
❌ When reconnection delay starts at 1 second
   And maximum delay is 30 seconds
   And randomization factor of 0.5 is applied
   Then the connection re-establishes
✅ When the connection drops and re-establishes
   Then the message send resumes
   And the user doesn't lose progress
```

Retry logic, delays, randomization → removed. User-observable reconnection → kept.

---

### Pattern 3: Atomic Guarantees

```gherkin
❌ Then credits are reserved atomically before processing
   And double-spending is prevented
✅ Given the user has 100 credits
   When the user sends a message consuming 25 credits
   Then the balance updates to 75
```

Atomic locks, transaction semantics → removed. Balance accuracy → kept (observable).

---

### Pattern 4: Design Specifications (Hex Codes)

```gherkin
❌ Then colors are: "#3b82f6", "#10b981", "#f59e0b", "#ef4444"
✅ Then each dataset gets a distinct color
   And colors are reused consistently beyond 8 datasets
```

Hex codes → removed to a design spec. Observability (distinct colors) → kept.

---

## Quick Decision Tree: Functional vs NFR?

**Q: Does the scenario mention...**

- Feature flags, deployment config, tenant setup? → **NFR (deployment)**
- WebSocket, reconnect, retry, timeout, connection protocol? → **NFR (reliability)**
- Rate limit, concurrent cap, requests-per-minute? → **NFR (scalability)**
- Database, API endpoint, namespace, JWT, checkpointer? → **NFR (architecture)**
- Hex colors, font names, pixel dimensions? → **Design spec** (unless observable UI consistency is the point)
- Atomic reservation, transactional guarantee, double-spend prevention? → **NFR (transaction)**

**If YES to any above** → Move to NFR specification. Write a functional alternative.

**If NO to all above** → Check:
- Is there a user-initiated action (`When`)? ✓
- Is there an observable outcome (`Then`)? ✓

Both YES → Functional requirement ✅

### Meta / scope / process content (NOT a scenario, even though it has a `Then`)

A clause can have a grammatical `When`/`Then` and still NOT be a functional scenario. Route these to `## Out of Scope / Meta` instead of numbering them:

| Meta pattern | Example | Why it's not a scenario |
|---|---|---|
| Negative-scope claim | `Then no Stock Needed to PO action is added` | Asserts absence in a diff/roadmap, not feature behavior |
| Test-run report | `Then 641 Jest suites pass` | Describes tests that already ran, not user-observable behavior |
| Process / release-activity claim | `Then local proof is not production acceptance` | Meta claim about what evidence means |
| Cross-ticket routing | `Then EAS-4137 remains separate` | Scope-routing note, not behavior |

**Exception — architectural contracts phrased as boundaries.** "The framework does not expose generic REST/SQL access" or "Agent Settings cannot execute LUI commands" ARE scenarios: a regression test in the delivered codebase would fail if the contract were violated. The test: **would a regression test in the delivered codebase fail if this were violated?** Yes → scenario. No (the only "test" is re-reading a diff or roadmap) → meta.

This is the most common failure mode when the pitch is framed as an "acceptance authority" or "implementation spec" — those documents bundle real ACs with scope/evidence/process sections, and all of it looks authoritative. Apply Step 8 of the SKILL rigorously.

---

## When NOT to Use This Skill

This skill focuses on **functional requirements only**. For:
- **Performance specs** (latency, throughput) → See performance NFR template
- **Reliability specs** (uptime, failure modes) → See reliability NFR template
- **Accessibility specs** (WCAG, screen readers) → See accessibility NFR template
- **Security specs** (encryption, token handling) → See security NFR template
