# Edge Case Instructions (Pass 2 Generation + Authoring)

Edge cases are extra test coverage RBST adds **beyond** what the Gherkin scenarios' Acceptance Criteria state. They exist as their own artifact class with their own generation rules (Pass 2 of the Requirement Analysis), their own ID namespace (`EC-N.M`), and their own Labels rules (`@edge-case` never combines with `@requirement`).

This document is the single canonical spec for edge cases. It covers **both**:

- **Generation** — how a Requirement Analysis author decides *what* edge cases to add and where (the RA-stage concern, formerly in `requirement-analysis-guide.md`).
- **Authoring** — how a test-case author turns each `EC-N.M` into an executable CSV test case (the create-test-cases-stage concern, formerly Pattern 7 in `testcase-instructions.md`).

Edge case rules are the part of RBST most likely to evolve as the team learns from real Test Set audits. Consolidating both concerns here means when the team wants to iterate — add a new category, adjust the density thresholds, change the labeling rule — the change happens in **one file**, and every skill picks it up automatically.

---

## What is an edge case in RBST

An edge case is a test that:

- Verifies behavior **not explicitly stated** in any Gherkin `Then` clause — i.e., not covered by an existing `@requirement` test case ID (`x.y.z`).
- A competent QA engineer would test anyway, because the class of behavior (idempotency, empty state, boundary value, etc.) is a common failure mode for the feature type.
- Traces to a **category** from the closed set below, not to a specific requirement ID.
- Uses the **`EC-N.M` ID namespace** — a namespace that is deliberately separate from the `x.y.z` requirement IDs, so requirement and edge-case coverage can be counted and audited independently.
- Carries `@edge-case` as its **category label** (never `@requirement`) and **never** carries `@regression`/`@smoke` regardless of priority — see [`labels.md`](./labels.md).

Edge cases are not "we forgot to write an AC" tests. If a scenario's ACs are incomplete, the fix is to update the Gherkin, not to backfill with edge cases. Edge cases are for behavior classes that the pitch author reasonably didn't spell out because they're "obviously" required — but that history says still break in production.

---

## When to run Pass 2

Pass 2 is the second pass of the Requirement Analysis. Run it **only** when:

- Main RA (Pass 1) is complete and human-approved.
- All 🔴 **Must Fix** PitchFeedback items are resolved (or documented assumptions are explicitly accepted by the pitch author).
- 🟡 **Clarify** items are resolved or marked *"proceed with assumption"* by the pitch author.

Adding edge cases before the Pass 1 requirements are stable produces noise — the requirements might still change, and edge cases pinned to unstable requirements have to be re-derived.

---

## Edge case categories (the closed set)

Scan each **functional area** of the feature for these seven patterns. A feature may yield 0–3 edge cases per area, per category.

| Category | What to look for | Example |
|---|---|---|
| **Idempotency** | Same operation performed twice yields the same result | PUT same payload twice — still succeeds with 200/201, no state change |
| **Empty / zero state** | Feature area has no data at all | Pillar screen with zero metric definitions displayed |
| **Boundary values** | Min/max-length strings, zero values, single item vs. many | Display name at maximum character limit; grid with one row vs. many |
| **State transition** | Entity cycles through states | Enable → disable → re-enable a definition |
| **Graceful degradation** | Expected data is missing or deleted mid-flow | Navigate to metric detail when the underlying definition was deleted |
| **Invalid input combinations** | Individually valid fields that are invalid together | Valid pillar key + non-existent metric key in the same PUT path |
| **Async / timing** | Precondition depends on a background job or cron | Cron-triggered downstream state — flag as async, do not generate a full test until the setup path is confirmed |

**The list is closed.** New categories only enter the set through a documented update to this file (an update-standards change).

---

## How many edge cases to add

Density guidance, not a hard cap. Judgment beats the numbers when a category clearly doesn't apply (e.g., a pure GET endpoint has no idempotency question — GETs are naturally idempotent).

| Feature type | Typical range |
|---|---|
| **API-only** | 2–4 edge cases (idempotency, error input combos, empty state) |
| **UI-only** | 2–4 edge cases (empty states, navigation with no data, boundary values) |
| **Mixed API + UI** | 4–8 edge cases across both layers |

If you find yourself under 2 for a real feature (not a trivial one), you're probably missing categories. If you find yourself over 8, you're probably duplicating existing `@requirement` coverage.

---

## Output format (RA Pass 2 → JSON + rendered .txt)

Edge cases are appended after the `## Detailed Test Cases` table in the rendered `.RequirementAnalysis.txt`, in a dedicated `## Edge Cases` section. In the corresponding `.RequirementAnalysis.json`, edge cases populate the `edge_cases[]` array (schema at `.claude/lib/rbst/schemas/requirement-analysis.schema.json`).

### The `EC-N.M` ID convention

- Namespace is **completely separate** from `x.y.z` requirement IDs. `EC-1.1` never collides with `1.1.1`.
- `N` counts the edge case's ordinal position across the whole feature (starting at 1, monotonically increasing).
- `.M` allows an edge case to expand into multiple related test scenarios (rare — most edge cases are `EC-N.1` only, i.e., a single scenario).

### Edge Cases Table (in rendered .txt)

Uses the same header as `## Detailed Test Cases`:

```
## Edge Cases

| Test Case ID | Test Scenario | Expected Result | Test Data |
|---|---|---|---|
| EC-1.1 | Submit the same valid PUT payload a second time immediately after a successful first call | Response is 200 or 201; definition state is unchanged on the second call | Same valid payload used in TC-001; first PUT already executed |
| EC-2.1 | Navigate to a pillar screen that has no enabled metric definitions | Pillar screen renders without error and displays no metric tiles | Pillar with all metric definitions disabled or absent |
```

The renderer (`render_requirement_analysis.py`) produces this table deterministically from the RA JSON's `edge_cases[]` array.

---

## Authoring the edge case as a CSV test case

Each `EC-N.M` from the RA becomes one test case in the CSV file, following the same AAA structure as requirement tests but with:

- **Local Test Case ID** — `EC-NNN` in the CSV's first column (e.g. `EC-001`), corresponding to the `EC-N.M` from the RA. The mapping is positional: the RA's first edge case becomes CSV `EC-001`, second becomes `EC-002`, etc.
- **Requirement Test Case IDs** — `EC-N.M` (the source ID from the RA, keeping the dotted-decimal form for traceability).
- **Category label** — `@edge-case` (never `@requirement`).
- **No priority-driven labels** — never `@regression` or `@smoke` regardless of the test's Priority.
- **Priority** — usually Minor or Trivial (edge cases rarely block release). Set to Major only when a specific edge case is severe enough that its failure would block a release.

Every other field follows the same rules as `@requirement` tests: exactly one Test Type label, exactly one Module label, at least one Ticket label, Gate label when applicable — see [`labels.md`](./labels.md).

### Which structural pattern to use

Edge cases follow the same 6 structural patterns as requirement tests — see [`test-patterns.md`](./test-patterns.md). The category maps to a natural pattern:

| Edge case category | Typical pattern from test-patterns.md |
|---|---|
| Idempotency | [Pattern 2 (User Action Workflow)](./test-patterns.md#pattern-2-user-action-workflow) — one act (the repeated operation), asserts on unchanged state |
| Empty / zero state | [Pattern 1 (Component Verification)](./test-patterns.md#pattern-1-component-verification) — assert the empty-state UI renders correctly |
| Boundary values | [Pattern 5 (Boundary / Limit Enforcement)](./test-patterns.md#pattern-5-boundary--limit-enforcement) — same shape, same boundary-pattern exception |
| State transition | [Pattern 2](./test-patterns.md#pattern-2-user-action-workflow) applied twice, one test per direction — OR one boundary-style test if transitioning through the full cycle is the requirement |
| Graceful degradation | [Pattern 4 (Error State / Recovery)](./test-patterns.md#pattern-4-error-state--recovery) — the "trigger" is arriving with missing data, the assert is the graceful fallback |
| Invalid input combinations | [Pattern 4 (Error State / Recovery)](./test-patterns.md#pattern-4-error-state--recovery) — trigger is the invalid submission, assert is the surfaced validation error |
| Async / timing | Typically skipped — see the anti-pattern below |

### Real example — `EC-1.1` (Idempotency, from EAS-3268 DataBeat)

```
Local Test Case ID:       "EC-001"
Requirement Test Case IDs: "EC-1.1"
Gherkin Scenario IDs:      "SCN-1"
Summary:                   "DataBeat FSS Metric Ingestion - Verify Metric Definition State Is Unchanged when Same PUT Request Is Sent Twice"
Priority:                  "Minor"
Test Type:                 "API"
Labels:                    "@edge-case @api @EpicAISystemsFUE @EAS-3268"
User Group:                "Admin"
Linked Work Item:          "EAS-3268"
Preconditions:             "[SEEDED_METRIC_DEF] is a valid metric definition already created via PUT."

Step 1 [arrange]  Navigate to Admin > DataBeat FSS Metrics
                  → FSS Metrics admin page is displayed
Step 2 [act]      Send the identical PUT request a second time with the same payload
                  Data: [SEEDED_METRIC_DEF]
                  → Second PUT request is sent
Step 3 [assert]   Verify the response status is 200 or 201
                  → Response status is 200 or 201 ; await expect(responseStatus).toHaveText('200')
Step 4 [assert]   Verify the metric definition state is unchanged after the second call
                  → Metric definition fields are identical to the state after the first PUT ; await expect(metricDefinitionResponse).toEqual(firstPutResponse)
```

Note the step structure: the pre-existing metric definition is **Type 2 seeded
data**, so it is declared once in `Preconditions` with a `[SEEDED_XXX]`
placeholder and is deliberately NOT restated as an `Ensure …` arrange step —
that duplication is [AP-2 in `preconditions.md`](./preconditions.md). Step 1 is
the mandatory navigation step; Step 2 is the single `act`.

Notes on the labels:

- `@edge-case` — not `@requirement`. Category label is mutually exclusive with `@requirement`.
- No `@regression` / `@smoke` — priority-driven labels apply to requirement tests only. Even a Blocker-priority edge case gets neither.
- `@api` — this test asserts on a raw API response. If the test asserted through the UI (checking that a "definition already exists" message shows), it would be `@ui` instead.
- `@EpicAISystemsFUE` — the Module label. Same module rules as any test.
- `@EAS-3268` — the Ticket label, always required.

---

## Anti-patterns

Named failure modes seen in real edge-case audits, each with the specific fix.

### AP-1 — Edge case duplicates a requirement test

```
❌ EC-1.1 — Verify metric definition is created successfully with valid input
     (identical to TC-1.1.1 in the requirement pass)
```

**Why wrong:** The edge case adds no coverage. Both tests exercise the same happy path.

**Fix:** Drop the edge case. If the concern is "the happy path might not have enough assertions," strengthen `TC-1.1.1` instead (add multi-assert coverage per [aaa-pattern.md](./aaa-pattern.md#multi-assert-pattern-one-act-multiple-verifies)).

### AP-2 — `EC-N.M` ID collides with `x.y.z` requirement ID

```
❌ EC-1.1.1  (three-part — looks like a requirement test case ID)
```

**Why wrong:** EC-N.M uses two components (integer N, integer M). Three-component `EC-N.M.K` invades the `x.y.z` namespace and causes traceability confusion.

**Fix:** Renumber. Every EC uses exactly two dot-separated components.

### AP-3 — `@requirement` label on an edge case

```
❌ Labels: "@requirement @edge-case @ui @EpicAISystemsFUE @EAS-3268"
```

**Why wrong:** Category is mutually exclusive. A test is either evidence of an AC (`@requirement`) or extra coverage beyond the ACs (`@edge-case`) — never both.

**Fix:** Drop `@requirement`. Label reads `"@edge-case @ui @EpicAISystemsFUE @EAS-3268"`.

### AP-4 — `@regression` or `@smoke` label on an edge case

```
❌ Labels: "@edge-case @regression @ui @EpicAISystemsFUE @EAS-3268"
```

**Why wrong:** Priority-driven labels apply to `@requirement` tests only. Edge cases never carry `@regression`/`@smoke` regardless of the test's Priority — see [`labels.md#priority--labels-matrix`](./labels.md#priority--labels-matrix).

**Fix:** Drop the priority-driven label.

### AP-5 — Full test case generated for an async / cron-dependent edge case

```
❌ EC-3.1  Wait for the nightly rebuild cron to run and verify metrics are refreshed
     (test blocks for ~12 hours; no way to trigger the cron from within the test)
```

**Why wrong:** The test can't be executed reliably by a manual tester in a reasonable time window. Every async/cron edge case has this problem.

**Fix:** In the RA, flag the async concern with a note under the Edge Cases section: *"Async/cron concern noted: the nightly rebuild's effect on cached metrics should be re-verified whenever the rebuild path changes. No executable test generated (cron cannot be triggered from a test context)."* Do not generate a test case. Revisit if the setup path becomes tester-controllable.

### AP-6 — Boundary edge case that duplicates a Pattern 5 test in the requirement pass

```
❌ TC-5.1.1  (requirement)  Service Pool Rates - Verify Zero-Rate Definition Rejected when Both Day Rate and Usage Are Zero
   EC-1.1  (edge case)      Service Pool Rates - Verify Rate Rejected when Values Are Zero
     (same behavior, less specific title)
```

**Why wrong:** The requirement pass already generated a Pattern 5 boundary test that covers the same enforcement. The edge case is a lower-quality duplicate.

**Fix:** Drop the edge case. Requirement-derived Pattern 5 tests already cover the boundary enforcement class.

### AP-7 — Edge case for a feature area that has zero relevant categories

```
❌ EC-8.1 — Static tooltip on the icon still displays correct copy
     (added because "we should have some edge case for this area")
```

**Why wrong:** No category from the closed set applies — the "test" is padding. Testing exists to catch regressions; a test that verifies unchanging static content adds no signal.

**Fix:** Drop the edge case. If the feature area genuinely has no relevant categories, the density guidance permits 0 edge cases for that area.

### AP-8 — Coverage Summary not updated after Pass 2

```
❌ RA reports:  Total Test Cases: 27   (only counts requirement test cases from Pass 1)
   RA reports:  Total CSV Rows:   27   (should include the 4 edge cases too)
```

**Why wrong:** The Coverage Summary metrics are supposed to reflect the final artifact set — the CSV that ends up in Xray has both requirement and edge case rows.

**Fix:** After Pass 2, update the RA's Coverage Summary to add `Edge Cases: N` and recompute `Total CSV Rows` to include them.

---

## Quality checklist (Pass 2)

Run before finalizing the RA's edge case additions:

- [ ] Edge cases cover **at least idempotency** (if API) and **empty/zero state** (if UI).
- [ ] No edge case duplicates an existing requirement-based test case (AP-1).
- [ ] Every `EC-N.M` ID uses exactly two dot-separated components (AP-2).
- [ ] Every edge case's Labels reads `@edge-case`, never `@requirement` (AP-3), and never `@regression`/`@smoke` (AP-4).
- [ ] Async / cron-dependent concerns are flagged with a note, not silently generated as full tests (AP-5).
- [ ] `EC-N` IDs are sequential starting from `EC-1` (separate namespace from `x.y.z`).
- [ ] `## Edge Cases` section is appended after `## Detailed Test Cases` in the rendered `.txt`.
- [ ] Coverage Summary is updated: `Edge Cases: N` added, `Total CSV Rows` recomputed (AP-8).

---

## Cross-references

- **Requirement Analysis guide (Pass 1)** — how requirement test cases are extracted in the primary pass: [`requirement-analysis-guide.md`](../../create-requirement-analysis/references/requirement-analysis-guide.md).
- **Test patterns** — the 6 structural shapes edge case tests use (mapping table above): [`test-patterns.md`](./test-patterns.md).
- **Labels** — the `@edge-case` category label rules and the no-priority-driven-labels invariant: [`labels.md`](./labels.md).
- **AAA pattern** — the arrange/act/assert structure edge case tests still follow: [`aaa-pattern.md`](./aaa-pattern.md).
- **12 Traits** — same quality bar for edge cases as for requirement tests: [`12-traits.md`](./12-traits.md).
- **RA JSON schema** — `edge_cases[]` array shape: `.claude/lib/rbst/schemas/requirement-analysis.schema.json`.
- **Machine-checkable enforcement** — validate.py rejects `@requirement` + `@edge-case` together and `@regression`/`@smoke` on `@edge-case` tests: [`rbst.labels`](../../../lib/rbst/scripts/rbst/labels.py) `rejected_combinations()`.
