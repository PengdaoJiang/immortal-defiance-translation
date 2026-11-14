# Twentyfirst recovery candidate — independent technical audit

Auditor: `/root/audit_twentyfirst_backup_candidate`, 2026-10-31 UTC.

**PASS, bounded preparation only. Not actual backup completion.** Fixed formal
HEAD `9535519f4662a8b0ed9fc13d52676fdba4ee27c0`, tree
`c07c9db12976d9fb1e5527257589effef9e70cff`: 1587 draft paths / 92846
pinned-index source paragraphs / 10 of 14 produced packages. Later working-tree
drafts do not change these counts. M5 remains incomplete; M6 is not started.

## Independently established

- Recomputed all 19 preparation locks and every source-provenance lock. The four
  builders/verifiers are complete twentieth successors with round-label changes
  only. Transport and old-byte auditor are identical; tests change only labels
  and current/prior source bindings. Reproduced the entire consolidated diff.
  Metadata-checker changes remain metadata-only. All Python sources compile.
- Compared the complete snapshot evolution too: all functions and all top-level
  AST outside five scope/default assignments are unchanged. All 40 older roots
  and 123 older exact files survive in the immutable reference; its seven added
  roots, 26 prior-proof files and twentieth-base defaults are explicit.
- Actual snapshot at observation: 41858 B /
  `c9fdc255c7d64d2a9383964463210ecae1e96bee7500ad5d5eca8e4407c8c9f1`.
  All reference roots/files and every function survive. Root's later reviewed
  exact additions are only `review-1589-guixu`, `review-1597-1598-surfaces`, and
  `review-1594-mother`: 50 roots total. All then-observed regular files were
  selected; 9196 selected paths is a bounded observation, not a capture ceiling
  or globally atomic instant. No inherited cache or recovery scope was removed.
- Rehashed all nine local whole inputs: twentieth standalone plus ordered
  1716/1726/1745/1803/1823/1840/1901/1937 deltas. Actual ordered parent/archive,
  logical-manifest/part-ID distinction, receipts and formal ancestry match.
  Preservation plan: 10545 member instances / 10474 paths / 10545 distinct
  path-hash versions / 71 additional prior destinations / 90 historical Git
  references / zero collisions. This is not the future post-build byte audit.
- Ran **36/36** cases independently in new sibling scratch
  `twentyfirst-audit-fixtures-20261031-195100`: 15 transport and 21 Git,
  byte-preservation and deployment cases. Exactly 32MiB and larger inputs restore
  from ordered 16MiB parts without the original whole in the download directory;
  malformed/damaged/missing parts, overwrites, logical-ID errors and deliberately
  omitted old versions are rejected. Pure WIP restoration succeeds with old input
  paths unavailable and reads exact historical commits, not TARGET substitutes.
- Note-assembly audit is inherited, not reopened: its manifest lock and all 49
  current input size/hash/mtime locks matched before and after this audit. Its
  existing 218 tests were not repeated. Current hashes of exactly `AUDIT.md`,
  `audit.py`, `audit-results.json`, `input-manifest.json`, and
  `legacy-checker-268D801F.py` are recorded in the independent results.

## Root-only execution and exact scope

Retain only the 13 proposed compact prep files, the seven exact runtime sources,
these six audit files, and the five named note-audit files, through their exact
allowlists. Do not scan prep/audit/fixture/cache trees. Existing inherited scope
stays untouched. Append reviewed exact additions to the **then-current** actual
snapshot and pin its new SHA; never deploy the immutable reference or roll scope
back. Preserve later separately reviewed exact additions as well.

Actual execution must still establish original full/LFS plus a single new
cumulative in a new empty isolated bare; pure standalone WIP recovery with zero
old-archive reads; the separate nine-authority all-old-byte audit; remote raw
checks; parts-only reconstruction and independent recovery; and the final
accurate receipt before changing defaults. Old inputs are preservation-audit
authority, never restore fallbacks. Do not create a ninth old-chain delta.

The inherited stable-read/terminal-inventory contract records unstable, vanished
and changed-after files explicitly; it is not globally atomic. Restore only to
new isolated destinations, never over an active repository. Preserve failure
remnants and old backups. No backup was built/uploaded/restored here, and no
snapshot/default/project/index/ref/commit, old evidence, shared permission,
literary acceptance, helper, desktop state, or M6/M7 was changed. Root-supplied
prior remote evidence is trusted history, not independently repeated proof.

`AUDIT-SHA256SUMS.json` content-locks the other five exact audit files (self
excluded). Fixtures are separate local evidence and are not deliverables.
