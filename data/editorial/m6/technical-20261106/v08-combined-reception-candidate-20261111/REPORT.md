# V08 combined reception candidate, not applied or approved

## Result

No change to `scripts/optimized_translation/combined_adjudication.py` or
`scripts/pipeline_governance.py` is needed. The combined reader already supports
exactly two authentic components and distinct P/C/A per component. Existing
producer string-confirmation parsing and the existing three-receipt stage work
with a same-actual-author narrow P metadata view that binds the full governed
subject while explicitly retaining its limited reading scope and old-eight
P/C responsibility. The corresponding same-actual-C view directly reads that
new P view. Neither metadata view changes any frozen literary original.

The candidate receiver change adds only the separately selected exact V08
contract `m6-v08-two-component-reception-input/v1`. It preserves the ordinary
whole-volume and separately selected V07 approved amendment branches. It requires:

- exact V08 SU875–1122, 248 units / 13911 paragraphs;
- twelve en replacements in seven files, 94 present segment-note fields and
  13817 absent keys, 254 retained installed en afters, no supersession exception;
- exactly the old eight-operation P/C pair and new four-operation P/C view pair,
  with their actual five distinct participants including the final whole A;
- the four observed original roots pinned to exact paths, bytes and SHA256;
- all original own children retained exactly, each new view selecting its
  original root and all own children, preserving two literary children and
  replacing only its selected input manifest with a small new direct manifest;
- actual P reading 26/26, actual C reading 31/31, both explicitly no personal
  whole-volume reading claim; each actual author signs only its own view;
- P/C view chronology at or after their own original freezes, and C view at or
  after its selected P view; default receipt-time checks remain unchanged;
- exact new final whole-volume producer subject through the existing governance
  reader, plus exact eight/four component provenance and all four new carriers.

The existing receiver's complete candidate census, all-non-en inversion,
retained-after checks, source/range checks, final subject computation, whole
selected QA, stage/receipt validation, exact allowed writes and rollback remain.
The apply function is byte-for-byte unchanged. Every original P/C root and own
child is added to the existing guard set, so new views cannot retire their
actual source artifacts between prepare and apply. This is not a new registry,
new generic artifact system, additional literary adjudication, or acceptance.

The original-eight P/C retain their own identities as directly locked final-A
components. Only the new-four P view -> new-four C view -> final whole A form
the existing primary three-receipt stage. The additional P/C component is not
misrepresented as another person's work or copied into a new twelve-op delta.
The finite test uses the real governance receipt readers to verify this exact
three-receipt representation accepts the final governed subject and still
rejects a different full subject. No formal receipt IDs are allocated by tests.

## Deliverables

- `receiver-v08.patch`: receiver-only candidate diff, based on exact current
  receiver SHA256 `d40d8245db018d61631b1ce0618d950098e264b2a69d5f522b7892a7b20151e8`.
- `v08_helpers.py`: readable source of the injected narrow helper block.
- `build_candidate.py`: strict one-baseline build and syntax check. It writes
  only an external candidate under H and this directory's diff; it never installs.
- `test_v08_reception.py`, `tests.log`: 28 finite metadata/shape/receipt tests.
- `existing-four-tests.log`: four directly relevant existing combined-reader
  synthetic tests, all passed.
- `AUTHOR_REQUIREMENTS.md`: exact minimum author-owned view fields, direct input
  selectors and real reading boundaries. It is a proposal, not a signature.
- `rebase-evidence.txt`: exact old3494 -> currentd40d baseline difference. The
  single parent-reviewed +5-byte alignment correction is retained. Reversing
  precisely that parent patch reconstructs the earlier known SHA256. No V07
  suite was rerun or altered.
- `parent-subject-identity.json`: written by parent, NOT edited by this worker.

Candidate complete receiver is only at
`H/v08-combined-reception-testing-20261111/receive_volume_candidate.py`.
H is the checkout's parent; it is not a required persistent literary address.
Rebuild from the reviewed diff or strict builder, never copy an older receiver
onto a more recent parent baseline.

## Bounded evidence actually executed

1. `python -B <candidate-domain>/build_candidate.py`
2. `python -B <candidate-domain>/test_v08_reception.py`
   PASS: 28 tests in 0.126 s on the currentd40d receiver base.
3. Existing `CombinedReaderTests` methods:
   `test_two_real_components_same_target_preserve_provenance_and_all_other_fields`,
   `test_one_component_is_bounded_compatible`,
   `test_C_to_P_identity_mismatch_rejected`, `test_source_mismatch_rejected`.
   PASS: 4 tests in 0.009 s. These use synthetic source fixtures only.

The finite view tests read/hash only the four selected real original P/C roots
and their exact own children, plus synthetic small views held in memory. They
never traverse a manifest's source/naming/history references. Tests do not
execute `prepare`, `apply`, real target QA, Git operations, source-container
reads/hashes, source admission, native or cold operations. No real prose or
whole repository was copied. Negative cases include false full-volume reading,
P/C scope conflation, coordinator signature, altered old roots, dropped original
children, wrong C-to-new-P edge, merged/reassigned component ownership,
partial component selection, wrong four-carrier scope, incorrect note/retention
counts, missing producer string confirmation, contradictory whole subject,
backdating and wrong three-receipt governed subject.

## Outstanding real literary / formal work

1. The actual new P and C must independently write and first-freeze the views
   specified in `AUTHOR_REQUIREMENTS.md`. The C original records 31/31, not P26.
   Parent supplies FINAL12 identity from its retained mechanical record; no
   whole-volume P/C reread is requested or claimed.
2. Actual final A `/root/continue_m6_correction/adjudicate_v08_whole_volume`
   must consume both exact components including the new views, all applicable
   effective P/C inputs, complete final 13911 English and necessary Chinese,
   and explicitly dispose of all twelve operations, 254 en retentions, four
   separate non-en mappings, full notes, actual constraints and interfaces.
   It uses canonical two-component `direct_P_C_inputs`, not a single-chain
   flat alias, and no root-level uniform P/C IDs that would erase authorship.
3. A real independent technical reviewer must review this exact patch and its
   tests. This candidate author does not approve or install its own code.
4. Only parent installs an approved adaptation, supplies a current authenticated
   code/HEAD/contract pin and unused real primary three receipt IDs, executes
   the existing necessary complete selected QA once, reviews preparation, then
   invokes existing apply/rollback under its sole writer authority.

No actual combined final-A prepare has been executed here. Passing finite tests
is not a literary finding, real receipt, full QA result or formal reception.
