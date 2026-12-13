"""Helper for skills to import the `rbst` library package.

Skills place a single line at the top of their Python entry-point:

    import pathlib as _pl, sys as _sys
    _sys.path.insert(
        0,
        str(
            _pl.Path(__file__).resolve().parents[3]
            / "lib" / "rbst" / "scripts"
        ),
    )

…then ``import rbst.labels`` etc. works without any install step.

This file is here mainly so the helper recipe is discoverable from the
``rbst`` library itself. It is not auto-imported by anything.
"""

from __future__ import annotations

from pathlib import Path


def rbst_shared_scripts_dir() -> Path:
    """Absolute path to ``.../rbst-shared/scripts``.

    Callers can put it on sys.path.
    """
    return Path(__file__).resolve().parent
