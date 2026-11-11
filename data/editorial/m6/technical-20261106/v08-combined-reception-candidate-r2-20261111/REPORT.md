# V08 combined reception candidate r2

Status: repaired candidate, awaiting independent review. Not applied or approved.
Actual author remains `/root/continue_m6_correction/prepare_v08_combined_reception`.

## Scope and precise repairs

The independent r1 review correctly reproduced two gaps. Its 13-test result is
read as reported: the two `observed_gap` successes demonstrated missing rejection,
not safe reception. The exact reviewed report is retained unchanged at
`../v08-combined-reception-review-20261111/REPORT.md`, SHA256
`d033caa32e6ebe61792a7efa620962cd1a647d1a5bc108807ec658d2e465b030`;
its identity SHA256 is
`6abd2f28014eba36672911c0fa5f6f8b8e8d606001754980c44c4c8b5973edb9`.

r2 changes exactly two locations, both inside strict-V08 `v08_role_views`:

1. New C may omit `subject_sha256`. If present, it must equal `FINAL_SUBJECT`,
   which is already required to equal its `candidate_subject_sha256`. Present
   null or a contradictory alias now rejects. P's mandatory subject remains.
2. When validating the selected new C view, parse final A's actual
   `first_frozen_at_utc`; require both selected C and final A to be timezone-aware
   UTC and require A >= C. Equal instants and later fractional UTC instants are
   allowed. Missing/malformed A dates fail closed. No reading or literary freeze
   time is generated, replaced or backdated by this code.

Every other r1 function is AST-identical, including `prepare`, `main`, ordinary
and V07 functions and the complete `apply` function. No existing 28+4 test suite,
V07 suite, actual prepare/apply or real QA was rerun. No change to formal
receiver, scripts, frozen r1, literary outputs, receipt registry, parent subject
record, Git or remote was made. The real new P view and C/A work remain their
authors' responsibility; this candidate neither edits nor signs those artifacts.

## Exact deliverables

- `r1-to-r2.patch`: two-location difference against the frozen 119646-byte r1
  candidate. 1722 bytes, SHA256
  `370ab709219d17416bb67f4db7fecb0aca528d4822f637b492e174ec4eb78982`.
- `receiver-v08-r2.patch`: complete final patch against the still-current
  106062-byte receiver base SHA256
  `d40d8245db018d61631b1ce0618d950098e264b2a69d5f522b7892a7b20151e8`.
  17421 bytes, SHA256
  `6451c2b82e8c6977339b2959b30c059d6ecef0e971c7fc8a4cbe661d5f931726`.
- `build_r2.py`: verifies the exact current base, frozen r1 receiver/lock and
  independent review identities, applies exactly two in-memory replacements,
  syntax-checks and writes only new r2 candidate/diffs.
- `test_r2.py`, `test-results.txt`: twelve focused checks, exit 0, 0.213s.
- `identity.json`: author-owned technical freeze of this r2 deliverable.

Complete resulting receiver exists only at
`H/v08-combined-reception-r2-testing-20261111/receive_volume_candidate_r2.py`,
120190 bytes, SHA256
`0608c4e2a45aa13fa0b7c2b05003e6f63131e30367cc3f4f9602f8209b766a15`.
H is the checkout parent and is only the temporary technical testing location.
The existing frozen r1 candidate remains 119646 bytes, SHA256
`0841c271f3c82f7dfe1d16ccb7708f7c067cd43b6fc95f3e384678dfa2fa69c6`.

## Limited tests actually run

Commands:

- `python -B <r2-domain>/build_r2.py`
- `python -B <r2-domain>/test_r2.py`

The twelve tests cover the two independent-review counterexamples now rejecting,
A=C UTC accepting, A>C fractional +00 accepting, naive/non-UTC/missing/invalid
A rejecting, non-UTC selected C rejecting, C subject absent/equal accepting and
conflicting/null rejecting. One structural test proves only `v08_role_views`
changed from r1, with all other functions including prepare/main/apply unchanged.

The earlier r1 fixture is imported only to construct its small in-memory
metadata cases. None of its test methods is run. The test fixture reads the
selected four original P/C roots and their own children only, never their
source/naming/history edges. Mutated synthetic C/A roots are reserialized and
their corresponding in-memory contract pins are updated before checks, as in
the independent review's exact reproduction. There is no real prepare,
combined-A execution, source-container reading/hash, target QA, Git/remote,
native/cold, formal ID allocation or whole-text copy.

The r1 28+4 logs and independent 13-case evidence are reusable prior evidence,
not claimed as rerun or relabelled as r2 rejection successes. r1 artifacts and
all identities in its frozen output lock were rechecked without modification.

## Remaining work

The independent reviewer must examine this two-location r2 difference. Only the
sole parent may apply an approved exact full patch and execute the necessary
formal one-pass selected QA/reception. Actual C view and final whole A must
retain their real first-freeze chronology; an earlier A cannot claim to have
read a later C view. All original literary scope, ownership, reading, notes,
retention, subject and rollback requirements from r1 remain unchanged.
