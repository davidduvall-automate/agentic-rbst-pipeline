# Feature Flags Reference

## At a Glance

- **Gating label:** `@feature-flag`
- **Title Sub Module:** `Feature Flags`
- **Mechanism:** [Unleash](https://www.getunleash.io/) runtime feature flags — development/rollout toggles, separate from Enhancement Codes (tenant-tier entitlements). Gate features during development/rollout and are typically removed once a feature is fully shipped.
- **Total:** 2 flags

---

## Test Authoring Rules

- Any test case whose behavior is organized around a flag's on/off state **must** carry the `@feature-flag` label and nest `Feature Flags` as the title's Sub Module, under the test's own natural Module Name — so all flag-gated tests can be grouped and re-verified together when a flag's state changes (see `update-standards/QA-TestCase-Process.md#label-conventions`). The test also still needs its own mandatory Module label (an enhancement-code tag or `@EpicAISystemsCORE`) — see `update-standards/enhancement-codes.md`.
- Unlike System Switches, flags are dev/ops-controlled and cannot be toggled by a tester in-app — treat the flag's state as a **Precondition**, never a step (see `update-standards/QA-TestCase-Process.md` → Preconditions: Field vs. Arrange Steps).

---

## Reference Data

| # | Flag | Git Date | Usages | Status |
|---|---|---|---|---|
| 1 | `sampleFlag` | 11/17/2025 | 0 | keep |
| 2 | `isBetaType` | 6/22/2026 | 1 | keep |

