# Test Case Writing Guide

This file is the **landing page** for RBST test case authoring standards. Every rule an author or reviewer needs lives in one of the topic files linked below. This page is a table of contents, a workflow overview, and a final quality checklist — no deep-dive content is duplicated here.

**Related guide (Stage 3 output):** [`requirement-analysis-guide.md`](../../create-requirement-analysis/references/requirement-analysis-guide.md) — how the RA document (the input to this Stage) is structured.

---

## Overview: From Requirements to Test Cases

Each Stage 3 Requirement Analysis document contains a hierarchical mapping:

```
Scenario → Requirements → Test Case IDs
```

The Stage 4 author's job is to intelligently group related test case IDs into comprehensive, executable CSV test cases. **Key principle:** maximize coverage while minimizing execution time by combining related verifications into logical workflows — but never combine across different preconditions, different actions, or independently-failing behaviors.

---

## Reading map — the RBST standards

Every rule lives in exactly one canonical file. Read the file for the topic you need; do not restate its content anywhere else.

| Concern | Canonical file |
|---|---|
| Title format, the "Verify" rule, the Descriptiveness Bar, 8 named title anti-patterns | [`title-convention.md`](./title-convention.md) |
| Structural quality bar for a single test case — 12 named traits + 4 most-common violations + reviewer self-check | [`12-traits.md`](./12-traits.md) |
| Arrange/Act/Assert structure, the mandatory `Verify` rule on assert steps, the multi-assert pattern, the boundary exception, 4 named AAA anti-patterns | [`aaa-pattern.md`](./aaa-pattern.md) |
| The 6 mechanical rules for turning Gherkin scenarios into CSV rows, plus an end-to-end worked example | [`gherkin-to-steps.md`](./gherkin-to-steps.md) |
| The 6 canonical test case patterns + pattern picker decision matrix + 4 worked smart-combination examples | [`test-patterns.md`](./test-patterns.md) |
| Preconditions column vs. Arrange steps — the decision rules, decision matrix, examples by state type, 6 named anti-patterns | [`preconditions.md`](./preconditions.md) |
| The closed RBST label set — 8 dimensions, Priority → Labels matrix, Test Type decision tree, Gate label pairing, 8 named label anti-patterns | [`labels.md`](./labels.md) |
| Edge case generation (Pass 2) + authoring rules — the 7 categories, density guidance, `EC-N.M` namespace, structural pattern mapping, 8 named anti-patterns | [`edge-case-instructions.md`](./edge-case-instructions.md) |
| The 16-column Xray CSV import format — column definitions, working example, common mistakes | [`xray-csv-format.md`](./xray-csv-format.md) |
| Small compact CSV example — 6 test cases, RBST v2.7 compliant | [`testcase-example.csv`](./testcase-example.csv) |
| Large real-world CSV example — 66 test cases from EAS-3288 | [`../examples/EAS-3288_Reporting_Agent.TestCases.csv`](../examples/EAS-3288_Reporting_Agent.TestCases.csv) |

---

## Priority quick reference

Priority is set on the `Priority` column and mechanically drives which `@regression` / `@smoke` labels apply per the [Priority → Labels matrix in labels.md](./labels.md#priority--labels-matrix). Full assignment criteria live at [`xray-csv-format.md#priority-assignment-guide`](./xray-csv-format.md#priority-assignment-guide).

| Priority | Use when the test case… |
|---|---|
| **Blocker** | Gates all other testing — if it fails, nothing else can be tested (e.g., login) |
| **Critical** | Blocks dependent tests if failing, but unrelated areas can still be tested (e.g., core create/write path) |
| **Major** | Covers a main feature area; failure doesn't cascade, but still blocks release *(default)* |
| **Minor** | Further validates the feature; release impact evaluated per bug |
| **Trivial** | Extra coverage; bugs here rarely block a release |

**When uncertain, default to `Major`.** Ask: *"If this test fails, does it prevent testing anything else?"* → Critical or Blocker. *"Is this supplementary content/polish?"* → Minor or Trivial.

---

## Workflow: writing a test case from an RA

The end-to-end procedure for Stage 4 authoring. Each step points at the canonical spec for the rules it applies.

1. **Read the source RA.** Load `docs/features/<FeatureKey_Name>/RequirementAnalysis.json` (and the paired `.txt` for human-readable review). See [`requirement-analysis-guide.md`](../../create-requirement-analysis/references/requirement-analysis-guide.md) for the document format.
2. **Group requirement test case IDs.** Default is 1 RA test case ID → 1 CSV test case. Combine only when the IDs verify different attributes of the same visible state after a single interaction. See the [smart combination examples in test-patterns.md](./test-patterns.md#smart-combination-examples).
3. **Pick the structural pattern.** Every requirement test fits one of 6 canonical patterns; every edge case follows the same 6 patterns plus its own generation rules. Use the [pattern picker in test-patterns.md](./test-patterns.md#pattern-picker-decision-matrix).
4. **Write the title.** Follow [`title-convention.md`](./title-convention.md). Every title passes both the shape regex (`rbst.enums.TITLE_RE`) AND the 3-test Descriptiveness Bar.
5. **Author the test steps.** Apply the [6 Gherkin translation rules](./gherkin-to-steps.md) to produce arrange / act / assert rows following the [AAA pattern](./aaa-pattern.md). Every assert step's Action starts with `Verify`; every assert Expected Result is non-empty. Use the [multi-assert pattern](./aaa-pattern.md#multi-assert-pattern-one-act-multiple-verifies) for composite outcomes.
6. **Classify every fact.** Each precondition fact lands in **exactly one** of `Preconditions` (col 10) or an `arrange` step per [`preconditions.md`](./preconditions.md). Identity facts and seeded records are always Preconditions.
7. **Assign labels.** One Category (`@requirement` or `@edge-case`), one Test Type, one Module, at least one Ticket, plus Priority-driven and (when applicable) Gate labels per [`labels.md`](./labels.md). Never a role-as-label.
8. **Run the [Quality Checklist](#quality-checklist)** below.
9. **Run `@validate-rbst-artifacts`** — hard gate. Must pass before the CSV goes to `@check-xray-coverage` / `@import-xray-testset`.

---

## Maintaining traceability

While combining RA test case IDs into consolidated CSV test cases, keep the mapping unambiguous:

1. **Each CSV test case maps back to one or more RA scenarios** — the `Requirement Test Case IDs` column (col 2) lists the RA test case IDs covered.
2. **Every RA test case ID is covered exactly once** — either by its own CSV row, or by inclusion in a combined row.
3. **Expected results cover all the requirements** represented by the combined RA test case IDs. If a combined test can't cover all of them, it wasn't a legitimate combination — split.

**Example:**

```
Requirements Analysis:  13 scenarios · 43 requirements · 43 test case IDs (1.1.1 through 13.3.1)
CSV Output:             13 test cases (combined from the 43 IDs)
                        Each CSV test case maps to 1–6 RA test case IDs
                        All 43 RA test case IDs are covered by the 13 CSV rows
```

---

## Reference Examples

Examples are **supplementary calibration** — the schemas in `.claude/lib/rbst/schemas/` and the topic files above are the source of truth. Use the examples for pattern recognition, not as templates to be matched byte-for-byte.

1. **EAS-3288 (AI Reporting Agent) — the canonical large example.** Files at `../examples/EAS-3288_Reporting_Agent.TestCases.csv` and `../../create-gherkin-requirements/examples/EAS-3288_Reporting_Agent.GherkinBDD.txt`. 69 scenarios → 66 CSV test cases (all `@requirement`, each with Priority-driven `@regression`/`@smoke`, Test Type, Module, and Ticket labels per the closed label set). Demonstrates UI-focused test cases across navigation, mode switching, conversation flow, report rendering, interactive viewer, exports, folder management, sharing, and reliability/rate-limit scenarios. Ideal reference for arrange/act/assert step patterns, Playwright assertions appended with `; `, and the Gherkin Scenario column (col 16) format. The Stage 3 RA piece of this trace was retired when the JSON-first pipeline landed; see EAS-3282 (below) for RA mechanics.
2. **EAS-3282 (Service Pool Reservation Rates) — the canonical paired RA example.** Files at `../../create-requirement-analysis/examples/EAS-3282_Service_Pool_Reservation_Rates.RequirementAnalysis.{json,txt}`. Same JSON in → same `.txt` out via `render_requirement_analysis.py`. Read for the JSON-first workflow, `scenarios[]` usage, edge case patterns, and `coverage_summary_notes`.
3. **EAS-3315 (Agent Operations) — small compact example.** File at `./testcase-example.csv`. 6 test cases (4 `@requirement`, 2 `@edge-case`) demonstrating Gate labels (`@user-permission`, `@feature-flag`) paired with a gating Sub Module, mandatory Module/Ticket tags, a Blocker/Critical `@smoke` case, and `@edge-case` rows.

---

## Quality Checklist

Before finalizing your CSV, walk through this list. Every ✗ is a `@validate-rbst-artifacts` failure or a Trait violation.

- [ ] Every RA test case ID is covered by a CSV row (either its own row, or combined into a multi-ID row per [test-patterns.md smart-combination examples](./test-patterns.md#smart-combination-examples)).
- [ ] Related verifications are combined into logical test cases; separate user workflows remain separate.
- [ ] Every title follows the [RBST title convention](./title-convention.md) — 2-, 3-, or 4-part shape, outcome begins with `Verify` + capital letter, no product-code prefix, passes the Descriptiveness Bar.
- [ ] Every test follows the [AAA structure](./aaa-pattern.md) — one act step per test (except the [boundary exception](./aaa-pattern.md#boundary-pattern-exception)), one or more asserts.
- [ ] Step 1 is always a navigation `arrange` step — `Navigate to <Module> > <Page>` → `<Screen> is displayed`. **No login step ever.**
- [ ] `arrange` step actions start with `Ensure`, `Navigate to`, `Open`, `Configure`, `Select`, etc. — never `Login as`.
- [ ] `act` step action uses an imperative verb (`Click`, `Send`, `Drag`, `Submit`, `Mount`).
- [ ] Every `assert` step's Step Action starts with `Verify`; Step Expected Result is non-empty and describes an observable outcome. The Expected does NOT start with `Verify`.
- [ ] Playwright assertions (`; await expect(...).toBeVisible()` etc.) appear only on `assert` step Expected Results, never on `arrange` or `act` rows.
- [ ] Expected results are specific and measurable — no `"Element appears"` or `"System works"`.
- [ ] Exact Gherkin terminology preserved verbatim (permissions like `"aiReports:view"`, UI strings, feature-flag names, icon/data-test-id values). Embedded double quotes are escaped by doubling (`""example""`).
- [ ] Every identity fact (permission held/missing, role) is in `Preconditions`, never restated as an `arrange` step — see [`preconditions.md`](./preconditions.md).
- [ ] Every `[SEEDED_XXX]` reference in Step Data has a matching sentence in `Preconditions`.
- [ ] Empty `Preconditions` cells are left as `""` — never hand-write the literal `[None]` in the raw CSV cell.
- [ ] `Labels` follows the [closed set in labels.md](./labels.md) — one Category label, Priority-driven `@regression`/`@smoke` on `@requirement` cases, exactly one Test Type label, exactly one Module label, at least one Ticket label, and a Gate label paired with its title Sub Module when applicable. Role labels are invalid.
- [ ] Edge cases (rows with `EC-###` in col 1) carry `@edge-case` (never `@requirement`) and never carry `@regression`/`@smoke`. See [`edge-case-instructions.md`](./edge-case-instructions.md).
- [ ] Traceability to RA scenarios is maintained — `Requirement Test Case IDs` column (col 2) lists every RA test case ID this row covers.
- [ ] Every test case satisfies all [12 traits](./12-traits.md) — walk the 30-second reviewer self-check before finalizing.
- [ ] `@validate-rbst-artifacts` passes cleanly.
