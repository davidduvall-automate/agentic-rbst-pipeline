# `.claude/lib/`

Shared libraries used by the skills in `.claude/skills/`.

Unlike skills, nothing in here is invoked directly by an agent or a user. These are **runtime dependencies** — code and data that skills import from at the Python level.

## Why separate from `skills/`?

Skills are things you call (e.g. `@validate-rbst-artifacts`). Libraries are things skills import from. Keeping them separate makes it immediately obvious which folders contain runnable agent tools and which contain shared infrastructure.

## Contents

| Folder | What it is |
|---|---|
| `rbst/` | RBST schemas, Python constants, and sync helpers. Imported by `validate-rbst-artifacts`, `create-test-cases`, and `import-xray-testset`. |

## How skills consume a library

At the top of a skill's Python entry point, the library's `scripts/` directory is added to `sys.path`:

```python
import pathlib, sys
sys.path.insert(
    0,
    str(pathlib.Path(__file__).resolve().parents[3] / "lib" / "rbst" / "scripts"),
)
from rbst.labels import normalize_rbst_labels
```

No install step needed — the library travels with the repo.
