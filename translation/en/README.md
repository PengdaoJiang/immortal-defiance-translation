# English translation

Read the [complete English text](master/immortal-defiance.en.txt) or the [bilingual edition](master/immortal-defiance.bilingual.jsonl). Both represent the translation at this Git revision. To propose a correction, edit the relevant [unit](units/) or [metadata](metadata.json), not the generated text. From the repository root, run `python -B scripts/restore_master.py` to regenerate both files and their [manifest](master/manifest.json), then `python -B scripts/restore_master.py --check` to verify them without writing. Earlier versions are in Git history.

## Structured text

Each file in `units/` represents one physical source unit, such as `units/SU-000001.json`. It follows `schemas/translation-unit.schema.json`, carries its unit-level `source_critical_sha256`, and aligns English target segments with stable source paragraph IDs.

`pilot-draft` and `draft` support partial work; `review` and `approved` cover every source paragraph. Repeating a source ID across segments expresses one-to-many alignment; multiple source IDs in one segment express many-to-one alignment. Source changes mark dependent targets stale for scoped review.

`data/alignment/status.tsv` records each unit's state. `translation-qa` checks the structured text during revision. The M5/M6 work packages record responsibility for the original whole-book translation, accepted at M7 on 2026-11-14. New proposals follow the [contribution guide](../../CONTRIBUTING.md).

## Metadata and delivery

`metadata.json` contains the book title/author line, synopsis and thirteen volume headings under `schemas/metadata-translation.schema.json`. Production derives their source identities in `build/manifests/metadata-source.json`; reviewed metadata covers that complete inventory.

The [reader-note selection](reader-notes.json) specifies which notes are shown and where. When revising a note, check its original anchor and when a reader first encounters it. Keep a deferred note out of an earlier chapter unless its disclosure has been reviewed.

Whole-book completion covers all 2,079 source units and the approved metadata layer. During source preparation, an empty target tree passes file-format QA; the delivery gate separately evaluates full-book coverage.
