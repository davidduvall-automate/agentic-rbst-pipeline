# Feature Pitch Template (v2)

**Feature Name:** [Insert feature name here]

**Status:** [Draft / In Review / Approved / Building / Delivered]

**Date Created:** [YYYY-MM-DD]

**Owner:** [Product manager or discovery author]

**Delivery Ticket(s):** [e.g., EAS-3814]

**Discovery Ticket / RTPRD:** [e.g., RTPRD-2506]

---

## 1. User Stories

Describe the main objective from the user's perspective. Include one or more user stories if multiple functionalities are identified.

> ⚠️ **Role must be from the closed enum** in the Gating Register (Section 2) — Admin, Data Admin, Homeowner, Facility Admin, Data Coordinator, Lead Technician, Materials Manager, Materials Technician, Report Admin, Report User, On-Site Manager, Technician, or User Admin — or explicitly stated as "any authenticated user (subject to permissions)". Free-text roles like "authorized person" or "standard user" are not acceptable.

**Format Example:**

- As an **Admin**, I want to update material metadata through the Ron360 chat, so that I can make routine corrections without switching to the Materials Master screen.
- As a **Data Coordinator**, I want to review the proposed changes before they commit, so that I can catch mistakes before they hit the record.

**Your Content:**

[Add your user story here]

---

## 2. Gating Register

Every applicable row must be populated. Use **"N/A"** for rows that don't apply — an explicit N/A proves the author considered the question.

> ⚠️ **All identifiers must be verbatim** as they appear in code (e.g., `materials:update`, not "Materials Update permission"). These strings drive the softened Gherkin wording downstream tests use.

### 2a. Feature Flags

| Internal Identifier | Default State | User-Observable Wording | Toggle Location | Notes |
|---|---|---|---|---|
| `useMyFeature` | Off in prod, On in dev | "My Feature is enabled/disabled for the tenant" | Admin → Company Settings → Feature Toggles | Tenant-level flag |

If the pitch describes any scenario where the flag toggles user-visible behavior on/off, provide the exact user-observable wording (avoid "feature flag is enabled" as a Given clause — that is a deployment idiom, not user-observable).

### 2b. Permissions

| Permission Code (verbatim) | Description | Default Roles | Exists in Momentum? |
|---|---|---|---|
| `myFeature:view` | Read access to My Feature screen | Admin, Data Coordinator | Yes / No / New — verify at `src/permissions/enum` |
| `myFeature:add` | Ability to create new My Feature records | Admin | New — must be added |

**Cross-check step:** Before submitting the pitch, verify each permission code exists in the Momentum permissions enum. Mark new codes as "New — must be added" so engineering knows to provision them.

### 2c. Enhancement Codes

| Code | Enum Key | Feature Name | Basic | Pro | Enterprise | Notes |
|---|---|---|---|---|---|---|
| `AI_MY_FEATURE` | myFeature | My Feature (AI) | OFF | ON | ON | NEW code — add to `update-standards/enhancement-codes.md` |

Use "N/A" if the feature does not require or introduce an enhancement code.

### 2d. Classic System Switches (SSM)

| SSM Code | Purpose | Status | Notes |
|---|---|---|---|
| — | — | N/A — this feature does not interact with Classic system switches | — |

Populate only when the feature must read from, respect, or supersede a Classic SSM. Mark superseded switches with the modern equivalent that replaces them.

### 2e. User Groups (Closed Enum)

Select one or more from: **Admin · Data Admin · Homeowner · Facility Admin · Data Coordinator · Lead Technician · Materials Manager · Materials Technician · Report Admin · Report User · On-Site Manager · Technician · User Admin**

- **Primary role:** [e.g., Admin]
- **Secondary role(s):** [e.g., Materials Manager for approvals]
- **Or:** ☐ Any authenticated user (subject to permissions)

**Your Content:**

[Populate every subsection above, or write "N/A" per row]

---

## 3. Product/User Requirements (Customer Compliance)

List specific requirements that must be met for the feature to be considered functional and ready. Each requirement must describe a **user-observable delivery**, not an internal capability.

> ⚠️ **Observable-signal rule:** If a requirement is a rejection or block ("system prevents X"), also state **what the user sees** when the block is triggered. If a requirement says "existing behavior continues unchanged", state **which minimum behaviors** must remain intact.

**Format Example — good:**

- New "Update Metadata via AI" row action on the Materials Master grid, visible to users with `myFeature:view`.
- When a user submits an update request through chat, a "Prepared" plan appears in the Agent Operations panel with a "Review" button labeled `Review operation plan`.
- When a user submits an update to a material they lack `materials:update` on, an inline chat message `You don't have permission to update materials in that facility.` displays.
- After a successful update commit, a toast `Material <partNumber> updated.` appears and the row's Last Modified column refreshes.

**Format Example — anti-patterns to avoid:**

- ❌ "The form does not allow the transaction to post." → What does the user see instead?
- ❌ "Existing standard air conditioning entry behavior continues unchanged." → Which behaviors — success toast, form reset, navigation?
- ❌ "Ability to update customer profile information." → Which fields? What does the save button say? What confirmation appears?

**Your Content:**

[Add requirement 1]

[Add requirement 2]

---

## 4. Out of Scope

List features, functionalities, or requirements that are explicitly excluded from this pitch.

**Format Example:**

- Mobile app implementation (desktop only for now)
- Auto-execution without user review (deferred to Phase 2)
- Bulk update across multiple materials (single-part only)
- Integration with third-party inventory systems
- Migration of existing manual-edit history

**Your Content:**

[Add features or requirements that are out of scope]

---

## 5. Flows / Navigational Overview

Describe the user journey and navigation paths at the UX level only. Include decision points and where users navigate next. Skip this section if the feature is backend-only.

**Format Example:**

1. User opens Ron360 chat from any Materials screen → types "Update material 12345's warranty tracking to true" → Ron360 responds with a proposed plan and a `Review operation plan` action.
2. User clicks `Review operation plan` → Agent Operations drawer opens showing the affected material, current value, proposed value, and required permission → User clicks `Approve`.
3. On successful commit → Drawer closes → Toast `Material 12345 updated.` appears → Ron360 chat message confirms the update with a link back to the operation history.

**Your Content:**

[Add navigation flow]

---

## 6. UI

Include screenshots, mockups, or images of the user interface. Skip this section if the feature is backend-only.

**Format Example:**

- [Screenshot or mockup of Ron360 offer bubble with `Review operation plan` action]
- [Screenshot or mockup of Agent Operations drawer with Approve/Request revision/Reject controls]
- [Screenshot or mockup of post-commit toast and refreshed row]
- [Screenshot or mockup of empty state / no operations available]

**Your Content:**

[Attach or embed UI images/screenshots here]

---

## 7. Text Fields Requirements

Specify validation rules, character limits, and input requirements for all user-facing components.

### 7a. Input Fields

**Format Example:**

| Field Name | Type | Validation Rules | Required |
|---|---|---|---|
| Email Address | Text Input | Must be valid email format (`xxx@xxx.xx`) | Yes |
| Phone Number | Text Input | 10 digits, no special characters | No |
| Order Quantity | Number Input | Must be between 1–999 | Yes |
| Comments | Text Area | Max 500 characters | No |

**Your Content:**

[Add your text fields requirements table here]

### 7b. Data Grids & Read-Only Displays

For every grid, table, KPI strip, or list this feature introduces:

**Format Example:**

| Column / Card Label | Data Type | Source Field | Sortable | Filterable | Default Sort |
|---|---|---|---|---|---|
| Material Number | text | `Material.partNumber` | Yes | Yes (Contains, Equals) | asc |
| Current VMRS | text | `Material.vmrsId → VMRS.description` | Yes | Yes (Is One Of) | — |
| Mean Cost | currency | `Material.meanCost` | Yes | Yes (>=, =, <=, Is Between) | — |
| Warranty Tracking | boolean | `Material.isTrackingWarranty` | Yes | Yes (Equals) | — |

**Your Content:**

[Add your grid columns table here, or write "N/A — no grids in this feature"]

---

## 8. Exact Copy Register

**Every user-visible string** mentioned in Sections 3, 5, or the Acceptance Criteria must appear here verbatim.

> ⚠️ **Why this matters:** downstream QA test cases quote these strings verbatim in `Step Expected Result` values, and automated tests lock Playwright assertions to them. Missing copy is the single largest source of ambiguity in test authoring.

### 8a. Buttons & Actions

**Format Example:**

| Location | Label (verbatim) | Trigger / Result |
|---|---|---|
| Materials Master row action menu | "Update Metadata via AI" | Opens Ron360 chat pre-scoped to that material |
| Agent Operations drawer footer | "Approve" | Commits the plan through the service |
| Agent Operations drawer footer | "Request revision" | Sets status to "Revision requested" |
| Agent Operations drawer footer | "Reject" | Sets status to "Rejected"; no commit |
| Chat action row (on plan offer) | "Review operation plan" | Opens the Agent Operations drawer for the plan |

### 8b. Empty States

**Format Example:**

| Location | Copy (verbatim) |
|---|---|
| Agent Operations panel, no operations | "No operations yet — use Ron360 to prepare one." |
| Ron360 chat, first visit | "Hi, I'm Ron360. Ask me to update material metadata, or type `help` to see what I can do." |

### 8c. Confirmation / Success Messages

**Format Example:**

| Trigger | Message (verbatim) | Surface | Auto-dismiss |
|---|---|---|---|
| Plan approved and committed | "Material {partNumber} updated." | Toast | 3s |
| Plan rejected | "Operation rejected. No changes were made." | Toast | 3s |
| Plan revision requested | "Revision requested — Ron360 will follow up." | Toast | 3s |

### 8d. Error / Rejection Messages

**Format Example:**

| Trigger | Message (verbatim) | Surface |
|---|---|---|
| User lacks `materials:update` permission | "You don't have permission to update materials in that facility." | Chat message |
| User lacks `myFeature:view` permission and accesses route | "This feature isn't enabled for your account." | Full-page 403 view |
| Feature flag disabled for tenant | Ron360 does not offer the operation; no message; the offer bubble simply does not appear | — |
| Source material changed since plan preparation | "The material was changed after this plan was prepared. Please try again." | Drawer inline banner + Approve button disabled |
| Invalid `vmrsId` submitted | "That VMRS code isn't valid. Try a code from the VMRS lookup." | Chat message (from service validation) |
| Missing required metadata field | "Please tell me at least one field to update." | Chat message |

### 8e. Field Labels & Helper Text

**Format Example:**

| Location | Label | Helper text |
|---|---|---|
| Agent Operations drawer, Affected Records table | "Current value" | "The value on the material before your change" |
| Agent Operations drawer, Affected Records table | "Proposed value" | "The value Ron360 will write if you approve" |

**Your Content:**

[Populate every applicable subsection above]

---

## 9. Test Data & Environment Setup

Any dependency that must be true before a tester can exercise this feature.

### 9a. Required Preconditions

**Format Example:**

- [ ] Feature flag `useMyFeature` enabled on the test tenant
- [ ] Test user has permissions: `myFeature:view`, `myFeature:add`, `materials:update`
- [ ] Enhancement code `AI_MY_FEATURE` provisioned for the tenant tier (Pro or Enterprise)
- [ ] Seed data: at least 5 materials in the selected facility with VMRS codes assigned; 2 materials with warranty tracking enabled; 1 material on an open PO
- [ ] Async / cron dependency: N/A (no cron dependency)

### 9b. Test Tenants / Databases

**Format Example:**

- Dev DB: `RTA02859_C` (EAS dev)
- Preview environment: `https://preview.eas.com/tenant-XYZ`
- Do the test records need to be reset after each run? ☑ Yes — provide reset script: `scripts/reset-parts-metadata.sql`

### 9c. Known Data Constraints

**Format Example:**

- The `isChargeable` field cannot be toggled on materials already on open POs (service-side validation).
- Parts imported from EpicAISystems Classic have read-only VMRS fields for the first 24h.

**Your Content:**

[Populate preconditions, test tenants, and constraints — or write "N/A" per row]

---

## 10. What's Already Built

List existing dependencies, components, or features already implemented that support this feature.

**Format Example:**

- Agent Operations control plane (EAS-3310) → Supports Requirement: "Prepared plans display in a review drawer"
- Ron360 chat with `AI_USE` gating (EAS-3288 base) → Supports Requirement: "User can initiate the operation from chat"
- `PartsService.updatePart` (existing Momentum service) → Supports Requirement: "Committed updates run through the existing service and its validation"
- Database Tables: `materials`, `agentOperations` → Supports Requirement: "Persist prepared plans and completed operations"

**Your Content:**

[Add existing feature/dependency and its relationship to requirements]

---

## 11. Related Works

List any existing features or functionalities that are related to this new feature. Helps identify dependencies, overlaps, or opportunities for code reuse.

**Format Example:**

- Ron360 Reporting Agent (EAS-3288) — Uses the same chat surface, orchestrator, and permission plumbing.
- Stock Needed to PO automation (EAS-3315) — Same Agent Operations substrate; different action family.
- Part Receipt Invoice Capture (EAS-3559 / RTPRD-2350) — Candidate next action family after this one lands.

**Your Content:**

[Add link to related feature and brief description of relationship]

---

## 12. Related Jira Tickets

Every ticket this pitch depends on, blocks, is a discovery for, or otherwise relates to.

**Format Example:**

| Ticket | Relationship | Notes |
|---|---|---|
| EAS-3310 | Depends on | Agent Operations control plane |
| EAS-3314 | Blocks | LUI Verified Operations |
| EAS-3315 | Related | Stock Needed to PO demo workflow |
| EAS-3484 | Prior planning | Internal AI API Readiness (fallback epic) |
| EAS-3483 | Later track | External AI Access Through MCP |
| RTPRD-2350 | Discovery | Material Receipt Invoice Capture |

**Your Content:**

[Add ticket table]

---

## 13. LUI / AI Sample Prompts

**Skip this section if the feature does not involve Ron360 / LUI / Axle chat.**

For any feature where a user prompts the AI, provide concrete example prompts. This is the single most common source of missing test setup for AI features.

**Format Example:**

### Happy-path prompts (should succeed and prepare a plan)

- "Update material 12345's warranty tracking to true."
- "Change the VMRS code on material ABC-100 to 013-000-000."
- "Set the bin location on material 12345 to A-15-3."

### Expected-to-fail prompts (should be refused, with a specific reason)

- "Delete material 12345." → action not in catalog; reason: "I can only update metadata fields — I can't delete parts."
- "Change the on-hand quantity of material 12345 to 50." → adjacent operation, out of scope; reason: "Quantity changes need to go through the inventory adjustment workflow."
- "Update material 12345's chargeable status." → permission required but user lacks it; reason: "You don't have permission to change chargeable status (`PURCHASE_ORDERS_MANAGE_CHARGEABLE` needed)."

### Ambiguous prompts (should request clarification, not guess)

- "Update the roofing pads." → no canonical Material.id; response: "Which material number would you like to update?"
- "Update material 12345." → no fields specified; response: "Which fields would you like to update on material 12345?"
- "Fix the VMRS on all the roofing parts." → multi-record intent (out of scope); response: "I can update one part at a time — which one should we start with?"

**Your Content:**

[Add prompt tables, or write "N/A — not an AI-facing feature"]

---

## 14. Acceptance Criteria

Define acceptance criteria for each user story and product requirement using the Given-When-Then format.

> ⚠️ **Coverage rule:** For **each** user story or requirement, provide at minimum:
> - ✅ **Happy path** — what the user sees when the action succeeds
> - ❌ **Validation failure** — what the user sees when input fails validation
> - 🔒 **Authorization failure** — what happens when the user lacks the required permission or the feature flag is off
> - 🎯 **Edge case** (optional but recommended) — boundary conditions, empty states, rate limits, concurrent updates, stale data, etc.

Every message copy referenced here must also appear verbatim in the Exact Copy Register (Section 8).

**Format Example:**

### User Story 1: Update material metadata through Ron360 chat

**AC-1.1 ✅ Happy path**

- Given the user has `materials:update` on the selected facility
- And `useMyFeature` is enabled for the tenant
- And a canonical `Material.id` has been resolved for material number `12345`
- When the user asks Ron360 "Update material 12345's warranty tracking to true"
- Then Ron360 responds with the message "I can prepare a Material Metadata Update for review."
- And a `Review operation plan` action button is shown on the response
- And no data has been changed yet

**AC-1.2 ❌ Validation failure — missing field**

- Given the user has all required permissions
- When the user asks Ron360 "Update material 12345"
- Then Ron360 responds "Please tell me at least one field to update."
- And no Agent Operation is created

**AC-1.3 🔒 Authorization failure — missing permission**

- Given the user does not have `materials:update` on the selected facility
- When the user asks Ron360 to update a material's metadata
- Then Ron360 responds "You don't have permission to update materials in that facility."
- And no Agent Operation is created

**AC-1.4 🎯 Edge case — stale data between prepare and commit**

- Given Ron360 prepared a plan to change material 12345's VMRS
- And the material's VMRS was changed by another user before approval
- When the user clicks "Approve" on the prepared plan
- Then the drawer displays "The material was changed after this plan was prepared. Please try again."
- And the Approve button is disabled
- And no commit occurs

### Requirement 2: [next requirement…]

[Repeat the four-row structure per user story / requirement]

**Your Content:**

[Add acceptance criteria for each user story and requirement using the four-row structure]

---

## 15. Prototyping (Optional)

Only include if a prototype exists and its link is useful for reviewers. Skip otherwise.

**Format Example:**

- **Prototype Link:** [https://www.figma.com/file/abc123/…](https://www.figma.com/file/abc123/)
- **Fidelity:** High-fidelity interactive
- **Known Limitations:** Static data only; error states not clickable

**Your Content:**

[Add prototype link + brief limitations, or omit this section]

---

## Notes for Pitch Authors

- Maintain clarity and conciseness throughout this document.
- Focus on what the user sees and does, not technical implementation.
- If you find yourself writing "the system atomically…", "the WebSocket reconnects with retry logic…", or "the record is cached in Redis…" — that is a Non-Functional Requirement (NFR). Move it to a separate NFR appendix, and write the user-observable equivalent here.
- Include diagrams or visuals where they clarify the feature.
- **Update this document as requirements change** — the pitch is the source of truth for build, QA, and downstream test artifacts.

## Notes for Reviewers

Before approving this pitch for build, confirm:

- [ ] User group role is from the closed enum (Section 1)
- [ ] Gating Register is fully populated with verbatim identifiers or explicit N/A per row (Section 2)
- [ ] Every rejection/block has a stated user-visible signal (Section 3)
- [ ] Every UI string referenced in the ACs is in the Exact Copy Register (Sections 8 + 14)
- [ ] Test data + environment setup is answered (Section 9)
- [ ] Every AC has a happy, validation-failure, and authorization-failure row (Section 14)
- [ ] Sample LUI prompts provided if this is an AI feature (Section 13)
- [ ] All permissions verified against `src/permissions/enum` in Momentum (Section 2b)
- [ ] Enhancement code verified against `update-standards/enhancement-codes.md` (Section 2c)
