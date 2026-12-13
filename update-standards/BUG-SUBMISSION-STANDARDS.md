# Bug submission standards

How a defect found by this suite gets written up in HIVE. Every bug we file follows
this — the point is that a triager can scan ten of them and know where everything is
without reading any of them twice.

Two tickets are the worked examples. Open one alongside this document and copy its
shape:

- **[HIVE-19071](https://epicaisystems.atlassian.net/browse/HIVE-19071)** — QA-2605,
  overlapping shifts are accepted.
- **[HIVE-19073](https://epicaisystems.atlassian.net/browse/HIVE-19073)** — QA-1724,
  measurement default unit never applied.
- **[HIVE-17486](https://epicaisystems.atlassian.net/browse/HIVE-17486)** — the other
  case: bringing **someone else's existing bug** up to this standard instead of
  filing a duplicate.

Agents filing these have the same rules, in operational form with the API calls and
field IDs, in
[`.claude/skills/jira-bug-filing/SKILL.md`](../.claude/skills/jira-bug-filing/SKILL.md).
**The skill and this document must agree — change both, or neither.**

---

## Before you file anything

**1. Search for an existing bug.** Several JQL searches across
`project in (HIVE, EAS)`: the symptom wording, the screen name, the endpoint name.
Then check the `Defect` links already on the `QA-####` test — a local markdown
register cannot see Jira issue links, and that is exactly how QA-1798 got recorded
as "needs bug filed" when HIVE-17486 had been tracking it for months.

If an open bug already covers it, **update that one**: widen its scope, add the new
evidence as a comment, and leave the original reporter and their words alone.

**2. Prove it is the product, not our spec.** Run the positive control — the same
action with known-good input, on a fixture you control. A long list of refuted
hypotheses is not evidence; every one of them can be varying something downstream of
an input that was already invalid.

> HIVE-19075 was filed against the labor dialog's Save handler citing eight refuted
> hypotheses and 8/8 reproduction, and retracted the same day: the spec opened a
> shift dated 07/16 and supplied a labor row dated 08/07, outside the shift window.
> The same row inside the window saved.

Note what made it plausible — **the product refused silently**, so an invalid input
and a broken handler looked identical from outside. When the symptom is "nothing
happened", suspect the input first.

**3. One bug per defect, and never bundle a case you have not reproduced yourself.**
A bundled case that turns out to be different doesn't just add noise, it invalidates
the ticket carrying it.

**4. Assume filing is irreversible.** There is no delete through the integration. A
retraction is a Rejected status and a comment, permanently in the project history.

---

## Never put credentials or customer data in a ticket

HIVE tickets are visible to everyone with Jira access and their history cannot be
purged — editing the field does not un-publish what was in it. **No passwords, API
tokens, session cookies, or bearer headers**, in any field or attachment. Name the
role instead: "logged in as an admin on EpicAISystems03214, facility 1". A leak means the
credential has to be rotated.

Same for real customer names, addresses, and homes when the defect came from a
support ticket. Reproduce it on an automation tenant and describe it there.

---

## The title

```
[Product][Module] - [observed symptom] [when it happens]
```

```
[EAS][Shift Management] - New shift is accepted and saved under overlap with the technician's existing shift
[EAS][Roofing Inspection] - Unit shows "--" and depth cells are empty under an asset with no per-home Roofing Setup
[EAS][Estimate Work Orders] - Est. Total Cost keeps counting a deleted transaction until the page is reloaded
```

The bracketed pair is what a triager filters on, the symptom is what a duplicate
search matches, and **the condition is what makes it a distinct bug** — most
near-duplicates in HIVE differ only by trigger, so a title without one gets closed
as a dupe of something it isn't.

| Material          | Rule                                                                                                                                                                                                                        |
| ------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Product**   | `EAS` for everything this suite raises.                                                                                                                                                                                |
| **Module**    | The screen as a user names it (`Shift Management`, `Roofing Inspection`) — **not the Jira component**, which is coarser and already its own field. HIVE-19071's component is `Paperless On-Site`, which nobody would search for. |
| **Symptom**   | What the product observably does, present tense, in its own words (`Unit shows "--"`). Never `does not work`, `is broken`, `issue with`, and never `test fails` — the bug is in the product, not the suite.                 |
| **Condition** | The state or action that triggers it. Not optional unless the defect is genuinely unconditional.                                                                                                                            |

`under` is the default connector, but use whichever of `under` / `after` / `when` /
`until` / `with` reads as plain English. **Read the title aloud before saving** —
"…under delete without a reload" got rejected in review for exactly this. If the
condition won't sit naturally after a connector, fold it into the symptom, the way
"keeps counting a deleted transaction until the page is reloaded" does.

Also: no `QA-####` or `HIVE-####` in the title (the label and the `Defect` link
carry that, and they're searchable), no extra bracketed batch tags, sentence case
after the dash, quote UI strings only when short and load-bearing (`"--"`), and keep
it **≤ ~120 characters** — Jira truncates around there in list views, and the
condition is at the end, so an overlong title loses the material that distinguishes it.

---

## The fields

### Steps to Reproduce, Expected Results, Actual Results

**These three are plain-text fields with no renderer.** Anything that looks like
formatting comes out literally, as `#`, `*bold*`, `{{code}}`, `||header||`. So:
number steps by hand, `-` for bullets, ALL CAPS for emphasis, one line per case
instead of a table, and no backticks.

**Expected and Actual are 1–2 sentences each. Hard limit.** They are the
at-a-glance verdict in a triager's issue list, not the writeup — everything longer
goes in the description. Neither field restates its own name; Jira labels them
already, and they can't render bold, so an `EXPECTED RESULT:` prefix is either
redundant or ugly. Open with the sentence.

**Expected Results must contain the word "should".** It states the requirement, and
"should" is what marks it as the requirement rather than a description of current
behaviour. Write "the save should be rejected", never "the save is rejected".

> Shift Management should reject every new shift that overlaps an existing shift for
> the same technician, since a technician should not be on two shifts at once. After
> the four attempts below, exactly one shift should remain on 12/20/2026 — the
> 8:00 AM to 1:00 PM baseline, unchanged.

**Actual Results** is what happened instead, with the count.

> Three of the four overlapping shifts were accepted and saved with no validation
> message of any kind, leaving the technician double-booked. Only the fully
> containing case (6:00 AM to 2:00 PM) was rejected.

**Steps to Reproduce** can be as long as it needs to be, but it holds **nothing but
the numbered steps** — no environment or user preamble. Seed data goes inline in the
step that uses it, any case matrix the steps iterate goes at the bottom, and quirks a
human re-running it will trip over go in ("reload the page, the SPA caches this
switch").

```
1. Go to Maint. & Repair > Settings > Shift Management.
2. Add a baseline shift for technician 911272680 (CHPM) DAVID DUVALL on 12/20/2026,
   8:00 AM to 1:00 PM, and confirm it appears in the grid.
3. Add a second shift for that same technician on the same date using overlap
   case 1 below, and note whether the save is accepted or rejected.
4. Re-search the day's shifts for that technician and count how many exist.
5. Delete the shift just created, then repeat steps 3 and 4 for each remaining case.

Overlap cases, all against the 8:00 AM to 1:00 PM baseline:
Case 1 - straddles the start - 7:00 AM to 9:00 AM
Case 2 - straddles the end - 12:00 PM to 2:00 PM
Case 3 - fully contained - 9:00 AM to 11:00 AM
Case 4 - fully containing - 6:00 AM to 2:00 PM
```

### Environment

The **environment and the user**, one per line, and nothing else — so those two
things live in exactly one place instead of being repeated at the top of Steps:

```
NewStage
Tenant: EpicAISystems03214, facility 1
User: logged in as an admin
```

### Everything else

| Field                       | What we set                                                                                                                                                                         |
| --------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Found In**                | Required, no default — the create fails without it. `Regression` for anything this suite finds, `Internal Beta / Staging` for hands-on newstage exploration, `Production` for prod. |
| **Affected Environment**    | `New Stage` for newstage, `Production` for prod.                                                                                                                                    |
| **Data Impacting**          | Required and **silently defaults to `No`**, so it reads wrong if you skip it. `Yes` for any defect that corrupts, loses, double-counts, or mis-attributes stored data.              |
| **Customer Under Warranty** | Leave defaulted unless a customer actually raised it.                                                                                                                               |
| **Components**              | Verbatim from the project's list, never invented. There is no "Shift Management" component; those defects use `Paperless On-Site`.                                                     |
| **Labels**                  | `playwright` and `QA-####`. **No `@` prefix** — HIVE labels don't use one.                                                                                                          |
| **Priority**                | **Do not set it.** Leave the default `Minor`; priority is the PM's call, not QA's.                                                                                                  |
| **Severity / Impact**       | Always set, per the rubrics below. These two _are_ QA's call — they're factual readings, and the PM combines them into the priority.                                                |
| **Reporter**                | **The person who found or requested it**, never the integration account.                                                                                                            |

### Severity — how badly is functionality broken?

| Value   | Meaning                                                            |
| ------- | ------------------------------------------------------------------ |
| `Sev-0` | Can't get into the app, or revenue/profit is impacted              |
| `Sev-1` | Functionality is broken with no workaround, or financials impacted |
| `Sev-2` | Functionality is broken but a workaround exists                    |
| `Sev-3` | UI/cosmetic issues, or corner cases                                |

The decision almost always turns on **whether a workaround exists inside the app**,
so the ticket says what the workaround is, or why there isn't one, rather than
leaving it to be inferred. Configuring the thing per-record instead of relying on a
broken tenant default _is_ a workaround, even when it's tedious — argue Sev-2, or
state explicitly why the manual path doesn't count.

### Impact — how many users or assets are affected?

| Value                    | Meaning                                         |
| ------------------------ | ----------------------------------------------- |
| `Extensive / Widespread` | Affects most or all users                       |
| `Significant / Large`    | Affects a large portion of users                |
| `Moderate / Limited`     | Affects a subset of users or specific scenarios |
| `Minor / Localized`      | Affects very few users, or a narrow edge case   |

Impact is the **population**, not the annoyance. Pick what you can support: a defect
gated on a configuration or an action ("only when a technician is double-booked") is
`Moderate / Limited` unless you can show that configuration is the common one. If a
number would change the answer, say so in the description rather than guessing
upward — inflating Impact costs the field its meaning.

---

## The description

Markdown, and where everything that didn't fit the three short fields lives.
**Every section gets its own `##` header, including the first** — an unheaded
opening paragraph reads as stray text above the ticket rather than as the summary.

**Do not hard-wrap the paragraphs.** Jira does not reflow: a single newline inside a
paragraph becomes a hard break, so prose wrapped at 80 columns renders as a ragged
column half the width of the field. One long line per paragraph, blank lines between
them, wrapping only inside a fenced block. This is invisible from the API side — the
round-trip looks like what you sent. Look at the rendered issue.

Also: Markdown `<!-- comments -->` display literally. Use a plain italic line for a
placeholder.

### `## Summary`

Two or three sentences. What breaks, where, under what condition.

### `## Failing requirement`

Name the `QA-####` test, then quote the requirement **verbatim, bold, in a
blockquote**:

```md
**QA-2605** — _Shift Management - Shift Creation - Prevent Overlapping Shifts_:

> **"Verifies the system rejects new shifts that overlap an existing shift's start,
> end, or full duration, and leaves the original shift unchanged."**
```

The bold is not decoration. That sentence is the reason the bug exists, and a plain
blockquote reads as background quoting rather than as the thing that broke — it has
to be the first thing the eye lands on. Quote it from the QA test's own description;
do not paraphrase, or the developer ends up arguing with you instead of with the
spec.

Then, in plain prose: what the product must do and does not, the cases enumerated,
and **explicitly whether this is a partial gap or the rule being absent**. Be blunt.
This is the section a developer argues with, so leave no room to read the defect as
cosmetic.

### `## Likely mechanism`

The probable cause, the hypotheses **already refuted** (with what was measured to
refute them — this is the most valuable part of the ticket for whoever fixes it),
and anything that must not be mistaken for the bug. Separate the layers when the
evidence does: "the server returns the corrected total; only the loaded UI is stale"
is what stops someone debugging the backend for a day.

### `## Impact`

The downstream reports, roll-ups and decisions affected, and whether the user gets
any warning at all. End with the workaround, or the absence of one, and the Severity
it implies — that is the sentence a triager reaches for when they disagree with your
Sev.

### `## Evidence`

A short italic placeholder for the requester to attach their recording and
screenshots under. **Always include the header even when you have nothing to put in
it** — a bug with nowhere to hang evidence gets none.

### `## Acceptance criteria`

Gherkin. Not optional — see below.

### `## Related`

Prior bugs and observations for the same area, each with its status and one line on
why it is or isn't this one. This is what stops a genuine regression being closed as
a duplicate of the ticket that originally fixed it.

**Do not add a section about the automated spec, the `test.fail()` wrapper, or the
`docs/documented-failures/` file.** That is our bookkeeping and it's noise to
everyone reading the ticket; the repo records the bug key on its side. If a
developer specifically needs the pointer, it goes in a comment.

---

## Acceptance criteria are always Gherkin

They get lifted straight into the Xray test cases written against the bug, so prose
criteria create work and ambiguity. Given/When/Then, in a ` ```gherkin ` fenced
block — Jira renders the fence as a monospaced panel, so the alignment survives.

```gherkin
Feature: Shift Management prevents overlapping shifts for the same technician

  Background:
    Given I am an admin on tenant EpicAISystems03214, facility 1
    And technician 911272680 (CHPM) DAVID DUVALL has a shift on 12/20/2026 from 8:00 AM to 1:00 PM

  Scenario Outline: A new shift that overlaps an existing shift is rejected
    When I add a shift for that same technician on 12/20/2026 from <begin> to <end>
    Then the save should be rejected
    And I should see the validation message "Overlaps existing event"
    And exactly 1 shift should exist for that technician on 12/20/2026

    Examples:
      | overlap shape       | begin    | end      |
      | straddles the start | 7:00 AM  | 9:00 AM  |
      | straddles the end   | 12:00 PM | 2:00 PM  |
      | fully contained     | 9:00 AM  | 11:00 AM |
      | fully containing    | 6:00 AM  | 2:00 PM  |

  Scenario: Adjacent shifts that only touch are still allowed
    When I add a shift for that same technician on 12/20/2026 from 1:00 PM to 5:00 PM
    Then the shift should be saved
    And exactly 2 shifts should exist for that technician on 12/20/2026
```

Rules that keep the scenarios testable:

- **`Given` is state, `When` is the single action under test, `Then` is observable
  outcome.** No `When` inside a `Then`, no assertion hiding in a `Given`.
- **Every `Then` says "should"** and names something a tester can see or measure — a
  message, a field value, a count, a status code. `Then it works` is not a step.
- **Every symptom in the bug gets its own `Then`.** A step that says "verify the data
  is correct" verifies nothing. If the bug says three fields came back empty, that is
  three steps naming three fields. If something should be clickable, a step clicks it
  and asserts where it lands. Read your own Actual Results back and check each thing
  it complains about is asserted somewhere by name.
- **`Scenario Outline` + `Examples`** whenever the same behaviour is checked across a
  set of inputs — that's one test case with a data table, not N scenarios.
- **Shared setup goes in `Background`** so each scenario reads as one behaviour.
- **Add the boundary case that must still pass** (adjacent shifts that merely touch,
  the per-home override that still wins) so the fix can't over-correct and pass by
  rejecting everything.
- **Add a scenario distinguishing the correct failure from an incidental one** where
  that's a real risk — a rejection with the validation message versus a backend 500.
- Concrete values, not placeholders: real tenant, real employee number, real times.

---

## Attribution

**The Reporter is the person who found or requested the bug**, always. Bugs filed
through the Atlassian integration are created by the `Integrations` account, so
Reporter has to be set explicitly after creating the issue. The Activity trail still
shows `Integrations` as creator and that can't be changed after the fact — Reporter
is the field people filter on, and it has to be right.

When updating **someone else's** existing bug, leave their Reporter alone and quote
their original report verbatim at the top of the description. New findings go in a
comment; don't silently rewrite their words.

## Linking

- A `Defect` link to the `QA-####` Xray test the defect was found by.
- A `Relates` link to any closed observation or Backlog bug covering the same area,
  so reviewers see the history and it doesn't look net-new.

---

## Before you hit save

1. Title is `[Product][Module] - symptom + condition`, under ~120 characters, reads
   aloud as English, condition intact.
2. Expected and Actual are still 1–2 sentences each, no restated field name, and
   Expected contains "should". If either grew a bullet list while you were drafting,
   cut it back and move the detail to the description.
3. Acceptance criteria are Gherkin, fenced, every `Then` phrased as "should" and
   naming something observable, and every symptom in Actual Results asserted by its
   own step.
4. The quoted requirement under `Failing requirement` is bold, verbatim, and in a
   blockquote.
5. No leaked markup — no `#`, `*`, `{{` or `||` in the three plain-text fields — and
   in the description every section has its `##` header, `Summary` included, with no
   hard-wrapped paragraphs. Compare against HIVE-19071 if anything looks off.
6. Steps to Reproduce is numbered steps only; environment and user are in the
   Environment field.
7. No credentials, tokens, or customer personal data anywhere on the issue.
8. `Found In`, `Affected Environment`, `Data Impacting`, `Severity` and `Impact` are
   all set deliberately, and the description says what the workaround is or why there
   is none, so the Severity can be argued with.
9. Reporter is the requester, not Integrations.
10. `Defect` link to the QA test, `Relates` links to the history.

Then record the bug key back in `docs/documented-failures/QA-####.md` and in
`BLOCKED-TESTS.md` if the case is parked there, and tell the requester what still
needs a human — usually attaching the video.
