# Verified private standalone recovery 23
Formal target: cc181ec4c5e51e08f30a706c3d78d85c0277479a
Formal tree: 3d462b48c2d0dba867b3d605c7d5ff86300cbb69
1655 complete draft units / 96625 source paragraphs. 11/14 M5 packages produced; translations remain draft, not accepted. M5 unfinished; M6/M7 not started.
Stamp 20261101-104600 is the chosen artifact label, not capture time. Actual collection 2026-11-01T10:51:34.068900+00:00; per-file capture 10:51:38.438620–10:51:50.071233 UTC. Per-file stable snapshot, not global atomic instant. Terminal changed/unstable/vanished lists empty. Later work is not claimed at this formal checkpoint.
## Exact recoverable files
Original complete baseline e237f01bb8ce60911514b29dbae5487f9e495177 remains required:
immortal-defiance-e237f01b.bundle SHA256 50f060b2e0332cfaec3a6fa23fa301a57db4daa369f8597b982407ff3f5240fe, 1098196619 bytes.
Historical LFS archive SHA256 22d127301f236b7a9821170f5ab7c67d182d2bbf1a3a267186d6e2aa3d3d837b; all three exact LFS members rehashed in both verifications, no LFS checkout performed.
New cumulative Git, only TARGET minus that original baseline:
immortal-defiance-cumulative-e237f01b-twentythird-20261101-104600.bundle
31148219 bytes; SHA256 b4721feacbbe72203b3af7028f74689e3098fe441e36423172e08f4de0ad94e8
Drive archive: private-drive-8a14ededebf99f8b83
Optional completed transport manifest: 1326 bytes; SHA256 e0f92fda22d8c593bee56ea5335c788333d7dae3a40bfe8084a554e390f02332
Drive cumulative manifest: 1NYElC-gISER6ChRWqTS4mruy1kwyk5v0

Standalone WIP whole:
immortal-defiance-wip-consolidated-twentythird-cc181ec4-20261101-104600.tar.gz
64393136 bytes; SHA256 6bb9f7aad886c365fbacd9da5053cf04184d9e9f662e92642abb13f1e9c5291b
Whole is transported as four ordered binary parts; a part is NOT an independent archive.
Completed logical manifest: 2241 bytes; SHA256 bc385097146c7302b0c236bc3557322345d7854576dd1b13ee6c4db7da7e5e6e
Drive logical WIP base: private-drive-ab2ab1e22ff3571e67
Part 1: 16777216 bytes; SHA256 9f29e222893ebad0b8619be8c858079238acfe4812cbff3a290a6221f6cc3f2d; Drive private-drive-d4e5223ad1da6a569c
Part 2: 16777216 bytes; SHA256 ed3cbbd4726267bed74d34f8d9567b21b1165d88b7b22cdd12002773e2a18ff4; Drive private-drive-00cf81f361af976075
Part 3: 16777216 bytes; SHA256 6fc93d827ab58c1f910f27022391bcb77d93e100499d0315311689743d426e1c; Drive private-drive-9d2f567d99a0aab8e6
Part 4: 14061488 bytes; SHA256 84bd3e95a2647944f175ecda652ba364ad291026f8d47adc026d2b728a18247e; Drive private-drive-e4d65964384ca6f7ca

## Actual verification completed
Every Git/part binary was uploaded, fetched raw, downloaded, byte-compared to the local transport file and copied from the downloaded material into a new download-only directory. Both completed manifests were uploaded and fetched raw, then byte-compared; no uncertain upload was blindly retried.
Remote-only ordered assembly verified all parts and reconstructed whole archive hash/length. The new remote-only directory did not receive the local original WIP whole.
Two separate NEW empty bare repositories restored only original full baseline + one new cumulative (local, then reassembled remote cumulative). Each verified exact HEAD/tree/tag/history, all draft source bindings/counts and package states, historical selected records, all three historical LFS members, full fsck, no alternates/hardlinks/shallow state/active-repository object source.
Two separate pure WIP expansions (local whole, then remote-only reconstructed whole) each wrote/read/rehashed 12353 regular data members /263545447 data bytes plus manifest, 144 exact historical Git refs from its independent bare, 60 same-path prior versions, no old WIP archive read.
Separate preservation audit read all nine authoritative standalone22+eight inputs and verified all12069 member byte versions preserved. These old archives are preserved but are NOT new WIP restoration dependencies.
Embedded manifest: 34109222 bytes; SHA256 501187cf32ae1fb0d2e0a9df897b7a53d130db08bfc71c3c488425fb178dbb51.
Default may switch only after this receipt's own upload/raw comparison. New default is standalone23 with zero post23 deltas; never append a ninth post22 delta.
## Technical and operational scope
Independent audit:48 inherited tests,14 adversarial rejections,two tiny isolated cumulative restorations, actual12069 old members/126 inherited historical refs; exact root-execution allowlist successor additionally passed6 original-gate cases. Runtime functions remained unchanged. Root actual fail-fast binding/count/capacity gates passed. An earlier preflight rejected three missing literal allowlist paths before any archive build; original author added only those exact paths, independent audit verified, root then re-ran actual gates. No gate bypass.
User-authorized one-round cleanup removed only independently proven reconstructible restore/test copies, retaining all archives, originals, candidates, scripts and proof. This is unrelated to literary acceptance and does not restore running processes.
No GitHub push, sharing change, desktop wake, or M6/M7. Fixed 08:30 report snapshot remains unchanged.
## Retained local verification records
VERIFY-cumulative-twentythird-20261101-104600.json: 3629 bytes / SHA256 ab5d8feb417ebeb9d56f7f4b989ae44f41a0939b42fe9d8f8e27ff0bd350692a
VERIFY-cumulative-remote-twentythird-20261101-104600.json: 3624 bytes / SHA256 ffb6c0e5c57cb103f7afc0932fd8fb3ed466c0ebcf59e62fece8722f220782f7
VERIFY-wip-twentythird-20261101-104600.json: 2018 bytes / SHA256 676bbe16ae1092435fba9e53c98640c04b6c98f33f1ddb381a237980012945ef
VERIFY-wip-remote-twentythird-20261101-104600.json: 2056 bytes / SHA256 a2befb6950c21e3a978e90b9ef19a8eaf68b722e2e3a3a53d8deb4e66e766f14
AUDIT-wip-old-byte-preservation-twentythird-20261101-104600.json: 664 bytes / SHA256 ef119a723e28704ff5f5fa74e5b57b404bc3442c502f4c1dd4f727c70e37ba8c
