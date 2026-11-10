# Parent-only application and next commands

These are instructions, not executed formal changes. The sole actual outlet
is `/root/advance_translation_m6`. Keep original author/reviewer task identities
in their exact old records. Never pass the old outlet merely to satisfy a flag.
No remote update is authorized.

## 1. Exact narrow reader installation

From the checkout, parent may check the baseline and intact candidate, then
install precisely its bytes. The new local patch is identical to the old patch.
Stop on any mismatch; inspect a previous/uncertain outcome before retrying.

```sh
R=$(pwd -P)  # Run from the assigned latest-main checkout.
H=$(dirname "$R")
C="$H/missing-note-hash-compat-20261110"
N="$H/advance-outlet-reception-20261110"
cd "$R"
printf '%s  %s\n' \
  aeee98bfde3a790a4776111de7f2686fb4bc4719d1c51b89b4fb60bd5daccba7 \
  scripts/optimized_translation/combined_adjudication.py | sha256sum -c -
printf '%s  %s\n' \
  0f6a952d370346c0eccf7b54da23c40a3ed5e15185127fd9533d71b06834e073 \
  "$C/combined_adjudication.py" | sha256sum -c -
# Only after both checks pass, parent installs the reviewed candidate:
cp "$C/combined_adjudication.py" scripts/optimized_translation/combined_adjudication.py
printf '%s  %s\n' \
  0f6a952d370346c0eccf7b54da23c40a3ed5e15185127fd9533d71b06834e073 \
  scripts/optimized_translation/combined_adjudication.py | sha256sum -c -
```

The parent must retain the needed exact author/review evidence and include the
source change in its local committed snapshot before actual authenticated
prepare. This guide does not stage, commit, rewrite the entry or re-sign any
original. A code-only worktree change against an old selected HEAD cannot pass
`verify_pipeline`; this is an existing identity check, not a new gate. No old
synthetic suite needs rerunning for these unchanged pins.

## 2. New receiver ready for parent's check

No formal receiver file needs overwriting. Use the already prepared new
external candidate from its required adjacent-to-checkout location:

```sh
printf '%s  %s\n' \
  8fadf5e019c9595c17851bf5f232c36ad6311608296ceefff1ac46a41565f29f \
  "$N/receive_rolling_slices.py" | sha256sum -c -
```

The archived domain copy is not an executable location because its __file__
parent calculation would select the wrong REPO. Old receiver and REBINDING
originals remain unchanged.

## 3. Only after genuine V09 A is ready and parent arranges execution

Set A to the exact completed V09 output lock explicitly delivered by its actual
adjudicator. Do not infer its readiness from a pathname or these technical
reports. Select the latest committed HEAD containing that exact lock and the
installed reader. Use fresh never-existing OUT and P names. The current tracked
entry handles combined-A, runs the existing scoped validator once, and prepares
an unreachable Git tree without formal worktree/index/ref installation.

```sh
# A must be externally selected from the real ready lock, not guessed here.
: "${A:?Set exact completed V09 final A relative path from the actual ready lock}"
B=$(git -C "$R" rev-parse HEAD)
OUT="$H/advance-v09-1131-1146-prepared-$(date +%s%N)-$$"
P="[historical staging path omitted](date +%s%N)-$$"
test ! -e "$OUT" && test ! -e "$P" && \
  python3 -B -X pycache_prefix="$P" \
  "$R/scripts/optimized_translation/entry.py" \
  --repository "$R" --expected-head "$B" prepare \
  --source-index "$H/pinned-source-index-v2.json" \
  --source-index-sha256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca \
  --final-a-lock "$A" --output "$OUT"
```

After successful actual prepare, the parent obtains exact PREPARED/QA/plan
hashes from those new files and prepares the existing strict SCOPE and TOTALS
contracts from the real candidate/current summary. Do not prefill synthetic en,
changed-file or paragraph counts. SCOPE must name the two exact ordered note
pointers and real independent roles. Use the same B throughout; if HEAD moves,
follow the existing stale-snapshot rule rather than bypass it.

Then set SCOPE, TOTALS and every SHA below from the genuine newly pinned files.
This first receiver invocation is check-only; it rebinds the exact plan/payload
but does not rerun QA or install.

```sh
: "${SCOPE:?Set exact new scope contract path}"
: "${TOTALS:?Set exact new current totals contract path}"
PREP_SHA=$(sha256sum "$OUT/PREPARED.json" | cut -d' ' -f1)
QA_SHA=$(sha256sum "$OUT/QA.json" | cut -d' ' -f1)
PLAN_SHA=$(sha256sum "$OUT/plan-1.json" | cut -d' ' -f1)
SCOPE_SHA=$(sha256sum "$SCOPE" | cut -d' ' -f1)
TOTALS_SHA=$(sha256sum "$TOTALS" | cut -d' ' -f1)
RECEPTION_OUT="$H/advance-v09-1131-1146-reception-$(date +%s%N)-$$"
P="[historical staging path omitted](date +%s%N)-$$"
test ! -e "$RECEPTION_OUT" && test ! -e "$P" && \
  python3 -B -X pycache_prefix="$P" "$N/receive_rolling_slices.py" \
  --slice v09-1131-1146 --expected-head "$B" \
  --prepared "$OUT" --prepared-sha256 "$PREP_SHA" \
  --qa-sha256 "$QA_SHA" --plan-sha256 "$PLAN_SHA" \
  --final-a-lock "$A" --scope-input "$SCOPE" --scope-sha256 "$SCOPE_SHA" \
  --totals "$TOTALS" --totals-sha256 "$TOTALS_SHA" \
  --output "$RECEPTION_OUT" --formal-outlet /root/advance_translation_m6 \
  --mode check
```

Only the sole outlet decides and invokes the subsequent existing `--mode
install`, with another fresh launch prefix and exact current inputs. It must
check uncertain results first and preserve existing evidence-handoff/rollback
limits. Install adds zero QA. No real A/prepare/QA/check/install in this section
was run by the preparing helper.
