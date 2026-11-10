# Minimal reusable test retention

This is a handoff recommendation, not a source-code change made by the reviewer.

The three runtime proposal sources are approved at their exact reviewed pins. The producer's present `test_title_reception.py` is valid for the current H layout, but copying it unchanged into R would break `D.parent / 'latest-main'`, `D / 'proposal'`, `RECEIVER` and its static scoped-source read. The observation script and its result are historical evidence only; do not advertise them as a portable runtime route.

## Smallest adaptation for the technical author

1. Retain the producer's pure test under `scripts/optimized_translation/test_title_reception.py` alongside `test_combined_adjudication.py`. Retain the existing fixture import; do not duplicate the 100 existing regression tests or copy all of H/proposal into the project.
2. With `D = pathlib.Path(__file__).resolve().parent`, resolve `R = D.parent.parent` and import runtime modules from `D`, not `D / 'proposal'`. This now tests the actual installed project modules.
3. Accept an explicit `--receiver PATH` argument, consume it before `unittest.main`, and read the exact retained receiver source selected for this run. Its tests already extract only pure functions through AST, so they need not execute or relocate the receiver's H-specific entry. The caller verifies the selected receiver SHA before running. Do not introduce a registry or a new platform layer.
4. In the static single-validator test, read `pathlib.Path(source.__file__)` instead of `D / 'proposal/scoped_source.py'`.
5. Keep all invented data and assertions unchanged. Run the adapted 23-test module once with a fresh never-existing external `pycache_prefix`, `python -B -X pycache_prefix=...`, and the retained receiver's exact path. This is the narrow migration verification. The already valid 123-test result need not be replayed to justify an unchanged historical finding. If runtime source bytes change, rerun the actually affected assertions.

The parent should assign these small loader/path changes to the technical author. No new literary P/C/A is required for test relocation, and no frozen domain original should be edited or re-signed.

## Independent review tests

`test_review_title_reception.py` is self-contained apart from the existing project `test_combined_adjudication.Fixture`; it does not import the producer's H test or proposal directory by convention. It takes explicit `--repository`, `--candidate-modules`, `--receiver`, `--baseline-receiver` and `--scratch-root` arguments. In this review, candidate modules and receiver point to the frozen proposal. After installation, `--candidate-modules R/scripts/optimized_translation` selects the real installed modules. The chosen scratch directory must exist, and all temporary files are created inside it.

The baseline-receiver argument is solely for the independent exact-inheritance AST proof. That proof and its exact baseline pin may remain historical review evidence rather than becoming a new everyday runtime dependency. If the parent elects to retain these nine tests as well, keep the file next to the established tests and supply explicit exact retained source paths; do not preserve an entire temporary H tree merely to satisfy default lookup assumptions.
