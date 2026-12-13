# CLAUDE.md

Conventions for working in this repo with Claude Code (or any agent that reads `.claude/skills/`). `README.md` is the user-facing guide; `HANDOFF.md` is the quick start for new QA team members. This file is the short list of rules an agent must follow.

## What this repo is

A pipeline of Claude Code skills that turns a Confluence pitch into validated, Xray-imported test cases for EpicAISystems's Requirement-Based System Testing (RBST), and a set of tools for managing the resulting Test Sets, Plans and Executions in Jira/Xray.

## Pipeline

Run in order; the pipeline runs in **two phases** with a human approval gate between them (stages 1–2c, then stop; stage 2d onward after the answered file is saved). Each stage reads the previous stage's output from `docs/features/<FeatureKey_Name>/`.

| Stage | Skill | Produces |
|---|---|---|
| 1 | `@export-confluence-pitch` | `Pitch.txt` |
| 2 | `@create-gherkin-requirements` | `GherkinBDD.txt`, `PitchFeedback.md` |
| 2b | `@create-user-stories` (only if 2+ section dividers) | `user-stories/<NN>_<Section>/GherkinBDD.txt` |
| 2c | `@create-dev-questions` | `Open-Questions-for-Dev-<TicketKey>.md` |
| **Gate** | **Human approval (Claude Code / Engineering)** | `Open-Questions-for-Dev-<TicketKey>-ANSWERED.md`, saved by the user |
| 2d | `@create-gherkin-requirements revise` | `functionalGherkinBDD.txt` (Revision 2 Gherkin; the input to stage 3) |
| 3 | `@create-requirement-analysis` | `RequirementAnalysis.json/.txt` |
| 4 | `@create-test-cases` | `TestCases.source.json`, `TestCases.csv`, `traceability.source.json` |
| 5 | `@validate-rbst-artifacts` | Pass/fail gate; always run before import |
| 6 | `@check-xray-coverage` | `RBST-Summary.md` (new vs. existing tests) |
| 7 | `@import-xray-testset` | Jira Test issues in a Test Set, plus a Test Execution |
| 8 | `@create-manual-test-plan` | `manual-test-plan.md` |
| 9 | `@promote-testing-status` | Statuses moved to testing-ready |

`@upgrade-testset-rbst` runs the 7-phase upgrade flow for an existing Test Set. `@upgrade-test-cases` enriches individual tests one at a time. Everything else under `.claude/skills/` is an Xray management or export tool; see the README skill catalog.

## Rules for the approval gate

- After `@create-dev-questions`, stop. Never continue to stage 2d or `@create-requirement-analysis` in the same run, even for a chained or `--full` prompt.
- Resume only when `docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>-ANSWERED.md` exists, or the user explicitly skips the gate for that feature.

## Layout

- `.claude/skills/<name>/SKILL.md` — each skill's instructions; `scripts/` holds its code.
- `.claude/lib/rbst/` — shared JSON Schemas and constants (labels, user groups, Test Type GUIDs). Not a skill. This repo is its source of truth; there is no upstream sync.
- `update-standards/` — the written standard (`QA-TestCase-Process.md`, `new-testcase-writing-standards.txt`, and the onboarding PDF source).
- `docs/` and `backup/` — gitignored working folders. They are empty in a fresh clone.
- `tests/` — Python tests.

## Commands

```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
cp .env.example .env     # then fill in your own credentials
npm test                 # pytest + shared JS library self-test; needs no credentials
npm run check:specs      # Verify/await-expect guard over staged specs (see Known issues)
```

## Rules

1. **Never commit credentials.** `.env` files are gitignored. Each person fills in their own values from `.env.example`.
2. **Jira writes are real.** Skills that create, update, transition or delete issues act on the live Jira/Xray instance. Show a dry-run or plan and get the user's confirmation before applying. `@delete-xray-issues` and the `--apply` flag of `@transition-xray-tests` exist for exactly this reason; do not bypass them.
3. **Follow standards v2.9.** Closed label set, one Test Type of `API`/`E2E`/`FUNCTIONAL`/`UI`, `Verify` prefix on every assert step action, step 1 is a navigation step with no login step, titles are `<Module> - Verify <Outcome> when <Action>`. The authority is `update-standards/QA-TestCase-Process.md`; the machine-readable form is `.claude/lib/rbst/`.
4. **JSON first.** `*.source.json` files are the source; `.txt` and `.csv` are rendered from them. Edit the JSON, re-render, then run `@validate-rbst-artifacts`.
5. **Changing a schema or constant** means editing the schema and its Python module together, then running `npm test`. See `.claude/lib/rbst/SOURCE.md`.
6. **Do not reference external repositories** (such as the org-wide agent tooling repo) from code, docs or comments. This repo is self-contained.
7. **Keep the docs in step with the skills.** When you add, rename or retire a skill, update the README tables, `workflow-diagram.md` and this file in the same change.

## Known issues

- `npm run check:specs` reports violations in older files under `.claude/skills/upgrade-test-cases/specs/`. They predate standards v2.9 (Playwright assertions only on `Verify` steps) and are kept as a record of what was pushed to Jira. New specs should pass.
- Python and Node minimums in the README are not exhaustively tested. The repo is tested on Python 3.14 and Node 20.
