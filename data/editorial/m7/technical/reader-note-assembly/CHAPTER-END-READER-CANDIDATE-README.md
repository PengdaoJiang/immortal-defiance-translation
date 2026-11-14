# Chapter-end neutral origin / explicit lookup reader candidate

Patch: chapter-end-reader-candidate.patch, targeting only scripts/read_master_chapter.py. No exporter, selection, literary wording or target-file changes.

Root cause: chapter_end_reader_notes were rendered solely in endnote collection. Neutral origins and lookup handled only reader_note_refs (after-segment). Candidate adds an origin-neutral chapter-end link and an explicit --lookup-note origin/hash command, with spoiler warning; body remains exclusively after whole chapter. Endnote backlinks retain origin. Lookup now resolves exact chapter-end full value by its digest, validating reader-note shapes/duplicates/embedded content through existing _notes. Original lookup remains distinct and refuses unbound originals. No tooltip/hidden body or automatic early disclosure.

Validation: test_chapter_end_reader_candidate.py 22/22 PASS,0.669s, includes all17existing chapter presentation regression tests plus5new tests. New tests verify neutral link and exact digest lookup, one late body and no early text, reject wrong hash/unbound original/malformed or duplicate or embedded notes, disambiguate multiple notes, and exercise >400 real V11/V12 chapter-end whole-field selections. Existing after-segment shared releases, nine marker-free origins, original lookup, metadata, inline presentation and invalid-field regressions pass. Existing subprocess tests still invoke unchanged production CLI; candidate functions are used by all imported function regression tests. Installer should rerun CLI after applying patch.

Candidate files only. Formal script/tree, reader-notes.json and Git untouched.

read_master_chapter_candidate.py SHA256 9864c66a4411d1657d46dba48743ea96e5dfb0477f6686168db7e904fa19b865
chapter-end-reader-candidate.patch SHA256 0617cde8c94fea9c96a9659767f149e63441d5db5e39a8d55d9869e7b47bc314
test_chapter_end_reader_candidate.py SHA256 f2b13abe5334e1d3551596c5bc6d9234a653ae9da9e315d4947220259240e0a5
