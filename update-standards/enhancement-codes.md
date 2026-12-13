# Enhancement Codes Reference

## At a Glance

- **Gating label:** `@enhancement-code`
- **Title Sub Module:** `Enhancement Codes`
- **Location:** `additonal-configuration.entity.ts` → `EnhancementIds` enum
- **Mechanism:** Enhancement codes control tenant-level feature availability and are mapped to the `Basic`, `Pro`, and `Enterprise` package tiers. They are synced to `sysregfl` via the additional-tier API.
- **Total:** 96 codes across 5 categories
- **Also the Module label source:** every one of these codes (plus `@EpicAISystemsCORE`) doubles as the closed set for the *mandatory* Module label (v2.6) that every RBST test case carries, independent of whether the code's gated behavior is itself under test — see `update-standards/QA-TestCase-Process.md#label-conventions`.

> **Tier model note:** This replaces the legacy Silver/Gold/Platinum/Diamond/Concierge model. Codes marked "Excluded" are customer-specific, deprecated, or legacy and are managed outside the packaging system. Add-on codes are provisioned independently and unaffected by tier changes.

---

## Test Authoring Rules

- Any test case whose behavior is organized around an Enhancement Code's tier/on-off state **must** carry the `@enhancement-code` label and nest `Enhancement Codes` as the title's Sub Module, under the test's own natural Module Name (e.g. `Air Conditioning Entry - Enhancement Codes - <Outcome>`) — see `update-standards/QA-TestCase-Process.md#label-conventions`. This is separate from — and combines with — the test's own mandatory Module label below.
- A code's tier assignment is tenant-level package configuration, not something a tester can toggle from within EAS — treat it as a **Precondition** (e.g. `"Tenant's package tier has EpicAISystemsSHD OFF."`), never an Arrange step (see `update-standards/QA-TestCase-Process.md` → Preconditions: Field vs. Arrange Steps).
- A code mentioned only incidentally (the tenant happens to have it ON/OFF but the test isn't organized around that fact) does not qualify for the label.

---

## Reference Data

### Tier Features (ON/OFF) — 57 codes
**Mechanism:** Simple on/off toggle per tier. ON = feature accessible; OFF = feature blocked (nav item disabled/hidden, backend enforced).
| # | Code | Feature | Basic | Pro | Enterprise |
|---|---|---|---|---|---|
| 1 | `FLTSUC` | Data Success Scorecard | ON | ON | ON |
| 2 | `STKSAT` | Stakeholder Satisfaction (Data Success sub-feature) | ON | ON | ON |
| 3 | `INTCUL` | Intentional Culture (Data Success sub-feature) | ON | ON | ON |
| 4 | `RSCEFF` | Resource Efficiency (Data Success sub-feature) | ON | ON | ON |
| 5 | `RISKMG` | Risk Management (Data Success sub-feature) | ON | ON | ON |
| 6 | `EpicAISystemsAST` | Home Management | ON | ON | ON |
| 7 | `EpicAISystemsWOR` | Work Order Management | ON | ON | ON |
| 8 | `EpicAISystemsPUR` | Purchase Orders | ON | ON | ON |
| 9 | `EpicAISystemsVEN` | Vendor Management | ON | ON | ON |
| 10 | `EpicAISystemsPRT` | Materials Inventory | ON | ON | ON |
| 11 | `EpicAISystemsBCI` | Materials Barcoding | ON | ON | ON |
| 12 | `EpicAISystemsBCP` | Thermal Barcode Module | ON | ON | ON |
| 13 | `EpicAISystemsIVW` | Attachments / Image Viewer | ON | ON | ON |
| 14 | `EpicAISystemsWAR` | Warranties (Materials and OEM alerts) | ON | ON | ON |
| 15 | `EpicAISystemsEFI` | Air Conditioning/Heat Pump Integration | ON | ON | ON |
| 16 | `EpicAISystemsALE` | EFI Autoloader | ON | ON | ON |
| 17 | `GEOTBT` | Smart Home IoT Integrations (OOTB) | ON | ON | ON |
| 18 | `EpicAISystemsESR` | Scheduled Reporting | ON | ON | ON |
| 19 | `EpicAISystemsREP` | Reports / Crystal Reports | ON | ON | ON |
| 20 | `EpicAISystemsFUE` | Air Conditioning Island Management | ON | ON | ON |
| 21 | `EpicAISystemsBIL` | Billing (Simple in Basic; Standard in Pro; Advanced in Enterprise) | ON | ON | ON |
| 22 | `EpicAISystemsNOT` | Notifications (PM Due only in Basic; full in Pro/Enterprise) | ON | ON | ON |
| 23 | `EpicAISystemsANF` | Advanced Notifications | ON | ON | ON |
| 24 | `EpicAISystemsASM` | Home Status (basic in Basic; custom in Pro/Enterprise) | ON | ON | ON |
| 25 | `EpicAISystemsWOS` | WO Status Tracking (basic in Basic; custom in Pro/Enterprise) | ON | ON | ON |
| 26 | `EpicAISystemsAPI` | API | ON | ON | ON |
| 27 | `EpicAISystemsANA` | Analytics / Qlik | ON | ON | ON |
| 28 | `EpicAISystemsDSH` | Dashboards | ON | ON | ON |
| 29 | `EpicAISystemsINV` | Invoice | ON | ON | ON |
| 30 | `EpicAISystemsDRI` | Homeowner Report | ON | ON | ON |
| 31 | `EpicAISystemsTOL` | Tool Checkout | ON | ON | ON |
| 32 | `EpicAISystemsQPO` | Quick Purchase Orders | ON | ON | ON |
| 33 | `EpicAISystemsPST` | Post-WO Supplies and Taxes | ON | ON | ON |
| 34 | `EpicAISystemsGAF` | Grid Advanced Features | ON | ON | ON |
| 35 | `USRIMP` | User Import | ON | ON | ON |
| 36 | `EpicAISystemsCDB` | Configuration Dashboard | ON | ON | ON |
| 37 | `EpicAISystemsORG` | Organization (infrastructure) | ON | ON | ON |
| 38 | `EpicAISystemsADM` | Admin (infrastructure) | ON | ON | ON |
| 39 | `INTEGS` | General Integrations | ON | ON | ON |
| 40 | `EpicAISystemsTWO` | Tricode Work Order | ON | ON | ON |
| 41 | `3CNOTE` | 3C Note | ON | ON | ON |
| 42 | `EpicAISystemsUCR` | Employee Management (certificates/expirations) | OFF | ON | ON |
| 43 | `EpicAISystemsWAC` | Automatic Warranty Claims | OFF | ON | ON |
| 44 | `EpicAISystemsPDV` | Home Inspection Integrations (OOTB) | OFF | ON | ON |
| 45 | `EpicAISystemsPAP` | On-Site Management (Paperless On-Site) | OFF | ON | ON |
| 46 | `EpicAISystemsPIN` | Contractor Inspections | OFF | ON | ON |
| 47 | `EpicAISystemsPSI` | Plumbing Position Inspections | OFF | ON | ON |
| 48 | `ADVPOS` | Automatic PO Creation | OFF | ON | ON |
| 49 | `EpicAISystemsPUA` | PO Approval Process | OFF | ON | ON |
| 50 | `EpicAISystemsSRT` | Standard Repair Time (SRT) | OFF | ON | ON |
| 51 | `EpicAISystemsSER` | Service Requests Portal | OFF | ON | ON |
| 52 | `EpicAISystemsRCL` | Campaign Management / Automated Recalls | OFF | ON | ON |
| 53 | `EpicAISystemsSHD` | On-Site Scheduler | OFF | OFF | ON |
| 54 | `EpicAISystemsAXD` | Repair Module | OFF | OFF | ON |
| 55 | `EpicAISystemsZON` | Zone Maintenance | OFF | OFF | ON |
| 56 | `EpicAISystemsCNM` | Custom Navigation Menu | OFF | OFF | ON |
| 57 | `EpicAISystemsZRF` | Facility Hierarchy | OFF | OFF | ON |

---
### Limit-Based Features — 3 codes
**Mechanism:** Enabled at all tiers but with quantity caps. New logic required to count resources per tenant and enforce caps on creation.
| # | Code | Feature | Basic | Pro | Enterprise |
|---|---|---|---|---|---|
| 58 | `EpicAISystemsWMT` | Workflows | 1 | 5 | Unlimited |
| 59 | `EpicAISystemsCUG` | Custom User Groups | 2 | 5 | Unlimited |
| 60 | `EpicAISystemsCCF` | Custom Fields | OFF | 100 | Unlimited |

---
### Add-Ons — 16 codes
**Mechanism:** Provisioned independently. Not included in any base tier. Not affected by tier changes.
| # | Code | Feature | Notes |
|---|---|---|---|
| 61 | `GPSIST` | Smart Home IoT (GPS Insight resale) | |
| 62 | `EpicAISystemsMP1` | Service Pool | |
| 63 | `EpicAISystemsALF` | Service Pool Auto Late Fee | Sub-feature of Service Pool |
| 64 | `EpicAISystemsEQU` | Equipment | |
| 65 | `EpicAISystemsEQT` | Equipment Tracking Mobile | Sub-feature of Equipment |
| 66 | `EpicAISystemsTIR` | Plumbing Management | |
| 67 | `EpicAISystemsFRM` | Custom Forms | Included in Enterprise |
| 68 | `EpicAISystemsINS` | EpicAISystems Inspect | Included in Enterprise |
| 69 | `EpicAISystemsSUB` | Sublet Invoice Capture | High limits in Enterprise |
| 70 | `EpicAISystemsVLO` | Home Location | |
| 71 | `EpicAISystemsRDC` | Emergency Dispatch | |
| 72 | `PPLNET` | PeopleNet Integration | |
| 73 | `EpicAISystemsLME` | McLeod Loadmaster Interface | |
| 74 | `EpicAISystemsLMA` | McLeod Loadmaster Advanced | |
| 75 | `EpicAISystemsCLV` | Clever Devices DTC | |
| 76 | `NAPAPT` | NAPA IBS | |

---
### Excluded from Packaging — 19 codes
**Mechanism:** Customer-specific, deprecated, or legacy. Managed outside the packaging system.
| # | Code | Reason |
|---|---|---|
| 77 | `VT0001` | Veolia customer-specific |
| 78 | `FBACCT` | Fay block accounting |
| 79 | `WCFLUP` | WC flup |
| 80 | `WASTEC` | Waste tech |
| 81 | `VAN001` | Home appreciation |
| 82 | `COWLIT` | Cowlitz revenue |
| 83 | `VEGACC` | Vegas accounting |
| 84 | `GRNGR1` | Custom work |
| 85 | `EpicAISystemsCBS` | Community bus / Sage |
| 86 | `VTODDO` | Legacy date out |
| 87 | `PMLTST` | Legacy PM test flag |
| 88 | `FIN008` | Legacy PM update once |
| 89 | `EpicAISystemsVCF` | Deprecated (replaced by `EpicAISystemsCCF`) |
| 90 | `EpicAISystemsDBE` | Email dashboard (internal) |
| 91 | `EpicAISystemsLRT` | Dashboard alerts (internal) |
| 92 | `EpicAISystemsKPI` | KPIs (internal) |
| 93 | `EpicAISystemsGID` | EpicAISystems Guides (internal) |
| 94 | `EpicAISystemsHLP` | Best practices (internal) |
| 95 | `EpicAISystemsMSG` | EpicAISystems Messenger (internal) |

---
### Recently Added — 1 code
**Mechanism:** Newly introduced; official tier/category classification pending.
| # | Code | Feature | Notes |
|---|---|---|---|
| 96 | `EpicAISystemsAI` | AI Agent features (AI automation) | Added 2026-08 for EAS-3315 (Agent Operations); reused for other AI-agent feature areas (e.g. EAS-3288 AI Reporting Agent) — tier classification TBD |

---
### Nav Item → Enhancement Code Mapping
**Purpose:** Shows which enhancement code gates each EAS navigation item.
| Nav Item | Enhancement Code |
|---|---|
| Home | _(none)_ |
| Data Success | `FLTSUC` |
| Stakeholder Satisfaction | `STKSAT` |
| Intentional Culture | `INTCUL` |
| Resource Efficiency | `RSCEFF` |
| Risk Management | `RISKMG` |
| Dashboard | `EpicAISystemsDSH` |
| Reports | `EpicAISystemsREP` |
| Assets | `EpicAISystemsAST` |
| Class | `EpicAISystemsAST` |
| Status | `EpicAISystemsAST` |
| Asset Settings | `EpicAISystemsAST` |
| Equipment | `EpicAISystemsEQU` |
| Work Orders | `EpicAISystemsWOR` |
| Work Order Templates | `EpicAISystemsWOR` |
| Ready for Review | `EpicAISystemsWOR` |
| Planned Work Maintenance | `EpicAISystemsWOR` |
| PM's Due | `EpicAISystemsAST` |
| My Work | `EpicAISystemsPAP` |
| On-Site Activity | `EpicAISystemsPAP` |
| Assign Jobs | `EpicAISystemsPAP` |
| On-Site Scheduler | `EpicAISystemsSHD` |
| Kiosk Mode | `EpicAISystemsPAP` |
| Maint & Rep Settings | `EpicAISystemsWOR` |
| DVIRs | `EpicAISystemsDRI` |
| Inspection Templates | `EpicAISystemsPIN` |
| Repair Maintenance | `EpicAISystemsAXD` |
| Repair Forms | `EpicAISystemsAXD` |
| Service Request Queue | `EpicAISystemsSER` |
| Materials | `EpicAISystemsPRT` |
| Tag Queue | `EpicAISystemsPRT` |
| Material Request | `EpicAISystemsPRT` |
| POs | `EpicAISystemsPUR` |
| PO Approvals | `EpicAISystemsPUA` |
| Vendor | `EpicAISystemsVEN` |
| Warranty Claims | `EpicAISystemsWAR` |
| Material Mang Settings | `EpicAISystemsPRT` |
| Tools Management | `EpicAISystemsTOL` |
| Check Out | `EpicAISystemsTOL` |
| Check In | `EpicAISystemsTOL` |
| Air Conditioning Entry | `EpicAISystemsFUE` |
| Load EFI | `EpicAISystemsEFI` |
| Review Exceptions | `EpicAISystemsEFI` |
| EFI History | `EpicAISystemsEFI` |
| Air Conditioning Settings | `EpicAISystemsFUE` |
| Reservations | `EpicAISystemsMP1` |
| Service Pool Assets | `EpicAISystemsMP1` |
| Service Pool Settings | `EpicAISystemsMP1` |
| Customers | `EpicAISystemsORG` |
| Departments | `EpicAISystemsORG` |
| Facilities | `EpicAISystemsORG` |
| Contacts | `EpicAISystemsORG` |
| Admin | `EpicAISystemsADM` |
| Users | `EpicAISystemsADM` |
| Company Info | `EpicAISystemsADM` |
| User Groups | `EpicAISystemsADM` |
| Integrations | `INTEGS` |
| API Keys | `EpicAISystemsAPI` |

> **Runtime Feature Flags moved:** EAS's Unleash runtime feature flags are no longer duplicated here — see `update-standards/feature-flags.md` for the authoritative list.
