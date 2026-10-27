# English translation units

Formal translation has not started. One JSON file will represent one physical source unit: `units/SU-000001.json`. Every file must conform to `schemas/translation-unit.schema.json`, declare the exact unit-level `source_critical_sha256`, and align every English target segment to one or more stable source paragraph IDs.

`pilot-draft` and `draft` may be incomplete. `review` and `approved` must cover every source paragraph. Repeating a source paragraph ID across target segments explicitly represents one-to-many alignment, while listing several source IDs on one target segment represents many-to-one alignment. A changed source hash makes the target stale and blocks approval.

Every translation file also needs a matching row in `data/alignment/status.tsv`. Literary receipts and dossiers are recorded once per continuous volume in `data/editorial/translation-work-packages.json`: M5 uses one producer receipt per `TR-V*`/`TR-META` package, while M6 uses one producer—counter-reviewer—adjudicator chain per package. Source-unit files do not need individual receipt fields. Run `python -X utf8 scripts/novel_pipeline.py translation-qa` before review or commit.

An empty translation directory is deliberately QA-valid during source preparation: it means there are no malformed target files, not that the book is translated. Final-delivery completeness is a separate gate and must require all 2,079 source units plus the metadata layer to be approved.

The book title/author line, synopsis, and thirteen volume headings use the separate `metadata.json` contract in `schemas/metadata-translation.schema.json`. Its source IDs and lock hash are generated in `build/manifests/metadata-source.json`; `review` or `approved` metadata must cover every listed item. A full-book delivery cannot be marked complete while this metadata layer is absent or unapproved.
