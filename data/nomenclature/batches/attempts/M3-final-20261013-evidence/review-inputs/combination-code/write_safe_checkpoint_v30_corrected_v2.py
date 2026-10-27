"""Correct the v1/v2 precondition distinction without changing frozen artifacts."""
from pathlib import Path
from prepare_use_association import sha, js, save, rel

ROOT = Path(__file__).resolve().parents[3]
W = Path(__file__).resolve().parent
OLD = W / 'handoff-safe-through-v30-and-project-reservations-20261015.json'
OUT = W / 'handoff-safe-through-v30-corrected-v2-20261015.json'


def main():
    assert sha(OLD) == '72EA2435141FF8FEE471FB3848F33F40D6CB35600BF6867B60F5947E22713DAC'
    assert not OUT.exists()
    data = js(OLD)
    data['superseded_handoff_with_incorrect_integrity_prerequisite'] = {'path': rel(OLD), 'sha256': sha(OLD)}
    data['current_v2_transaction_correction'] = {
        'code_path': 'scripts/novel_pipeline.py:assemble_m2_repair external-v2 branch directly returns _assemble_m2_external_repair; it does not call legacy _m2_repair_stale_prestate.',
        'code_sha256': sha(ROOT / 'scripts/novel_pipeline.py'),
        'actual_read_scope': 'Current _assemble_m2_external_repair complete function and assemble_m2_repair external-v2 dispatch/first legacy fallback block, read after explicit root correction.',
        'not_required': 'A new PROJECT-M3-INTEGRITY chain is NOT a current v2 transaction prerequisite. Do not wait for7001-7003 or expand that chain. The real root integrity P and any in-flight C remain immutable history; no automatic A follows.',
        'required': 'Exact archived stale predecessor; formal M2 decision false and M3 false; full current Chinese evidence with preserved M0/M1 and English/N0 historical bytes; actual new distinct M2 PROJECT P/C/A; v2 candidate registry may append only M2 receipts.',
        'authorization_boundary': 'No formal reopening or stale write performed here. Root performs any separately authorized controlled prestate change. This correction does not manufacture future stale evidence or acceptance.'}
    data['PROJECT_receipt_allocation_supersedes_old_unknown_reservation_wait']['M3_integrity_not_required_for_v2'] = True
    data['PROJECT_receipt_allocation_supersedes_old_unknown_reservation_wait']['7001_7003_lifecycle'] = 'Already allocated identities stay preserved, not reused. Do not require or extend this optional historical integrity branch for v2; root says in-flight C may finish naturally without automatic A.'
    data['PROJECT_receipt_allocation_supersedes_old_unknown_reservation_wait']['M2_7004_7006'] = 'Remain reserved for the actual new M2 PROJECT P/C/A.'
    data['next_existing_steps_only'] = [
        'Root controls accurate current stale predecessor and gate M2=false/M3=false under the actual v2 route. A PROJECT-M3-INTEGRITY chain is not required and must not be an invented gate.',
        'Bind independent canglong-2146-m2-narrow-v1 payload to that real stale predecessor in a new immutable M2-only candidate, then recompute the complete Chinese projection/PROJECT subject using existing pipeline. Actual7004-7006 M2 P/C/A inherit3354 unchanged active items and unchanged adopted groups without renewed research.',
        'Use existing v2 m2-repair-assemble dry-run/controlled transaction only with its precise final candidate and complete registry. Incoming rows are M2 only; do not insert7001-7003 M3 rows into that transaction. Historical English and N0, M0/M1 and receipt identity/evidence remain protected.',
        'After one accepted final M2 snapshot, rebind all18 M3 package manifests once. Preserve exact accepted substantive P/C/A responsibility and already prepared current fields/uses; review only actual changes and necessary dependencies. Old signatures never sign new hashes.',
        'Any new public guard requires explicit root stable-input window. No guard is active, no cross-call proof/cache is valid, and all present candidate outputs remain unchanged.'
    ]
    data['state'] = 'Safe stop: all materialization/check processes exited0; no public guard or formal input window. All assigned exact field/use candidates are frozen. This corrected handoff is effective and supersedes only the erroneous integrity-chain prerequisite in the immediately preceding handoff; no candidate/P/C/A/registry/snapshot bytes changed.'
    save(OUT, data)
    print({'path': rel(OUT), 'sha256': sha(OUT)}, flush=True)


if __name__ == '__main__': main()
