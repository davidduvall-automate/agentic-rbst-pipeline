# RBST Labels (Closed Set) — MANDATORY

Every RBST test case's `Labels` column is populated from a **closed vocabulary** — seven dimensions in total: six fully-enumerable ones plus one pattern-validated dimension (Ticket), all stacking on the same test case. Anything outside this set causes validation to fail.

This document is the single canonical spec for RBST labels. Every skill and doc that mentions the label rules links here.

---

## Why a closed label set

Free-form labels seem convenient during authoring but become a nightmare at query time. A Test Set with `@ui-test`, `@ui`, `@ui-only`, and `@user-interface` is technically the same intent expressed four ways — filter searches miss tests, dashboards misreport coverage, and every reviewer has to memorize an ever-growing folklore of "what does this label mean here."

The RBST closed set eliminates that class of drift by:

- **Fully enumerating** the vocabulary. Every allowed label appears in `rbst.labels.FIXED_RBST_LABELS` and its friends. If it's not in the enum, it's not valid.
- **Requiring exactly one label per closed dimension** where the dimension is exclusive (Category, Test Type, Module) — you can't accidentally split coverage across two synonyms.
- **Driving Priority-dependent labels from Priority itself**, not from the author's judgment — so `@regression` / `@smoke` classifications don't drift over time.
- **Pattern-validating the one open dimension** (Ticket labels) so it's still constrained.

Machine enforcement lives in [`rbst.labels`](../../../lib/rbst/scripts/rbst/labels.py); the human spec is here.

---

## The 7 label dimensions

Every RBST test case's `Labels` column is a space-separated list, in a single quoted cell, drawn from exactly these dimensions:

| # | Dimension | Cardinality | Values |
|---|-----------|-------------|--------|
| 1 | **Category** | exactly 1 | `@requirement` OR `@edge-case` |
| 2 | **Priority-driven** | 0–2 | `@regression`, `@smoke` — driven by Priority, never hand-picked. **Requirement tests only.** |
| 3 | **Test Type** | exactly 1 | `@functional`, `@ui`, `@e2e`, `@api` — paired 1:1 with the CSV `Test Type` field value `FUNCTIONAL` / `UI` / `E2E` / `API` (see [Test Type — the decision tree](#test-type--the-decision-tree)) |
| 4 | **Gate** | 0–1 | `@system-switch`, `@enhancement-code`, `@feature-flag`, `@user-permission` |
| 5 | **Module** | exactly 1 | One enhancement-code tag (`@EpicAISystemsWOR`, `@EpicAISystemsAI`, `@EpicAISystemsTIR`, …) OR `@EpicAISystemsCORE` |
| 6 | **Ticket** | 1+ | `@EAS-####` / `@HIVE-####` — pattern-validated, not enumerated |
| 7 | **Architectural** | 0+ | `@one-way-door`, `@destructive`, `@multi-user`, `@multi-tenant`, `@multi-facility` |

Row-legal example labels:

```
"@requirement @functional @EpicAISystemsFUE @EAS-180"
"@requirement @regression @api @EpicAISystemsFUE @EAS-180"
"@requirement @regression @smoke @functional @EpicAISystemsFUE @EAS-180"
"@requirement @regression @system-switch @functional @EpicAISystemsFUE @EAS-180"
"@edge-case @functional @EpicAISystemsCORE @EAS-180"
```

Any of these rows are complete: exactly one Category, one Test Type, one Module, at least one Ticket, and Priority-driven `@regression`/`@smoke` (or none, for `@edge-case`). Gate + Architectural are optional per row.

---

## The complete closed set

The single authoritative table of every allowed RBST label:

| Label | Dimension | When it applies |
|-------|-----------|-----------------|
| `@requirement` | Category (exactly 1) | Required on every RBST-authored test case. Traces to a specific Acceptance Criterion. |
| `@edge-case` | Category (exactly 1) | Required on every edge-case test case. Extra coverage beyond the ACs. NEVER combines with `@requirement` or with `@regression`/`@smoke`. |
| `@regression` | Priority-driven (0–2) | `@requirement` cases only. Required on `Blocker`, `Critical`, and `Major` per the [Priority → Labels matrix](#priority--labels-matrix). |
| `@smoke` | Priority-driven (0–2) | `@requirement` cases only. Required on `Blocker` and `Critical` per the [smoke admission criteria](#priority--labels-matrix). |
| `@functional` | Test Type (exactly 1) | Verifies a business requirement / acceptance criterion — the happy path, a business rule (alone or in combination), field-level validation, a permission variant, a negative path, or a state transition — regardless of whether the test is driven manually or via Playwright. **The default Test Type for RBST-authored cases.** Paired CSV `Test Type` field: `FUNCTIONAL`. Un-retired in v2.9 with a stricter definition than its pre-v2.8 meaning. |
| `@ui` | Test Type (exactly 1) | Verifies the presentation layer itself — cross-browser layout, responsive design, DOM structure, focus order, realistic content-length survival — not a business rule that happens to run in a browser (that is `@functional`). Paired CSV `Test Type` field: `UI`. Narrowed in v2.9. |
| `@e2e` | Test Type (exactly 1) | A complete, multi-system user journey (UI + services + database + third-party integrations), deliberately kept to a small, curated, revenue-/compliance-critical suite. Not a substitute for validation-rule or edge-case coverage — that belongs in `@functional`/`@api`. Paired CSV `Test Type` field: `E2E`. Promoted from the Architectural dimension in v2.9 with a stricter bar than the old "spans multiple modules" tag. Never combines with `@smoke` (too slow/fragile for the admission bar). |
| `@api` | Test Type (exactly 1) | Treats the service as a black box and exercises its public REST/GraphQL surface exactly as a client would, no UI involved: status codes, payloads, authentication/authorization (including the negative case — can user A read user B's record?), validation failures and their error bodies, pagination boundaries, idempotency/duplicate submission, and rate-limiting/timeout behavior. Paired CSV `Test Type` field: `API`. |
| `@system-switch` | Gate (0–1) | Test's core subject is a System Switch's on/off state (in-app Admin toggle). Pair with `System Switches` Sub Module segment in the title. |
| `@enhancement-code` | Gate (0–1) | Test's core subject is an Enhancement Code's tier/on-off state (tenant-tier entitlement). Pair with `Enhancement Codes` Sub Module segment. |
| `@feature-flag` | Gate (0–1) | Test's core subject is a Feature Flag's on/off state (dev/rollout toggle, not tester-controllable in-app). Pair with `Feature Flags` Sub Module segment. |
| `@user-permission` | Gate (0–1) | Test's core subject is a permission held/missing on the test account. Pair with `User Permissions` Sub Module segment. |
| One enhancement-code tag (e.g. `@EpicAISystemsWOR`, `@EpicAISystemsAI`, `@EpicAISystemsTIR`, `@EpicAISystemsFUE`) or `@EpicAISystemsCORE` | Module (exactly 1) | Names the licensed module the test's terminal outcome belongs to; `@EpicAISystemsCORE` for ungated platform behavior. Full list in `update-standards/enhancement-codes.md`. |
| `@EAS-####` / `@HIVE-####` | Ticket (1+) | The ticket(s) this test traces to, as a Label — in addition to the `Linked Work Item` column. Pattern-validated (`@[A-Z]+-[0-9]+`), not enumerated. |
| `@one-way-door` | Architectural (0+) | Any test whose mutations cannot be reversed by an in-test teardown (deletions of shared records, one-way state transitions). |
| `@destructive` | Architectural (0+) | Test intentionally deletes or corrupts data as part of its assertion. Cannot be `@smoke`. |
| `@multi-user` | Architectural (0+) | Test requires more than one user session. |
| `@multi-tenant` | Architectural (0+) | Test requires more than one tenant. |
| `@multi-facility` | Architectural (0+) | Test requires more than one facility. |

**Everything else fails validation**, including but not limited to:

- Role labels (`@admin`, `@homeowner`, `@manager`, `@materials-manager`) — role is a **field** (`User Group`), not a label. See [`preconditions.md`](./preconditions.md) on how role/permission facts land in `User Group` and `Preconditions`, never in Labels.
- `@regression` / `@smoke` combinations that don't match the Priority → Labels matrix.
- Either priority-driven label on an `@edge-case` test.
- A Gate label whose title lacks the matching Sub Module segment, or vice versa.
- Multiple Gate labels, multiple Test Type labels, or multiple Module labels on the same test.
- Any test missing its Test Type, Module, or Ticket label.
- `@unit-be` / `@unit-fe` — retired v2.9. That layer is developer-owned (unit/component/contract/integration/database testing) and out of RBST's scope; see [Test Type — the decision tree](#test-type--the-decision-tree) below.

`@destructive` is a valid Architectural label (v2.6). `@e2e` moved from Architectural to Test Type in v2.9 — see the decision tree.

---

## Priority → Labels matrix

`@regression` and `@smoke` are **never hand-picked** — they are driven mechanically by the `Priority` column, per this table:

| Priority (requirement tests) | Required Labels |
|---|---|
| **Blocker** or **Critical** | `@requirement @regression @smoke`* |
| **Major** | `@requirement @regression` |
| **Minor** or **Trivial** | `@requirement` |
| **Edge case (any priority)** | `@edge-case` — no priority-driven labels ever |

\* subject to the **smoke admission criteria** below.

### Smoke admission criteria

Priority alone is necessary but not sufficient for `@smoke`. A Blocker/Critical `@requirement` test carries `@regression @smoke` **unless** it fails the admission criteria below, in which case it carries `@regression` alone and keeps its Priority. Priority means release impact; admission is a separate, narrower question about whether the test can physically run in a smoke suite. A test that fails admission is not thereby less critical.

A Blocker/Critical test qualifies for `@smoke` only if it satisfies all of:

- **Non-destructive** — no `@destructive` label.
- **No teardown required** — no arrange step needed data cleanup after the test.
- **Order-independent** — test can run at any position in the smoke suite without depending on any other test's side effects.
- **Fast** — runs in well under 30 seconds.
- **Exercises the default-ON gate baseline** — no Gate label, no `@one-way-door`/`@multi-user`. A test whose behavior depends on a mechanism being toggled to a non-default state, or on more than one user session, is Major at most.

**How the validator applies this.** Four of the five criteria are mechanically detectable from the label set, and are enumerated in [`rbst.labels.SMOKE_BLOCKING_LABELS`](../../../lib/rbst/scripts/rbst/labels.py): any Gate label (the test runs off the default-ON baseline), `@destructive` or `@one-way-door` (mutations a smoke run must not make), `@multi-user` (not order-independent), and Test Type `@e2e` (too slow/fragile for the <30s bar). When any of those is present, `required_labels_for_priority()` drops `@smoke` from the Blocker/Critical requirement, and `rejected_combinations()` separately rejects the test if it carries `@smoke` anyway. Note that `@multi-tenant` and `@multi-facility` are deliberately NOT admission-blocking.

The remaining two criteria — runs well under 30 seconds, needs no teardown — are **not** mechanically checkable. They stay a matter of author and reviewer judgement: if a Blocker/Critical test is slow or needs cleanup, drop `@smoke` yourself and keep `@regression`. The validator will accept that, because it cannot tell the difference.

> **Fixed (v2.9.1):** before this, `PRIORITY_REQUIRED_LABELS` demanded `@smoke` on every Blocker/Critical test while `rejected_combinations()` forbade it alongside any of the eight labels above — so a Blocker test carrying a Gate label was **unsatisfiable**, failing validation whether or not it carried `@smoke`. The earlier wording here ("no escape hatch — lower the Priority to Major") described that deadlock rather than the intended rule, and conflicted with `QA-TestCase-Process.md`, `xray-csv-format.md`, and `new-testcase-writing-standards.txt`, which all specify "keeps `@regression` alone". Those three were correct; this file has been corrected to match them and the code now implements it.

### Where Priority comes from

The Priority column value itself is set per the [Priority Assignment Guide in xray-csv-format.md](./xray-csv-format.md#priority-assignment-guide) — Blocker / Critical / Major / Minor / Trivial per the "release impact" and "when to use" columns there. When uncertain, default to `Major`.

Every row in the matrix above still needs exactly one Test Type label, exactly one Module label, and at least one Ticket label, plus a Gate label when applicable — the matrix only covers the Category + Priority-driven dimensions.

---

## Test Type — the decision tree

Exactly one Test Type label per test case, paired 1:1 with the CSV `Test Type` field value (v2.9):

| Label | CSV `Test Type` field |
|---|---|
| `@functional` | `FUNCTIONAL` |
| `@ui` | `UI` |
| `@e2e` | `E2E` |
| `@api` | `API` |

The mapping is enforced by `validate-rbst-artifacts` — a mismatch between the label and the CSV field is a hard error. The canonical map lives at [`rbst.labels.TEST_TYPE_LABEL_TO_XRAY_FIELD`](../../../lib/rbst/scripts/rbst/labels.py).

**RBST authors only the QA-owned behavior layer and its adjacent interface layer.** Unit (back-end/front-end), Component, Contract, Integration, and Database/Data-Integrity testing are developer-owned, build-time-layer concerns — written by the engineer who wrote the code, living in the codebase's own test suite — and are never RBST's to author. By the time a ticket reaches this pipeline, that layer is already the developer's responsibility (see [`requirement-analysis-guide.md` §2b](../../create-requirement-analysis/references/requirement-analysis-guide.md) for how a requirement with no QA-observable surface gets routed instead of forced into a retired label).

Decide by walking this tree top-down and stopping at the first "yes":

```
Is it a business rule from the acceptance criteria — the happy path, a
business rule alone or in combination, field-level validation, a
permission variant, a negative path, or a state transition — regardless
of whether it is driven manually or via Playwright?
├── YES → @functional (CSV Test Type: FUNCTIONAL) — the default
└── NO ↓
    Does it genuinely require a rendered browser to verify presentation,
    layout, or interaction mechanics (cross-browser rendering, responsive
    design, DOM structure, focus order, content-length survival), with no
    distinct business-rule assertion?
    ├── YES → @ui (CSV Test Type: UI)
    └── NO ↓
        Does it assert on a raw API/network response (status code, JSON
        body, HTTP header), treating the service as a black box?
        ├── YES → @api (CSV Test Type: API)
        └── NO ↓
            Is it a hand-picked, deliberately small, revenue- or
            compliance-critical, multi-system customer journey (UI +
            services + database + third-party integrations)?
            ├── YES → @e2e (CSV Test Type: E2E)
            └── NO ↓
                It is not RBST's to author. It belongs to the developer's
                own unit/component/contract/integration/database suite, or
                to a different QA artifact entirely (a sanity check, an
                exploratory charter, or the UAT sign-off document from
                @create-manual-test-plan). Do not force it into one of the
                four labels above, and do not reach for a retired
                @unit-be/@unit-fe label to make it fit.
```

Notes:

- **v2.9 migration:** pre-v2.9 `@ui` tests are `@functional` in v2.9 unless the test's own subject is genuinely presentation/rendering — re-examine each one rather than blanket-converting. Pre-v2.9 `@unit-be`/`@unit-fe` tests have no automatic migration target; re-home as `@api`/`@functional` if a QA-observable surface genuinely exists, otherwise drop the RBST test case and record the requirement via `not_test_authored_requirements`.
- Automation stage does not change the label: a `@functional` case may start manual and move to Playwright automation later without ever becoming `@ui` — `@ui` is reserved for tests whose **own subject** is the rendering/presentation layer, not "this happens to be automated."
- A test that uses SQL for Arrange/teardown but **asserts** through the UI or API stays `@functional`/`@ui`/`@api` — none of the four RBST Test Types cover a test whose **assert** steps verify by querying the back end directly; that shape moved out of scope in v2.9 (it was `@unit-be`).
- `@e2e` never combines with `@smoke` — E2E tests are inherently too slow, expensive, and fragile to meet the smoke admission bar (non-destructive, no teardown, order-independent, <30s).

---

## Gate labels

Apply the matching Gate label when a **System Switch**, **Enhancement Code**, **Feature Flag**, or **user permission**'s state (ON or OFF, held or missing — either direction qualifies) is the **primary variable the test is organized around** — whether set via a literal step (typical for System Switches) or via Preconditions (typical for Enhancement Codes, Feature Flags, and permissions, which per [`preconditions.md`](./preconditions.md) can never be a step).

**A mechanism merely mentioned in passing does not qualify.** If a test happens to run under a specific switch state but its subject is something else, it does not carry the Gate label.

**At most one Gate label per test.** The [Atomic trait](./12-traits.md) discourages testing two gating mechanisms in one test.

**Mandatory pairing with the title Sub Module:** whenever a Gate label applies, the title's Sub Module segment must be the matching canonical string. See [Gating tests](./title-convention.md#gating-tests-sub-module--the-canonical-gate-string).

| Gate label | Paired Sub Module string in title | Example title |
|---|---|---|
| `@system-switch` | `System Switches` | `Air Conditioning Entry - System Switches - Verify …` |
| `@enhancement-code` | `Enhancement Codes` | `Work Orders - Enhancement Codes - Verify …` |
| `@feature-flag` | `Feature Flags` | `AI Reports - Feature Flags - Verify …` |
| `@user-permission` | `User Permissions` | `Admin - User Permissions - Verify …` |

The label and the title's Sub Module segment always travel together. Validator checks the pairing in both directions.

---

## Module labels

**Mandatory on every test case**, independent of Gate — the Module label names *what* the test's terminal outcome belongs to. Gate only fires when a mechanism's on/off state is itself under test.

A test may carry both a Module and a Gate label (e.g. an `@enhancement-code`-gated test inside the `@EpicAISystemsTIR` module), **except**:

- `@EpicAISystemsCORE` **never** combines with a Gate label — a test gated by a specific mechanism is by definition module-scoped, not core.

A test spanning multiple modules end-to-end (a Test Type `@e2e` test) tags only its **terminal outcome's** module.

The full list of enhancement-code Module labels lives at `update-standards/enhancement-codes.md`; the current set includes `@EpicAISystemsWOR` (Work Orders), `@EpicAISystemsAI` (AI features), `@EpicAISystemsFUE` (Air Conditioning), `@EpicAISystemsTIR` (Plumbing), `@EpicAISystemsCORE` (ungated core platform), and others.

---

## Ticket labels

At least one required per test case — the Jira ticket(s) whose acceptance criteria (or, for a defect-driven test, the defect itself) this test traces to.

Pattern-validated by `@[A-Z]+-[0-9]+` — this is the one open-set dimension. Common ticket prefixes:

- `@EAS-####` — feature tickets (EAS project)
- `@HIVE-####` — regression guards (defect-driven, HIVE project)

Multiple ticket labels are allowed when the test traces to more than one ticket (e.g. a shared behavior verified for two features).

---

## Architectural labels

Optional, additive, free-standing suite-organization tags. Not paired with a title segment. Multiple can apply to the same test.

| Label | Meaning |
|---|---|
| `@one-way-door` | Test's mutations cannot be reversed by an in-test teardown. Excludes from `@smoke`. |
| `@destructive` | Test intentionally deletes or corrupts data as part of the assertion. Excludes from `@smoke`. |
| `@multi-user` | Test requires more than one user session. |
| `@multi-tenant` | Test requires more than one tenant. |
| `@multi-facility` | Test requires more than one facility. |

`@e2e` moved to the Test Type dimension in v2.9 — see [Test Type — the decision tree](#test-type--the-decision-tree).

---

## Format

Labels are **space-separated** in a **single quoted CSV cell**:

```csv
"@requirement @functional @EpicAISystemsFUE @EAS-180"
"@requirement @regression @api @EpicAISystemsFUE @EAS-180"
"@requirement @regression @smoke @functional @EpicAISystemsFUE @EAS-180"
"@requirement @regression @system-switch @functional @EpicAISystemsFUE @EAS-180"
"@requirement @regression @e2e @multi-facility @EpicAISystemsWOR @EAS-2211 @HIVE-4402"
"@edge-case @functional @EpicAISystemsCORE @EAS-180"
```

Every `@` prefix is required — no bare labels. No commas, no semicolons. No trailing whitespace inside the cell.

---

## Anti-patterns

Named anti-patterns from real audits, each with a specific fix.

### AP-1 — Hand-picking `@smoke` or `@regression` off-matrix

```
❌ Priority: Minor
   Labels:   "@requirement @regression @smoke @ui @EpicAISystemsFUE @EAS-180"
```

**Why wrong:** Minor tests get `@requirement` only per the Priority → Labels matrix. Adding `@smoke`/`@regression` because the author "wants this in the smoke suite" bypasses the mechanical rule and lets label drift creep back in.

**Fix:** If the test genuinely belongs in the smoke suite, raise its Priority to Critical (or Blocker) — that's what Priority means. Then `@smoke`/`@regression` follow mechanically.

### AP-2 — Priority-driven labels on `@edge-case`

```
❌ Labels: "@edge-case @regression @ui @EpicAISystemsCORE @EAS-180"
```

**Why wrong:** Edge cases never get `@regression` or `@smoke` regardless of Priority. Edge cases are extra coverage; regression/smoke gating applies to Requirement tests only.

**Fix:** Drop `@regression`. The label set becomes `"@edge-case @ui @EpicAISystemsCORE @EAS-180"`.

### AP-3 — Gate label without matching Sub Module in title

```
❌ Title:  "Air Conditioning Entry - Verify Air Conditioning Field Is Enabled when Switch Is On"
   Labels: "@requirement @regression @system-switch @ui @EpicAISystemsFUE @EAS-180"
```

**Why wrong:** `@system-switch` requires the title's Sub Module to be `System Switches`. Without the paired title segment, filter searches for "all system-switch tests" don't find this one via the title, and Gate labels become disconnected from title structure.

**Fix:** Either update the title to `Air Conditioning Entry - System Switches - Verify Facility Field Is Enabled when Cross-Facility HVAC Switch Is On`, OR drop `@system-switch` if the switch isn't the primary test subject (see [Gate labels](#gate-labels) rule).

### AP-4 — Two Test Type labels

```
❌ Labels: "@requirement @regression @functional @api @EpicAISystemsFUE @EAS-180"
```

**Why wrong:** Exactly one Test Type label per test (v2.9 — this cardinality rule is unchanged since v2.7). Combining any two of `@functional`/`@ui`/`@e2e`/`@api` is not valid.

**Fix:** Walk the [Test Type decision tree](#test-type--the-decision-tree). Pick exactly one. If it's a business rule from the acceptance criteria → `@functional` (the default). If it genuinely requires a rendered browser to verify presentation/layout with no distinct business-rule assertion → `@ui`. If it asserts on a raw API/network response → `@api`. If it's a hand-picked, small, critical-journey suite entry → `@e2e`.

### AP-4b — Reaching for a retired Test Type label

```
❌ Labels: "@requirement @regression @unit-be @EpicAISystemsAST @EAS-180"
❌ Labels: "@requirement @regression @unit-fe @EpicAISystemsAI @EAS-180"
```

**Why wrong:** `@unit-be` and `@unit-fe` were retired in v2.9 — unit/component/contract/integration/database testing is developer-owned, and RBST never authors it.

**Fix:** Re-home the test as `@api`/`@functional` if a QA-observable surface genuinely exists for the requirement. Otherwise, drop the RBST test case entirely and record the requirement via `not_test_authored_requirements` (developer's own unit-test responsibility) — see `requirement-analysis-guide.md` §2b.

### AP-5 — Missing Module or Ticket label

```
❌ Labels: "@requirement @regression @functional @EAS-180"            (no Module label)
❌ Labels: "@requirement @regression @functional @EpicAISystemsFUE"              (no Ticket label)
```

**Why wrong:** Module and Ticket are both mandatory. Missing either fails validation because the test can't be filtered by its home module or traced back to its source ticket.

**Fix:** Add the missing label. Every test has both.

### AP-6 — Role-as-label

```
❌ Labels:      "@requirement @regression @admin @ui @EpicAISystemsFUE @EAS-180"
```

**Why wrong:** Roles are not in the closed label set. Which persona runs the test lives in the `User Group` **field** — see [`preconditions.md`](./preconditions.md).

**Fix:** Delete `@admin`. Set `User Group: Admin` in the CSV column instead.

### AP-7 — `@EpicAISystemsCORE` combined with a Gate label

```
❌ Labels: "@requirement @regression @feature-flag @functional @EpicAISystemsCORE @EAS-180"
```

**Why wrong:** `@EpicAISystemsCORE` is for ungated platform behavior. A test gated by a specific Feature Flag is by definition module-scoped, not core.

**Fix:** Swap `@EpicAISystemsCORE` for the module the gated feature belongs to (e.g. `@EpicAISystemsAI`).

### AP-8 — Free-form Architectural labels

```
❌ Labels: "@requirement @regression @large-payload @functional @EpicAISystemsFUE @EAS-180"
```

**Why wrong:** Architectural labels are a closed set (`@one-way-door`, `@destructive`, `@multi-user`, `@multi-tenant`, `@multi-facility`). Free-form additions cause the exact drift the closed label set exists to prevent.

**Fix:** If the concept genuinely applies to multiple tests, propose adding it to the closed set (an update-standards change). If it applies to only this one test, put it in the test description, not the labels.

### AP-9 — Treating "spans two screens" as `@e2e`

```
❌ Labels: "@requirement @regression @e2e @EpicAISystemsWOR @EAS-180"     (test just opens two screens in one workflow)
```

**Why wrong:** Pre-v2.9, `@e2e` was a loose Architectural tag for "spans multiple modules." As a v2.9 Test Type, `@e2e` has a much stricter bar: a complete, multi-system customer journey, hand-picked into a deliberately small, revenue-/compliance-critical suite. A test that merely opens Agent Settings after a chat action, or navigates through two feature screens in one workflow, does not qualify — it is still `@functional`.

**Fix:** Use `@functional` unless the test genuinely belongs in the small, curated E2E suite. When in doubt, it's `@functional`.

---

## Cross-references

- **Priority Assignment Guide** — how the Priority column value is chosen: [`xray-csv-format.md#priority-assignment-guide`](./xray-csv-format.md#priority-assignment-guide). Priority drives `@regression` / `@smoke`.
- **Title convention** — the Sub Module rule that pairs with Gate labels: [`title-convention.md`](./title-convention.md), specifically [Gating tests](./title-convention.md#gating-tests-sub-module--the-canonical-gate-string).
- **Preconditions rules** — where role and permission facts land (in `User Group` / `Preconditions`, never Labels): [`preconditions.md`](./preconditions.md).
- **12 Traits** — Trait 11 (Traceable) requires the `@EAS-####` / `@HIVE-####` Ticket label; Trait 1 (Atomic) is why at most one Gate label per test: [`12-traits.md`](./12-traits.md).
- **Machine-checkable enforcement** — validate.py imports the enum and function set from [`rbst.labels`](../../../lib/rbst/scripts/rbst/labels.py):
  - `FIXED_RBST_LABELS` — the full closed set (excluding pattern-validated Ticket labels)
  - `REQUIRED_RBST_CATEGORY_LABELS` — `@requirement` / `@edge-case`
  - `PRIORITY_REQUIRED_LABELS` + `required_labels_for_priority()` — the Priority → Labels matrix
  - `TEST_TYPE_LABELS` — `@functional` / `@ui` / `@e2e` / `@api`
  - `TEST_TYPE_LABEL_TO_XRAY_FIELD` — canonical 1:1 map from Test Type label to CSV `Test Type` field value (`FUNCTIONAL` / `UI` / `E2E` / `API`)
  - `GATING_LABELS` + `GATING_LABEL_TITLE_SEGMENT` + `gating_label_title_mismatches()` — Gate label ↔ title Sub Module pairing enforcement
  - `CORE_MODULE_LABEL` (`@EpicAISystemsCORE`) + `ENHANCEMENT_CODE_LABELS` — Module enum
  - `TICKET_LABEL_PATTERN` — the `@[A-Z]+-[0-9]+` regex
  - `ARCHITECTURAL_LABELS` — the five Architectural labels
  - `rejected_combinations()` — the specific illegal combinations (edge-case + regression, EpicAISystemsCORE + Gate, multiple Test Types, etc.)
