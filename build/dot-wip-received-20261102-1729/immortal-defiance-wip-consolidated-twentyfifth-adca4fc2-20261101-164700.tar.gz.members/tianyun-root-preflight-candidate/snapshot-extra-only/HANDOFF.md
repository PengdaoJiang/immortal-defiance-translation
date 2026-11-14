# Snapshot EXTRA — smallest candidate

Candidate only, task `/root/verify_tianyun_successor`.
The actual `[historical staging path omitted]` was neither edited nor executed.

Baseline: 8059 B,
`1566F3C0D97708C36E50691D0D583A9943BB7607E1A34704C9CBCE3D2F89D256`.

The **only** proposed edit appends the exact directory name
`tianyun-root-preflight-candidate` to `EXTRA`. Its existing recursive `rglob`
already includes this directory's necessary nested evidence and this
`snapshot-extra-only` subdirectory, so no other directory or wildcard is added.
No entire-shared/parent selection, prior-scope expansion, filtering change,
rolling-policy change, base-chain fallback, or backup is performed.

The current tenth standalone base path, Drive ID and hash are unchanged, as are
all prior selectors, stable-read checks, archive/member/hash logic, defaults and
CLI. The complete AST is identical after removing that one tuple member; the
complete bytes differ only by that exact insertion.

Seven tests pass. Inventory tests use temporary files inside this candidate
directory and a stub that never runs Git; they verify exact added descendants,
preservation of prior selected paths, exclusion of unrelated siblings, and
unchanged selection when the new directory is absent. No real source inventory,
archive read, snapshot creation, upload or formal-tool change occurs.

Run: `PYTHONDONTWRITEBYTECODE=1 python -m unittest -v test_snapshot_extra.py`.
See `snapshot-extra.patch`, `tests.log`, and `verification.json` for root review.
