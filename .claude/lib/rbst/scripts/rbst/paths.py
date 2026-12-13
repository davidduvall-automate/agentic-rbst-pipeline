"""Shared path resolver for RBST artifacts in the EpicAISystems layout.

EpicAISystems supports two on-disk layouts:

**Preferred — feature folder (current):**

    docs/features/<FeatureKey_Name>/Pitch.txt
    docs/features/<FeatureKey_Name>/GherkinBDD.txt
    docs/features/<FeatureKey_Name>/GherkinBDD.json              [JSON source, optional]
    docs/features/<FeatureKey_Name>/PitchFeedback.md
    docs/features/<FeatureKey_Name>/RequirementAnalysis.json     [JSON source]
    docs/features/<FeatureKey_Name>/RequirementAnalysis.txt
    docs/features/<FeatureKey_Name>/TestCases.csv
    docs/features/<FeatureKey_Name>/TestCases.source.json        [JSON source, optional]
    docs/features/<FeatureKey_Name>/traceability.json
    docs/features/<FeatureKey_Name>/traceability.source.json     [JSON source, optional]
    docs/features/<FeatureKey_Name>/RBST-Summary.md

``<FeatureKey_Name>`` is the Jira key + underscore-separated readable name
(e.g. ``EAS-3310_EAS_3116___Agent_Operations_Control_Plane``). The
``<base>`` argument may be either the full folder name **or** the bare ticket
key (``EAS-3310``); the resolver discovers the folder by exact match first
then by ticket-key prefix.

**Legacy — per-kind directory:**

    docs/pitches/<base>.Pitch.txt
    docs/pitches/<base>.source.html                  [new — durable snapshot]
    docs/pitches/<base>.source-metadata.json         [new — durable metadata]
    docs/gherkin-bdd/<base>.GherkinBDD.json          [JSON source]
    docs/gherkin-bdd/<base>.GherkinBDD.txt           [rendered]
    docs/pitch-feedback/<base>.PitchFeedback.md
    docs/user-stories/<base>_<N>_<section>.UserStory.txt
    docs/requirement-analysis/<base>.RequirementAnalysis.json   [JSON source]
    docs/requirement-analysis/<base>.RequirementAnalysis.txt    [rendered]
    docs/test-cases/<base>.TestCases.source.json     [JSON source]
    docs/test-cases/<base>.TestCases.csv             [rendered]
    docs/traceability/<base>.traceability.source.json   [JSON source]
    docs/traceability/<base>.traceability.json          [rendered, post-import]
    docs/rbst-summary/<base>.RBST-Summary.md         [approval-gate artifact]

The resolver returns the **feature folder path if a feature folder exists**
for the requested base, otherwise the legacy path. This keeps the validator
backward compatible with the per-kind layout while supporting the current
flat per-feature layout used by every skill in the pipeline.

The repo root is configurable so scripts can be invoked against alternate
checkouts or scratch dirs (e.g. ``--root /tmp/rbst-EAS-3158``).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


TICKET_RE = re.compile(r"^[A-Z][A-Z0-9]*-[0-9]+$")


def _discover_feature_folder(docs_dir: Path, base: str) -> Path | None:
    """Find a ``docs/features/<FeatureKey_Name>/`` folder for ``base``.

    Two discovery strategies, in order:

    1. Exact: ``docs/features/<base>/`` exists → return it.
    2. Ticket-key prefix: if ``base`` looks like a Jira key (``EAS-3310``),
       look for ``docs/features/<base>_*/`` and return the first match.

    Returns ``None`` when no feature folder is found.
    """
    features_dir = docs_dir / "features"
    if not features_dir.is_dir():
        return None
    exact = features_dir / base
    if exact.is_dir():
        return exact
    if TICKET_RE.match(base):
        for candidate in sorted(features_dir.iterdir()):
            if not candidate.is_dir():
                continue
            name = candidate.name
            if name == base or name.startswith(f"{base}_") or name.startswith(f"{base}-"):
                return candidate
    return None


@dataclass(frozen=True)
class EasPaths:
    """Resolved on-disk paths for one RBST artifact base name.

    When a matching ``docs/features/<FeatureKey_Name>/`` directory exists,
    every artifact path resolves to the flat-per-feature layout (filenames
    have **no base prefix**). Otherwise the legacy per-kind layout is used.
    """

    root: Path
    docs_dir: Path
    base: str
    feature_dir: Path | None = field(default=None)

    # --- internal helpers --------------------------------------------------
    def _feature_path(self, filename: str) -> Path | None:
        if self.feature_dir is None:
            return None
        return self.feature_dir / filename

    def _resolve(self, feature_filename: str, legacy_subdir: str, legacy_filename: str) -> Path:
        feature = self._feature_path(feature_filename)
        if feature is not None and feature.exists():
            return feature
        legacy = self.docs_dir / legacy_subdir / legacy_filename
        if legacy.exists():
            return legacy
        # Neither exists yet — prefer the feature path when a feature dir is
        # known, so callers writing new files land in the modern layout.
        if feature is not None:
            return feature
        return legacy

    # Pitches / source snapshots
    @property
    def pitch_txt(self) -> Path:
        return self._resolve(
            "Pitch.txt", "pitches", f"{self.base}.Pitch.txt"
        )

    @property
    def source_html(self) -> Path:
        return self._resolve(
            "source.html", "pitches", f"{self.base}.source.html"
        )

    @property
    def source_metadata_json(self) -> Path:
        return self._resolve(
            "source-metadata.json",
            "pitches",
            f"{self.base}.source-metadata.json",
        )

    # Gherkin BDD
    @property
    def gherkin_bdd_json(self) -> Path:
        return self._resolve(
            "GherkinBDD.json",
            "gherkin-bdd",
            f"{self.base}.GherkinBDD.json",
        )

    @property
    def gherkin_bdd_txt(self) -> Path:
        return self._resolve(
            "GherkinBDD.txt",
            "gherkin-bdd",
            f"{self.base}.GherkinBDD.txt",
        )

    @property
    def pitch_feedback_md(self) -> Path:
        return self._resolve(
            "PitchFeedback.md",
            "pitch-feedback",
            f"{self.base}.PitchFeedback.md",
        )

    # Requirement analysis
    @property
    def requirement_analysis_json(self) -> Path:
        return self._resolve(
            "RequirementAnalysis.json",
            "requirement-analysis",
            f"{self.base}.RequirementAnalysis.json",
        )

    @property
    def requirement_analysis_txt(self) -> Path:
        return self._resolve(
            "RequirementAnalysis.txt",
            "requirement-analysis",
            f"{self.base}.RequirementAnalysis.txt",
        )

    # Test cases
    @property
    def test_cases_source_json(self) -> Path:
        return self._resolve(
            "TestCases.source.json",
            "test-cases",
            f"{self.base}.TestCases.source.json",
        )

    @property
    def test_cases_csv(self) -> Path:
        return self._resolve(
            "TestCases.csv",
            "test-cases",
            f"{self.base}.TestCases.csv",
        )

    # Traceability
    @property
    def traceability_source_json(self) -> Path:
        return self._resolve(
            "traceability.source.json",
            "traceability",
            f"{self.base}.traceability.source.json",
        )

    @property
    def traceability_json(self) -> Path:
        return self._resolve(
            "traceability.json",
            "traceability",
            f"{self.base}.traceability.json",
        )

    # Approval-gate summary
    @property
    def rbst_summary_md(self) -> Path:
        return self._resolve(
            "RBST-Summary.md",
            "rbst-summary",
            f"{self.base}.RBST-Summary.md",
        )


def resolve_paths(
    base: str,
    *,
    root: Path | str | None = None,
    docs_dir: Path | str | None = None,
) -> EasPaths:
    """Resolve EpicAISystems paths for one artifact base name.

    ``base`` may be either:
      * a Jira ticket key (e.g. ``EAS-3310``), or
      * a feature folder name (e.g. ``EAS-3310_EAS_3116___Agent_Operations_Control_Plane``).

    If a matching folder is found under ``docs/features/``, every artifact
    path resolves to the flat-per-feature layout (no base prefix on
    filenames). Otherwise the legacy per-kind layout is used.

    ``root`` defaults to the current working directory.
    ``docs_dir`` defaults to ``<root>/docs``.
    """
    resolved_root = Path(root).resolve() if root else Path.cwd().resolve()
    if docs_dir is None:
        resolved_docs = resolved_root / "docs"
    else:
        candidate = Path(docs_dir)
        resolved_docs = (
            candidate if candidate.is_absolute() else (resolved_root / candidate)
        ).resolve()
    feature_dir = _discover_feature_folder(resolved_docs, base)
    return EasPaths(
        root=resolved_root,
        docs_dir=resolved_docs,
        base=base,
        feature_dir=feature_dir,
    )
