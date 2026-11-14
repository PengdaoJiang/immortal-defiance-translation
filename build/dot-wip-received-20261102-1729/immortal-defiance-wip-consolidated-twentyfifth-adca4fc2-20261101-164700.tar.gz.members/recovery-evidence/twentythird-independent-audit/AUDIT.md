# Independent technical audit: standalone23 candidate

## Verdict

**PASS for the locked preparation/runtime candidate, conditional on root-only execution gates. This is not a completed standalone23 backup.** No runtime blocker was found. The exact frozen runtime source locks are in `APPROVED-CANDIDATE-LOCKS.json`. A metadata-only provenance wording ambiguity is recorded below; no candidate or live collector was edited by this auditor.

### Actual independently performed checks

- Reproduced **39 small fixture + 4 production-threshold metadata + 5 preflight AST cases: 48 PASS**. Production policy remains 32 MiB inclusive split threshold and 16 MiB ordered binary parts. No actual 32 MiB test payload was created.
- All 34 entries of candidate SHA256SUMS verified. Four whole core programs equal predecessor22 after only disclosed round/name/count substitutions. Transport and separate old-input preservation auditor are byte-identical to predecessor22.
- Fresh read-only bindings/scope check verified exactly standalone22 plus eight ordered actual deltas, their whole hashes, manifest lineage/logical locator, and receipt locks: **12,069 old member instances; 12,022 paths; 47 historical same-path destinations; zero collisions; 126 historical Git references**.
- Separately rehashed all **12,069 actual old archive member instances**, not just their metadata. Separately read all **126 historical commit/path bodies** and checked blob OID, size, SHA256 and ancestry to observed HEAD. Original archives and Git data were not modified.
- Exact candidate preservation loops passed nine-version tiny fixtures. A deliberately self-consistent omitted historical byte version was rejected by the independent old-input authority audit.
- Pure WIP fixture recovery passed while every recorded old-archive path was unavailable. Required old WIP base is null, deltas empty, and external old WIP reads zero. Historical references are read at their original commit, including a path deleted at TARGET.
- **14 extra malformed extraction/dependency/manifest-lock cases rejected:** parent/absolute/dot/empty-component paths, symlink, hardlink, directory, duplicate/unlisted member, wrong member size/hash, old-base dependency, wrong embedded manifest lock. No escape file or success report was created.
- Exact candidate thin-pack/import/header/target/isolation AST recovered a tiny original full bundle plus exactly one cumulative into **two new empty bares** (local and simulated downloaded-only cumulative). Raw simulated downloaded bytes match; baseline tag, historical deleted blob, fsck, no alternates/remotes/shallow/hardlinked objects passed. These are bounded synthetic checks, **not actual remote proof or production Git/LFS recovery**.
- Current live collector authority remained `[historical staging path omitted]`, not the archived reference. Inherited old21/old22/current-reference function AST and scope subsets passed, including original repo `review-1619-artifacts/C.md` and distinct new workspace `review-1619-p2` root. Current selected files all pass the live allowed-source guard. No preparation/audit fixture forest, broad `[historical staging path omitted]`, workspace root or backup root is selected.
- Fresh post-cleanup capacity observation: **5,325,819,904 B available vs 3,618,919,898 B planning budget: planning PASS**. All four removed standalone22 proof-copy paths correctly use the exact locked historical measurements solely as capacity budget. No dependency on those deleted copies is introduced; no verification/isolation requirement is weakened. This auditor performed no deletion.

`BINDINGS-SCOPE.json` observed 10,703 selected paths; a later `SCOPE.json` observed 10,719 with the same live script hash as literary files continued to arrive. Neither observation is a fixed execution inventory or formal checkpoint. Root must use the actual then-current selector and fresh freeze, not either stale count/reference.

## Exact boundaries and remaining requirements

The candidate pending boundary has null target/tree/counts. Observed HEAD `67cc213da578c41b1b8d91717cf426f8499423e3` and tree are provenance only. No fabricated target or actual backup completion is claimed.

Root must still:

1. Review/add only compact exact candidate/audit evidence to the then-current live collector. Never overwrite that collector with the archived reference. Fix actual current target/tree/counts in a new explicit boundary file; validate all five matching arguments. Hold HEAD through capture.
2. Refresh capacity, freeze actual collector SHA after exact additions, and recheck scope/locks. Growing literary work requires the real live inventory, not stale prep defaults.
3. Build the actual cumulative from original full baseline `e237f01b…` only and actual consolidated WIP from exactly nine authorities. Run actual old-byte preservation audit and unchanged content/history/LFS/fsck verification.
4. Complete **two new empty independent bares and two new pure WIP restores**, first local, then remote-only. Use original full + one new cumulative only; no active objects/alternates/hardlinks/old Git increments or WIP chain supplementation.
5. Raw-download size/hash/byte-compare every actual remote transport binary and completed manifest; reconstruct only from downloaded declared parts. Retain original whole archives and unique evidence. Update rolling defaults only after all actual proof and accurate final receipt pass; do not reinstall stale standalone22/reference defaults.

Actual builds, large restores, remote upload/raw checks, final receipt and default switch were **not performed** by this audit. No cleanup beyond root's separately authorized/verified round is authorized here.

## Provenance wording observation

Candidate `SOURCE-CAPTURE.json` and archived snapshot correctly lock immutable copy-time **71,873 B / `aca45c56440ab7606d2f67aa88c51603351edd2bf532b9e4868facfe3c75c980`**. `SOURCE-PROVENANCE.json` snapshot row lists later live observation **72,271 B / `a76329ea9cb9b249f652da16c9a6b215cebf12da00b48349b14811f5663c48f5`**, but its `source_capture_state` wording calls this a copy-time lock. These must not be confused. Recommend labeling the former as capture and the latter as later observation. Runtime scope/binding tests correctly distinguish them; this is metadata-only, not a restore defect. Any candidate metadata revision needs fresh exact locks, not deployment of its reference collector.

## Harness and artifact confinement

Exact retained test functions were called with tiny fixtures under this audit directory instead of the author's prep. The two exact preflight `main` ASTs changed **only the report-output parent guard** from prep to this audit directory; no validation or production logic changed. Capacity used exact imported `observe()`. See `HARNESS-NOTE.json`.

Only `ROOT-ALLOWLIST.json`'s exact compact files are proposed for recovery evidence. Fixture trees and logs are deliberately not proposed. All actual writes were small auditor-owned artifacts under `audit-twenty-third-backup`; no candidate/live collector/formal repository source, original archive, permission or remote state was changed.
