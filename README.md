# Agentic RBST Pipeline

> **Specification → clean Gherkin → human-approved requirements → schema-validated test cases — automated with AI skills and deterministic gates**

The **RBST (Requirement-Based Software Testing)** pipeline turns a product pitch or feature specification into validated, traceability-linked test cases in **two phases** separated by an explicit **Human-in-the-Loop (HITL) approval gate**.

Rather than trusting an LLM to emit final test artifacts unchecked, every stage is constrained by a **single-source-of-truth standards library** (`.claude/lib/rbst/`): JSON Schemas, closed label/enum sets, title conventions, and a hard deterministic validator (`@validate-rbst-artifacts`) that must exit `0` before artifacts are accepted.

See [`workflow-diagram.md`](workflow-diagram.md) for the full stage-by-stage technical reference — including the [Standards Architecture](workflow-diagram.md#appendix--standards-architecture-single-source-of-truth) appendix.

---

## Pipeline at a Glance

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'14px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':45}}}%%
flowchart TD
    IN(["Feature Pitch / Spec<br/>Pitch.txt"])
    S2["@create-gherkin-requirements"]
    S2b["@create-user-stories<br/>(conditional: 2+ sections)"]
    S2c["@create-dev-questions<br/>Open-Questions-for-Dev"]
    G2c[/"HUMAN APPROVAL GATE<br/>Engineering answers questions<br/>save *-ANSWERED.md"/]
    S2d["@create-gherkin-requirements revise<br/>functionalGherkinBDD.txt"]
    S3["@create-requirement-analysis"]
    S4["@create-test-cases"]
    V4(["@validate-rbst-artifacts<br/>exit 0 hard gate"])
    OUT(["Validated CSV + JSON<br/>+ Traceability Artifacts"])

    IN -->|"*.Pitch.txt"| S2
    S2 -->|"*.GherkinBDD.txt"| S2b
    S2b -->|"user-stories/&lt;NN&gt;_&lt;Section&gt;/"| S2c
    S2 -.->|"0-1 sections: skip"| S2c
    S2c -->|"Open-Questions-for-Dev.md<br/>PHASE 1 ENDS"| G2c
    G2c -->|"ANSWERED.md saved<br/>PHASE 2 STARTS"| S2d
    S2d -->|"functionalGherkinBDD.txt"| S3
    S3 -->|"*.RequirementAnalysis.json/.txt"| S4
    S4 -->|"*.TestCases.csv + sources"| V4
    V4 -->|"pass"| OUT

    classDef skill fill:#e3f2fd,stroke:#1976d2,color:#0d47a1,stroke-width:2px
    classDef validate fill:#fffde7,stroke:#fbc02d,color:#f57f17,stroke-width:2px
    classDef review fill:#ffe0b2,stroke:#e65100,color:#bf360c,stroke-width:2px
    classDef input fill:#e0f7fa,stroke:#00838f,color:#006064,stroke-width:2px
    classDef out fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20,stroke-width:2px

    class IN input
    class S2,S2b,S2c,S2d,S3,S4 skill
    class V4 validate
    class G2c review
    class OUT out
```

---

## Prerequisites

| Requirement | Version | Purpose |
|---|---|---|
| **Python** | 3.8+ | Schema validator (`validate.py`) and `pytest` suite |
| **Node.js** | 18+ | Shared utility library (`.claude/lib/rbst/js/rbst-common.mjs`, zero npm deps) |
| **AI Coding Assistant** | — | Claude Code, Windsurf/Cascade, or any assistant supporting `.claude/skills/` |

---

## Installation & Verification

### 1. Clone

```bash
git clone https://github.com/davidduvall-automate/agentic-rbst-pipeline.git
cd agentic-rbst-pipeline
```

### 2. Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Installs: `requests`, `python-dotenv`, `jsonschema`, `pytest`

### 3. Verify the install

```bash
npm test    # Runs pytest + shared JS library self-test; no credentials needed
```

---

## Included Skills & Architecture

### Core Authoring & Validation Pipeline

| Stage | Skill | Input | Output |
|---|---|---|---|
| 1 | `@create-gherkin-requirements` | `Pitch.txt` | `GherkinBDD.txt` + `PitchFeedback.md` (strips smuggled NFRs) |
| 1b | `@create-user-stories` *(conditional, 2+ sections)* | `GherkinBDD.txt` | `user-stories/<NN>_<Section>/GherkinBDD.txt` × N |
| 1c | `@create-dev-questions` | `GherkinBDD.txt` | `Open-Questions-for-Dev-<TicketKey>.md` (**Phase 1 ends**) |
| Gate | **Human Approval** | `Open-Questions-for-Dev-<TicketKey>.md` | `Open-Questions-for-Dev-<TicketKey>-ANSWERED.md` (**Phase 2 starts**) |
| 2a | `@create-gherkin-requirements revise` | `GherkinBDD.txt` + `*-ANSWERED.md` | `functionalGherkinBDD.txt` (Revision 2 Gherkin) |
| 2b | `@create-requirement-analysis` | `functionalGherkinBDD.txt` | `RequirementAnalysis.json/.txt` (Pass 1: requirements; Pass 2: 7-category edge cases) |
| 3 | `@create-test-cases` | `*.RequirementAnalysis.json` | `*.TestCases.source.json`, `*.TestCases.csv`, `*.traceability.source.json` |
| 4 | `@validate-rbst-artifacts` | All `*.source.json` + CSV artifacts | Exit `0` (pass) or exit `1` with actionable schema/symmetry errors |

### Shared Standards & Agent Layer

* **`.claude/lib/rbst/`** — Single source of truth for JSON Schemas (`gherkin-bdd`, `requirement-analysis`, `test-cases`, `traceability`), closed label/enum sets, title-convention regexes, and shared Python/Node utilities.
* **`.claude/agents/playwright-test-planner.md`** — Agent definition for pairing AI test planning with deterministic Playwright assertions.
* **`update-standards/`** — Written RBST process standards, bug submission standards, feature-flag/switch conventions, and title rules.
* **`CLAUDE.md`** — Agent execution rules, approval-gate enforcement, and JSON-first authoring invariants.

---

## License

MIT — see [`LICENSE`](LICENSE).
