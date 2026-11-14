# Exact source-preserving M1 technical core, version 2

This is an isolated review artifact. It does not modify the formal repository, create literary decisions, or grant M6/M7 access.

## Proven boundaries

- Exact actual new P/C/A 4101/4102/4103, three source anchors, six signed predecessor inputs, all 182 prior batch contracts, all 2093 scopes, and unchanged source are checked.
- Historical eight-patch proof remains mandatory. The three new source issues cannot use it as a replacement for their own actual chain.
- Only the privately issued proof enables unchanged M1 input reconstruction and, after exact assembly, the old registry getter.
- 82 local tests passed. Independent reviewer verified this exact 4E0F5F97 / 2E3C967D code with real sealed proof and 13 failing closed fault injections.
- A prior exact code version FF6D5D09 / DF1A52B1 ran the normal `m1-assemble` CLI to exit 0 in the isolated `integration-new` checkout. Its 2093-row result is CF038D006E8082F345BF359AA8E7A52A04BAC8FAAC5E1BEA42BAC0A6F249E0D6. Those earlier CLI results are not mislabeled as a run of this later source version.
- Complete M2 historical endpoint integration is still unfinished. Two exact historical reader primitives are included, but no complete M2 acceptance claim is made.
- Performance experiments are separate and are not in this patch.

## Reproduction

From `[historical staging path omitted]`:

```sh
git -C immortal-defiance-translation apply --check ../source-successor-tech/frozen-v2-core/m1-preserved-v2-core.patch
cd source-successor-tech/candidate
PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_source_preserved_issue_delta tests.test_source_successor_boundaries tests.test_m2_exact_history_readers tests.test_pipeline_governance_selected tests.test_project_paths
```

The exact independent seal check is `[historical staging path omitted]` and its result is `[historical staging path omitted]`. It uses a separately frozen source snapshot and only reads the actual assembled candidate.

To make another independently writable candidate, use `cp -a --reflink=auto`, never `cp -al`. Choose a fresh destination, then run the checked preparation helper with this exact source directory:

```sh
cp -a --reflink=auto immortal-defiance-translation source-successor-tech/integration-v2-core
python source-successor-tech/prepare_real_candidate.py source-successor-tech/integration-v2-core source-successor-tech/frozen-v2-core/scripts
cd source-successor-tech/integration-v2-core
PYTHONDONTWRITEBYTECODE=1 python scripts/novel_pipeline.py m1-assemble
sha256sum data/alignment/zh-review.tsv
```

Expected final alignment SHA: CF038D006E8082F345BF359AA8E7A52A04BAC8FAAC5E1BEA42BAC0A6F249E0D6. Expected statuses: 2031 approved, 60 unresolvable, 2 repaired. The helper copies the three real frozen receipt rows exactly and changes only the superseded statuses of their actual prior chain. It checks write-through aliases before any write.

No command in this document applies the patch to the formal repository.
