# Narrow execution-allowlist successor audit: PASS

Root may rerun the **real unchanged fail-fast preflight and capacity gates**, then execute the previously audited candidate only if those gates pass. This is not a gate bypass, completed preflight, archive or backup claim.

Actual scope is **18 original exact entries + 3 literal paths = 21**, not 21 old entries plus three. Every old key/value remains identical. The only additions under `twenty-third-backup-prep/` are:

- `ROOT-EXECUTION-BOUNDARY.json`
- `CHECK-root-20261101-104600.json`
- `CAPACITY-root-20261101-104600.json`

No wildcard, recursive directory, fourth report, fixture or temporary-tree permission was added. Both root-generated reports were absent at this audit; this auditor did not create them.

The exact old **3,587 B / `96232ada558004c8aec2a823f424c9616f21b99f9983862f5c1c8199b53f403a`** allowlist remains in `ROOT-ALLOWLIST.before-root-execution-20261101-104600.json` and is newly locked. Removing only the three literal additions and successor metadata from the new JSON reconstructs that old file **byte-for-byte**.

New candidate locks independently verified:

- `ROOT-ALLOWLIST.json`: **5,412 B**, SHA256 `9673b4513f2228646dc927a85c4f9c0df1ef309d55bf0cb228d360ef6e3f6a88`.
- `SHA256SUMS.json`: **6,143 B**, SHA256 `3c68e44d7563e15a06a75f8d8d9a9684f80804c9dcfa7488f215335b82ee2007`.
- All **35** entries verified. The previous SHA256SUMS is exactly reconstructible by reverting only the allowlist lock and removing the old-copy lock. Runtime functions, README, inputs and prior test evidence remain unchanged; no 48-case or 12,069-member rerun was necessary.

Six bounded tests executed the **unchanged exact gate assertions**: old map rejects the boundary; new map accepts only the three literals/all retained entries; a fourth unapproved file still fails; exact fixed boundary passes and mismatched draft count fails.

Read-only boundary lock matches root's fixed `cc181ec4c5e51e08f30a706c3d78d85c0277479a` / tree `3d462b48c2d0dba867b3d605c7d5ff86300cbb69`, counts **1655 / 96625 / 11**. This narrow audit verifies those declared boundary bytes, not a substitute for root's real HEAD/tree/count/content gates.

Use `APPROVED-CANDIDATE-LOCKS-execution.json`, `EXECUTION-ROOT-ALLOWLIST.json` and `EXECUTION-SHA256SUMS.json` as the latest exact audit locks/proposal. Earlier observations remain historical. Root must freeze the actual current live collector after exact additions, rerun both real gates, and complete all local/remote restore and raw-byte proof from `FINAL-AUDIT.md` before switching defaults.
