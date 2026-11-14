# Conservative Tianyun reception guard — candidate only

Task: `/root/verify_tianyun_successor`. Root decides whether to enable it. The
actual `[historical staging path omitted]` was not edited or executed.
Baseline is exactly 5853 B, SHA256
`F234A4C58E12249040FB243AD1B4A322F28808076B8A6926325F459F161455C1`.

## Exact change and safe scope

Only two pure preflight functions and their calls in the existing replacement
and new-unit loops were added. Both run after existing schema/source/coverage
checks and all three old guards, before the existing atomic install. They only
raise an anchored error returning the candidate to its original producer; they
do not edit English, Chinese, files, notes, or status. Body segments only.

* School: the exact mapped segment has source `天运宗` and English the complete
  whitespace-separated `Heavenly Fortune School` (case-insensitive, word bounded).
* Person: the exact mapped segment has `天运子`; removing every such complete
  string leaves **no other `天运`** anywhere in all source paragraphs mapped to
  that segment. Segments containing `天运子[弟孙女嗣民侄]` are also conservatively
  skipped: a substring such as `天运子弟` is not proof of a person. Only then is
  word-bounded English `Heavenly Fortune`, not followed by a whitespace-separated
  `Planet` or `School` head, rejected.

These checks apply the already accepted person/school roots, not a new literary
judgment, a universal English ban, a Chinese segmenter, or a coverage certificate.
The current P/A owner evidence is in the separately delivered bounded Tianyun
successor verification. No former translation batch or whole book was scanned.

## Explicit non-coverage

* A mixed source segment containing person and place/school/ordinary `天运` is
  skipped by the **person** guard, even when its personal English is actually
  wrong. A separate school match can still reject the school regression.
* All three known mixed old carriers are skipped by the person guard:
  `981P2`, `981P27`, `982P53`. The school guard catches the first two. `982P53`
  therefore deliberately passes both guards despite its old personal mistake.
* Real personal constructions that happen to start `天运子弟…`, etc., are also
  skipped rather than forcing a potentially false name boundary. This finite
  suffix exclusion is not a general proof of Chinese word boundaries.
* Complete `Heavenly Fortune Planet`, its possessives and case/whitespace
  variants pass. Source-local clear short place `Heavenly Fortune` passes;
  mixed-person/place short-form segments are not forcibly classified as person.
* Notes/titles, other English alternatives, internal punctuation replacing
  spaces, and unmatched Chinese variants are outside scope. The person guard
  assumes the exact source-local `天运` surface belongs to the named person
  after the explicit exclusions; it does not infer identities from English.

## Verification

* `test_tianyun_root_preflight.py`: 30 tests passed, including canonical roots,
  Planet/short place, mixed owners, source substring extensions, exact segment
  boundaries, case/whitespace/punctuation, non-mutation, both hooks, and complete
  AST equality with the 5853 B baseline after removing only the two additions.
  Each of the original three guard function bodies is also byte-identical.
* The three unmodified inherited fixture files were reused against this
  candidate: 55 behavior/hook tests passed. Only two predecessor-specific AST
  comparison methods are omitted by `run_inherited_fixtures.py`, replaced by
  the stronger exact-current-baseline checks above. The runner prints their
  exact names. No installer top-level code is imported or executed.
* `verify_real_batch.py` read only the 30 actual frozen old/new carriers and
  their locked generated Chinese source: old personal guard rejects 27,
  old school guard rejects 2, combined 29/30 with the intentional `982P53`
  omission above. All 30 new carriers pass both guards, without mutation.

Re-run from this directory (use your checkout path for `--repo`):

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest -v test_tianyun_root_preflight.py
PYTHONDONTWRITEBYTECODE=1 python run_inherited_fixtures.py
PYTHONDONTWRITEBYTECODE=1 python verify_real_batch.py --repo CHECKOUT --batch [historical staging path omitted] --output real-979-986-verification.json
```

`tianyun-root-preflight.patch` is the complete proposed tool delta. Root retains
the baseline and candidate hashes in `candidate-file-hashes.json`. This folder
is candidate evidence only; no formal acceptance, receipt, or installation is
claimed.
