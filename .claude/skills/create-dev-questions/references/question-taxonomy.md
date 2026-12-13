# Question Taxonomy — How to Generate Dev Questions from Gherkin

This reference defines the 7 categories of questions to generate from GherkinBDD scenarios. For each scenario in the Gherkin, scan for the triggers listed in each category and generate the corresponding questions.

---

## A. General / Cross-Cutting Questions

These apply to the entire feature, not individual scenarios. Always generate all of them.

### A1. Test data fixtures

**Triggers:** Every feature needs test data. Always generate.

**Questions to generate:**
- Do we have standard test receipt/document files for each scenario type? List the specific types needed (e.g., "receipt matching a specific PO", "receipt with no PO number", "receipt with over-quantity", "receipt with duplicate document number", "receipt with unresolvable vendor").
- If standard fixtures exist, what are the file names and what PO numbers / vendors / materials do they contain?
- If no fixtures exist, can the dev team provide sample files with known content?
- Are there standard test PO numbers, vendor names, and material numbers to use consistently? Or does QA create their own per environment?

### A2. UI selectors / test IDs

**Triggers:** Every feature needs selectors for automation. Always generate.

**Questions to generate:**
- Build a table of every UI element referenced in the Gherkin (buttons, inputs, dialogs, tables, alerts, banners, links) and ask for the `data-testid` attribute (or equivalent selector) for each.
- Scan the Gherkin for: "selects", "clicks", "displays", "is shown", "is offered", "dialog opens", "button", "action", "field", "grid", "table", "heading", "message", "warning", "error", "note", "label", "checkbox", "selector", "dropdown".

### A3. Navigation

**Triggers:** The Gherkin Background or scenarios mention navigation, or scenarios start from a specific step.

**Questions to generate:**
- What is the full navigation path to the feature screen? (e.g., `EAS > Home > PO Receipt Capture`)
- Is there a dev tool / URL parameter / test harness to jump directly to a specific step with pre-seeded data, or must the tester always start from the beginning?
- How does the user navigate between steps within the flow?

### A4. Permissions setup

**Triggers:** The Gherkin Background or scenarios mention permissions, roles, or entitlements.

**Questions to generate:**
- How does QA configure a user with specific permissions (or remove them) in the test environment? (admin UI, API, database?)
- List every permission mentioned in the Gherkin and ask how to grant/revoke each.
- Can a single test user have different permissions per facility, or do we need separate users?

### A5. Tenant configuration

**Triggers:** The Gherkin mentions tenant-level settings, system switches, or configuration options.

**Questions to generate:**
- How does QA configure each tenant-level setting in the test environment?
- Is there a single test tenant where all settings can be toggled, or do we need separate tenants?
- List every tenant setting mentioned in the Gherkin (approval required, auto-close, invoice number required, date ranges, numbering rules, etc.).

### A6. Server-side verification / API

**Triggers:** The Gherkin has outcomes not visible in the UI (e.g., "recorded against facility B", "the receipt is posted", "the purchase order is updated").

**Questions to generate:**
- What API endpoints can QA use to verify server-side state? List each specific state to verify.
- Are there admin screens or reports where QA can verify these without hitting the API?

### A7. Processing / async behavior

**Triggers:** The Gherkin involves processing, scanning, matching, OCR, or any operation that isn't instantaneous.

**Questions to generate:**
- How long does processing typically take?
- Is there a polling mechanism, webhook, or synchronous wait?
- Can intermediate results be inspected before the final result?
- Are there loading indicators? What do they look like?

---

## B. Section-Specific Questions

These are generated per scenario within each section. Tag each question with the scenario number and (if known) the test case key.

### Category F: UI behavior & message wording

**Triggers in the Gherkin:**
- "a message displays" / "a message reads" / "a note reads" / "a heading reads"
- "a warning" / "an error" / "an alert" / "an informational message"
- "is displayed" / "is shown" / "is offered" / "is hidden" / "is disabled" / "is unavailable"
- "dialog opens" / "drawer opens" / "grid is displayed"

**Questions to generate:**
- Is the message a toast, banner, inline alert, or modal?
- What is the exact text? Does it include dynamic values (e.g., `<status>`, `<purchase order number>`)?
- How long does it stay visible? Does it auto-dismiss?
- Is the "disabled" state visually distinct (greyed out, hidden, or shown with explanation)?
- Is the "hidden" state completely absent, or is there a placeholder?

### Category F: Interactive elements

**Triggers in the Gherkin:**
- "the user selects" / "the user clicks" / "the user types" / "the user enters"
- "the user opens" / "the user clears" / "the user accepts"

**Questions to generate:**
- Is the element a button, link, dropdown, text input, checkbox, or something else?
- Where is it positioned (above table, in a toolbar, on a row, in a context menu)?
- Is it always visible, or does it appear on hover/condition?
- What is the exact label text?
- Does it have a loading state after interaction?

### Category F: Dialogs and modals

**Triggers in the Gherkin:**
- "dialog opens" / "drawer opens" / "confirmation asks"

**Questions to generate:**
- Is it a modal, a drawer (side panel), a new page, or an inline expansion?
- What are the exact button labels? (e.g., "Stay" / "Discard", "Cancel" / "Continue")
- Does it close on background click, ESC key, or only via the buttons?
- Are entered values preserved if the dialog stays open after an error?

### Category F: Tables and grids

**Triggers in the Gherkin:**
- "listed" / "table" / "grid" / "row" / "column"

**Questions to generate:**
- What columns are visible?
- Is the table paginated, virtualized, or fully rendered?
- Does the table update in place after changes, or does it reload?
- Are rows sortable, filterable, or selectable?

### Category F: Form fields

**Triggers in the Gherkin:**
- "field" / "input" / "prefilled" / "required" / "date" / "number" / "price" / "quantity"

**Questions to generate:**
- Is the field a text input, number input, date picker, dropdown, searchable combobox, or something else?
- Does it have validation (min/max, format mask, character restrictions)?
- How is "required" indicated (asterisk, label, color, validation on submit)?
- Does it update in real-time or on blur?
- What is the default/prefilled value?

### Category D: Permission-gated behavior

**Triggers in the Gherkin:**
- "the user has the X permission" / "the user does not have the X permission"
- "is offered to users who may" / "is hidden without"

**Questions to generate:**
- When an action is "not offered" due to missing permission, is it completely absent, visible but disabled, or shown with an explanation?
- Is the permission check client-side (UI hides the element) or server-side (UI shows it but server refuses)?

### Category G: Loading and transition states

**Triggers in the Gherkin:**
- "processing completes" / "is loaded" / "is reloaded" / "is rebuilt" / "is re-matched"

**Questions to generate:**
- Is there a loading indicator? What type (spinner, progress bar, skeleton)?
- How long does the operation typically take?
- Does the page/step reload entirely, or does just the affected section update?
- Is the operation synchronous (blocking) or asynchronous (user can interact with other elements)?

---

## Question Numbering

Number questions sequentially across the entire document:
- Section A questions: A1.x, A2.x, A3.x, etc.
- Section B questions: continue the numbering from where A left off, or use a flat sequential numbering (1, 2, 3, ...) per section.

Use whichever numbering style is clearest. The key requirement is that each question has a unique identifier the dev can reference in their answers.

---

## What NOT to Ask

- **Don't ask about business logic that's already in the Gherkin.** The Gherkin says "only open PO lines can be received against" — don't ask "what are the rules for which PO lines can be received?" That's already answered.
- **Don't ask about things the tester can determine by using the UI.** If the tester can just look at the screen and see that a field is a dropdown, don't ask about it.
- **Don't ask about implementation details that don't affect testing.** "Is the backend using PostgreSQL or MongoDB?" is not a testing question.
- **Don't ask about things covered by the general questions.** If A2 already asks for all UI selectors, don't ask again in a section-specific question.
