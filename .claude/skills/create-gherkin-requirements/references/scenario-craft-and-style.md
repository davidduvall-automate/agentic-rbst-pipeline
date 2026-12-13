# Scenario Craft & Style Reference

Adapted from the internal *Writing Good BDD Gherkin* reference (which synthesizes Andy Knight's Automation Panda series), re-exemplified against EAS domains.

**Division of labor with the other references:** `gherkin-methodology.md` decides *whether a clause belongs in a scenario at all* (functional vs. NFR vs. meta). This document assumes that question is already answered and covers *how to phrase and size a scenario once you know it's functional* — the craft that determines whether a reader who has never seen the feature can understand it.

## Contents

1. [The Two Governing Rules](#the-two-governing-rules)
2. [One Scenario, One Behavior](#one-scenario-one-behavior)
3. [Declarative Beats Imperative](#declarative-beats-imperative)
4. [Third Person, Present Tense, Always](#third-person-present-tense-always)
5. [Subject–Predicate Steps — No Fragments](#subjectpredicate-steps--no-fragments)
6. [Scenario Titles](#scenario-titles)
7. [Scenario Outline Sizing](#scenario-outline-sizing)
8. [Background Discipline](#background-discipline)
9. [Independence: Setup Dependency vs. Execution Dependency](#independence-setup-dependency-vs-execution-dependency)
10. [Then Only Asserts](#then-only-asserts)
11. [Quick Reference Checklist](#quick-reference-checklist)

---

## The Two Governing Rules

- **The Golden Gherkin Rule.** Treat other readers as you would want to be treated. Write Gherkin so people who don't know the feature will understand it.
- **The Cardinal Rule of BDD.** One scenario, one behavior.

Nearly every rule below is a corollary of one of these two.

---

## One Scenario, One Behavior

A pitch AC that narrates a mini-journey — "the user does A and sees B, then does C and sees D" — describes **two behaviors**, not one. It becomes two sequentially-numbered scenarios, not one scenario with two `When`/`Then` pairs. `Given`–`When`–`Then` steps must not repeat within a scenario: a `Given` may not follow a `When`, and a `When` may not follow a `Then`. If honoring that order doesn't work, the AC is covering more than one behavior — which is information, not an obstacle.

**This is not agent normalization.** Splitting doesn't invent or reinterpret anything — every word of substance still comes from the pitch. It only decides which scenario boundary each existing word belongs in. Traceability downstream keys off `Scenario N` / `SCN-N`, never off the pitch's `AC-N`, so producing more scenarios than the pitch had ACs is expected and safe.

### Worked example

```gherkin
❌ AC-12: Technician searches the materials catalog and opens a result
   Given the technician is on the Materials Catalog screen
   When the technician searches the catalog for SKU "BRK-2201"
   Then materials matching "BRK-2201" are listed
   When the technician opens the first result in the list
   Then the material detail page is displayed
```

```gherkin
✅ Scenario 12: Materials catalog search by SKU
     Given the technician is on the Materials Catalog screen
     When the technician searches the catalog for SKU "BRK-2201"
     Then materials matching "BRK-2201" are listed

   Scenario 13: Opening a material from search results
     Given materials catalog search results for SKU "BRK-2201" are displayed
     When the technician opens the first result in the list
     Then the material detail page for the selected material is displayed
```

Scenario 13's `Given` restates — in the pitch's own terms — the state Scenario 12's `When` produces. It does not require Scenario 12 to have actually run first (see [Independence](#independence-setup-dependency-vs-execution-dependency)).

### When NOT to split

If the "second sentence" is really the same discrete action narrated over two clauses — "the user types a value and submits it" — that's one action, not two. Keep it as a single `When` with an `And` continuation. The test: **would a reader need a fresh trigger to get from the first `Then` to the second action?** If yes, split. If the second clause is just finishing the first action, don't.

### Narrow exception: standing invariants with no discrete trigger

A small class of ACs assert a permanent, always-true negative capability with nothing that "triggers" it — e.g. "the Drafts system folder can never be renamed, deleted, or shared." These may stay `Given` → `Then` with no `When`. Keep this exception narrow: the moment the fact only becomes true *after* a specific action (a user attempts the blocked action, say), name that action as the `When` instead of leaving the assertion floating. When in doubt, do **not** invent a fake `When` just to satisfy the ordering rule — that's step-type laundering (see [Then Only Asserts](#then-only-asserts)) and it's worse than leaving the exception visible.

---

## Declarative Beats Imperative

Imperative steps describe *how* an action is performed — the mechanics. Declarative steps describe *what* is being accomplished and leave the how to whatever consumes the Gherkin next. In this pipeline, that consumer is `@create-test-cases`: its `act` step ("Rule 3" in `.claude/skills/create-test-cases/references/gherkin-to-steps.md`) is where a literal click/type/select sequence belongs. The Gherkin `When` should stop at business intent.

```gherkin
❌ When the homeowner clicks the Quick Air Conditioning icon
   And the homeowner clicks the Quantity field
   And the homeowner types "-"
   And the homeowner types "5"
   And the homeowner clicks Save
```

```gherkin
✅ When the homeowner enters a Quick Air Conditioning quantity of "-5"
```

**Practical test:** read the step aloud to someone who has never seen this feature. If they can tell you what the product does, it's declarative enough. If they can only tell you which buttons get pressed, it isn't. Declarative steps also survive UI redesigns — when a field becomes a modal, a declarative `When` stays true; an imperative one needs a rewrite.

---

## Third Person, Present Tense, Always

Every step — `Given`, `When`, `Then`, `And`, `But` — is **third person** and **present tense**, with no exceptions. Mixing first and third person in the same file reads like two authors arguing.

- **Never "I."** `Given I am authenticated as an Admin user` is wrong even though it's the oldest default in this pipeline's own template — the correct form is `Given the user is authenticated as an Admin user` (or the specific role: `Given the Data Coordinator is authenticated`). Naming the actor in third person also surfaces role-specific behavior that "I" hides.
- **`Given` describes state**, not an action in progress. `Given the user opens the AI Reports screen` reads like a `When` because "opens" is an action; the state version is either `Given the AI Reports screen is displayed` or — if opening the screen really is the trigger under test — it belongs in `When`, not `Given`.
- **`When` is present tense**, one action, happening now: `When the agent searches the queue for "billing"`, not `searched` (past) or `will search` (future).
- **`Then` is present tense**, an assertion about a property of the product right now: `Then only tickets matching "billing" are listed`, not `will be listed`. Future tense quietly reintroduces a timeline, which is the procedural mindset this whole document exists to avoid.

```gherkin
❌ Given I am authenticated as an Admin user
   And the agent navigates to the ticket queue
   When the agent searched the queue for "billing"
   Then matching tickets will be listed

✅ Given the user is authenticated as an Admin user
   And the ticket queue is displayed
   When the agent searches the queue for "billing"
   Then only tickets matching "billing" are listed
```

A past-tense or perfect-tense `Given` is fine when it genuinely describes a **completed prior state**, not an action happening now: `Given a report has been generated`, `Given a report was shared with the user by someone else`. The distinction is tense-as-current-action (`opens`, `generates`, `clicks` — reads like a `When`) versus tense-as-established-precondition (`has been generated`, `was shared`, `is displayed` — reads like a `Given`).

---

## Subject–Predicate Steps — No Fragments

Every `And`/`But` continuation needs its own subject and predicate. A fragment is ambiguous and gets reused wrongly the next time someone needs a similar step.

```gherkin
❌ Then the results page lists matching work orders
   And the work order count
   And the applied filters
```

```gherkin
✅ Then the results page lists matching work orders
   And the results page displays the total work order count
   And the results page displays the applied filters
```

Longer and unambiguous beats short and guessable, every time.

---

## Scenario Titles

A `Scenario N: <Title>` is carried forward from the pitch's `AC-N: <Title>` (see SKILL.md Step 5), but two mechanical cleanups apply — neither invents content, both are formatting fixes:

1. **No assertion-verb prefix.** Strip a leading `Verify`/`Assert`/`Should` if the pitch's AC title has one. `Verify that the agent can reassign a ticket` → `Ticket reassignment`. *(This is a different convention from the CSV test-case title, which the `@create-test-cases` stage deliberately prefixes with `Verify` per `.claude/skills/create-test-cases/references/title-convention.md` — that's the Xray/Jira test-management convention for a different artifact and audience. Don't let one bleed into the other.)*
2. **No behavior-merging conjunction.** A title needing "and"/"or"/"because"/"since"/"so" to join two different flows is usually two behaviors wearing one title — split the scenario (see [above](#one-scenario-one-behavior)) and give each half its own title.

**This is not the same as banning every "and"/"or" in a title.** A conjunction that joins items in a genuine list, or names one toggle/dual-direction action, is fine — it isn't hiding a second behavior:

```gherkin
✅ Expand and collapse folders          # one toggle behavior, not two
✅ Move a report into or out of a folder # one action, two directions
✅ Table paging, sorting, and column filtering  # a list of related capabilities
```

versus a real merge that should split:

```gherkin
❌ The user can request a quote from the home page banner or from the pricing page
✅ Two scenarios, or one Scenario Outline: "Quote request from each entry point"
```

| Weak title | Better title |
|---|---|
| Verify that the technician can reassign a work order | Work order reassignment |
| The AI Reports menu item should be hidden when the feature flag is off | AI Reports menu item is hidden when AI Reports is disabled for the tenant |
| Assert overdue invoices are displayed in red | Overdue invoices are displayed in red |
| The user can export a report from the toolbar as CSV or as PDF, depending on the button clicked | Two scenarios, or one Scenario Outline: "Report export by format" |

If a good title is hard to write, the scenario is usually not actually scoped to one behavior yet — go back and check before spending more time on the title itself.

---

## Scenario Outline Sizing

An `Examples:` table is specification by example — a handful of illustrative rows, not a data-driven test harness. Before adding a row or column, ask:

1. **Does this row exercise a distinct equivalence class?** Two rows hitting the same code path with different-looking values buy nothing.
2. **Does every combination actually need coverage?** `N` columns with `M` values each is up to `M^N` rows. Prefer each input appearing once over full combinatorics.
3. **Do any columns represent separate behaviors?** If two columns are never referenced together in the same step, split the outline by column instead.
4. **Does the reader need to see this data,** or can the value be named as a class and hidden in the test-case step instead (`@create-test-cases` resolves named classes like "an expired card" into concrete field values)?

```gherkin
Scenario Outline 5: Reservation rate validation rejects invalid day-rate amounts
  Given the user is configuring a Reservation Rate
  When the user enters "<amount>" as the day rate
  Then the form displays the "<message>" validation message

  Examples:
    | amount  | message                          |
    | 0       | Day rate must be greater than 0  |
    | -25.00  | Day rate must be greater than 0  |
    | 25.005  | Day rate supports two decimals   |
    | abc     | Day rate must be a number        |
```

Four rows, four distinct rules (zero, negative, precision, type). Adding `-30.00` would add a row and no new information.

---

## Background Discipline

`Background:` runs before every scenario in the file, so it earns its keep only when the state is genuinely shared by **all** of them.

- Keep it to a couple of steps.
- Keep every step a `Given` — never a `When`/`Then` hiding in `Background`.
- If it only applies to *some* scenarios, it belongs in those scenarios, not `Background`.
- Keep it declarative — a long `Background` is usually setup detail that should be a precondition closer to where it's actually used.

(Full mechanics — when to omit `Background:` entirely, indentation — are in `../SKILL.md` § Output File Structure.)

---

## Independence: Setup Dependency vs. Execution Dependency

"Scenarios must be independent" does not mean scenarios can't build on each other narratively. It means each scenario's own `Given` steps must be sufficient to run it — first, last, alone, or in any order.

- **Setup dependency (fine):** Scenario 13's `Given materials catalog search results for SKU "BRK-2201" are displayed` describes a state Scenario 12's `When` produces, without requiring Scenario 12 to have actually executed.
- **Execution dependency (a defect):** a scenario that only passes because a *different* scenario happened to run immediately before it and left the system in a particular state.

This is exactly what makes splitting a multi-behavior AC (§ [One Scenario, One Behavior](#one-scenario-one-behavior)) safe rather than risky: the second scenario declares the precondition it needs in its own `Given`, in the pitch's own words — it doesn't require the first scenario to run.

---

## Then Only Asserts

`Then`/`And` verify an observable outcome. They never take an action and never perform cleanup. If a pitch narrates something like "...and then the test data is removed," that's process/test-evidence language — route it to `## Non-Functional Notes` or `## Out of Scope / Meta` (see SKILL.md Step 8), not into a `Then`.

Relabeling an assertion as a `When` (or an action as a `Then`) to force a scenario to "parse cleanly" is **step-type laundering**: the scenario still parses, but it now lies about its own structure. If the honest labeling doesn't fit the Given→When→Then order, the scenario is covering more than one behavior — split it (§ [One Scenario, One Behavior](#one-scenario-one-behavior)) instead of relabeling a step.

---

## Quick Reference Checklist

- [ ] Exactly one `When` per scenario (or a documented standing-invariant exception) — no repeated `Given`→`When`→`Then` cycles
- [ ] Every step is third person, present tense — no `I`, no past/future tense
- [ ] `Given` describes state; `When` performs one action; `Then` only asserts
- [ ] No click-by-click mechanics in `When` — one action at the level of business intent
- [ ] Every `And`/`But` is a complete subject–predicate phrase, not a fragment
- [ ] Scenario title has no `Verify`/`Assert`/`Should` prefix and no behavior-merging conjunction (lists and single-toggle actions are fine)
- [ ] Every `Examples:` row is a distinct equivalence class; no full combinatorial sprawl
- [ ] `Background:` holds only state genuinely shared by every scenario in the file
- [ ] Every scenario's `Given` is sufficient to run it alone — no execution dependency on another scenario
