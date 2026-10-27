# Staging retirement completion

status: completed
completed_at: 2026-08-27

The active `data/nomenclature/staging/` and `data/editorial/staging/` trees have been retired. Their recoverable byte copies remain under ignored `build/retired-staging-20260827/`; no formal receipt output points there, and pipeline defaults now use `build/staging/` for future disposable candidates.

The M3 integrity chain cites the former path `data/nomenclature/staging/m3-adjudication-synthesis.py` as evidence of automatic acceptance. That locked dossier is not rewritten. The exact cited script is preserved at:

- `data/editorial/history/integrity-reopen-20260827/m3-adjudication-synthesis.historical.py`
- SHA-256: `0BA655FBDF292F9D6634A39A343166E835C4A214B6D5332DC784421829E2F9B2`
- byte relationship: identical to `build/retired-staging-20260827/nomenclature/m3-adjudication-synthesis.py`

This script is provenance evidence only. It is outside the active pipeline, must not generate counter-review or adjudication, and confers no current M3 authority.

The governed lifecycle close prompted by `RCP-20260827-1502` is recorded in `data/editorial/history/integrity-reopen-20260827/lifecycle-transition.tsv`: two M2 accepted chains, 78 M3 accepted chains, and nine M4 accepted chains were moved to `stale` without changing task identity, hashes, artifact paths, timestamps, or review edges. The affected M2 and M3 dossier rows were retained as `superseded` historical inputs.

Canonical row authority was closed without deleting the research record. In `data/nomenclature/items.tsv`, 1,522 former `approved` rows moved to `rendering-review`, while the four Earth-Escape owner/variant rows (`NOM-000227`, `NOM-000231`, `NOM-000232`, `NOM-000233`) moved to `zh-researching`. In `data/nomenclature/rendering-candidates.tsv`, all 1,526 former `approved` candidates moved to `shortlisted`; their wording, sources, and receipt references remain available for fresh literary review. The resulting exact table hashes are:

- `data/nomenclature/items.tsv`: `809924F133EED4A356CBFEF0E8F1C6DF30B94EB39406D4F7C428701B2DE40B88`
- `data/nomenclature/rendering-candidates.tsv`: `8985BB0B40B2CA38FA0DED49E22AF106DE4513D964E7B9EA0F11B55CABB0FF00`

Accordingly, `data/nomenclature/manifest.json` declares neither Chinese research nor English naming complete, and the M2/M3 snapshots are explicit `stale` controls. These transitions prevent historical booleans or row labels from silently restoring milestone authority.

A final reference-level lifecycle pass closed the remaining stale claims without deleting their research text. Exactly 337 `name-analysis.tsv` rows whose former `approved` status pointed to stale M3 reviews moved to `superseded`; exactly 21 `chinese-origins.tsv` rows whose former `supported` status pointed to the stale M2 package moved to `superseded`. All other fields, including wording, source links and historical receipt IDs, were preserved. The resulting hashes are:

- `data/nomenclature/name-analysis.tsv`: `EB99F61E5A79926D703B486C88D69341FC8372CBE4BCA45547D9ECEEBAF33D2F`
- `data/nomenclature/chinese-origins.tsv`: `4549067B46DA012B61BAE6EDF378469F74A5E46837D1E50A76A6F6C6F08E2A9B`

No active `approved` name analysis or `supported` origin claim now points to a stale or superseded receipt. Structural nomenclature QA therefore remains valid while correctly reporting both M2 and M3 as incomplete; the preserved English rows emit a historical-input warning rather than regaining authority.
