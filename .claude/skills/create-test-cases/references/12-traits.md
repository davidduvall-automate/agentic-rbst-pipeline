# The 12 Traits of Highly Effective Tests (MANDATORY)

The RBST quality bar for individual test cases. Every test case — whether newly authored, rewritten from a legacy test, or upgraded interactively — must satisfy all 12 traits.

This document is the single canonical spec for the traits. Every skill and doc that mentions them links here instead of restating the table.

---

## Why 12 traits, not one big rule

A test that passes the [title convention](./title-convention.md) and the [AAA pattern](./aaa-pattern.md) can still be a **bad test** — flaky, redundant, or unreadable. The 12 traits catch the semantic and process-level failures that structural checks miss:

- **Structural traits** (2, 3, 5, 8, 12) prevent flaky, environment-dependent, or unreproducible tests.
- **Semantic traits** (1, 6, 7, 11) make sure the test communicates its intent to the reader.
- **Enforcement traits** (4, 9, 10) push the test toward being automatable and CI-friendly.

Each trait maps to a real class of drift we've seen in production Test Sets. The "Common Violations" section at the end catches the four highest-frequency failures.

---

## The 12 Traits

| # | Trait | What to check | Class |
|---|---|---|---|
| 1 | **Atomic** | Tests exactly one behavior or scenario — not an umbrella for multiple features. | semantic |
| 2 | **Independent** | Does not depend on other tests, shared mutable state, or hardcoded pre-existing data. The `Preconditions` column fully describes the required state so the test can run in any order. | structural |
| 3 | **Repeatable** | Produces the same result every run. Includes a teardown / cleanup step if the test creates or mutates data. | structural |
| 4 | **Self-validating** | Every step has a clear observable expected result — no ambiguous "check the page" outcomes. Every `assert` Step Action starts with `Verify`; every `assert` Step Expected Result is non-empty. See [The "Verify" rule](./aaa-pattern.md#the-verify-rule-mandatory). | enforcement |
| 5 | **Focused** | Single responsibility. Split if two distinct behaviors are being tested. Exactly one `act` step (except the [documented boundary pattern](./aaa-pattern.md#boundary-pattern-exception)). | structural |
| 6 | **Clear** | Title follows the [RBST title convention](./title-convention.md) and passes the [Descriptiveness Bar](./title-convention.md#the-descriptiveness-bar). Steps use plain English — no wiki markup, abbreviations, or backend jargon. | semantic |
| 7 | **Complete** | Covers the full user-observable scenario end-to-end, not just the happy path or a fragment of the flow. | semantic |
| 8 | **Reliable** | No conditional steps ("if a dialog appears, click…"). Preconditions guarantee state; setup steps create state. Never both. | structural |
| 9 | **Fast** | No unnecessary waits, polls, or arbitrary sleeps. Assertions are direct; setup is minimal. | enforcement |
| 10 | **Maintainable** | Uses stable UI-layer language — button labels, field names, page titles. No hardcoded record IDs, database values, or internal API endpoints in step text. | enforcement |
| 11 | **Traceable** | Title, description, and/or labels link back to the specific requirement, ticket, or user story the test covers. In RBST, this is enforced by `Linked Work Item`, the `@EAS-####`/`@HIVE-####` Ticket label, and the `Requirement Test Case IDs` column. | semantic |
| 12 | **Role-aware** | `User Group` field expresses the actor for the test. Never a login step in the steps body; role context is metadata, not procedure. | structural |

---

## The four most common violations (60%+ of trait failures)

Real-world audit data — these four account for the majority of trait failures we've seen when upgrading legacy Test Sets:

**V-1: Missing teardown when the test creates data** — violates **Repeatable (3)**.
Fix: add a numbered teardown step at the end that deletes or reverts anything the test created. If the created record has a dependency graph, delete in reverse order.

**V-2: Hardcoded data that must pre-exist** — violates **Independent (2)** and **Repeatable (3)**.
Fix: move the data reference to a `[SEEDED_XXX]` placeholder in Step Data and declare the record in `Preconditions`. See [`preconditions.md`](./preconditions.md).

**V-3: Conditional steps ("if X, then Y")** — violates **Reliable (8)**.
Fix: guarantee the branch in `Preconditions`. If the test needs the "X is true" path, `Preconditions` should say `X is true`, and the test steps should assume that fact. Never write both branches.

**V-4: Login step as Step 1** — violates **Role-aware (12)**.
Fix: delete the login step. Role context lives in `User Group`. Step 1 is always a navigation step to the feature under test.

Other frequent violations:

- **Playwright assertions on non-`Verify` steps** — violates **Self-validating (4)**. Assertions only on `assert` rows.
- **Wiki markup or abbreviations in step text** (`*bold*`, `_italic_`, `pkw` for "planned work") — violates **Clear (6)** and **Maintainable (10)**.
- **Umbrella titles like "Verify User Management Works"** — violates **Atomic (1)**, **Clear (6)**, and the [Descriptiveness Bar](./title-convention.md#the-descriptiveness-bar).

---

## Quick self-check (run before finalizing any test case)

A 30-second checklist a reviewer can run before pressing "approve" on a test case:

- [ ] Title follows the [RBST title convention](./title-convention.md) — 2-, 3-, or 4-part shape, outcome begins with `Verify` followed by a capital letter, passes the Descriptiveness Bar. *(Traits 1, 6, 11)*
- [ ] No other test in the same set covers the same single behavior. *(Trait 1)*
- [ ] Exactly one `act` step (or a documented [boundary pattern](./aaa-pattern.md#boundary-pattern-exception) with multiple act/assert cycles). *(Trait 5)*
- [ ] `Preconditions` is self-contained: every identity fact (permission, role) and every `[SEEDED_XXX]` reference is declared. No implicit dependencies. *(Traits 2, 8, 12)*
- [ ] Steps use stable UI labels, not IDs or backend terms. No wiki markup. *(Traits 6, 10)*
- [ ] Every `assert` Step Action starts with `Verify`; every `assert` Step Expected Result is non-empty and describes an observable outcome. *(Trait 4)*
- [ ] `Priority` reflects the actual release impact, and the `@regression`/`@smoke` labels match per the priority-driven rule in [`labels.md`](./labels.md). *(Trait 11)*
- [ ] Step 1 is a navigation step — never a login step. *(Trait 12)*
- [ ] If the test creates or mutates data, a teardown step is present at the end. *(Trait 3)*
- [ ] No conditional steps ("if …, do …"). *(Trait 8)*

If any check fails, revise the test before advancing. The traits are a **hard gate** for RBST-compliant test cases, not a set of suggestions.

---

## Cross-references

- **The title convention** — how the title itself communicates the requirement being tested: [`title-convention.md`](./title-convention.md).
- **The AAA pattern** — the arrange/act/assert structure every RBST test follows, including the boundary-pattern exception referenced in Trait 5, the "Verify" rule referenced in Trait 4, and the multi-assert pattern: [`aaa-pattern.md`](./aaa-pattern.md).
- **Preconditions rules** — the "Field vs. Arrange Steps" decision that governs Traits 2, 8, and 12: [`preconditions.md`](./preconditions.md).
- **Closed label set** — the labels a test must carry per Trait 11: [`labels.md`](./labels.md).
- **Machine-checkable enforcement** — the validator that catches structural violations of Traits 4 (Verify prefix, non-empty expected), 6 (title regex), 11 (linked work item), and 12 (valid user group): imported constants from [`rbst.enums`](../../../lib/rbst/scripts/rbst/enums.py).
