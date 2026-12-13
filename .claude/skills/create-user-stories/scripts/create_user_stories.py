#!/usr/bin/env python3
"""Stage 2b of the RBST pipeline — split an oversized GherkinBDD.txt into
self-contained per-section "user story" slices.

Trigger rule: count `# ─── <Section Name> ───` divider lines in the source
GherkinBDD.txt.

    0-1 dividers  -> no-op. Process docs/features/<FeatureKey_Name>/GherkinBDD.txt
                     directly with @create-requirement-analysis (today's behavior).
    2+ dividers   -> split. Write one self-contained slice per section to
                     docs/features/<FeatureKey_Name>/user-stories/<NN>_<Section>/GherkinBDD.txt

Each slice repeats, verbatim, from the source document:
  - the `Feature:` block
  - the `Background:` block (if present)
  - that section's own `# ─── <Section Name> ───` divider line
  - only that section's scenarios, keeping the ORIGINAL global scenario
    numbers (never renumbered)

Everything before `Feature:` (Source URL / Title / Page ID, and any
Feature Flags / Permissions / System Switches gating blocks) and everything
in a trailing `## Non-Functional Notes` or `## Out of Scope / Meta` section
is intentionally NOT copied into slices — it stays as whole-document context
in the root GherkinBDD.txt only.

This script is deterministic (no LLM calls) and idempotent: re-running it
only ever (re)writes `GherkinBDD.txt` inside each `user-stories/<NN>_<Section>/`
folder. It never touches sibling `RequirementAnalysis.*` / `TestCases.csv`
files that a later stage may have already written into those folders.

Usage:
    python3 create_user_stories.py --base <FeatureKey_Name> [--root <path>] [--output-root <path>] [--dry-run]

    # Ticket-key prefix lookup also works (resolves docs/features/EAS-3116_*/):
    python3 create_user_stories.py --base EAS-3116

Exit codes:
    0  split completed, or no-op (fewer than 2 sections found)
    1  error (missing input file, no 'Feature:' line found, etc.)
    2  invocation error (bad args)
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys

# --- Make the rbst lib package importable -----------------------------------
_HERE = pathlib.Path(__file__).resolve()
_RBST_SHARED_SCRIPTS = _HERE.parents[3] / "lib" / "rbst" / "scripts"
sys.path.insert(0, str(_RBST_SHARED_SCRIPTS))

from rbst.paths import resolve_paths  # noqa: E402  # type: ignore[import]

# --- Patterns ----------------------------------------------------------------
# Section divider: "# ─── <Name> ───" or the documented "# ─── Section N: <Name> ───"
# Dash-like glyphs accepted: box-drawing '─', ASCII '-', em dash '—'. A single
# em dash INSIDE a section name (e.g. "Data Visualization — Tables") is safe
# because the delimiter run requires 2+ consecutive dash-like characters.
DIVIDER_RE = re.compile(
    r"^#\s*[─\-—]{2,}\s*(?:Section\s+\d+\s*:\s*)?(?P<name>.+?)\s*[─\-—]{2,}\s*$"
)
FEATURE_RE = re.compile(r"^Feature:\s*.+$")
SCENARIO_NUM_RE = re.compile(r"^Scenario(?:\s+Outline)?\s+(\d+):", re.MULTILINE)
HEADING_RE = re.compile(r"^##\s+\S")  # '## Non-Functional Notes' / '## Out of Scope / Meta'


def sanitize_slug(name: str) -> str:
    """Section name -> filesystem-safe slug (matches the hand-piloted EAS-3116 convention).

    Strips punctuation other than '&', collapses whitespace, spaces -> '_'.
    "Admin: Consumption & Credit Management" -> "Admin_Consumption_&_Credit_Management"
    "Data Visualization — Tables"            -> "Data_Visualization_Tables"
    """
    cleaned = re.sub(r"[^A-Za-z0-9&\s]", "", name)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned.replace(" ", "_")


def find_dividers(lines: list[str]) -> list[tuple[int, str]]:
    dividers = []
    for i, line in enumerate(lines):
        m = DIVIDER_RE.match(line)
        if m:
            dividers.append((i, m.group("name").strip()))
    return dividers


def find_feature_index(lines: list[str]) -> int | None:
    for i, line in enumerate(lines):
        if FEATURE_RE.match(line):
            return i
    return None


def find_heading_boundary(lines: list[str], start: int) -> int:
    """First index >= start starting a '## ...' heading, else len(lines)."""
    for i in range(start, len(lines)):
        if HEADING_RE.match(lines[i]):
            return i
    return len(lines)


def split_sections(text: str) -> tuple[list[str], list[dict]]:
    """Return (shared_header_lines, sections). sections == [] means no-op (<2 dividers)."""
    lines = text.splitlines()
    dividers = find_dividers(lines)
    if len(dividers) < 2:
        return [], []

    feature_idx = find_feature_index(lines)
    if feature_idx is None:
        raise ValueError("no 'Feature:' line found in the document")

    first_divider_idx = dividers[0][0]
    shared_header = lines[feature_idx:first_divider_idx]

    sections: list[dict] = []
    for i, (div_idx, name) in enumerate(dividers):
        next_idx = dividers[i + 1][0] if i + 1 < len(dividers) else len(lines)
        end_idx = min(next_idx, find_heading_boundary(lines, div_idx))
        content = lines[div_idx:end_idx]
        while content and content[-1].strip() == "":
            content.pop()
        sections.append({"ordinal": i + 1, "name": name, "lines": content})
    return shared_header, sections


def assemble_slice(shared_header: list[str], section_lines: list[str]) -> str:
    return "\n".join(shared_header + section_lines).rstrip("\n") + "\n"


def build_folder_name(ordinal: int, name: str) -> str:
    return f"{ordinal:02d}_{sanitize_slug(name)}"


def scenario_range(section_lines: list[str]) -> str:
    nums = SCENARIO_NUM_RE.findall("\n".join(section_lines))
    if not nums:
        return "?"
    return nums[0] if len(nums) == 1 else f"{nums[0]}-{nums[-1]}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Split a multi-section GherkinBDD.txt into per-section user-story slices."
    )
    parser.add_argument(
        "--base", required=True, help="Feature ticket key (EAS-3116) or full FeatureKey_Name folder name"
    )
    parser.add_argument("--root", default=None, help="Repo root (default: cwd)")
    parser.add_argument(
        "--output-root",
        default=None,
        help="Override output directory (default: <feature_dir>/user-stories) — mainly for dry-run/regression testing",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print the plan without writing any files")
    args = parser.parse_args()

    paths = resolve_paths(args.base, root=args.root)
    if paths.feature_dir is None:
        print(f"error: no docs/features/ folder found for base '{args.base}'", file=sys.stderr)
        return 1

    gherkin_path = paths.gherkin_bdd_txt
    if not gherkin_path.exists():
        print(f"error: {gherkin_path} does not exist", file=sys.stderr)
        return 1

    text = gherkin_path.read_text(encoding="utf-8")
    try:
        shared_header, sections = split_sections(text)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if not sections:
        n = len(find_dividers(text.splitlines()))
        print(
            f"{n} section divider(s) found (need 2+) — no split needed. "
            f"Process {gherkin_path} directly with @create-requirement-analysis."
        )
        return 0

    output_root = (
        pathlib.Path(args.output_root) if args.output_root else (paths.feature_dir / "user-stories")
    )

    print(f"{len(sections)} sections found in {gherkin_path} — splitting into {output_root}/\n")
    header = f"{'Folder':<48}{'Scenarios':<12}Section"
    print(header)
    print("-" * len(header))

    for section in sections:
        folder_name = build_folder_name(section["ordinal"], section["name"])
        out_dir = output_root / folder_name
        out_path = out_dir / "GherkinBDD.txt"
        content = assemble_slice(shared_header, section["lines"])
        rng = scenario_range(section["lines"])
        if rng == "?":
            print(f"warning: section '{section['name']}' has no scenarios", file=sys.stderr)

        print(f"{folder_name:<48}{rng:<12}{section['name']}")

        if not args.dry_run:
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path.write_text(content, encoding="utf-8")

    if args.dry_run:
        print("\n(dry run — no files written)")
    else:
        print(f"\nWrote {len(sections)} GherkinBDD.txt slices under {output_root}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
