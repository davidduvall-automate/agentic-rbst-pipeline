"""RBST label allowlist and normalizer.

Aligned with new-testcase-writing-standards.txt v2.9 (2026-09): the closed
label set has seven independent dimensions (plus one fully-open,
pattern-validated dimension), all combined on the same test case:

1. Category (exactly one, required): @requirement or @edge-case.
2. Priority-driven (0-2, @requirement only): @regression / @smoke, derived
   from Priority via PRIORITY_REQUIRED_LABELS — never hand-picked. @smoke
   additionally requires the test to meet the smoke admission criteria
   (non-destructive, no teardown, order-independent, <30s, exercised at the
   default-ON gate baseline); the mechanically-checkable parts of that (no
   Gate label, no @destructive/@one-way-door/@multi-user, no Test Type
   E2E) are enforced by rejected_combinations() below — the
   timing/independence parts remain an authoring-time judgment call.
3. Test Type (exactly one, required): @functional / @ui / @e2e / @api —
   describes what the assert steps verify AND drives the paired Xray Test
   Type field (FUNCTIONAL / UI / E2E / API). Rewritten in v2.9: @unit-be
   and @unit-fe are retired — RBST authors only the QA-owned behavior
   layer and its adjacent interface layer; unit/component/contract/
   integration/database testing is developer-owned and out of this
   pipeline's scope (see create-requirement-analysis-guide.md §2b).
   Decision rule:
     - @functional → the test verifies a business requirement/acceptance
              criterion (happy path, a business rule alone or combined,
              field-level validation, a permission variant, a negative
              path, or a state transition), regardless of whether it is
              driven manually or via Playwright. The default.
     - @ui   → the test's own subject is the presentation layer itself
              (cross-browser layout, responsive design, DOM structure,
              focus order, content-length survival) — not a business rule
              that happens to run in a browser (that is @functional).
     - @e2e  → a complete, multi-system user journey (UI + services +
              database + third-party integrations), deliberately kept to
              a small, curated, revenue-/compliance-critical suite. Not a
              substitute for validation/edge-case coverage.
     - @api  → the test asserts on a raw API/network response (status
              code, JSON body, header) rather than the DOM, treating the
              service as a black box.
   Mutually exclusive — exactly one applies. This keeps the pre-v2.9
   "exactly one Test Type" cardinality but the values are new.
4. Gate (0-1 in practice): @system-switch / @enhancement-code /
   @feature-flag / @user-permission — singular (renamed from the pre-v2.6
   plural forms) — applied when that mechanism's state (ON or OFF, held or
   missing — either direction qualifies) is the primary variable the test
   is organized around (see GATING_LABEL_TITLE_SEGMENT for the paired
   title-naming rule). Authoring-time judgment call; only the
   title<->label pairing and the at-most-one-Gate-tag rule are
   mechanically enforced here.
5. Module (exactly one, required): one enhancement-code tag (e.g. @EpicAISystemsWOR,
   @EpicAISystemsTIR — see update-standards/enhancement-codes.md) naming the
   licensed module the test's terminal outcome belongs to, or @EpicAISystemsCORE for
   ungated platform behavior (auth, session, nav, tenant/facility
   switching, shell). Independent of Gate: Module is always present; Gate
   only fires when that mechanism's on/off state is itself under test. A
   test may carry both, except @EpicAISystemsCORE never combines with a Gate tag.
6. Ticket (1+, required): @EAS-#### / @HIVE-#### — the ticket(s) this test
   traces to, as a Label. Validated by pattern (TICKET_LABEL_PATTERN)
   rather than a closed enum, since ticket numbers are unbounded. This is
   in addition to, not a replacement for, the Linked Work Item field.
7. Architectural (0+, optional, additive): @one-way-door / @destructive /
   @multi-user / @multi-tenant / @multi-facility — free-standing
   suite-organization tags, not paired with a title segment. @destructive
   was re-instated in v2.6 (invalid pre-v2.6); @e2e moved out of this
   dimension in v2.9 and is now a Test Type (see item 3) — a test that
   merely spans multiple screens no longer qualifies for the stricter
   Test Type bar on that basis alone.

Role/permission-as-actor context (which user runs the test) is still
expressed via the User Group field (customfield_14660), not via labels —
@user-permission is about the permission/toggle being the subject under
test, not about who is running it.
"""

from __future__ import annotations

import re
from typing import Iterable

# --- 1. Category -------------------------------------------------------------
# Every test case must carry exactly one of these.
REQUIRED_RBST_CATEGORY_LABELS: frozenset[str] = frozenset(
    {
        "@requirement",
        "@edge-case",
    }
)

# --- 2. Priority-driven -------------------------------------------------------
# Labels assigned purely from Priority — never hand-picked by the author.
PRIORITY_DRIVEN_LABELS: frozenset[str] = frozenset(
    {
        "@regression",
        "@smoke",
    }
)

# Priority -> additional Labels required on a @requirement test case, on top
# of @requirement itself. @edge-case cases never receive any of these,
# regardless of priority — edge cases are extra coverage beyond the ACs, not
# release-gating regression/smoke candidates. Unrecognized priority values
# resolve to an empty set here; validating Priority itself against the
# closed {Blocker, Critical, Major, Minor, Trivial} enum is a separate
# concern from this label rule.
PRIORITY_REQUIRED_LABELS: dict[str, frozenset[str]] = {
    "Blocker": frozenset({"@regression", "@smoke"}),
    "Critical": frozenset({"@regression", "@smoke"}),
    "Major": frozenset({"@regression"}),
    "Minor": frozenset(),
    "Trivial": frozenset(),
}

# --- 3. Test Type --------------------------------------------------------------
# Exactly one required per test case (v2.9 — mutually exclusive; describes
# what the assert steps verify AND drives the paired Xray Test Type field
# FUNCTIONAL/UI/E2E/API). Retired in v2.9: @unit-be and @unit-fe — RBST
# authors only the QA-owned behavior layer and its adjacent interface
# layer; unit/component/contract/integration/database testing is
# developer-owned and out of scope for this pipeline (see
# create-requirement-analysis-guide.md §2b). Migration rule: a pre-v2.9
# @ui test becomes @functional unless its own subject is genuinely
# presentation/rendering (re-examine, don't blanket-convert); @e2e is new,
# promoted from the pre-v2.9 Architectural dimension with a stricter bar
# (small, curated, revenue-/compliance-critical journeys only — most
# former Architectural-@e2e tests are @functional, not true E2E).
TEST_TYPE_LABELS: frozenset[str] = frozenset(
    {
        "@api",
        "@e2e",
        "@functional",
        "@ui",
    }
)

# Test Type label ↔ paired Xray Test Type field value. The two are locked
# together: every test's Labels column carries exactly one entry from
# TEST_TYPE_LABELS, and its Test Type CSV column carries the matching value
# from this map (API / E2E / FUNCTIONAL / UI). validate.py enforces both
# sides. Importer scripts read this map to derive the Xray field from the
# label when the CSV cell is missing.
TEST_TYPE_LABEL_TO_XRAY_FIELD: dict[str, str] = {
    "@api": "API",
    "@e2e": "E2E",
    "@functional": "FUNCTIONAL",
    "@ui": "UI",
}

# --- 4. Gate ------------------------------------------------------------------
# Applied when a System Switch, Enhancement Code, Feature Flag, or
# permission's state (ON or OFF, held or missing — either direction
# qualifies) is the primary variable a test is organized around. Incidental
# mentions do not qualify. At most one is allowed per test case (enforced
# by rejected_combinations() below; the Atomic trait is the rationale).
# Singular naming (v2.6) — renamed from @system-switches/@enhancement-codes/
# @feature-flags/@user-permissions.
GATING_LABELS: frozenset[str] = frozenset(
    {
        "@system-switch",
        "@enhancement-code",
        "@feature-flag",
        "@user-permission",
    }
)

# Gating label -> canonical title segment. When a gating label is present,
# the test's title must carry this exact string as one of its " - "
# -delimited segments (Module or Sub Module tier, nested under the
# feature's natural module — e.g. "Air Conditioning Entry - System Switches -
# <Outcome>"), and vice versa. This pairing is the one part of the
# gating-label contract that can be mechanically enforced; see
# gating_label_title_mismatches() below. Which tests qualify for the label
# in the first place is an authoring-time judgment call.
GATING_LABEL_TITLE_SEGMENT: dict[str, str] = {
    "@system-switch": "System Switches",
    "@enhancement-code": "Enhancement Codes",
    "@feature-flag": "Feature Flags",
    "@user-permission": "User Permissions",
}

# --- 5. Module (enhancement-code) ---------------------------------------------
# Exactly one required on every test case (v2.6, new dimension). Names the
# licensed module the test's terminal outcome belongs to. Source of truth
# for the code list: update-standards/enhancement-codes.md (95 codes across
# 4 categories, plus @EpicAISystemsAI added 2026-08 for AI-agent feature areas —
# originally EAS-3315's Agent Operations, since reused for other AI-agent
# features, e.g. EAS-3288's AI Reporting Agent). @EpicAISystemsCORE covers ungated
# platform behavior (auth, session, nav, tenant/facility switching, shell)
# and never combines with a Gate tag.
CORE_MODULE_LABEL: str = "@EpicAISystemsCORE"

_TIER_FEATURE_CODES: frozenset[str] = frozenset(
    {
        "FLTSUC", "STKSAT", "INTCUL", "RSCEFF", "RISKMG", "EpicAISystemsAST", "EpicAISystemsWOR",
        "EpicAISystemsPUR", "EpicAISystemsVEN", "EpicAISystemsPRT", "EpicAISystemsBCI", "EpicAISystemsBCP", "EpicAISystemsIVW", "EpicAISystemsWAR",
        "EpicAISystemsEFI", "EpicAISystemsALE", "GEOTBT", "EpicAISystemsESR", "EpicAISystemsREP", "EpicAISystemsFUE", "EpicAISystemsBIL",
        "EpicAISystemsNOT", "EpicAISystemsANF", "EpicAISystemsASM", "EpicAISystemsWOS", "EpicAISystemsAPI", "EpicAISystemsANA", "EpicAISystemsDSH",
        "EpicAISystemsINV", "EpicAISystemsDRI", "EpicAISystemsTOL", "EpicAISystemsQPO", "EpicAISystemsPST", "EpicAISystemsGAF", "USRIMP",
        "EpicAISystemsCDB", "EpicAISystemsORG", "EpicAISystemsADM", "INTEGS", "EpicAISystemsTWO", "3CNOTE", "EpicAISystemsUCR",
        "EpicAISystemsWAC", "EpicAISystemsPDV", "EpicAISystemsPAP", "EpicAISystemsPIN", "EpicAISystemsPSI", "ADVPOS", "EpicAISystemsPUA",
        "EpicAISystemsSRT", "EpicAISystemsSER", "EpicAISystemsRCL", "EpicAISystemsSHD", "EpicAISystemsAXD", "EpicAISystemsZON", "EpicAISystemsCNM",
        "EpicAISystemsZRF",
    }
)

_LIMIT_BASED_CODES: frozenset[str] = frozenset({"EpicAISystemsWMT", "EpicAISystemsCUG", "EpicAISystemsCCF"})

_ADD_ON_CODES: frozenset[str] = frozenset(
    {
        "GPSIST", "EpicAISystemsMP1", "EpicAISystemsALF", "EpicAISystemsEQU", "EpicAISystemsEQT", "EpicAISystemsTIR", "EpicAISystemsFRM",
        "EpicAISystemsINS", "EpicAISystemsSUB", "EpicAISystemsVLO", "EpicAISystemsRDC", "PPLNET", "EpicAISystemsLME", "EpicAISystemsLMA",
        "EpicAISystemsCLV", "NAPAPT",
        "EpicAISystemsAI",  # added 2026-08 — AI-agent features (EAS-3315, EAS-3288, ...)
    }
)

_EXCLUDED_FROM_PACKAGING_CODES: frozenset[str] = frozenset(
    {
        "VT0001", "FBACCT", "WCFLUP", "WASTEC", "VAN001", "COWLIT", "VEGACC",
        "GRNGR1", "EpicAISystemsCBS", "VTODDO", "PMLTST", "FIN008", "EpicAISystemsVCF", "EpicAISystemsDBE",
        "EpicAISystemsLRT", "EpicAISystemsKPI", "EpicAISystemsGID", "EpicAISystemsHLP", "EpicAISystemsMSG",
    }
)

ENHANCEMENT_CODE_LABELS: frozenset[str] = frozenset(
    f"@{code}"
    for code in (
        _TIER_FEATURE_CODES
        | _LIMIT_BASED_CODES
        | _ADD_ON_CODES
        | _EXCLUDED_FROM_PACKAGING_CODES
    )
) | frozenset({CORE_MODULE_LABEL})

_UPPER_ENHANCEMENT_MAP: dict[str, str] = {
    code.upper(): code for code in ENHANCEMENT_CODE_LABELS
}

# --- 6. Ticket ------------------------------------------------------------------
# At least one required per test case (v2.6, new dimension). Not a closed
# enum — validated by pattern, since ticket numbers are unbounded. Matches
# the same ^[A-Z]+-[0-9]+$ ticket-key shape used by linked_work_item
# elsewhere in the schema, with the leading @ of a Label.
TICKET_LABEL_PATTERN: re.Pattern[str] = re.compile(r"^@[A-Z][A-Z0-9]*-[0-9]+$")

# --- 7. Architectural -----------------------------------------------------------
# Optional, additive, free-standing suite-organization tags — not paired
# with a title segment. @destructive was re-instated in v2.6 (invalid
# pre-v2.6); @one-way-door/@multi-user/@multi-tenant/@multi-facility are
# new in v2.6. @e2e moved out of this dimension in v2.9 and is now a Test
# Type (see TEST_TYPE_LABELS) with a stricter bar than the old "spans
# multiple screens" tag.
ARCHITECTURAL_LABELS: frozenset[str] = frozenset(
    {
        "@one-way-door",
        "@destructive",
        "@multi-user",
        "@multi-tenant",
        "@multi-facility",
    }
)

# Labels that disqualify a test from the @smoke suite, and therefore relax
# the Blocker/Critical "must also carry @smoke" rule in
# PRIORITY_REQUIRED_LABELS. Each member is independently rejected alongside
# @smoke by rejected_combinations(); without this set the two rules
# contradict each other and a Blocker/Critical test carrying any of them
# cannot satisfy the validator under ANY label set.
#   - Gate labels: the test runs off the default-ON gate baseline.
#   - @destructive / @one-way-door: mutations a smoke run must not make.
#   - @multi-user: needs more than one session, so not order-independent.
#   - @e2e: inherently too slow/fragile for the <30s smoke bar (v2.9).
# @multi-tenant and @multi-facility are deliberately NOT here — they are
# not rejected alongside @smoke, so they impose no such constraint.
SMOKE_BLOCKING_LABELS: frozenset[str] = (
    GATING_LABELS
    | frozenset({"@destructive", "@one-way-door", "@multi-user", "@e2e"})
)

# Closed set of the fully-enumerable RBST labels (v2.6). Ticket labels are
# validated separately via TICKET_LABEL_PATTERN since they are not
# enumerable. No other labels are accepted — no role-as-actor labels
# (@admin, @homeowner, etc.; actor role lives in User Group, not Labels), and
# no free-form label outside the sets below.
FIXED_RBST_LABELS: frozenset[str] = frozenset(
    REQUIRED_RBST_CATEGORY_LABELS
    | PRIORITY_DRIVEN_LABELS
    | TEST_TYPE_LABELS
    | GATING_LABELS
    | ENHANCEMENT_CODE_LABELS
    | ARCHITECTURAL_LABELS
)


class UnsupportedLabelError(ValueError):
    """Raised when one or more labels fall outside the closed RBST set."""


def _canonicalize_label(raw: str) -> str | None:
    """Return the canonical stored form of a label, or None if unrecognized.

    Category/Priority-driven/Test-Type/Gate/Architectural labels are
    lowercase-hyphenated and matched case-insensitively on input. Module
    (enhancement-code) and Ticket labels preserve upper-case source casing
    on output (``@EpicAISystemsWOR``, ``@EAS-3315``) and are matched
    case-insensitively on input. Returns ``""`` for a blank/whitespace-only
    input (caller should skip it).
    """
    value = str(raw or "").strip()
    if not value:
        return ""
    label = value if value.startswith("@") else f"@{value}"

    upper = "@" + label[1:].upper()
    if upper in _UPPER_ENHANCEMENT_MAP:
        return _UPPER_ENHANCEMENT_MAP[upper]
    if upper in ENHANCEMENT_CODE_LABELS:
        return upper
    if TICKET_LABEL_PATTERN.match(upper):
        return upper

    lower = label.lower()
    if lower in FIXED_RBST_LABELS:
        return lower

    return None


def normalize_rbst_labels(
    raw_labels: Iterable[str] | str,
    *,
    strip_prefix: bool = False,
) -> list[str]:
    """Normalize and validate RBST labels.

    Accepts either an iterable of strings or a whitespace-delimited string.
    Returns a deduplicated, normalized list preserving first-seen order.
    Adds a leading ``@`` to bare labels. Raises ``UnsupportedLabelError`` if
    any label is not in the closed set (fixed dimensions or the Ticket
    pattern).

    When ``strip_prefix`` is True, returns labels without the leading ``@``
    (for direct upload to Jira, which strips ``@`` from label values).
    """
    if isinstance(raw_labels, str):
        tokens = raw_labels.split()
    else:
        tokens = list(raw_labels)

    normalized: list[str] = []
    invalid: list[str] = []
    seen: set[str] = set()

    for raw in tokens:
        canonical = _canonicalize_label(raw)
        if canonical is None:
            invalid.append(str(raw))
            continue
        if not canonical:
            continue
        out = canonical[1:] if strip_prefix else canonical
        if out in seen:
            continue
        seen.add(out)
        normalized.append(out)

    if invalid:
        raise UnsupportedLabelError(
            f"Unsupported RBST label(s): {', '.join(invalid)}"
        )

    return normalized


def smoke_admissible(labels: Iterable[str]) -> bool:
    """Return True if a test carrying ``labels`` can be admitted to @smoke.

    The smoke admission criteria (v2.6, extended v2.9) exclude a test whose
    behaviour depends on a gating mechanism being toggled off the default-ON
    baseline, that mutates data irreversibly, that needs more than one user
    session, or that is a full multi-system E2E journey. Those four classes
    are mechanically detectable from the label set; the remaining criteria
    (runs in well under 30s, needs no teardown, order-independent) are not,
    and stay a matter of author and reviewer judgement.
    """
    return not (frozenset(labels) & SMOKE_BLOCKING_LABELS)


def required_labels_for_priority(
    priority: str, labels: Iterable[str] | None = None
) -> frozenset[str]:
    """Return the @regression/@smoke labels required on a @requirement test
    case of the given Priority.

    Returns an empty set for Minor/Trivial and for any priority value
    outside the closed Priority enum. Only meaningful for @requirement
    cases — callers must check the category label first, since @edge-case
    cases never require (or allow) @regression/@smoke at any priority.

    ``labels`` is optional and, when supplied, applies the smoke admission
    criteria: a Blocker/Critical test carrying a SMOKE_BLOCKING_LABELS
    member requires @regression ALONE, because rejected_combinations()
    separately forbids it from carrying @smoke. Without this, such a test
    is unsatisfiable — it is required to carry @smoke and simultaneously
    forbidden from carrying it, so no label set passes validation. Callers
    that can see the test's labels SHOULD pass them; the no-labels form is
    retained for backwards compatibility and returns the unconditioned
    matrix row.
    """
    required = PRIORITY_REQUIRED_LABELS.get(priority, frozenset())
    if labels is not None and not smoke_admissible(labels):
        required = required - {"@smoke"}
    return required


def title_segments(title: str) -> list[str]:
    """Split a test-case title into its ' - '-delimited segments, stripped.

    Used to check the Module / Sub Module / Sub Section / Outcome tiers
    without needing a full title parser.
    """
    return [seg.strip() for seg in str(title or "").split(" - ")]


def gating_label_title_mismatches(
    title: str, label_set: Iterable[str]
) -> list[str]:
    """Return human-readable mismatches between gating labels and title.

    Checks both directions against GATING_LABEL_TITLE_SEGMENT: every gating
    label present must have its canonical segment somewhere in the title,
    and every canonical gating segment present in the title must have its
    matching label. Shared by both the JSON (TestCases.source.json) and CSV
    validation paths so the rule is defined in exactly one place.
    """
    labels = set(label_set)
    segments = set(title_segments(title))
    issues: list[str] = []
    for label, segment in GATING_LABEL_TITLE_SEGMENT.items():
        has_label = label in labels
        has_segment = segment in segments
        if has_label and not has_segment:
            issues.append(
                f'carries {label} but its title does not include the '
                f'"{segment}" segment'
            )
        elif has_segment and not has_label:
            issues.append(
                f'title includes the "{segment}" segment but is missing '
                f"the matching {label} label"
            )
    return issues


def rejected_combinations(
    label_set: Iterable[str], *, priority: str | None = None
) -> list[str]:
    """Return human-readable RBST label combination violations (v2.6).

    Covers cross-dimension cardinality and mutual-exclusion rules that go
    beyond simple closed-set membership: exactly-one Test Type, exactly-one
    Module tag, at-least-one Ticket tag, at-most-one Gate tag, and the
    smoke/gate/architectural/regression mutual-exclusion rules. Category
    (@requirement/@edge-case, exactly one) and the base Priority -> Labels
    matrix are checked separately by callers via
    REQUIRED_RBST_CATEGORY_LABELS / required_labels_for_priority — this
    function does not repeat them.
    """
    labels = set(label_set)
    issues: list[str] = []

    test_type_hits = labels & TEST_TYPE_LABELS
    if not test_type_hits:
        issues.append(
            "is missing a Test Type label (exactly one of @functional/@ui/"
            "@e2e/@api is required)"
        )
    elif len(test_type_hits) > 1:
        issues.append(
            f"carries {len(test_type_hits)} Test Type labels "
            f"({', '.join(sorted(test_type_hits))}) — exactly one is required"
        )

    module_hits = labels & ENHANCEMENT_CODE_LABELS
    if not module_hits:
        issues.append(
            "is missing a Module label (exactly one enhancement-code tag, "
            "or @EpicAISystemsCORE, is required on every test case)"
        )
    elif len(module_hits) > 1:
        issues.append(
            f"carries {len(module_hits)} Module labels "
            f"({', '.join(sorted(module_hits))}) — exactly one is required"
        )

    gate_hits = labels & GATING_LABELS
    if len(gate_hits) > 1:
        issues.append(
            f"carries {len(gate_hits)} Gate labels "
            f"({', '.join(sorted(gate_hits))}) — at most one is allowed"
        )

    if not any(TICKET_LABEL_PATTERN.match(label) for label in labels):
        issues.append(
            "is missing a Ticket label (e.g. @EAS-3315 or @HIVE-1234)"
        )

    if CORE_MODULE_LABEL in labels and gate_hits:
        issues.append(
            "carries @EpicAISystemsCORE together with a Gate label "
            f"({', '.join(sorted(gate_hits))}) — @EpicAISystemsCORE is for ungated "
            "platform behavior only"
        )

    if "@smoke" in labels:
        if gate_hits:
            issues.append(
                "carries @smoke together with a Gate label "
                f"({', '.join(sorted(gate_hits))}) — a gate-off test is not "
                "run at the default-ON smoke baseline"
            )
        conflicting_architectural = labels & {
            "@destructive",
            "@one-way-door",
            "@multi-user",
        }
        if conflicting_architectural:
            issues.append(
                "carries @smoke together with "
                f"{', '.join(sorted(conflicting_architectural))} — fails "
                "smoke admission criteria"
            )
        if "@e2e" in labels:
            issues.append(
                "carries @smoke together with Test Type @e2e — E2E tests "
                "are inherently too slow/expensive/fragile to meet the "
                "smoke admission bar (v2.9)"
            )
        if "@regression" not in labels:
            issues.append("carries @smoke without @regression")
        if priority is not None and priority not in ("Blocker", "Critical"):
            issues.append(
                f'carries @smoke but Priority is "{priority}" (must be '
                "Blocker or Critical)"
            )

    if "@regression" in labels and priority in ("Minor", "Trivial"):
        issues.append(
            f'carries @regression but Priority is "{priority}" (Minor/'
            "Trivial never carry @regression)"
        )

    return issues
