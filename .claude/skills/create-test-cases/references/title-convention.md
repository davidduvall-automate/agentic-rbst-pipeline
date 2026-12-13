# Test Case Title Convention (MANDATORY)

The single canonical spec for RBST test case titles. This document is the
source of truth for the human-readable rules. The machine-checkable regex
lives at `rbst.enums.TITLE_RE_PATTERN` — validators import it directly;
this document quotes it once for reference.

---

## Why the title matters

EpicAISystems practises **requirement-based system testing (RBST)**. Every test verifies
a specific system contract. The title is that contract, rendered in plain
English.

Concretely, this means a reader browsing a Test Plan should be able to tell
what each test verifies **without opening a single test case**. A stack of
titles is a stack of requirement claims about the system-under-test — read
the titles top-to-bottom and you should have a functional understanding of
what's guaranteed to work.

If the title fails that bar — if the reader has to open the test to know
what's being verified — the title is the bug, not the reader.

Every rule below serves that outcome.

---

## The three shapes

Every RBST test title has one of three shapes:

```
2-part:  <Module> - Verify <Outcome>[ when <Action/Scenario>]
3-part:  <Module> - <Sub Module> - Verify <Outcome>[ when <Action/Scenario>]
4-part:  <Module> - <Sub Module> - <Sub Section> - Verify <Outcome>[ when <Action/Scenario>]
```

**Enforcement regex** (defined at `rbst.enums.TITLE_RE_PATTERN`, imported by
`validate.py`):

```regex
^(\[[^\]]+\] )?[^-]+ - ([^-]+ - )?([^-]+ - )?Verify [A-Z]
```

The regex only checks *shape* (materials + `Verify` prefix + capital letter after
`Verify`). The leading `[KEY]` group exists only so legacy HIVE
regression-guard titles (see below) still validate — new authoring never
uses it. Voice, descriptiveness, and semantic correctness are enforced by
the additional rules below plus reviewer judgment.

### Choosing 2 vs 3 vs 4 materials

Use the smallest number of materials that lets the title pass the descriptiveness
bar (below). Don't invent Sub Modules or Sub Sections just to fill slots — a
correct 2-part title is not a violation. But **don't collapse** a genuinely
distinguishing 3- or 4-part title into a shorter shape just to shorten
either.

| Shape | Use when | Do not use when |
|---|---|---|
| **2-part** | The Module alone is enough context, the feature is a single flat surface, or the outcome plus condition makes the scope obvious. | The Module has multiple distinct sub-areas that this test doesn't clearly belong to just from the Module name. |
| **3-part** | The Module has clearly-scoped Sub Modules (e.g. `Work Orders`, `Prices`, `Access & Visibility`) and the reader benefits from knowing which one. Gating tests (`<Module> - System Switches - Verify …`, `<Module> - Feature Flags - Verify …`) always use 3-part. | The Sub Module wouldn't tell the reader anything they can't infer from the Module. |
| **4-part** | The Sub Module itself has a further named sub-area that the test belongs to (e.g. `Work Orders > Planned Work Maintenance`, `Materials > Centralized Material`, `Repair Maintenance > Cost Estimates`). | The 4th material is a description, an adjective, or a duplication of information already in the outcome — those go in the Outcome or Action/Scenario. |

---

## The materials

| Segment | Rule | Example |
|---|---|---|
| **Module** | Top-level product area, TitleCase, no product-code prefix. Derives from the feature's licensed module or its EAS navigation root. | `Assets & Homes`, `PO Receipt Capture`, `Service Pool Rates`, `Admin` |
| **Sub Module** *(optional)* | A distinct named sub-area within the Module — usually a screen, a EAS nav child, or a feature panel. Also used for the four canonical Gate strings when a gating label applies. | `Asset Detail`, `Prices`, `Work Orders`, `Access & Visibility`, `System Switches`, `Feature Flags` |
| **Sub Section** *(optional; only when Sub Module also present)* | A further distinct named sub-area within the Sub Module. Not every test needs one. | `Planned Work Maintenance`, `Cost Estimates`, `Centralized Material`, `Customer` |
| **`Verify`** | Literal token, exact capitalization, followed by a single space. Never `verify`, `Check`, `Ensure`, `Assert`. | — |
| **Outcome** | A declarative noun phrase describing the observable end state. See "Declarative Voice" below. | `Asset Is Reassigned to Selected Facility` |
| **`when <Action/Scenario>`** *(optional)* | The specific trigger or precondition. Omit when the outcome is self-describing; include when the outcome depends on a specific action or state. | `when Manage Asset Is Submitted`, `when Mandatory Fields Are Empty` |

**Forbidden:**
- Product-code prefix (`EAS - `, `BP - `, `HIVE - `). The Jira key lives in
  the `Linked Work Item` column, never the title.
- Ticket key anywhere in the title (except HIVE regression guards: `[HIVE-XXXXX] <Module> - Verify …`).
- Lowercase or misspelled `Verify`.

---

## Declarative Voice (MANDATORY)

The Outcome segment (everything after `Verify`) must be written in
**declarative voice** — a noun phrase describing what the system does or the
state it ends up in, not an imperative command describing what the user
does.

**Why:** the action is already in the test steps. Repeating it in the title
adds no information. A declarative title tells you *what to check*; an
imperative title tells you *what to do*. Only one of those is what a
requirement statement should communicate.

**Pattern:** `[Subject] Is|Are|Can|Does|Are Not|Is Not [State or Action]
[optional condition]`

### Declarative outcomes (correct)

These are **outcome fragments**, not full titles — they show only the noun
phrase that appears after `Verify`. A full title puts one of these after
`<Module> - [<Sub Module> - [<Sub Section> - ]]Verify `.

```
✅ Purchase Order Is Approved Without Leaving the Capture Flow
✅ The Scanned Quantity Is Received
✅ A Line Price Is Edited on the Review Grid
✅ Receiving Is Blocked While the Purchase Order Is Not Approved
✅ Menu Item Is Hidden when Feature Flag Is Off
✅ Over-Receipt Is Highlighted with a Warning Icon
✅ A Duplicate Document Number Is Refused at Submission
✅ Back Navigation Returns to the Confirmation Step With No Edits
✅ Tax Is Adjusted on the Purchase Order
✅ The Reviewed Lines Are Received into Inventory
```

### Imperative outcomes (rejected)

```
❌ Approve the purchase order without leaving the capture flow
❌ Receive the scanned quantity
❌ Edit a line price
❌ Block receiving while the purchase order is not approved
❌ Hide menu item when feature flag is off
❌ Highlight over-receipt
❌ Refuse duplicate document numbers at submission
❌ Go back to the confirmation step with no edits
❌ Adjust tax on the purchase order
❌ Receive the reviewed lines
```

### Edge cases

- A **noun that happens to look like a verb** is fine: `"Receive Date Defaults to Today"` — `Receive Date` is a compound noun.
- An **action name used as a subject** is fine: `"Cancellation From the Confirmation Step Returns to Upload"` — `Cancellation` is a noun here.
- When the outcome is inherently **an action the system performs**, phrase it as *the system doing it*: `"The Receipt Posts as a Single Unit"`, not `"Post the receipt as a single unit"`.

The validator flags common imperative verbs (`Approve`, `Edit`, `Click`,
`Submit`, `Cancel`, `Save`, `Send`, `Delete`, `Update`, `Add`, `Remove`,
`Select`) when they appear as the first word after `Verify`. This is a
warning, not a hard error — but every warning is a signal to rewrite.

---

## The Descriptiveness Bar

Structural conformance (regex + declarative voice) is necessary but not
sufficient. A title also has to be **descriptive enough** that a reader can
recover the requirement from the title alone.

Every title must pass three tests:

### 1. The Requirement Test

**"Reading only this title, can I state the system contract being verified?"**

- ✅ `PO Receipt Capture - Verify Menu Item Is Hidden when useImportPoReceipt Feature Flag Is Off` → contract: *the menu item is not rendered when the specific feature flag is off*
- ❌ `PO Receipt Capture - Verify Menu Item Behavior` → contract: *unknown; "behavior" is unspecified*

### 2. The Fragment Test

**"If I saw only this title in a stack of 100 tests from across the product, would I know what feature area it belongs to?"**

- ✅ `Service Pool Rates - Verify Zero-Rate Definition Rejected when Both Day Rate and Usage Are Zero` → belongs to Service Pool rate configuration
- ❌ `Verify Zero Rejected` → could be any feature that has validation

### 3. The Substitutability Test

**"Could a reader confuse this title with a *different* test in the same test plan?"**

Titles must be specific enough that no two tests in the same plan can be
mistaken for each other. The specific verb, the specific state, and the
specific trigger together do this work.

- ✅ `Work Orders - Verify Status Transitions from Open to In Progress when the Work Order Is Assigned to a Technician` → uniquely identifies the transition
- ❌ `Work Orders - Verify Status Update` → could be any of a dozen tests about status transitions

If a title fails any of the three, expand the specific noun, add a
disambiguating condition, or promote a Sub Module / Sub Section that
narrows the scope. Do not settle for structural conformance and call the
title done.

---

## Curated Exemplary Titles

Pulled from real EAS features, chosen because each **passes all three
descriptiveness tests** and demonstrates a specific pattern.

### 2-part (Module is enough context)

```
✅ Service Pool Rates - Verify Zero-Rate Definition Rejected when Both Day Rate and Usage Are Zero
✅ Air Conditioning Quick Entry - Verify Negative Quantity Is Accepted when a Air Conditioning-Only Asset Corrective Action Is Selected
✅ Assets & Homes - Verify Property ID Header Block Displays Full Property ID, Series, Year, Make, and Model when Decode Status Is Success
✅ AI Reports - Verify Reserved Credits Are Refunded when Report Generation Is Cancelled
```

### 3-part (Sub Module narrows the surface)

```
✅ Assets & Homes - Asset Detail - Verify Asset Is Reassigned to Selected Facility when Manage Asset Is Submitted
✅ PO Receipt Capture - Access & Visibility - Verify Menu Item Is Hidden when useImportPoReceipt Feature Flag Is Off
✅ Service Pool - Rates Configuration - Verify Usage Allotment Fields Replace the Fixed-Threshold Field when Allotment Radio Is Selected
✅ Ron360 - Action Cards - Verify Proposal Card Renders with a Confirm Button when the Agent Has Sufficient Detail
```

### 4-part (Sub Section pinpoints the scope)

```
✅ Maint. & Repair - Work Orders - Planned Work Maintenance - Verify PM and Planned Boxes Are Displayed but Empty for an Asset with No Scheduled Work
✅ Repair - Repair Maintenance - Cost Estimates - Verify Estimated Labor Cost Is Included in the Repair Total when a Labor Line Is Added
✅ Assets & Homes - Home Detail - Property ID Details - Verify Decoded Variables Are Grouped by Property Category with Empty Groups Hidden
```

### Gating tests (Sub Module = the canonical Gate string)

Gating tests always use 3-part with the Sub Module set to one of
`System Switches`, `Feature Flags`, `Enhancement Codes`, or
`User Permissions`, paired with the matching Gate label.

```
✅ Admin - System Switches - Verify Cross-Facility HVAC Switch Toggles Between Enabled and Disabled States
✅ Air Conditioning Entry - System Switches - Verify Facility Field Is Enabled when Cross-Facility HVAC Switch Is On
✅ PO Receipt Capture - Feature Flags - Verify PO Receipt Capture Screen Is Rendered when useImportPoReceipt Flag Is On
✅ Service Pool - User Permissions - Verify Rate Configuration Is Read-Only when the User Lacks motorPool:edit
```

### Edge case titles

Edge-case tests carry `@edge-case` (never `@requirement`, never
`@regression`/`@smoke`) but follow the same title convention.

```
✅ Service Pool Rates - Verify Save Is Rejected with a Validation Error when Usage Allotment Amount Is Zero
✅ PO Receipt Capture - Uploading the Receipt - Verify Upload Is Rejected when File Size Exceeds 15 MB
✅ Assets & Homes - Verify Property ID Details Panel Is Hidden when Decode Status Is Failed or Pending
```

---

## Anti-Patterns (with concrete fixes)

Each anti-pattern below fails a specific check. The fix shows how to rewrite
so the title passes all three descriptiveness tests.

### AP-1 — Trailing abstract noun

```
❌ AI Chat - Verify AI Chat Icon Visibility
```

**Why wrong:** Fails the Requirement Test — the contract is unspecified. `Visibility` is a metric, not a state. Visible when? Hidden when? Under what condition?

**Fix:** Spell out the state and condition.

```
✅ AI Chat - Access & Visibility - Verify Chat Launcher Icon Is Rendered in the Toolbar for Users with the aiChat:view Permission
```

Other abstract trailing nouns to watch for: `Behavior`, `Functionality`,
`Handling`, `Support`, `Coverage`, `Feature`.

### AP-2 — Generic verb ("Works", "Functions", "Is Correct")

```
❌ PO Receipt Capture - Verify Prices Feature Works
```

**Why wrong:** Fails the Requirement Test — the contract has no observable signal. `Works` isn't a testable outcome. It gives no signal a QA engineer can assert against.

**Fix:** Name the concrete behavior.

```
✅ PO Receipt Capture - Prices - Verify Unit Price Is Recalculated when Line Quantity Is Updated on the Review Grid
```

### AP-3 — Missing trigger / scenario

```
❌ Work Orders - Verify Work Order Update
```

**Why wrong:** Fails the Substitutability Test — indistinguishable from other tests of the same feature. Which update? Which field? When? A test plan might have 30 tests about work-order updates — this title collides with all of them.

**Fix:** Add the specific field and trigger.

```
✅ Work Orders - Verify Status Transitions from Open to In Progress when the Work Order Is Assigned to a Technician
```

### AP-4 — Imperative voice

```
❌ PO Receipt Capture - Prices - Verify Edit a Line Price
```

**Why wrong:** Fails the Declarative Voice rule — the title describes setup, not the assertion. `Edit` tells the reader what to do. It doesn't tell them what will be true afterward.

**Fix:** Flip to a noun phrase describing the end state.

```
✅ PO Receipt Capture - Prices - Verify A Line Price Is Updated on the Review Grid when the User Edits and Saves
```

### AP-5 — Product-code prefix

```
❌ EAS - Assets & Homes - Asset Detail - Verify Asset Is Reassigned
```

**Why wrong:** Fails the Forbidden prefix rule. `EAS` is the project key. It lives in `Linked Work Item`, not the title.

**Fix:** Drop the prefix (regex won't match otherwise).

```
✅ Assets & Homes - Asset Detail - Verify Asset Is Reassigned when Manage Asset Is Submitted
```

### AP-6 — Missing Module

```
❌ Verify Launcher Icon Is Rendered in the Toolbar
```

**Why wrong:** Fails the Fragment Test — the reader can't locate the feature area. Without a Module, the reader has no idea what feature area this belongs to. Search in the test-plan tool will match hundreds of icon-related tests.

**Fix:** Restore the Module (and, if needed, a Sub Module).

```
✅ AI Chat - Access & Visibility - Verify Chat Launcher Icon Is Rendered in the Toolbar when the Chat Feature Flag Is On
```

### AP-7 — Vague qualifier ("Correctly", "Properly", "Successfully")

```
❌ AI Reports - Verify Report Is Displayed Correctly
```

**Why wrong:** Fails the Requirement Test — the contract is subjective. `Correctly` is a promise, not an assertion. It offloads the test's contract onto whoever reads the title.

**Fix:** Name the specific observable state.

```
✅ AI Reports - Verify Report Header Displays the Report Title, Generated Date, and Scope Band when Rendering Completes
```

### AP-8 — Lowercase / misspelled Verify

```
❌ Service Pool - verify Rate Is Applied
❌ Service Pool - Verify: Rate Is Applied
❌ Service Pool - VERIFY Rate Is Applied
```

**Why wrong:** Fails the Structural rule — the regex requires `Verify [A-Z]`. Case matters. Punctuation after `Verify` is not allowed. The token is `Verify ` (literal capital `V`, single space, then a capital letter).

**Fix:** Use the exact token.

```
✅ Service Pool - Verify Rate Is Applied when the Rate Is Configured and the Reservation Closes
```

---

## HIVE regression guards — no title prefix

Tests that guard a HIVE bug fix **do not** put the HIVE key in the title.
Older tests still have titles like `[HIVE-17920] Workflows - Verify …` from
before the ticket-key rule, but new tests follow the standard shape and put
the HIVE key in the `@HIVE-####` Ticket label (see the closed label set)
plus the `Linked Work Item` column when applicable. This keeps title
mechanics uniform across the whole test plan.

```
✅ Workflows - Verify Deleted Steps Are Not Rehydrated on Reload   (label: @HIVE-17920)
❌ [HIVE-17920] Workflows - Verify Deleted Steps Are Not Rehydrated on Reload
```

---

## The rule in one paragraph

Every RBST test title is a **requirement statement** — a specific,
observable, testable claim about the system, phrased so a reader can
reconstruct what's being verified without opening the test. It has 2, 3, or
4 dash-separated materials followed by `Verify` and a declarative noun phrase
describing the end state. The materials locate the feature; `Verify` marks the
assertion; the noun phrase names the contract; the optional `when …` names
the trigger. Product-code prefixes, imperative voice, generic verbs, and
abstract trailing nouns all break the requirement statement — they are
therefore forbidden or discouraged, whichever is stricter.

---

## Cross-references

- **Assert-step `Verify` rule** — every `assert` row's `Step Action` also
  starts with `Verify`. Constant: `rbst.enums.ASSERT_ACTION_PREFIX`.
  Rationale: assert-step `Step Action` is the mini-title of the assertion
  the step verifies; same reasoning as this document. See
  [`aaa-pattern.md`](./aaa-pattern.md#the-verify-rule-mandatory).
- **Closed label set** — Module, Sub Module, and Gate segments must pair
  with the corresponding closed-set labels. See
  [`labels.md`](./labels.md) for the
  label rules and [`rbst.labels.GATING_LABEL_TITLE_SEGMENT`](../../../lib/rbst/scripts/rbst/labels.py)
  for the exact canonical Sub Module ↔ Gate label pairings.
- **Requirement analysis** — the `test_case` field in
  `RequirementAnalysis.json` should be a **single sentence** describing what
  the test will verify. It's a description, not the final CSV title. The
  final title (which must follow this document) is written at the
  `@create-test-cases` stage. See
  [`create-requirement-analysis/references/requirement-analysis-guide.md`](../../create-requirement-analysis/references/requirement-analysis-guide.md).
- **Machine-checkable regex** — imported from
  `rbst.enums.TITLE_RE_PATTERN` /
  [`rbst.enums.TITLE_RE`](../../../lib/rbst/scripts/rbst/enums.py). Do not
  re-quote or re-compile this regex anywhere else in the codebase — import
  it.
