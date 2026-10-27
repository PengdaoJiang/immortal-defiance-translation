"""Append one existing-style same-outlet safe handoff; no new acceptance machinery."""
from pathlib import Path
from prepare_use_association import sha, js, save, rel, verify

ROOT = Path(__file__).resolve().parents[3]
W = Path(__file__).resolve().parent
OUT = W / 'handoff-safe-through-v30-and-project-reservations-20261015.json'


def ref(path): return {'path': rel(path), 'sha256': sha(path)}


def main():
    assert not OUT.exists()
    frozen = {
        'all-scopes-v27': '64A6D8509027AF0AE3BCE2417E73DFA5A2B80C05D5CF0B87D642DB64D5019040',
        'prepared-formations-measures-v29': '3040827F050CA727153285E2827243B44B2B486EC8D5BA519BD77B451EF3831B',
        'evidence-archive-v33': '3E79C9264CAB0ED13B49C8400E6DEB14CFBF4EF8761CDEA90445A66461B249CA',
        'all-scopes-v28': 'C2A4C5E96084810E405C4C3ACEC52F7F0E488323AE17A0B1B9DD9ABE11EE0171',
        'prepared-titles-0078-v30': '367DFB97ECFB441D6EA5EA30DF7EC7AC072DE14E83A894FDDB70131DEB682480',
        'evidence-archive-v34': '89ED7BF85D51007F98C390D1A8A8FBF83877A140B7C7C480D746539AA6F624BA',
        'receipt-reservations-2146-projects-20261015': '43939D88620FAE56CD0FA828E7F20E815EF32F8700A96C8100C8FF3655A51531',
    }
    results = {}
    for name, digest in frozen.items():
        result = verify(W / name / 'output-locks.json', digest)
        results[name] = {'output_lock': ref(W / name / 'output-locks.json'), 'locked_files_checked': len(result['files'])}
    formal = [ROOT / p for p in ('scripts/novel_pipeline.py', 'data/editorial/m2-chinese-nomenclature-snapshot.json', 'data/governance/task-receipts.tsv')]
    actual_integrity = ROOT / 'data/editorial/m3-canglong-2146-integrity-20261015.producer.md'
    assert sha(actual_integrity) == 'EC206E2DBF8104FC858A1D32237B69CA3A105B15CA248923F7A24AE678D4919F'
    data = {
        'mechanical_task_id': '/root/m3_final_combination_astra', 'main_task_id': '01a0b8cd-4168-7bb2-a7fd-afa33b150d85',
        'date': '2026-10-15',
        'state': 'All own materialization processes exited0. No public guard/window running. Current exact assigned fields and use/condition carriers prepared; safe stop. No formal writes, standard signatures, receipt rows, stale snapshot or acceptance produced by this outlet.',
        'predecessor': ref(W / 'handoff-safe-through-v27-and-canglong-20261015.json'),
        'formal_base_at_handoff': [ref(p) for p in formal],
        'immutable_outputs_verified': results,
        'latest_global_candidate': {
            'directory': rel(W / 'all-scopes-v28'), 'output_lock': results['all-scopes-v28']['output_lock'],
            'scope': 'All18 scopes inherit v26. v27 adds FORM2146/2296+MEAS11 exactmap targets+SEP75/1262; v28 adds TITLES927/3161 and0078 one surname-title use. Historical raw/current originals and old signed bytes remain in prior immutable versions.',
            'M2_change_relative_v26': 'Only NOM-002146 exact acceptedCN01-CN08 payload and genuine local Chinese P/C/A screening successor, same as independent formal-M2-only narrow candidate. No new M2 acceptance.',
            'M2_2146_draft_subject': '3A206EBF0E5E655949C78383A07D18FF537F84A614B5BDA462EDD8E039C70310',
            'M3_governed_item_changes_relative_v26': ['NOM-000075', 'NOM-000927', 'NOM-001262', 'NOM-002146', 'NOM-002296', 'NOM-003161'],
            'actual_use_changes_even_where_governed_subject_same': 'MEAS026/034/090/109 eleven exact existing-map row/target/span overrides, original381/434 author-confirmation correction;0078NOM356 existing key two fields. Same subject is NOT a claim those actual uses need no final exact confirmation/independent disposition.',
            'M2_transaction_warning': 'Never use this English-containing all-scopes candidate as M2 transaction input. Its screening.prior_snapshot is still the explicit draft old real BFBA predecessor copied from the separate narrow candidate, not a fabricated current stale predecessor. Final M2 replacement and all18M3 manifests are pending.'
        },
        'prepared_FORM_MEAS': {
            'directory': rel(W / 'prepared-formations-measures-v29'),
            'output_lock': results['prepared-formations-measures-v29']['output_lock'],
            'packages': js(W / 'prepared-formations-measures-v29/qa.json')['prepared_packages'],
            'scope': '78FORM+18MEAS prepared-item-records, complete current-use and conditions; not producer.json/manifest. FORM45ops includes 7uses28fields and two complete handoffs. SEP21mirrors=6 already-global source fields+15new ENPR fields. MEAS21ops materialize11 complete source-map overrides in current additional wrappers, per-item actual_uses, handoffs and priority/conditions.',
            'limits': '1166 consumes only in one brief incense-span, not old whole example.1810 nullfalse separate from1969 nullfalse. Preserve six full ALL maps and other targets; wrappers override exact keys once, not11newoccurrences.381tael/434catty corrected author explanation is current; old confirmation sentence stays historical.',
            'stable_after_v28': 'v28 changes no FORM/MEAS field, source, use or condition payload. Final packaging may reference latest archive index while preserving this frozen preparation.'
        },
        'prepared_TITLES_0078': {
            'directory': rel(W / 'prepared-titles-0078-v30'),
            'output_lock': results['prepared-titles-0078-v30']['output_lock'],
            'packages': js(W / 'prepared-titles-0078-v30/qa.json')['packages'],
            'scope': '343TITLES+18of0078 prepared records. Three entity fields,3161one actual current handoff mirror,927new current owner mirror with historical before unchanged.0078existing8EBE source key two fields only; current-content complete source overlay differs at exactly one original source row while content_utf8_exact stays unchanged.',
            'actual_A': 'Complete111E61DE A kept with original C/P responsibility,341adopted/two rework; current1360/3127/2765adoptions and C01 two-errors rejection explicitly bound. No re-research or future-byte signature.'
        },
        'latest_archive': {
            'directory': rel(W / 'evidence-archive-v34'), 'output_lock': results['evidence-archive-v34']['output_lock'],
            'index': ref(W / 'evidence-archive-v34/installation-root/data/nomenclature/batches/attempts/M3-final-20261013-evidence/archive-index-v33.json'),
            'boundary': 'Append-only exact explicitly locked P/C/A, original maps and direct literary attachments; existing copies reused by path+hash. Candidate-local versus formal-target explicit; not installed. No recursive historical completeness claim.'
        },
        'PROJECT_receipt_allocation_supersedes_old_unknown_reservation_wait': {
            'reservation_lock': results['receipt-reservations-2146-projects-20261015']['output_lock'],
            'M3_PROJECT_M3_INTEGRITY': {'producer': 'RCP-20261015-7001', 'counter_reviewer': 'RCP-20261015-7002', 'adjudicator': 'RCP-20261015-7003'},
            'M2_PROJECT': {'producer': 'RCP-20261015-7004', 'counter_reviewer': 'RCP-20261015-7005', 'adjudicator': 'RCP-20261015-7006'},
            'old_reservation_file_is_immutable_allocation_time_state': True,
            'root_actual_integrity_P_now_exists': ref(actual_integrity),
            'root_reported_state_not_receipt_acceptance': '7001 in prepared v29 receipts; genuine independent C task01a13f18-d838-7830-83eb-bec421e6ed09 assigned. No current stale transaction is inferred or performed here.',
            'preserved': 'Actual registry IDs, old5010-5012, package6001-6054 and6101-6133, REND6977-6985. No further receipt number allocated in this turn.'
        },
        'next_existing_steps_only': [
            'Root obtains genuine current integrity C/A and performs existing controlled stale lifecycle only when its exact prerequisites pass; this outlet does not manufacture current stale evidence.',
            'Bind independent canglong-2146-m2-narrow-v1 payload to root actual stale predecessor in a NEW immutable M2-only candidate; recompute current full Chinese projection/PROJECT subject with existing pipeline. Root assigns actual7004-7006 P/C/A; unchanged3354 active items and adopted screening groups inherit, not renewed literary research.',
            'Root runs existing v2 m2-repair-assemble dry-run and controlled transaction only with exact final candidate/registry; no uninstalled M3 English included.',
            'After one final accepted M2 snapshot, combine these prepared values and all previously signed valid M3 substance into one final input-binding version. All18 manifests require exact new binding; directory/version changes alone do not force full literary review. Changed fields/uses and necessary dependencies receive applicable actual same-P confirmation and distinct independent C/A, without attributing old signatures to new hashes.',
            'Any new public guard requires explicit root stable-input window. Old guard logs are historical evidence only, never cross-call cache/proof.'
        ],
        'protected_previous_work': 'All frozen v17/v19/v20/v21/v22/v23/v24/v25/v27 standards and actual P/C/A bytes remain unchanged.0079seven-source prep-v28 waits finalM2;825culture-three standards-v27 stay frozen. Earlier handoff records remain readable but ready-pending fields and unknownPROJECT wait are superseded by this handoff.',
        'hard_limits': 'Sole mechanical combination/number outlet; root sole formal writer. No helpers, interhelper messages, new management system, M4, translation, publication or human editorial work. Mechanical records are not literary authorship or acceptance.'
    }
    save(OUT, data)
    print(ref(OUT), flush=True)


if __name__ == '__main__': main()
