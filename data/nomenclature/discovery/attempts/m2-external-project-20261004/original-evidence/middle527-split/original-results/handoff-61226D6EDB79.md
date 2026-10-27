# F198 payload handoff

Status: complete scoped payload; proposed only. This is not a PROJECT receipt, formal assembly, M2 acceptance, or self-assigned task signature. The host binds this job's real identity from `thread.started`.

## Scope and locks

- Graph: `BE53592BB30930196CC6F097ECD683484485B057A2371384AB028876B6E1EE1D` (`data/nomenclature/discovery/r1-20261004-four-cultural.mechanical-draft.json`).
- Exact inputs: 198 total (177 NOM, 21 TP); groups `M2-SCREEN-F198-0001` through `M2-SCREEN-F198-0198`.
- Four batch counts: alchemy-body=44, artifacts-spells=63, geographic-remaining=27, mythic-remaining=64.
- Positive source-key/input links: 152; new Chinese-origin rows: 135; F198 source rows: 74.
- TP positive links: 18; these remain embedded `external_claims` and create no NOM rows.
- ZHOR IDs: `ZHOR-016752`–`ZHOR-016886`. Source IDs: `SRC-M2-F198-0001`–`SRC-M2-F198-0074`.
- Pipeline: `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`.

## Payload hashes

- `payload/chinese-origins.tsv`: `4E3B3B9B486A3B04AC1D67F14FE11A9A04F6368F51E299F17AEC32AAF4467CB6`
- `payload/sources.tsv`: `EEFCF167AEC468D75DD433D435398509D95ED0D8281F45B65444B0B9467E0A2A`
- `payload/input-dispositions.fragment.json`: `7D7D18D97AB4642D7C147943907540BF2C7E53D93B30FEE10B931AEE5BDE8CC7`

## Validation and limits

The standard `validate_m2_external_screening` accepts the 198-input scoped fixture: `valid=true`, `complete=true`, 198/198 scoped inputs. The full-pool report remains incomplete because the other M2 inputs are outside this job. This validation is mechanical and does not confer literary or M2 acceptance.

The graph's recorded dependency hashes for `data/nomenclature/schema.md`, `scripts/novel_pipeline.py`, and `data/nomenclature/items.tsv` predate current workspace bytes. `payload/input-locks.json` records both sides. The explicitly current pipeline and candidate item/form hashes were separately verified; the graph itself and all four P/C/A artifact locks match exactly.

Each row inherits its original locked P/C/A chain and exact C member line. Positive source facts use the C source record and its actual qualification; original access dates and any source limitations are preserved. A's specific EXT-13 source difference removes the historical Fengshen 43 link and retains the adopted MOE/DaoInfo evidence. S28 is registered as a Chinese scripture edition, not a critical edition. C25 is an institutional museum record, not treated as peer-reviewed research. Withdrawals, comparisons and screening-only rows have no positive claim chain.

No external research, English candidate, formal receipt, or mainline write occurred. See `payload/coverage.json`, `payload/source-coverage.json`, `payload/input-locks.json`, and the two validation reports for row-level provenance.
