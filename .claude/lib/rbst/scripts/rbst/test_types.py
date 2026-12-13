"""Xray Test Type → entity-property GUID map.

Maintained in this repo (originally ported from the QA tooling team's
import script). Edit here, and keep the JS importer values in step. See
`.claude/lib/rbst/SOURCE.md`.

Rewritten in v2.9: the v2.8 test-type set (API / UNIT-BE / UNIT-FE / UI)
has been retired in favor of API / E2E / FUNCTIONAL / UI — RBST authors
only the QA-owned behavior layer and its adjacent interface layer;
unit-test coverage is developer-owned and out of this pipeline's scope
(see create-requirement-analysis-guide.md §2b). These four values pair
1:1 with the Test Type labels @api / @e2e / @functional / @ui (see
labels.TEST_TYPE_LABEL_TO_XRAY_FIELD).

**GUIDs pending discovery.** The four v2.9 Test Type classifications need
to be configured in Xray Cloud before their entity-property GUIDs can be
discovered. The workflow is:

  1. In Xray Cloud settings, create the four test types (API, E2E,
     FUNCTIONAL, UI) if they do not already exist.
  2. Create a Jira Test issue for each and assign the desired Xray Test
     Type via the Xray UI.
  3. Retrieve the entity-property GUID for each:

        GET /rest/api/3/issue/{key}/properties/testType

  4. Replace the ``id: "<discover-id>"`` placeholder below with the real
     GUID (and keep `import_xray_testset.mjs` in step).

Until step 4 completes for a given type, ``@import-xray-testset`` refuses
to push the entity property to Jira and prints a clear error explaining
what to configure. Local authoring, validation, and CSV rendering all
work with placeholders — only the actual Xray push is gated.

Test Type classification is stored as a Jira issue *entity property*, not
as a custom field. ``kind`` distinguishes Manual (steps), Cucumber (Gherkin),
and Generic (unstructured) test definitions. All four v2.9 types use
``manual`` since RBST test cases are step-based.
"""

from __future__ import annotations

from typing import TypedDict


class TestTypeEntry(TypedDict):
    id: str
    name: str
    kind: str  # "manual" | "bdd" | "generic"


# Placeholder GUIDs — replace with real values discovered per the header comment.
_PLACEHOLDER_ID: str = "<discover-id>"


TEST_TYPE_IDS: dict[str, TestTypeEntry] = {
    "API": {
        "id": _PLACEHOLDER_ID,
        "name": "API",
        "kind": "manual",
    },
    "E2E": {
        "id": _PLACEHOLDER_ID,
        "name": "E2E",
        "kind": "manual",
    },
    "FUNCTIONAL": {
        "id": _PLACEHOLDER_ID,
        "name": "FUNCTIONAL",
        "kind": "manual",
    },
    "UI": {
        "id": _PLACEHOLDER_ID,
        "name": "UI",
        "kind": "manual",
    },
}


def has_real_guid(test_type_name: str) -> bool:
    """Return True iff the given Test Type entry has a real GUID (not the
    placeholder). Callers pushing to Xray should refuse to write the entity
    property when this returns False.
    """
    entry = TEST_TYPE_IDS.get(test_type_name)
    return entry is not None and entry["id"] != _PLACEHOLDER_ID


# Jira Test issue type ID for this Jira instance.
TEST_ISSUE_TYPE_ID: str = "11009"

# Xray Cloud hosts.
XRAY_INTERNAL_HOST: str = "https://us.xray.cloud.getxray.app"
XRAY_CLOUD_HOST: str = "https://xray.cloud.getxray.app"
