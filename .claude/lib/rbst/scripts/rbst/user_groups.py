"""Jira / Xray user-group option-ID map.

Maintained in this repo (originally ported from the QA tooling team's
import script). Edit here, and keep the JS importer values in step. See
`.claude/lib/rbst/SOURCE.md`.

These IDs are specific to the EAS Jira / Xray Cloud instance. The
customfield ID (`customfield_14660`) is the Jira User Group field; option IDs
were discovered via ``GET /rest/api/3/issue/{key}/editmeta``.
"""

from __future__ import annotations

# Jira customfield ID for "User Group" (multi-select option field).
USER_GROUP_CUSTOMFIELD_ID: str = "customfield_14660"

# Display name → Jira option ID.
USER_GROUP_IDS: dict[str, str] = {
    "Admin": "13718",
    "Data Admin": "13709",
    "Homeowner": "13716",
    "Facility Admin": "13719",
    "Data Coordinator": "13713",
    "Lead Technician": "13711",
    "Materials Manager": "13707",
    "Materials Technician": "13710",
    "Report Admin": "13708",
    "Report User": "13715",
    "On-Site Manager": "13714",
    "Technician": "13712",
    "User Admin": "13717",
}

# Case-insensitive lookup table built from USER_GROUP_IDS.
USER_GROUP_IDS_BY_KEY: dict[str, str] = {
    name.lower(): option_id for name, option_id in USER_GROUP_IDS.items()
}

# Closed set of valid display names, useful for validation.
VALID_USER_GROUPS: frozenset[str] = frozenset(USER_GROUP_IDS.keys())


def resolve_user_group_id(name: str) -> str | None:
    """Return the Jira option ID for a user-group display name, or None.

    Lookup is case-insensitive; the canonical display name (matching the
    keys in ``USER_GROUP_IDS``) is preferred.
    """
    if not name:
        return None
    direct = USER_GROUP_IDS.get(name)
    if direct is not None:
        return direct
    return USER_GROUP_IDS_BY_KEY.get(name.strip().lower())
