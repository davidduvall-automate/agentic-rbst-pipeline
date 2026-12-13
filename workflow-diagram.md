# EpicAISystems Requirement Analysis — Workflow Diagram

End-to-end view of the RBST-aligned requirement-analysis pipeline: **Confluence pitch → Gherkin scenarios → Xray-ready test cases → validation → Xray import / export**. A main agent orchestrates the specialized skills under `.claude/skills/`. The pipeline runs in **two phases**: Phase 1 ends at a **human approval gate** (the developer questions are answered by Claude Code / Engineering), and Phase 2 starts once the answered file is saved, and its first step is to rewrite the Gherkin with those answers (Stage 2d).

> **Status:** Authoring, validation, and Xray integration are end-to-end automated — see `.claude/skills/` for the current, growing set of skills (authoring, coverage/audit, and Xray CRUD). Credentials live in the repo-root `.env` (shared), with each skill's `scripts/.env` as an optional local override. Note: `delete-xray-issues` requires the **Delete Issues** Jira permission on the target project.

---

## Legend

| Symbol | Meaning |
|---|---|
| Blue node | A skill invoked by the main agent |
| Gray node | File artifact on disk (`*.Pitch.txt`, `*.GherkinBDD.txt`, `*.TestCases.csv`, etc.) |
| Cyan node | External input (Confluence URL, Xray Test Set key) |
| Yellow node | Automated validation gate |
| Orange node | Human review checkpoint |
| Purple node | Standalone script (not an agent skill) |
| Solid arrow | Required step |
| Dashed arrow | Optional or conditional path |

---

## End-to-End Pipeline

Each authoring stage emits its **JSON source** (the canonical, schema-validated representation) alongside the rendered human-readable artifact. The validator can run after **any** stage — it only checks the files that exist, which lets authors catch drift incrementally instead of waiting for the end.

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'14px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':45}}}%%
flowchart TD
    URL(["Confluence URL\nor Jira feature key"])
    subgraph P1["PHASE 1 — Prepare (stops at the gate)"]
        S1["@export-confluence-pitch"]
        S2["@create-gherkin-requirements"]
        S2b["@create-user-stories<br/>(conditional: 2+ sections)"]
        S2c["@create-dev-questions<br/>Open-Questions-for-Dev"]
    end
    G2c[/"HUMAN APPROVAL GATE<br/>Take Open-Questions-for-Dev-&lt;TicketKey&gt;.md to Claude Code / Engineering<br/>Save Open-Questions-for-Dev-&lt;TicketKey&gt;-ANSWERED.md"/]
    subgraph P2["PHASE 2 — Build and import (resumes after the gate)"]
        S2d["@create-gherkin-requirements revise<br/>Stage 2d: Gherkin Revision 2<br/>functionalGherkinBDD.txt"]
        S3["@create-requirement-analysis<br/>Pass 1: Requirements<br/>Pass 2: Edge Cases"]
        S4["@create-test-cases"]
        V4(["@validate-rbst-artifacts<br/>exit 0 hard gate"])
        S6["@check-xray-coverage"]
        S6b["Coverage-Analysis.md<br/>(Case C only: existing tests)"]
        R[/"Human Review<br/>RBST-Summary.md"/]
        X1["@import-xray-testset<br/>--from-summary"]
        XR[("Jira / Xray<br/>Test Set + Execution")]
        DOCS["Test Set + Execution descriptions<br/>attach functionalGherkinBDD.txt,<br/>RequirementAnalysis.txt,<br/>RBST-Summary.md, TestCases.csv"]
        T1["@create-xray-traceability<br/>(idempotent Test → Set links)"]
        T2["@transition-xray-tests<br/>Writing → In Use, --apply"]
        TR["Generate traceability.source.json<br/>(reads TestCases.created-keys.txt)"]
        S8["@create-manual-test-plan<br/>manual-test-plan.md"]
        HAND["Attach manual-test-plan.md +<br/>QA review package ZIP<br/>to the Test Execution"]
        S9["@promote-testing-status<br/>Testing / QA In Progress"]
    end

    URL --> S1
    S1 -->|"*.Pitch.txt"| S2
    S2 -->|"*.GherkinBDD.txt"| S2b
    S2b -->|"user-stories/&lt;NN&gt;_&lt;Section&gt;/<br/>GherkinBDD.txt × N"| S2c
    S2 -.->|"0-1 sections: skip"| S2c
    S2c -->|"Open-Questions-for-Dev.md<br/>PHASE 1 ENDS"| G2c
    G2c -->|"ANSWERED.md saved<br/>PHASE 2 STARTS"| S2d
    S2d -->|"functionalGherkinBDD.txt<br/>(Revision 2)"| S3
    S3 -->|"*.RequirementAnalysis.json/.txt<br/>(Req Pass + Edge Case Pass)"| S4
    S4 -->|"*.TestCases.csv + sources"| V4
    V4 -->|"pass"| S6
    S6 -->|"*.RBST-Summary.md"| R
    S6 -.->|"existing tests found"| S6b
    S6b -.->|"decisions updated"| R
    R -->|"approved"| X1
    X1 -->|"Tests + Exec linked<br/>TestCases.created-keys.txt"| XR
    XR -->|"post-import"| DOCS
    DOCS --> T1
    T1 -->|"links enforced"| T2
    T2 -->|"tests In Use"| TR
    TR -->|"traceability.source.json"| S8
    S8 -->|"manual-test-plan.md"| HAND
    HAND --> S9

    classDef skill fill:#e3f2fd,stroke:#1976d2,color:#0d47a1,stroke-width:2px
    classDef validate fill:#fffde7,stroke:#fbc02d,color:#f57f17,stroke-width:2px
    classDef review fill:#ffe0b2,stroke:#e65100,color:#bEASc,stroke-width:2px
    classDef input fill:#e0f7fa,stroke:#00838f,color:#006064,stroke-width:2px
    classDef xray fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20,stroke-width:2px

    class URL input
    class S1,S2,S2b,S2c,S2d,S3,S4,S6,X1,DOCS,T1,T2,TR,S8,HAND,S9 skill
    class V4 validate
    class R,G2c,S6b review
    class XR xray
```

> **The pipeline is two phases, not one run.** Phase 1 (Stages 1–2c) produces the Gherkin and the developer questions, then stops. You take `Open-Questions-for-Dev-<TicketKey>.md` to Claude Code / Engineering, check the reply and save it as `Open-Questions-for-Dev-<TicketKey>-ANSWERED.md` in the feature folder. Phase 2 (Stage 2d onward) starts only after that file exists, or after you explicitly skip the gate. An agent given a chained or `--full` prompt must still stop at the gate.

> **Stage 2b is conditional and processing-time-only.** It shards a large `GherkinBDD.txt` into per-section folders so Stages 3-4 never load 100+ scenarios at once. It does not change the pipeline's 1:1 guarantee — `user-stories/` is an internal authoring convenience; one feature ticket still maps to exactly one Xray Test Set at Stage 6/7.

> **Post-import enforcement runs after every import.** `@create-xray-traceability` idempotently ensures the `Test → Test Set` "tests" issue links exist for every test in the set; `@transition-xray-tests` bulk-advances every test from `Writing → In Use` (dry-run by default; `--apply` writes). Both are safe to re-run any time. See Stage 7's Post-Import Enforcement section for details.

> **JSON sources are the contract.** Stage 3 emits `*.RequirementAnalysis.json` (requirements + edge cases); Stage 4 emits `*.TestCases.source.json` and `*.traceability.source.json` — each validated against a schema in `.claude/lib/rbst/schemas/`. The validator runs incrementally: as soon as `*.RequirementAnalysis.json` exists you can run `@validate-rbst-artifacts --base <slug>` and catch schema issues without waiting for the full test-case bundle.

> **`<TicketKey>.RBST-Summary.md` is produced by Stage 5 (`@check-xray-coverage`).** It is the human review checkpoint between local authoring and Xray import. It contains: source metadata, coverage counts, a Local Case Mapping table (one row per test case — shows AC IDs, Scenario IDs, Requirement Test Case IDs, Coverage Decision, and Xray Test Key for existing tests), a Not-Test-Authored table, and any matching warnings. Review and adjust `Coverage Decision` values here before running `@import-xray-testset --from-summary`.

---

## Stage-by-Stage Detail

### Stage 1 — `@export-confluence-pitch`

Pull the raw pitch text out of Confluence.

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'14px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':50}}}%%
flowchart TB
    IN["Confluence Page URL<br/>or Jira feature ticket key"]
    e1["Resolve to Confluence page<br/>(fetch pitch URL if Jira key)"]
    e2["Fetch page via Confluence REST API<br/>body.storage format"]
    e3["Strip XHTML / macros<br/>decode entities"]
    e4[Apply Gherkin format validation]
    OUT["docs/features/&lt;FeatureKey_Name&gt;/<br/>Pitch.txt"]

    IN --> e1 --> e2 --> e3 --> e4 --> OUT

    classDef skill fill:#e3f2fd,stroke:#1976d2,color:#0d47a1
    classDef artifact fill:#fafafa,stroke:#616161,color:#212121
    classDef input fill:#e0f7fa,stroke:#00838f,color:#006064
    class IN input
    class e1,e2,e3,e4 skill
    class OUT artifact
```

**Invocation**

```text
@export-confluence-pitch <confluence-page-url>
@export-confluence-pitch EAS-3232            # Jira key — resolves pitch URL from customfield_13285
```

Credentials: repo-root `.env` (or local `.claude/skills/export-confluence-pitch/scripts/.env` override) — `CONFLUENCE_BASE_URL`, `CONFLUENCE_USER_EMAIL`, `CONFLUENCE_API_TOKEN`.

---

### Stage 2 — `@create-gherkin-requirements`

Convert the raw pitch into BDD scenarios and produce scenario-quoted pitch feedback.

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'14px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':50}}}%%
flowchart TB
    IN[Pitch.txt raw text]
    g1[Identify Feature + Background]
    g2["Author Given / When / Then<br/>scenarios — numbered SCN-1..N"]
    g3["Strip non-functional<br/>requirements<br/>functional scenarios only"]
    g4["Write *.GherkinBDD.txt"]
    g5["Write *.PitchFeedback.md<br/>with scenario-quoted issues"]
    OUT1["docs/features/&lt;FeatureKey_Name&gt;/<br/>GherkinBDD.txt"]
    OUT2["docs/features/&lt;FeatureKey_Name&gt;/<br/>PitchFeedback.md"]

    IN --> g1 --> g2 --> g3 --> g4 --> OUT1
    g3 --> g5 --> OUT2

    classDef skill fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    classDef artifact fill:#fafafa,stroke:#616161,color:#212121
    class IN,OUT1,OUT2 artifact
    class g1,g2,g3,g4,g5 skill
```

---

### Stage 2b — `@create-user-stories` *(conditional — 2+ sections only)*

Shard an oversized `GherkinBDD.txt` into self-contained per-section slices before requirement analysis begins. Deterministic script, no LLM calls — counts `# ─── Section Name ───` dividers; 0-1 is a no-op (today's behavior), 2+ triggers a split.

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'14px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':50}}}%%
flowchart TB
    IN["GherkinBDD.txt"]
    u1["Count '# ─── Section ───'<br/>divider lines"]
    u2{"2+ dividers?"}
    u3["For each section: slice<br/>Feature + Background<br/>(verbatim) + that section's<br/>own scenarios only<br/>(original numbering kept)"]
    OUT1["docs/features/&lt;FeatureKey_Name&gt;/<br/>user-stories/&lt;NN&gt;_&lt;Section&gt;/<br/>GherkinBDD.txt × N"]
    OUT2["no split —<br/>use root GherkinBDD.txt<br/>directly"]

    IN --> u1 --> u2
    u2 -->|"yes"| u3 --> OUT1
    u2 -->|"no (0-1)"| OUT2

    classDef skill fill:#e3f2fd,stroke:#1976d2,color:#0d47a1
    classDef artifact fill:#fafafa,stroke:#616161,color:#212121
    class IN,OUT1,OUT2 artifact
    class u1,u2,u3 skill
```

**Invocation**

```text
@create-user-stories EAS-3116
# or directly:
python3 .claude/skills/create-user-stories/scripts/create_user_stories.py --base <FeatureKey_Name>
```

Each `user-stories/<NN>_<Section>/` folder produced is then treated as a self-contained mini feature-folder for Stages 3-4: point `@create-requirement-analysis` and `@create-test-cases` at that folder's own `GherkinBDD.txt` exactly as you would the top-level feature folder.

---

### Stage 2c — `@create-dev-questions`

Reads the Gherkin (per section when Stage 2b ran, plus `Pitch.txt` and any `RequirementAnalysis.json` when present) and writes one consolidated `Open-Questions-for-Dev-<TicketKey>.md`. It collects everything a tester needs that the Gherkin does not say: UI selectors and navigation paths, test-data fixtures, permission and tenant setup, API endpoints, exact error wording, loading states. Invocation: `@create-dev-questions EAS-4121`.

**This is the end of Phase 1. The agent stops here.**

### Human Approval Gate — dev answers via Claude Code / Engineering

A person must get the questions answered before Phase 2, so the pipeline pauses.

1. Open `docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>.md`.
2. Give it to Claude Code / Engineering with this prompt (replace `<TicketKey>` and paste the file contents at the end):

   ```
   Please answer these open questions regarding <TicketKey>, and consider the branch that it is built on. Please answer these open questions I have so I can test it, and return the document as "Open-Questions-for-Dev-<TicketKey>-ANSWERED.md".

   Here are the questions:

   <paste the full contents of Open-Questions-for-Dev-<TicketKey>.md here>
   ```

3. Review the answers. Correct anything that contradicts the Gherkin or the pitch, and take any "unknown" answers to the developer.
4. Save the result as `docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>-ANSWERED.md`, next to the original.
5. Tell the agent to continue. Stage 2d checks that the answered file exists. If it does not, the agent stops and asks; it proceeds without it only when you explicitly skip the gate for that feature.

Stages 3-4 then use the answers so test steps are concrete instead of "Navigate to the relevant step". `@create-test-cases` reads the answered file when present.

### Stage 2d — `@create-gherkin-requirements revise` *(first step of Phase 2)*

Rewrites the Gherkin using the developer's answers. The first-pass `GherkinBDD.txt` (Revision 1) was written from the pitch alone, so it can be wrong about flags, permissions, validation rules and exact behavior. Stage 2d produces `functionalGherkinBDD.txt` (Revision 2), a complete Gherkin document that is the **actual input to Requirement Analysis**. `GherkinBDD.txt`, `Pitch.txt` and the `-ANSWERED.md` file are never modified.

```text
@create-gherkin-requirements revise docs/features/<FeatureKey_Name>/GherkinBDD.txt using docs/features/<FeatureKey_Name>/Open-Questions-for-Dev-<TicketKey>-ANSWERED.md
```

The file starts with `Source Gherkin (Revision 1)`, `Source Dev Answers` and a `Scope of this file` block that lists every correction the answers drove. Open questions the answers could not close go under `## Needs a Product Decision`. Scenarios are numbered sequentially again, and that numbering is carried through the RA, the test cases and the traceability map. If the gate was skipped, so is this stage. See the "Revision 2 mode" section of `.claude/skills/create-gherkin-requirements/SKILL.md` for the rules.

### Stage 3 — `@create-requirement-analysis`

**Input:** `functionalGherkinBDD.txt` when it exists (otherwise `GherkinBDD.txt`).

Extract requirements from Gherkin scenarios and generate edge cases. This is the **human checkpoint** between "what the pitch says" and "how the tests are written." Two passes:

- **Pass 1 — Requirements:** Map each scenario to structured requirements (`x.y`) and test case IDs (`x.y.z`).
- **Pass 2 — Edge Cases:** Apply the 7 edge case categories (idempotency, empty state, boundary values, state transition, graceful degradation, invalid combos, async/timing) to generate `EC-N.M` IDs beyond what the ACs specify. **Run after PitchFeedback blockers are resolved.**

> **Label rule (v2.9 — closed set, 7 dimensions + open Ticket pattern):** Requirement-based test cases get `@requirement`; edge cases get `@edge-case` (never both). `@requirement` cases add `@regression`/`@smoke` per Priority (never `@smoke` with Test Type `@e2e`). Every case adds exactly one Test Type label (`@functional`/`@ui`/`@e2e`/`@api` — v2.9; retired `@unit-be`, `@unit-fe`, developer-owned and out of RBST's scope) paired 1:1 with the CSV `Test Type` field value (`FUNCTIONAL`/`UI`/`E2E`/`API`) — `@functional` is the default, exactly one Module label (an enhancement-code tag or `@EpicAISystemsCORE`), and at least one Ticket label (`@EAS-####`/`@HIVE-####`), and — when a System Switch/Enhancement Code/Feature Flag/permission's state is the primary variable under test — one Gate label paired with a matching Sub Module in the title. Role-as-actor context lives in the `User Group` column.

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'14px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':50}}}%%
flowchart TB
    IN["GherkinBDD.txt"]
    PF["PitchFeedback.md<br/>(read if exists)"]
    r1["Pass 1 — Requirements<br/>Scenario → x.y → x.y.z IDs"]
    r2["Pass 2 — Edge Cases<br/>Scan 7 categories per functional area<br/>Assign EC-N.M IDs"]
    r3["Emit RequirementAnalysis.json<br/>+ render .txt"]
    OUT1["docs/features/&lt;FeatureKey_Name&gt;/<br/>RequirementAnalysis.json"]
    OUT2["docs/features/&lt;FeatureKey_Name&gt;/<br/>RequirementAnalysis.txt"]

    IN --> r1
    PF -. "resolve blockers first" .-> r2
    r1 --> r2 --> r3
    r3 --> OUT1
    r3 --> OUT2

    classDef skill fill:#fff3e0,stroke:#f57c00,color:#e65100
    classDef artifact fill:#fafafa,stroke:#616161,color:#212121
    classDef input fill:#e0f7fa,stroke:#00838f,color:#006064
    class IN,PF,OUT1,OUT2 artifact
    class r1,r2,r3 skill
```

---

### Stage 4 — `@create-test-cases`

Generate RBST-aligned, requirement-based test cases in the **16-column Xray import format** (15 validator-enforced columns + col 16 `Gherkin Scenario`), plus the JSON-first sources and a traceability map. Reads the `*.RequirementAnalysis.json` from Stage 3 — does **not** re-derive requirements.

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'14px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':50}}}%%
flowchart TB
    IN["RequirementAnalysis.json"]
    t1["Read requirements + edge_cases<br/>from RA JSON"]
    t2["Apply RBST title convention:<br/>Module - Verify Outcome when Action<br/>(2-/3-/4-part; no product code prefix;<br/>declarative voice; must pass<br/>Descriptiveness Bar)"]
    t3["Write AAA steps<br/>(arrange / act / assert)<br/>Verify prefix on assert Action;<br/>Step Expected non-empty"]
    t4["Assign RBST labels + user_group<br/>@requirement → TC-NNN<br/>@edge-case → EC-NNN"]
    t5[Emit JSON sources + render CSV]
    OUT2["docs/features/&lt;FeatureKey_Name&gt;/<br/>TestCases.source.json"]
    OUT3["docs/features/&lt;FeatureKey_Name&gt;/<br/>TestCases.csv<br/>16-column RBST"]
    GEN["generate-traceability script<br/>(multi-section:<br/>run after all sections)"]
    OUT4["docs/features/&lt;FeatureKey_Name&gt;/<br/>traceability.source.json"]

    IN --> t1 --> t2 --> t3 --> t4 --> t5
    t5 --> OUT2
    t5 --> OUT3
    t5 -. single-section only .-> OUT4
    GEN --> OUT4

    classDef skill fill:#fff3e0,stroke:#f57c00,color:#e65100
    classDef artifact fill:#fafafa,stroke:#616161,color:#212121
    classDef script fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    class IN,OUT2,OUT3,OUT4 artifact
    class t1,t2,t3,t4,t5 skill
    class GEN script
```

**RBST CSV columns (15, in order):**

`Local Test Case ID, Requirement Test Case IDs, Gherkin Scenario IDs, Summary, Priority, Test Type, Labels, User Group, Linked Work Item, Preconditions, Step Number, Step Phase, Step Action, Step Data, Step Expected Result`

---

### Stage 4b — Generate Traceability *(multi-section documents only)*

When test cases span multiple section-based CSV files (e.g., authored per-section), run the traceability generator script to produce a single combined `*.traceability.source.json` artifact:

```bash
python3 .claude/skills/create-test-cases/scripts/generate_lui_traceability.py
```

**Inputs (read from disk, no LLM calls):**
- `docs/gherkin-bdd/<DocumentKey>.GherkinBDD.txt` — scenario titles (one combined file)
- `docs/requirement-analysis/<DocumentKey>_<N>_<Section>.RequirementAnalysis.txt` × 15 — requirement IDs and statements
- `docs/test-cases/<DocumentKey>_<N>_<Section>.TestCases.csv` × 15 — scenario linkage, observable signals, per-section CSV TC counts

**Output:** `docs/traceability/<DocumentKey>.traceability.source.json`

The JSON contains:
- `sources[]` — one entry per section with paths to all 4 input files
- `scenarios[]` — all scenarios with titles and source slugs
- `requirements[]` — all requirements with `scenario_id`, `statement`, `observable_signal`, `requirement_test_case_ids`
- `metrics` — `totals` + `by_section` counts for scenarios, requirements, requirement TCs, and CSV TCs

> **Note:** `docs/` is gitignored — the generated JSON is a local/attachment artifact only. The script lives in `.claude/skills/create-test-cases/scripts/` and is tracked in version control.

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'14px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':50}}}%%
flowchart TB
    G["*.GherkinBDD.txt<br/>(one combined file)"]
    RA["*.RequirementAnalysis.txt<br/>× N sections"]
    CSV["*.TestCases.csv × N sections"]
    p1["Parse Gherkin —<br/>scenario titles +<br/>section headers"]
    p2["Parse RA —<br/>req IDs + statements"]
    p3["Parse CSV —<br/>scenario linkage +<br/>observable signals<br/>+ per-section TC counts"]
    Merge["Merge: link requirements<br/>→ scenarios → signals"]
    OUT["docs/traceability/<br/>*.traceability.source.json<br/>(sources + scenarios<br/>+ requirements + metrics)"]

    G --> p1
    RA --> p2
    CSV --> p3
    p1 --> Merge
    p2 --> Merge
    p3 --> Merge
    Merge --> OUT

    classDef artifact fill:#fafafa,stroke:#616161,color:#212121
    classDef script fill:#f3e5f5,stroke:#7b1fa2,color:#4a148c
    class G,RA,CSV,OUT artifact
    class p1,p2,p3,Merge script
```

---

### Stage 5 — `@validate-rbst-artifacts`

Hard gate before any human review or Xray push. **Can run after any stage** — it only checks the files that exist for the given `<base>`, so authors can validate incrementally instead of waiting for the full bundle.

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'14px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':50}}}%%
flowchart TB
    IN["*.RequirementAnalysis.json<br/>*.TestCases.source.json<br/>*.traceability.source.json<br/>*.TestCases.csv"]
    v1["JSON Schema conformance<br/>(.claude/lib/rbst/schemas/)"]
    v2["Cross-source ID symmetry<br/>scenario / req / req_tc<br/>/ local_case"]
    v3["Closed label set + ≥1 category"]
    v4["user_group ∈ allowed enum"]
    v5["AAA phases + Verify prefix<br/>+ non-empty Step Expected"]
    v6["CSV header +<br/>blank-line separators<br/>+ sequential Step Number"]
    v7["Traceability<br/>coverage_decision rules"]
    OUT["exit 0 pass / exit 1 errors"]

    IN --> v1 --> v2 --> v3 --> v4 --> v5 --> v6 --> v7 --> OUT

    classDef skill fill:#fffde7,stroke:#fbc02d,color:#f57f17
    classDef artifact fill:#fafafa,stroke:#616161,color:#212121
    class IN,OUT artifact
    class v1,v2,v3,v4,v5,v6,v7 skill
```

**Invocation**

```text
@validate-rbst-artifacts --base <slug>
```

---

### Stage 6 — `@check-xray-coverage`

Runs after `@validate-rbst-artifacts` passes. Checks for an existing Test Set on the feature ticket, creates one if missing, compares local TCs to any existing tests, and writes a `docs/features/<FeatureKey_Name>/RBST-Summary.md` for human review before import.

**Output artifact — `docs/features/<FeatureKey_Name>/RBST-Summary.md` — contains:**
- Source metadata (URL, title, page ID)
- Xray Test Set key and test count
- Coverage counts (scenarios, requirements, local TCs, omissions)
- **Local Case Mapping table**: Local Case ID · Title · **Acceptance Criteria IDs** (AC-N) · Scenario IDs (SCN-N) · Requirement Test Case IDs (x.y.z) · Coverage Decision · Xray Test Key
- Not-Test-Authored requirements (explicit omissions with reasons)
- Unmatched existing tests (Case C only)
- Matching warnings (similarity scores near threshold)

The `Coverage Decision` column is editable — adjust values before passing to `@import-xray-testset --from-summary`.

> **Required for Case C:** When the Test Set has existing tests, write a Coverage Analysis document before running `@import-xray-testset`. See Stage 5b below.

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'14px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':50}}}%%
flowchart TB
    IN["Jira feature ticket key"]
    q1["GET issuelinks — find Test Sets<br/>issuetype.id = 11010"]
    cA["Case A: no Test Set<br/>→ POST /issue (QA, Test Set)<br/>→ issueLink: TS 'tests'<br/>EAS-XXXX"]
    cB["Case B: Test Set exists<br/>0 tests → all new-create"]
    cC["Case C: Test Set has N tests<br/>→ run export_xray_testset.py"]
    compare["For each local TC:<br/>1. Req-TC-ID match<br/>(description scan)<br/>2. IDF-weighted recall ≥ 0.35 fallback<br/>3. Steps equal?<br/>→ reuse or update"]
    OUT["*.RBST-Summary.md<br/>with Coverage Decision<br/>+ Xray Test Key per row"]

    IN --> q1
    q1 --> cA --> OUT
    q1 --> cB --> OUT
    q1 --> cC --> compare --> OUT

    classDef skill fill:#e3f2fd,stroke:#1976d2,color:#0d47a1
    classDef artifact fill:#fafafa,stroke:#616161,color:#212121
    classDef input fill:#e0f7fa,stroke:#00838f,color:#006064
    class IN input
    class q1,cA,cB,cC,compare skill
    class OUT artifact
```

**Invocation**

```text
@check-xray-coverage EAS-3232
```

Credentials in the repo-root `.env` (or local `.claude/skills/check-xray-coverage/scripts/.env` override):
- `JIRA_BASE_URL`, `JIRA_USER_EMAIL`, `JIRA_API_TOKEN` (required)
- `XRAY_CLIENT_ID`, `XRAY_CLIENT_SECRET` (only needed if Test Set has existing tests — Case C)

Outputs:
- `docs/features/<FeatureKey_Name>/RBST-Summary.md` with decisions: `new-create`, `existing-reuse`, `existing-update`, `waived`
- Xray Test Set auto-created in `QA` project if none exists, linked to feature ticket

---

### Stage 6b — Coverage Analysis *(required when Test Set has existing tests — Case C)*

A mandatory step when `@check-xray-coverage` finds an existing Test Set with tests. Written after `@check-xray-coverage` and before `@import-xray-testset`. It performs a step-level verification of each coverage decision, identifies granularity deltas between RBST and existing tests, surfaces gaps (behaviors in the existing set not covered by RBST), and provides a summary recommendation.

**Input:** `docs/features/<FeatureKey_Name>/RBST-Summary.md` + exported Xray Test Set CSV (`docs/features/<FeatureKey_Name>/<TestSetKey>-steps-export.csv`)

**Output artifact — `docs/features/<FeatureKey_Name>/Coverage-Analysis.md` — contains:**
- Requirement Coverage Map (Req ID → RBST TC → Existing Xray Test → Step Coverage → Decision)
- Granularity Delta table (where RBST tests are more granular than existing tests)
- Gaps: existing tests with no RBST equivalent and recommendations
- Step Quality Comparison (structural differences between RBST and existing steps)
- Summary Recommendation (action count by decision type)

**When decisions differ from the automated RBST Summary**, update the `Coverage Decision` column in `RBST-Summary.md` to match the Coverage Analysis before running `@import-xray-testset --from-summary`.

```text
@check-xray-coverage EAS-3232  ← generates RBST-Summary.md (automated)
# then: review + write docs/features/EAS-3232_<Name>/Coverage-Analysis.md (manual)
# then: update decisions in RBST-Summary.md if needed
@import-xray-testset --from-summary docs/features/EAS-3232_<Name>/RBST-Summary.md
```

---

### Stage 7 — Xray Integration

Stage 7 has three phases: **import** (create/update tests + auto-create Test Execution), **post-import enforcement** (traceability links, workflow status), and **management** (round-trip export, sync, group into Test Plans, delete). The post-import phase runs automatically for Mode B (`--from-summary`) and is available on-demand for Mode A.

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'14px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':50}}}%%
flowchart TB
    CSV["*.TestCases.csv<br/>(validated)"]
    RBST["*.RBST-Summary.md<br/>(from Stage 6)"]
    R[Human Review]
    X1["@import-xray-testset"]
    Xray[Jira / Xray Test Management]
    EXEC_B["EAS Test Execution<br/>(Mode B: auto-created by X1)"]

    subgraph post ["Post-Import Enforcement"]
        direction TB
        T1["@create-xray-traceability<br/>(idempotent Test → Set links)"]
        T2["@transition-xray-tests<br/>(Writing → In Use, dry-run then --apply)"]
        T3["Generate traceability.source.json<br/>(reads TestCases.created-keys.txt)"]
    end

    X3["@create-xray-testexecution<br/>(standalone Mode A)"]
    EXEC_A["EAS Test Execution<br/>(Mode A: created by X3)"]

    subgraph mgmt ["Management"]
        direction TB
        X2["@export-xray-testset"]
        SYNC["@sync-testexecution-testset<br/>(re-sync exec ↔ set, idempotent)"]
        X5["@create-xray-testplan<br/>(group Test Sets)"]
        X4["@delete-xray-issues<br/>(cleanup)"]
    end

    OUT["Xray Test Set CSV<br/>(round-trip export)"]
    PLAN["QA Test Plan<br/>(created by X5)"]

    CSV -. "Mode A: direct import" .-> R
    RBST -. "Mode B: --from-summary" .-> R
    R --> X1 --> Xray
    X1 -. "Mode B: auto post-import" .-> EXEC_B
    Xray --> post
    post -. "traceability + status enforced" .-> Xray

    Xray -. "Mode A: run afterward" .-> X3 --> EXEC_A
    Xray --> mgmt
    X2 --> OUT
    X5 --> PLAN

    classDef skill fill:#e3f2fd,stroke:#1976d2,color:#0d47a1
    classDef artifact fill:#fafafa,stroke:#616161,color:#212121
    classDef review fill:#ffe0b2,stroke:#e65100,color:#bEASc
    classDef input fill:#e0f7fa,stroke:#00838f,color:#006064
    class CSV,OUT,EXEC_A,EXEC_B,RBST,PLAN artifact
    class R review
    class X1,X2,X3,X4,X5,T1,T2,SYNC skill
    class Xray input
```

**Import:**
- `@import-xray-testset` — Two modes: **Mode A** creates Jira Test issues from a validated `*.TestCases.csv`; **Mode B** (`--from-summary`) applies coverage decisions from an RBST-Summary.md (`new-create`, `existing-update`, `existing-reuse`, `waived`) and auto-creates a Test Execution in EAS if none exists. Auth: `JIRA_BASE_URL`, `JIRA_USER_EMAIL`, `JIRA_API_TOKEN` in the repo-root `.env` (or local `import-xray-testset/scripts/.env` override).

**Post-Import Enforcement (Mode B auto-invokes; Mode A run manually):**
- `@create-xray-traceability` — Idempotently ensures every test in a Test Set has a Jira "Tests" issue link back to the Set itself. Run after every import or merge — safe to re-run. Auth: same repo-root `.env`.
- `@transition-xray-tests` — Bulk-transitions Tests through a workflow status (typically `Writing → In Use` after import). Accepts a Test Set key, Test Plan key, single Test key, comma-separated key list, or JQL. **Always dry-runs first**; `--apply` performs writes. Auth: same repo-root `.env`.

**Management (on-demand):**
- `@export-xray-testset` — Pulls every test in an Xray Test Set into CSV (one row per step). Auth: `JIRA_BASE_URL`, `JIRA_USER_EMAIL`, `JIRA_API_TOKEN` in the repo-root `.env` (or local `export-xray-testset/scripts/.env` override).
- `@create-xray-testexecution` — Creates a Test Execution in EAS from an existing Test Set, auto-populates all tests, and links both the execution and the set to a feature ticket. Auth: `JIRA_BASE_URL`, `JIRA_USER_EMAIL`, `JIRA_API_TOKEN` in the repo-root `.env` (or local `create-xray-testexecution/scripts/.env` override). Note: this step is **auto-invoked by `@import-xray-testset --from-summary`** if no Test Execution is linked yet.
- `@sync-testexecution-testset` — Re-syncs an existing Test Execution to contain every test from a Test Set (idempotent, additive-only — never removes tests already on the execution). Use whenever an execution drifts out of sync with its source set (e.g. after `@import-xray-testset` adds new tests). Auth: same repo-root `.env`.
- `@create-xray-testplan` — **Standalone utility (not part of the authoring pipeline).** Creates a Test Plan in the **QA project** from one or more existing Test Sets, aggregates and de-dupes all tests across sets, and links the plan and each set to a feature ticket. Invoke on demand any time you want a planning umbrella over a group of Test Sets. Auth: `JIRA_BASE_URL`, `JIRA_USER_EMAIL`, `JIRA_API_TOKEN` in the repo-root `.env` (or local `create-xray-testplan/scripts/.env` override).
- `@delete-xray-issues` — Deletes one or more Xray issues by key; accepts Test, Test Set, Test Execution, and Test Plan — refuses all other types. Requires **Delete Issues** permission. Auth: same repo-root `.env`.

### Stage 8 — `@create-manual-test-plan`

Run last, after the tests are in Xray. A deterministic script (`.claude/skills/create-manual-test-plan/scripts/gen_manual_test_plan.py <feature-folder>`) reads `Pitch.txt`, the Gherkin, `TestCases.csv`, `RequirementAnalysis.json` and `traceability.source.json` and writes `docs/features/<FeatureKey_Name>/manual-test-plan.md`: feature vision, entry criteria, environment and data setup, a recommended execution order, a step table for every test, one roll-up sign-off, a defect log and exit criteria. No Jira credentials are needed; the Test Set and Test Execution keys can be passed in for the header.

### Stage 9 — `@promote-testing-status`

The hand-off checkpoint between authoring and manual execution. It composes three `@transition-xray-tests` calls into one reviewable plan: every test in the Test Set to `In Use`, the Test Set and Test Execution to `Testing`, and the feature ticket to `QA In Progress`. Keys are read from the `manual-test-plan.md` header or passed as `--testset`, `--execution` and `--ticket`. It shows a single dry-run plan first and writes nothing without confirmation.

---

## File Artifacts & Directories

| Stage | Writes | Directory |
|---|---|---|
| 1. `@export-confluence-pitch` | `Pitch.txt` | `docs/features/<FeatureKey_Name>/` |
| 2. `@create-gherkin-requirements` | `GherkinBDD.txt` | `docs/features/<FeatureKey_Name>/` |
| 2. `@create-gherkin-requirements` | `PitchFeedback.md` | `docs/features/<FeatureKey_Name>/` |
| 2b. `@create-user-stories` *(conditional, 2+ sections)* | `GherkinBDD.txt` × N (per-section slices) | `docs/features/<FeatureKey_Name>/user-stories/<NN>_<Section>/` |
| 2c. `@create-dev-questions` | `Open-Questions-for-Dev-<TicketKey>.md` | `docs/features/<FeatureKey_Name>/` |
| Gate. Human approval (Claude Code / Engineering) | `Open-Questions-for-Dev-<TicketKey>-ANSWERED.md` *(saved by the user)* | `docs/features/<FeatureKey_Name>/` |
| 2d. `@create-gherkin-requirements revise` | `functionalGherkinBDD.txt` (Revision 2 Gherkin; the input to Stage 3) | `docs/features/<FeatureKey_Name>/` |
| 3. `@create-requirement-analysis` | `RequirementAnalysis.json` + `.txt` (Pass 1: requirements; Pass 2: edge cases `EC-N.M`) | `docs/features/<FeatureKey_Name>/` *(or per `user-stories/<NN>_<Section>/` folder when split)* |
| 4. `@create-test-cases` | `TestCases.source.json` + `TestCases.csv` (TC-NNN `@requirement`; EC-NNN `@edge-case`) | `docs/features/<FeatureKey_Name>/` |
| 4. `@create-test-cases` *(single-section)* | `traceability.source.json` *(generated after the import, from `TestCases.created-keys.txt`)* | `docs/features/<FeatureKey_Name>/` |
| 4b. generate-traceability script *(multi-section)* | `<DocumentKey>.traceability.source.json` + metrics | `docs/traceability/` |
| 4b. generate-traceability script | `generate_*_traceability.py` *(tracked)* | `.claude/skills/create-test-cases/scripts/` |
| 5. `@validate-rbst-artifacts` | stdout / stderr only (exit code gate) | — |
| 6. `@check-xray-coverage` | `RBST-Summary.md` (coverage decisions) | `docs/features/<FeatureKey_Name>/` |
| 6. `@check-xray-coverage` | QA Test Set (auto-created if missing) + issue link | Jira/Xray |
| 6. `@check-xray-coverage` | Exported Test Set CSV (Case C only) | `docs/features/<FeatureKey_Name>/` |
| 6b. Coverage Analysis *(manual)* | `Coverage-Analysis.md` | `docs/features/<FeatureKey_Name>/` |
| 7. `@import-xray-testset` | Jira Test issues + Test Set membership | Jira/Xray |
| 7. `@import-xray-testset --from-summary` | Updates RBST-Summary.md with new Xray keys | `docs/features/<FeatureKey_Name>/` |
| 7. `@import-xray-testset` | `TestCases.created-keys.txt` | `docs/features/<FeatureKey_Name>/` |
| 7. `@import-xray-testset` *(post-import)* | Test Set + Test Execution descriptions; Test Set attachments `functionalGherkinBDD.txt`, `RequirementAnalysis.txt`, `RBST-Summary.md`, `TestCases.csv` | Jira/Xray |
| 7. `@export-xray-testset` | Xray Test Set CSV | local path |
| 7. `@create-xray-testexecution` | Test Execution in EAS + issue links to feature ticket | Jira/Xray |
| 7. `@delete-xray-issues` | Deletes Test / Test Set / Test Execution issue(s) by key | Jira/Xray |
| 8. `@create-manual-test-plan` | `manual-test-plan.md` | `docs/features/<FeatureKey_Name>/` |
| 8. `@create-manual-test-plan` *(handoff)* | `manual-test-plan.md` and `<feature-key>-QA-review-package.zip` attached to the Test Execution | Jira/Xray |

---

## Validation Gates

| Gate | Enforced By | What it checks |
|---|---|---|
| Pitch format | Stage 1 | Keyword capitalization, em-dashes, scenario spacing |
| Pitch feedback scenario quoting | Stage 2 | Every issue in feedback quotes the original scenario from the pitch |
| JSON Schema conformance | Stage 5 | All four `*.source.json` files validate against `.claude/lib/rbst/schemas/*.schema.json` |
| Cross-source ID symmetry | Stage 5 | `scenario_id`, `requirement_id`, `requirement_test_case_id`, `local_case_id` ↔ test-case `id` |
| RBST labels | Stage 5 | Closed set only (v2.9 — 7 dimensions + open Ticket pattern) — exactly one category label per case (`@requirement`/`@edge-case`); `@regression`/`@smoke` per Priority on `@requirement` cases (never `@smoke` with Test Type `@e2e`); exactly one Test Type label (`@functional`/`@ui`/`@e2e`/`@api` — v2.9; retired `@unit-be`, `@unit-fe`, developer-owned and out of RBST's scope) paired 1:1 with the CSV `Test Type` field value — `@functional` is the default; exactly one Module label; ≥ 1 Ticket label; at most one Gate label ↔ title Sub Module pairing when applicable; optional Architectural tags (`@destructive`, `@one-way-door`, etc.). No role-as-actor labels. Role context lives in `User Group`. |
| user_group | Stage 5 | Plain group name (not @-prefixed) ∈ the 13 allowed RBST groups |
| AAA + Verify + Expected | Stage 5 | All three phases per case; every `assert` Step Action starts with `Verify`; Step Expected Result is non-empty (observable expected outcome) |
| CSV schema | Stage 5 | 16-column header (15 validator-enforced + col 16 `Gherkin Scenario`), exactly one blank line between groups, sequential `Step Number` |
| Traceability rules | Stage 5 | `coverage_decision` enum; `existing-reuse`/`existing-update` require `xray_test_key` + notes; `waived` requires reason; every requirement either mapped or in `not_test_authored_requirements` |
| Traceability metrics | Stage 4b | `totals.scenarios` matches unique SCN count across all sections; `totals.csv_test_cases` equals sum of per-section CSV TC counts |
| Human review | After Stage 5 | Coverage, correctness, narrative sanity |
| Xray API success | Stage 7 | Issue creation + Test Set membership returns 200/201 with key |

---

## Appendix — Shared Library — `rbst-lib`

Stages 4 and 5 rely on the `rbst-lib` shared library, which lives in `.claude/lib/rbst/` and is **never invoked directly**. It exposes:

- `.claude/lib/rbst/schemas/*.schema.json` — the four JSON Schemas (Draft 2020-12)
- `.claude/lib/rbst/scripts/rbst/` — Python constants: `FIXED_RBST_LABELS`, `REQUIRED_RBST_CATEGORY_LABELS`, `PRIORITY_DRIVEN_LABELS`, `PRIORITY_REQUIRED_LABELS` + `required_labels_for_priority()`, `TEST_TYPE_LABELS`, `GATING_LABELS`, `GATING_LABEL_TITLE_SEGMENT` + `gating_label_title_mismatches()`, `CORE_MODULE_LABEL`, `ENHANCEMENT_CODE_LABELS`, `TICKET_LABEL_PATTERN`, `ARCHITECTURAL_LABELS`, `rejected_combinations()`, `VALID_USER_GROUPS`, `USER_GROUP_CUSTOMFIELD_ID`, `TEST_CASE_AAA_PHASES`, `COVERAGE_DECISIONS`, `ASSERT_ACTION_PREFIX = "Verify"`, `TEST_TYPE_IDS`, ticket / title regex, and `resolve_paths()`

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'14px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':50}}}%%
flowchart LR
    subgraph shared ["rbst-lib (.claude/lib/rbst/)"]
        schemas["schemas/*.schema.json<br/>4 JSON Schemas (Draft 2020-12)"]
        constants["scripts/rbst/<br/>Python constants:<br/>labels, user_groups, AAA phases,<br/>coverage decisions, regex, resolve_paths()"]
    end

    V["@validate-rbst-artifacts"]
    TC["@create-test-cases"]

    schemas --> V
    constants --> V
    constants --> TC

    classDef skill fill:#e3f2fd,stroke:#1976d2,color:#0d47a1
    classDef infra fill:#fafafa,stroke:#616161,color:#212121
    class V,TC skill
    class schemas,constants infra
```

---

## Appendix — Standards Architecture: single source of truth

The RBST pipeline has a set of cross-cutting standards (the title convention, the AAA structure, the closed label set, the preconditions decision, the test patterns, edge case rules, the 12 traits, and the Gherkin translation rules). Each lives in **exactly one place** so that changes are made once and every consumer picks them up automatically.

Two shapes make this work:

- **Standards hub-and-spoke** (below) — every canonical spec lives in its own file under `.claude/skills/create-test-cases/references/`. Every skill and doc that mentions a standard links to the canonical file; no one re-quotes or re-teaches it.
- **Machine + human source-of-truth pair** — where a rule needs machine enforcement, the enforcement constants live in `.claude/lib/rbst/scripts/rbst/`, and the human spec cites them. The validator imports the constants, so its behavior can never drift from what the human spec teaches.

### The standards hub

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'13px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':50}}}%%
flowchart TD
    subgraph refs [".claude/skills/create-test-cases/references/ (the standards hub)"]
        LANDING["testcase-instructions.md<br/>(landing page: TOC + workflow + checklist)"]
        TITLE["title-convention.md"]
        TRAITS["12-traits.md"]
        AAA["aaa-pattern.md"]
        GHERKIN["gherkin-to-steps.md"]
        PATTERNS["test-patterns.md"]
        PRECOND["preconditions.md"]
        LABELS["labels.md"]
        EDGES["edge-case-instructions.md"]
        XRAY["xray-csv-format.md"]
        LANDING -. links to .-> TITLE
        LANDING -. links to .-> TRAITS
        LANDING -. links to .-> AAA
        LANDING -. links to .-> GHERKIN
        LANDING -. links to .-> PATTERNS
        LANDING -. links to .-> PRECOND
        LANDING -. links to .-> LABELS
        LANDING -. links to .-> EDGES
        LANDING -. links to .-> XRAY
    end

    subgraph consumers ["Consumers (every skill + top-level doc)"]
        S1["create-test-cases"]
        S2["upgrade-test-cases"]
        S3["edit-test-plan"]
        S4["upgrade-testset-rbst"]
        S5["validate-rbst-artifacts"]
        S6["create-requirement-analysis"]
        D1["README.md"]
        D2["workflow-diagram.md"]
        D3[".github/copilot-instructions.md"]
    end

    S1 -. link .-> refs
    S2 -. link .-> refs
    S3 -. link .-> refs
    S4 -. link .-> refs
    S5 -. link .-> refs
    S6 -. link .-> refs
    D1 -. link .-> refs
    D2 -. link .-> refs
    D3 -. link .-> refs

    classDef landing fill:#fff3e0,stroke:#f57c00,color:#e65100,stroke-width:3px
    classDef ref fill:#fff8e1,stroke:#f9a825,color:#5d4037
    classDef consumer fill:#fafafa,stroke:#616161,color:#212121

    class LANDING landing
    class TITLE,TRAITS,AAA,GHERKIN,PATTERNS,PRECOND,LABELS,EDGES,XRAY ref
    class S1,S2,S3,S4,S5,S6,D1,D2,D3 consumer
```

**The 9 canonical topic files** (each is the single source of truth for its concern):

| File | Concern |
|---|---|
| [`title-convention.md`](.claude/skills/create-test-cases/references/title-convention.md) | Title format, the "Verify" rule, the Descriptiveness Bar, curated exemplars, 8 named anti-patterns |
| [`12-traits.md`](.claude/skills/create-test-cases/references/12-traits.md) | Structural quality bar for a single test case, 12 named traits + 4 most-common violations |
| [`aaa-pattern.md`](.claude/skills/create-test-cases/references/aaa-pattern.md) | Arrange/Act/Assert structure, the mandatory `Verify` rule on assert steps, the multi-assert pattern, the boundary exception, 4 named AAA anti-patterns |
| [`gherkin-to-steps.md`](.claude/skills/create-test-cases/references/gherkin-to-steps.md) | The 6 mechanical rules for Gherkin → CSV translation, plus an end-to-end worked example |
| [`test-patterns.md`](.claude/skills/create-test-cases/references/test-patterns.md) | The 6 canonical test case patterns + pattern picker + 4 worked smart-combination examples |
| [`preconditions.md`](.claude/skills/create-test-cases/references/preconditions.md) | Preconditions column vs. Arrange steps decision rules, decision matrix, examples by state type, 6 named preconditions anti-patterns |
| [`labels.md`](.claude/skills/create-test-cases/references/labels.md) | The closed RBST label set, Priority → Labels matrix, Test Type decision tree, Gate label pairing, 8 named label anti-patterns |
| [`edge-case-instructions.md`](.claude/skills/create-test-cases/references/edge-case-instructions.md) | Edge case generation (Pass 2 categories, density) + authoring rules (EC-N.M namespace, structural pattern mapping), 8 named edge-case anti-patterns |
| [`xray-csv-format.md`](.claude/skills/create-test-cases/references/xray-csv-format.md) | The 16-column Xray CSV import format, column definitions, Priority Assignment Guide |

**The landing page** — [`testcase-instructions.md`](.claude/skills/create-test-cases/references/testcase-instructions.md) — is a short reading map + author workflow + final quality checklist. It contains no deep-dive content; it points at the 9 topic files.

### Machine + human source-of-truth pairs

Where a standard has machine-checkable rules, the enforcement constants live under `.claude/lib/rbst/scripts/rbst/` and the human spec cites them. The validator imports the constants — so its behavior can never drift from what the doc teaches.

```mermaid
%%{init: {'theme':'default','themeVariables':{'fontSize':'13px','background':'#ffffff','primaryTextColor':'#000000','edgeLabelBackground':'#ffffff'},'flowchart':{'nodeSpacing':30,'rankSpacing':50}}}%%
flowchart LR
    subgraph code ["rbst-lib (Python constants + regex)"]
        E1["rbst.enums<br/>TITLE_RE_PATTERN + TITLE_RE<br/>ASSERT_ACTION_PREFIX = 'Verify'<br/>TEST_CASE_AAA_PHASES<br/>COVERAGE_DECISIONS"]
        E2["rbst.labels<br/>FIXED_RBST_LABELS<br/>PRIORITY_REQUIRED_LABELS<br/>TEST_TYPE_LABELS<br/>GATING_LABELS + title-segment map<br/>rejected_combinations()"]
        E3["rbst.user_groups<br/>VALID_USER_GROUPS<br/>USER_GROUP_CUSTOMFIELD_ID"]
    end

    subgraph human ["Human specs"]
        H1["title-convention.md"]
        H2["aaa-pattern.md"]
        H3["labels.md"]
        H4["preconditions.md<br/>(indirect: cites User Group)"]
    end

    V["@validate-rbst-artifacts<br/>imports every constant"]

    E1 -- "cited by" --> H1
    E1 -- "cited by" --> H2
    E2 -- "cited by" --> H3
    E3 -- "cited by" --> H4

    E1 --> V
    E2 --> V
    E3 --> V

    classDef code fill:#e3f2fd,stroke:#1976d2,color:#0d47a1,stroke-width:2px
    classDef human fill:#fff3e0,stroke:#f57c00,color:#e65100,stroke-width:2px
    classDef enforcement fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20,stroke-width:2px

    class E1,E2,E3 code
    class H1,H2,H3,H4 human
    class V enforcement
```

### Why this shape

- **Drift becomes impossible by construction.** A change to the title regex is a change to one file (`rbst.enums`). A change to the label set is a change to one file (`rbst.labels`). Every skill picks it up on the next run.
- **The doc is discoverable from anywhere.** Whether a reader lands in `create-test-cases/SKILL.md`, `upgrade-testset-rbst/SKILL.md`, or `README.md`, one link takes them to the canonical spec.
- **The code enforces what the doc teaches.** The validator can't drift from the standard because it imports the standard.
- **Each concern can evolve independently.** When the team wants to add a new label, iterate on the edge-case categories, or add a Descriptiveness Bar heuristic, the change happens in exactly one file. Downstream consumers auto-refresh via their existing links.

---

*This document is the canonical workflow overview. Keep it in sync with `.claude/skills/*/SKILL.md` when stages change.*
