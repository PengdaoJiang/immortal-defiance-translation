# Nickname and numeric-form representation candidate

Status: local implementation candidate only. No formal code, schema, nomenclature row, owner ID, receipt, or acceptance was written.

## Inputs and scope

Exact inputs and byte hashes are in input-locks.json; the source script read for the patch is locked there as scripts/novel_pipeline.py. The FJ item table and FB candidate materializations match their supplied 68-file and candidate-combination locks. Effective-A reference paths and hashes are included through the EY evidence records.

The Chinese identities and scope used here are:

- NOM-000929 蚊兽王, title: a repeatable same-kind ruler title, not a new species or unique individual.
- NOM-001934 小紫, nickname: Zhou Ru's new nickname for the purple being she rides.
- NOM-002134 金子, nickname: the elder's called name for the responding golden-armored giant; it does not establish species or sex.
- NOM-002989 小黑, nickname: the animal called by the dream girl/old woman; keep separate from the earlier curved-blade sword spirit's same-form name.
- NOM-002869 4876, title: a stable person-reference, not an ordinary numeric mention.

The four existing English payloads read from FB are mosquito-beast king, Little Violet, Goldie, and Little Black. They remain unallocated/provisional data; this candidate neither re-ranks nor approves them. The 4876 English field remains held. The effective-A source files and exact hashes are in the input lock.

## Proposed code deltas

1. Add the entity owner category named-individual. Permit it only through the existing nickname and alias kind-to-owner mappings. It denotes a specifically named individual without saying human, biological species, manifestation, ancestry, sex, or magical creation mechanism. Do not apply it to an object here; the eventual literary P/C/A chain must decide the row representation and the single final outlet must allocate IDs.
2. Keep the current title route to power-title for term owners. It already exists in NOMENCLATURE_KIND_TO_OWNER_CATEGORIES, and power-title already exists in TERM_CATEGORIES; therefore NOM-000929 needs no new owner category.
3. Preserve the existing English-script check for ordinary English-script forms. Permit a digits-only rendering only when the nomenclature item lookup returns a real item whose kind is title, whose zh_form is a nonempty ASCII digit string, and whose english_form is byte-for-byte equal to that Chinese form. This provides a bounded representation path for a supported item such as 4876. The numeric exception does not add or select No. 4876; that Latin-script form remains subject to its already-adjudicated source context and the unchanged normal English-form and review checks. The exception itself rejects spaces, separators, CJK, full-width digits, mismatched digits, and arbitrary numeric English fields. All pre-existing approval, source-item, independent receipt, name-analysis, and QA validation remains in place.

The candidate does not change item identity, kind, source anchors, existing selections, English research, IDs, or M2/N0 projection/hash inputs.

## Replay

From the repository root, run:

    python build/cli-construction/m3-faithful-nickname-numeric-representation-preparation-20261011-fr/job-01/build/representation-candidate/replay_candidate.py

The runner verifies the exact source and evidence locks, validates the candidate artifact lock, applies the patch only to a disposable normalized copy, and runs the focused unittest suite. It writes no repository files outside this job. Passing tests establish only the mechanical behavior of this candidate, not literary acceptance or permission to apply it.
