# N0 core recovery provenance

Status: complete. The seven N0 proposal files and the pre-merge decision core
were recovered byte-for-byte. No verified JSON in this directory should be
edited; rerun the hash-gated recovery instead.

## Reproduction

From `.`:

```powershell
python -X utf8 build/staging/recovery/recover_n0_core.py
```

The script writes only `build/staging/recovery/`. It does not run
`prepare_candidate.py`, does not write under `data/`, and does not write under
`build/staging/m2-repair-20260828-candidate/`.

## Recovered artifacts

| File | Decisions | SHA-256 |
|---|---:|---|
| `n0-manual-chunk1.json` | 18 | `D05D1A66765235408F67C56BD36FFD65C499D7E60EA50E63850F0F83FD6A8BEC` |
| `n0-manual-chunk2.json` | 18 | `A7148E45B33109FA767BC00DD6CE04E7D9578FB6E3564F70969BD5EF61C0A594` |
| `n0-manual-chunk3.json` | 18 | `7EA56E31C88DEA6F1DCE49639C4EB9E3B725BA64224B356A36807FA15EF0FEB5` |
| `n0-manual-chunk4.json` | 18 | `B60838C2B8DB0F86986C62B7EB7D2528642F30EC496FC78D9F5221980314AE92` |
| `n0-manual-chunk5.json` | 18 | `492683CE9AAB26A42BD3D5B4EBE86BECAECCAECBE134878071E44546315E9952` |
| `n0-manual-chunk6.json` | 18 | `E26509084273A53297F0F3CC8C4408598FD1EFEF6A6936A5D9A1CE54EF04934B` |
| `n0-manual-chunk7.json` | 18 | `AD2832AEB0B415D23C403F90BBD19A9D90A1CC64581D640BC55C0E68DA366295` |
| `adjudication-decisions.json` | 303 | `92B66B16121DAE4CDDD1FCE9F4914CF86A9E7CBA0AA4C32BE205F50E1369D593` |

The proposal union is 126 unique batch IDs. The decision core contains all 18
hand-written special batches recorded by the historical audit.

## JSONL sources

- `[local-profile]\.codex\sessions\2026\08\08\rollout-2026-08-08T14-42-17-019fe01b-acc1-7ae3-938f-aafcc089fead.jsonl`
  supplies the shared final proposal edits, the exact decision generator and
  decision edits. Its line 77203 records the trusted core SHA.
- `[local-profile]\.codex\sessions\2026\08\31\rollout-2026-08-31T02-43-25-01a053fb-ca23-7091-a602-512303765a7b.jsonl`
  supplies the add/edit chains for chunks 1, 2, 4 and 5.
- `[local-profile]\.codex\sessions\2026\08\31\rollout-2026-08-31T06-27-49-01a054c9-3a3b-7a30-86ce-d6df06b1ade0.jsonl`
  supplies the add/edit chains for chunks 3 and 6.
- `[local-profile]\.codex\sessions\2026\08\31\rollout-2026-08-31T09-51-26-01a05583-a570-7ed0-9f9a-dab65244520f.jsonl`
  supplies later chunk 5 edits.
- `[local-profile]\.codex\sessions\2026\08\31\rollout-2026-08-31T09-54-58-01a05586-e079-7711-9881-102e19ddde93.jsonl`
  supplies the add/edit chain for chunk 7.
- `[local-profile]\.codex\sessions\2026\08\31\rollout-2026-08-31T09-58-02-01a05589-b0eb-73b0-9043-cbf871b589e9.jsonl`
  line 27213 records the final seven-file target census and complete hashes.

The decision generator reads only the formal, read-only
`data/nomenclature/batches/*.m2-repair-20260828.producer.json`, matching
counter-review files, and
`data/nomenclature/discovery/m2-n1-final-producer-literary-ledger.jsonl`.

## Idempotence and failure behavior

Every run starts from logged add events, replays the ordered logged edits, and
reconstructs the decision core from the logged generator plus formal inputs.
It does not use an existing recovered JSON as an input. Therefore a second run
produces the same bytes, not a second layer of edits.

Strict context checks reject a diff if its source line is not exact. Historical
intermediate hashes gate decision-generation phases, and all eight final writes
must match the fixed SHA-256 targets. Any mismatch exits nonzero and is reported
as a recovery failure; no mismatch is accepted or guessed through.
