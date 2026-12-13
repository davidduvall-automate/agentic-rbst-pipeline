# User Permissions Reference

## At a Glance

- **Gating label:** `@user-permission`
- **Title Sub Module:** `User Permissions`
- **Mechanism:** Momentum permission codes (verbatim strings, e.g. `materials:update`, `myFeature:view`) held or missing on a user's role. Unlike System Switches (tenant-wide admin toggle) or Enhancement Codes/Feature Flags (tenant-wide entitlement/rollout gates), permissions are **per-user** and vary by which User Group(s) the account belongs to.
- **Total:** No fixed enumerable list — permissions are feature-specific and introduced per pitch (see Reference Data below)

---

## Test Authoring Rules

### Label and Sub Module pairing
Any test case whose behavior is organized around a permission being held vs. missing **must** carry the `@user-permission` label and nest `User Permissions` as the title's Sub Module, under the test's own natural Module Name — so all permission-gated tests can be grouped and re-verified together (see `update-standards/QA-TestCase-Process.md#label-conventions`). The test also still needs its own mandatory Module label (an enhancement-code tag or `@EpicAISystemsCORE`) — see `update-standards/enhancement-codes.md`.

### Identity facts are always Preconditions
A permission held or missing is an **identity fact** about the test's actor. Per `update-standards/QA-TestCase-Process.md` → Preconditions: Field vs. Arrange Steps, identity facts are **always** stated in the Preconditions field and **never** restated as an Arrange/Ensure step — there is no exception for permissions, even though some other unrelated part of the app could technically grant/revoke them. This means:

- A permission-gated test's Step 1 is still plain navigation to the feature screen under test (not to a permissions-admin screen).
- The permission fact ("User lacks `materials:update`") lives in Preconditions.
- The User Group column expresses which role is running the test (the closed enum in `update-standards/QA-TestCase-Process.md#user-group-conventions`) — this is the actor context, separate from the `@user-permission` label, which marks the permission as the **subject** under test. The two can combine freely (e.g. `User Group: Technician` + `@user-permission` on a test proving a Technician without `materials:update` sees a read-only field).

### Which tests qualify
Apply the label when the test exists **because of** a specific permission's held/missing state — e.g. proving a button is hidden, a field is read-only, or an action is rejected specifically due to lacking (or having) a named permission code. Do not apply it to every test that happens to run as a particular User Group; a test using `User Group: Admin` by default (per the DEFAULT RULE) is not automatically a permissions test.

```
✅ Maint. & Repair - User Permissions - Estimate Hours Field Is Read-Only Without Edit Permission   (@user-permission, Preconditions: "User lacks materials:update")
✅ Assets & Homes - User Permissions - Create PM Action Hidden Without Edit Asset Permission      (@user-permission)
❌ Air Conditioning Entry - Facility Field Is Enabled When Switch Is ON                                          (User Group: Admin by default — not a permissions test, no label)
```

---

## Reference Data

### No fixed enumerable list
Unlike `system-switches.md` (74 switches) and `enhancement-codes.md` (96 codes), there is no single authoritative list of all Momentum permission codes in this repo — permissions are feature-specific and introduced per pitch. The source of truth for a given feature's permission codes is that feature's pitch:

- **Section 1 (User Group)** of `update-standards/pitch-template-v2.md` — states the primary/secondary User Group(s) the feature applies to.
- **Section 2b (Permissions)** of the Gating Register in `update-standards/pitch-template-v2.md` — lists every permission code the feature introduces or depends on, verbatim (e.g. `materials:update`), with description, default roles, and whether it already exists in the Momentum permissions enum.

When authoring or auditing a permission-gated test, check the feature's exported pitch/Gating Register (§2b) for the exact permission code and default roles, rather than guessing.
