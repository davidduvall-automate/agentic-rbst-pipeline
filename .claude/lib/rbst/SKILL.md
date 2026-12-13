---
name: rbst-lib
description: Shared library (not a skill) that owns the canonical RBST schemas, label allowlist, user-group + Xray test-type ID maps, AAA/pattern enums, and the path resolver. Skills (validate-rbst-artifacts, create-test-cases, import-xray-testset, …) import from here at runtime. This is infrastructure — it does not produce artifacts and is never invoked directly.
---

# RBST Shared Library

Single, authoritative location for the constants and schemas every RBST
skill in this repo depends on. This is a **library** — it does not
produce artifacts on its own and is never invoked directly.

## Contents

```
.claude/lib/rbst/
├── SKILL.md                                   ← this file
├── SOURCE.md                                  ← history of local divergence from the original RBST import
├── schemas/
│   ├── gherkin-bdd.schema.json                ← JSON Schema for Gherkin BDD source
│   ├── requirement-analysis.schema.json       ← JSON Schema for Requirement Analysis source
│   ├── test-cases.schema.json                 ← JSON Schema for local Test Cases source
│   └── traceability.schema.json               ← JSON Schema for Traceability source
└── scripts/
    └── rbst/
        ├── __init__.py
        ├── labels.py                          ← FIXED_RBST_LABELS + normalize_rbst_labels()
        ├── user_groups.py                     ← USER_GROUP_IDS (customfield_14660)
        ├── test_types.py                      ← TEST_TYPE_IDS (Xray entity-property GUIDs)
        ├── enums.py                           ← AAA phases, six test patterns, coverage decisions
        ├── paths.py                           ← EasPaths + resolve_paths(base, root=…)
        └── skill_path.py                      ← helper for sibling skills to import from here
```

## How skills consume this library

Each skill keeps its own runnable script; at the top of its Python
entry point it adds `.claude/lib/rbst/scripts/` to `sys.path`:

```python
# In e.g. .claude/skills/validate-rbst-artifacts/scripts/validate.py
import pathlib, sys
sys.path.insert(
    0,
    str(pathlib.Path(__file__).resolve().parents[3] / "lib" / "rbst" / "scripts"),
)
from rbst.labels import normalize_rbst_labels
from rbst.paths import resolve_paths
```

That keeps each skill self-contained while sharing one source of truth.

## When to open this library directly

- The user asks where a constant (label, user group, test type, AAA phase) is
  defined → point them at the appropriate file in `scripts/rbst/`.
- The user asks how a constant or schema changed over time — see
  [SOURCE.md](SOURCE.md). The assets here are the source of truth at runtime.

## Rules

1. **Local edits are authoritative when they align with v2.9.** The runtime source
   of truth is this library; there is no upstream sync. Since v2.3
   (2026-07) the schemas, label allowlist, and test-type enum diverge
   intentionally from the older upstream `RBST 2026-05` snapshot recorded
   in [SOURCE.md](SOURCE.md).
2. **The closed label set is closed (v2.9).** Seven fully-enumerable
   dimensions plus one pattern-validated dimension (Ticket), all combined
   on the same test case: **Category** (exactly one — `@requirement` or
   `@edge-case`, never both); **Priority-driven** (0-2, `@requirement` only
   — `@regression`/`@smoke` driven by `Priority`, never hand-picked, per
   `PRIORITY_REQUIRED_LABELS` in `labels.py`: Blocker/Critical → both;
   Major → `@regression` only; Minor/Trivial → neither; `@edge-case` never
   carries either one; `@smoke` additionally requires the smoke admission
   criteria — non-destructive, no teardown, order-independent, <30s,
   default-ON gate baseline, and never Test Type `@e2e`); **Test Type**
   (exactly one required — `@functional`/`@ui`/`@e2e`/`@api`, mutually
   exclusive, describing what the assert steps verify AND paired 1:1 with
   the CSV `Test Type` field value `FUNCTIONAL`/`UI`/`E2E`/`API` via
   `TEST_TYPE_LABEL_TO_XRAY_FIELD` in `labels.py`; retired in v2.9:
   `@unit-be` and `@unit-fe` — that layer is developer-owned and out of
   RBST's scope, migration mapping documented in `SOURCE.md`); **Gate**
   (0-1 in practice — `@system-switch`/`@enhancement-code`/
   `@feature-flag`/`@user-permission`, singular, applied when that
   mechanism's state is the primary variable under test, paired with a
   matching Sub Module segment in the title per
   `GATING_LABEL_TITLE_SEGMENT` — checked bidirectionally by
   `gating_label_title_mismatches()`); **Module** (exactly one required —
   one enhancement-code tag, e.g. `@EpicAISystemsWOR`/`@EpicAISystemsAI`, or `@EpicAISystemsCORE`, naming
   the licensed module the test's terminal outcome belongs to; see
   `ENHANCEMENT_CODE_LABELS` in `labels.py`); **Ticket** (one or more
   required — `@EAS-####`/`@HIVE-####`, pattern-validated via
   `TICKET_LABEL_PATTERN`, not a closed enum); **Architectural** (0+,
   optional — `@one-way-door`/`@destructive`/`@multi-user`/
   `@multi-tenant`/`@multi-facility`; `@destructive` was invalid pre-v2.6;
   `@e2e` moved out of this dimension in v2.9 and is now a Test Type).
   Cross-dimension cardinality and mutual-exclusion rules (exactly-
   one Test Type/Module, at-most-one Gate, `@smoke` vs. Gate/architectural/
   `@e2e` conflicts, etc.) are enforced by `rejected_combinations()` in
   `labels.py`. Role-as-actor labels (`@admin`, `@homeowner`,
   `@datacoordinator`, `@partsmanager`, etc.) remain **invalid**.
   Role-as-actor context lives in the `User Group` field
   (customfield_14660) — distinct from `@user-permission`, which marks the
   permission as the subject under test.
3. **Test Type field is one of `API` / `E2E` / `FUNCTIONAL` / `UI` (v2.9).**
   Paired 1:1 with the `@api`/`@e2e`/`@functional`/`@ui` Test Type label
   via `labels.TEST_TYPE_LABEL_TO_XRAY_FIELD`. Retired v2.9: `UNIT-BE`,
   `UNIT-FE` (developer-owned, out of scope). Retired v2.8 and never
   reinstated: `Manual`, `Automated`, `Regression`, `Smoke/Sanity`,
   `Cucumber`, `Database`.
4. **Local Test Case IDs (v2.3):** `TC-NNN` for requirement-based test
   cases, `EC-NNN` for edge-case test cases. Both are zero-padded and
   sequential within their namespace. The schema pattern is
   `^(TC|EC)-[0-9]{3,}$`.
5. **Ticket keys must match `^[A-Z]+-[0-9]+$`** (e.g. `EAS-3158`, `BP-211`).
   The schemas enforce this; downstream skills should match.

## Prerequisites

- Python 3.11+ (project standardized on Python).
- `jsonschema` package (declared in repo-level `requirements.txt`).
