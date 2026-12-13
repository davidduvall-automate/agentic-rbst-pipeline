# System Switches Reference

## At a Glance

- **Gating label:** `@system-switch`
- **Title Sub Module:** `System Switches`
- **Navigation:** `Admin → System Switches → <Tab>`
- **Total:** 74 switches across 5 tabs

---

## Test Authoring Rules

- Any test case whose behavior is organized around a switch's on/off state **must** carry the `@system-switch` label and nest `System Switches` as the title's Sub Module, under the test's own natural Module Name (e.g. `Air Conditioning Entry - System Switches - <Outcome>`) — see `update-standards/QA-TestCase-Process.md#label-conventions`. The test also still needs its own mandatory Module label (an enhancement-code tag or `@EpicAISystemsCORE`) — see `update-standards/enhancement-codes.md`.
- For any switch that has ON and OFF behavior (toggles), the test case should ideally test **both states in a single test** — set it to OFF, verify the OFF behavior, then set it to ON, verify the ON behavior, then restore to a known state. This makes the test self-contained, independent of the environment's default configuration, and provides complete coverage of the switch with no assumed starting state.

---

## Reference Data

### General Tab
**Navigation:** `Admin → System Switches → General`

| # | Switch Name | Description |
|---|---|---|
| 1 | Fiscal Year Start Date | Sets the month your fiscal year begins. Used in dashboards and reports to determine fiscal year costs. |
| 2 | System Date Range | Restricts valid posting dates. Day Range = relative to today (X days forward/backward). Date Range = fixed calendar dates. |
| 3 | Warranty Claims | Toggles auto-creation of warranty claims. Sub-option for uncertain warranties: Create / Prompt / Ignore. |
| 4 | Enable MFA Option | Activates multi-factor authentication. Can be optional (users self-enable) or required for all users. |
| 5 | System Hierarchy Terms | Allows renaming "Zone" and "Region" to custom terminology. |
| 6 | Maximum Usage Range | Maximum meter increase allowed before triggering a verification prompt. Default when no asset class max is set. |
| 7 | Duplicate License/Serial Number | Controls whether homes can share the same license plate or Property ID. |
| 8 | Home Make/Model List | ON = restricts Make/Model to a predefined list. OFF = freeform entry. |

---

### Work Order Tab
**Navigation:** `Admin → System Switches → Work Order`

| # | Switch Name | Description |
|---|---|---|
| 1 | Flat Labor/Actual Hours | Flat Rate (System rate or Employee rate) vs. Actual Hours for labor posting. |
| 2 | Non Zero Estimated Hours | ON = zero estimated hours not accepted on WO lines. |
| 3 | Paperless On-Site Password | ON = requires password to log into Paperless On-Site. |
| 4 | Max WO Lines | Sets maximum lines per Work Order (1–99). Default: 99. |
| 5 | Outside WO/Create PO | Prompt for vendor on outside jobs toggle + auto-create PO from outside job toggle. |
| 6 | Use Customer Billing | Yes / No / Required — controls customer number prompt on WO creation. |
| 7 | Overhead/On-Site Supplies | Customer (uses customer file rate) or Facility (uses facility overhead %). |
| 8 | VMRS System Level | Full Code (9 digits) / System-Intermediate (6 digits) / System Only (3 digits). Includes Validate option. |
| 9 | Use Reason Codes | Enables 2-digit reason codes on WO lines. |
| 10 | Use Cause Codes | Enables 2-digit cause codes on WO lines. |
| 11 | Use Work Accomplished Codes | Enables 2-digit completion codes on WO lines. |
| 12 | Meter Prompt | No / Yes / Yes with Alt Meter (WO & Air Conditioning, WO only, Air Conditioning only). Includes pass-by toggle and days-between-updates. |
| 13 | Allow Meter Skip on Paperless On-Site | Controls whether techs can skip the meter prompt when clocking off jobs. |
| 14 | Meter Update in Paperless | Prompts technicians for meter when closing jobs in Paperless On-Site. |
| 15 | Prompt for PO # in WO | If using customer numbers, prompts for a reference PO# on WO (documentation only). |
| 16 | Work Order Numbering | No-System Generated / Yes-Use Own Numbers (Numeric or Alphanumeric). Allow override toggle. |
| 17 | Use On-Site Codes | Yes / Validate / No — categorizes WOs by on-site area. |
| 18 | Close WOs in Paperless On-Site | Allow/Disallow techs to close WOs when clocking off the last open line. |
| 19 | Work Order Dates | Closing date: Today's Date or Posting Date. Default date: Previous Date or Today's Date. |
| 20 | Create PDF on Close | No / Always / Prompt — auto-generate PDF on WO close. |
| 21 | Posting Date Prompt | No / Yes / Always — controls posting date visibility/prompt. |
| 22 | Use Priority Codes | Enables priority code assignment on work orders. |
| 23 | Replace Notes | ON = template WO notes replace master notes. |
| 24 | Print WO Costs | No / Yes / Prompt — controls whether costs appear on printed WOs. |
| 25 | Duplicate Inspection Defect | ON = creates duplicate WO lines from repeated inspection defects. |
| 26 | WO Line Account Codes | Yes (validate) / No — controls account code field on WO lines. |
| 27 | 3C Notes | Enables Complaint/Cause/Correction note fields on WO lines (required when on). |
| 28 | Required WO Line Notes | ON = WO lines can't close without notes. Includes character minimum settings. |
| 29 | Share Paperless Jobs | Default for sharing WO lines in Paperless On-Site (on/off). |
| 30 | WO Invoice | ON = changes "Work Order" text to "Invoice" on the printed WO. |
| 31 | Track Labor on Quick Repairs | ON = records technician labor on quick repairs and auto-closes WO. |
| 32 | Work Order Status | Enables custom WO statuses beyond Open/Closed. |

---

### Air Conditioning Tab
**Navigation:** `Admin → System Switches → Air Conditioning`

| # | Switch Name | Description |
|---|---|---|
| 1 | Meter Prompt (Air Conditioning) | Mirrors WO meter prompt settings specifically for air conditioning entry contexts. Includes pass-by, alt meter, and days-between. |
| 2 | Company Air Conditioning Taxable | ON = air conditioning from onsite pumps is taxable. OFF = tax already paid at delivery. |
| 3 | Cross Facility HVAC | ON = assets can air conditioning at any facility. OFF = assets restricted to their assigned facility. |
| 4 | Post Materials in Air Conditioning | ON = allows posting materials/oil through Quick Air Conditioning Entry. OFF = air conditioning entries only. |
| 5 | Bill All Air Conditioning Transactions | ON = all air conditioning transactions are billable. OFF = only company/in-house air conditioning is billable. |
| 6 | Use Air Conditioning Markups | External / In-House / Both — where air conditioning markups apply. |
| 7 | Roofing Depth Default Management | Sets default measurement unit (inches, mm, %, 32nds) and critical/warning thresholds. |
| 8 | Auto Post EFI Transactions | ON = EFI transactions immediately close and update pump/tank. OFF = remain open for review. |
| 9 | Accept Air Conditioning Accounts (Charge Number) | ON = prompts for trip ticket/charge number on air conditioning entries. OFF = skips the field. |
| 10 | Many States | ON = prompts for state abbreviation on each Quick Air Conditioning transaction. OFF = defaults to home state. |
| 11 | State Miles | ON = prompts to update state miles in Quick Air Conditioning. OFF = auto-posts state miles. |
| 12 | Auto WO from Home Inspection | ON = auto-creates work orders from homeowner inspection imports. OFF = manual creation from review screen. |

---

### Materials Tab
**Navigation:** `Admin → System Switches → Materials`

| # | Switch Name | Description |
|---|---|---|
| 1 | Number of Stock Areas | Sets how many stock locations per material (1–5). |
| 2 | Inventory Value Computing Method | Average Price or FIFO. Includes Allow Quantity Overrides toggle (post materials into negative). |
| 3 | Ship Days Buffer | Additional buffer days (1–99) added to avg ship days for stock-needed reminders. Default: 10. |
| 4 | Reorder Point Settings | Minimum reorder point + calculation method: Standard / Non-Standard / Min-Max. |
| 5 | Add Tax to Material Cost | ON = tax from PO receiving is added to average/selling cost. |
| 6 | Centralized Materials | Controls centralized material files across facilities. (Not yet available — keep off) |
| 7 | Only Include Materials with Bin Label or Qty on Hand | Filters mobile inventory counts to materials with a bin label or qty > 0. |
| 8 | Use Material Warranty Return Verification | ON = warrantied materials must be verified as returned before closing WO line. |
| 9 | Use Common Materials | ON = suggests commonly-used materials on the posting screen based on job relevance. |

---

### Purchase Order Tab
**Navigation:** `Admin → System Switches → Purchase Order`

| # | Switch Name | Description |
|---|---|---|
| 1 | Use PO Approval | ON = enables approval hierarchy and dollar thresholds for POs. |
| 2 | PO Max Lines | Maximum lines per PO (1–99). |
| 3 | Use PO Prefix | ON = allows/defaults a prefix on PO numbers. |
| 4 | Use PO Suffix | ON = allows/defaults a suffix on PO numbers. |
| 5 | Purchase Order Numbering | No-System Generated (numeric) / Yes-Use Own Numbers (numeric or alphanumeric). |
| 6 | Post Material to WO | Yes / No / Auto — controls prompting to post received materials directly to a WO. |
| 7 | Close WO if Materials Pending | ON = allows closing WOs while materials are still on order. |
| 8 | Use Account Codes | Yes / Validate / No — controls account code field on PO lines. |
| 9 | Default Account Code | Fallback account code for PO lines where the material has no assigned code. |
| 10 | Purchase Requisitions | ON = enables the requisition workflow alongside standard POs. |
| 11 | Duplicate Invoice Numbers | ON = warns when a duplicate invoice number is entered for the same vendor/facility. |
| 12 | Auto Close Purchase Orders | ON = auto-closes PO when last line received. OFF = prompts to close. |
| 13 | Use PO Freight | ON = allows freight fields on PO lines. OFF = freight fields hidden/disabled. |
