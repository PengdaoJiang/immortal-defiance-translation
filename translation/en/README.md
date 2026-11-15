# Accepted English translation

M7 was accepted on 2026-11-14; the project is in maintenance. Read the [complete English text](master/immortal-defiance.en.txt) or the [bilingual master](master/immortal-defiance.bilingual.jsonl). The three files in `master/` retain the accepted bytes. From the repository root, `python -B scripts/restore_master.py --check` checks the delivery; omitting `--check` restores missing files.

## Structured text

Each file in `units/` represents one physical source unit, such as `units/SU-000001.json`. It follows `schemas/translation-unit.schema.json`, carries its unit-level `source_critical_sha256`, and aligns English target segments with stable source paragraph IDs.

`pilot-draft` and `draft` support partial work; `review` and `approved` cover every source paragraph. Repeating a source ID across segments expresses one-to-many alignment; multiple source IDs in one segment express many-to-one alignment. Source changes mark dependent targets stale for scoped review.

`data/alignment/status.tsv` records each unit's state. `data/editorial/translation-work-packages.json` records continuous volume-level responsibility: a producer receipt for M5, and a producer → counter-reviewer → adjudicator chain for M6. `translation-qa` checks the structured text during revision.

## Metadata and delivery

`metadata.json` contains the book title/author line, synopsis and thirteen volume headings under `schemas/metadata-translation.schema.json`. Production derives their source identities in `build/manifests/metadata-source.json`; reviewed metadata covers that complete inventory.

Whole-book completion covers all 2,079 source units and the approved metadata layer. During source preparation, an empty target tree passes file-format QA; the delivery gate separately evaluates full-book coverage.
