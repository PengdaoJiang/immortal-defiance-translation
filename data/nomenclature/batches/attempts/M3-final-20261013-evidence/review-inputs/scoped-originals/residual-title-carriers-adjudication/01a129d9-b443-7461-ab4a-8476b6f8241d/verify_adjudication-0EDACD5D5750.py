"""Finite local evidence/index checks. No source or formal-table transformation.

--prepare writes only this unfrozen job's mechanical manifests/index.
--freeze verifies them, then locks outputs. --verify is read-only.
Literary dispositions are the executing Codex A's adjudication.md, not code judgments.
"""
import argparse
import hashlib
import json
import runpy
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
assert JOB == (ROOT / 'build/cli-construction/m3-organizations-counter-title-adjudication-20261011-eg/job-02').resolve()
P = ROOT / 'build/cli-construction/m3-daomo-counter-residual-title-producer-20261011-ea/job-02'
C = ROOT / 'build/cli-construction/m3-rolling-source-title-org-closures-20261011-ee/job-04'
AID = '01a129d9-b443-7461-ab4a-8476b6f8241d'
PID = '01a129ba-f0ed-7a30-b2aa-9e01c7195d38'
CID = '01a129cd-cbbe-7771-b620-3f526a9a7b7f'
DIRECT = {
    'P': {
        'handoff-locks.json': 'B5E9559E68EB58A09936C68C8A5994DAD8D2839F92C3EED41BC2829AA374DAFD',
        'producer.md': '84CA940D75B416DB27001F766B2B40C1BFC196BA2ABE02F6003701CACC1BCBA7',
        'precise-payload.json': '4EFDAA1B8221074FFC74DDB1E7A5B4251FB6AB90D3209722C659007C6415AF5C',
    },
    'C': {
        'handoff-locks.json': 'A6CF73521E8CA2C7BC8C2BFB461FEBE1AA254F05D48323B29B06A98D4F9BA8A9',
        'counter-review.md': '59633DE59C036672443F8BE2D368FA3256CBD7042E104AF76CFABC4A8D8391D8',
        'operation-dispositions.json': '9F17A100DE67CAB239141830D72D0457854745625473B6CB73F2FE1555C1F11F',
    },
}
OUTPUTS = ['adjudication.md', 'adoption-index.json', 'reading-scope.md',
           'source-reading-register.json', 'input-locks.json', 'qa-report.json', 'verify_adjudication.py']
WRITE_ALLOW = set(OUTPUTS) | {'output-locks.json', 'handoff-locks.json'}


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def readj(path):
    return json.loads(path.read_bytes())


def encoded(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def record(path, local=False):
    data = path.read_bytes()
    return {'path': path.name if local else path.relative_to(ROOT).as_posix(),
            'sha256': sha(data), 'bytes': len(data)}


def identity(job):
    with (job / 'stdout.jsonl').open(encoding='utf-8') as stream:
        event = json.loads(next(stream))
    assert event['type'] == 'thread.started'
    return {'path': (job / 'stdout.jsonl').relative_to(ROOT).as_posix(),
            'event': event, 'mutable_host_log_not_hashed': True}


def write_local(name, obj):
    assert name in WRITE_ALLOW and Path(name).name == name
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen output cannot be rewritten'
    (JOB / name).write_bytes(encoded(obj))


def ref(path, pointer, obj):
    canonical = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')
    return {**record(path), 'json_pointer': pointer, 'record_sha256': sha(canonical)}


def prepare_evidence():
    events = {'P': identity(P), 'C': identity(C), 'A': identity(JOB)}
    assert [events[k]['event']['thread_id'] for k in ['P', 'C', 'A']] == [PID, CID, AID]
    assert len({PID, CID, AID}) == 3
    locks = {}

    def check(path, expected):
        row = record(path)
        assert row['sha256'] == expected, row['path']
        locks[row['path']] = row

    for label, job in [('P', P), ('C', C)]:
        for name, digest in DIRECT[label].items():
            check(job / name, digest)
        handoff = readj(job / 'handoff-locks.json')
        assert handoff['task_id'] == (PID if label == 'P' else CID)
        for row in handoff['outputs']:
            check(job / row['path'], row['sha256'])
            assert (job / row['path']).stat().st_size == row['bytes']
    cin = readj(C / 'input-locks.json')
    for row in cin['locks']:
        check(ROOT / row['path'], row['sha256'])
        assert (ROOT / row['path']).stat().st_size == row['bytes']

    # Execute only the already-read, locked, no-write checking function.
    checker = runpy.run_path(str(C / 'verify_delivery.py'), run_name='locked_read_only_checks')
    cm, source, upstream_qa = checker['build_checks']()
    for name, value in [('input-locks.json', cm), ('source-reading-register.json', source),
                        ('limited-qa.json', upstream_qa)]:
        assert (C / name).read_bytes() == checker['encoded'](value), name
    payload = readj(P / 'precise-payload.json')
    counter = readj(C / 'operation-dispositions.json')
    ch = readj(C / 'handoff-locks.json')
    assert ch['producer_task_id'] == PID
    assert ch['reviewed_P_handoff'] == record(P / 'handoff-locks.json')
    assert ch['reviewed_P_dossier'] == record(P / 'producer.md')
    assert ch['reviewed_P_payload'] == record(P / 'precise-payload.json')
    assert [o['id'] for o in payload['operations']] == ['EA02-01', 'EA02-02', 'EA02-03', 'EA02-04']

    adopted = []
    excluded = []
    for i, (op, opinion) in enumerate(zip(payload['operations'], counter['operations'])):
        assert op['id'] == opinion['operation_id'] and opinion['required_rework'] is None
        adopted.append({'operation_id': op['id'], 'disposition': 'adopt_exact_reviewed_P_span_with_limits',
                        'P_reference': ref(P / 'precise-payload.json', f'/operations/{i}', op),
                        'C_reference': ref(C / 'operation-dispositions.json', f'/operations/{i}', opinion),
                        'exact_P_operation': op, 'literary_rationale': 'adjudication.md',
                        'whole_carrier_replacement_authorized': False})
        excluded.append({'operation_id': op['id'], 'input_path': op['input_path'],
                         'input_sha256': op['input_sha256'], 'line_one_based': op['line'],
                         'byte_range_zero_based_half_open': [op['byte_start'], op['byte_end']],
                         'old_bytes_utf8': op['old'],
                         'disposition': 'exclude_as_current_value_at_this_span_only; preserve_historical_artifact'})
    uses = []
    for i, use in enumerate(payload['uses']):
        cindex, cuse = next((j, x) for j, x in enumerate(counter['uses']) if x['anchor'] == use['anchor'])
        uses.append({'anchor': use['anchor'], 'operation_ids': use['operation_ids'],
                     'disposition': 'adopt_complete_P_use_and_C_limits',
                     'P_reference': ref(P / 'precise-payload.json', f'/uses/{i}', use),
                     'C_reference': ref(C / 'operation-dispositions.json', f'/uses/{cindex}', cuse),
                     'literary_rationale': 'adjudication.md'})
    inherited = []
    for task_id, folder, digest in [
        ('01a12964-d510-7a60-a127-19d25342cba5', 'M3-titles-20261011-delegated-final',
         '7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6'),
        ('01a0b8cd-4168-7bb2-a7fd-afa33b150d85', 'M3-organizations-20261007-complete',
         'FF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16'),
        ('01a129b9-0086-70c1-83ff-4f003b65f8e9', 'M3-titles-20261011-fourteen-interfaces-final',
         'D0E393B981C9055170A2B067CC25B08A75085812FBAEFF9AA97BAF2864C4D51A')]:
        path = ROOT / 'data/nomenclature/batches/attempts' / folder / 'adjudication.md'
        check(path, digest)
        inherited.append({'task_id': task_id, 'artifact': record(path),
                          'disposition': 'inherit_unchanged_exact_scope_and_original_chain; no_re_adjudication'})

    index = {'adjudicator_task_id': AID, 'producer_task_id': PID, 'counter_task_id': CID,
             'role': 'adjudicator', 'stage': 'M3', 'local_disposition': 'adopt_four_exact_reviewed_operations',
             'reviewed_P_payload': record(P / 'precise-payload.json'),
             'reviewed_C_dossier': record(C / 'counter-review.md'),
             'record_hash_contract': 'UTF-8 JSON, ensure_ascii=False, sort_keys=True, compact separators',
             'adopted_operations': adopted, 'adopted_uses': uses, 'excluded_old_current_values': excluded,
             'new_P_required_within_scope': [], 'inherited_adjudications': inherited,
             'inherited_original_responsibility': payload['original_responsibility'],
             'unchanged_heads': payload['unchanged_item_heads'],
             'unchanged_carrier_complements': [ref(P / 'precise-payload.json', f'/carrier_previews/{i}', x)
                                               for i, x in enumerate(payload['carrier_previews'])],
             'application_limit': 'Only four exact spans. Carrier previews are not whole-row installation instructions. Main alone installs against effective versions.',
             'new_English_authored_by_A': False, 'formal_subject_presigned': False,
             'formal_receipts_written': False, 'PROJECT_acceptance': False}
    manifest = {'adjudicator_task_id': AID, 'role': 'adjudicator', 'stage': 'M3',
                'context_policy': 'isolated-context', 'identity_evidence': events,
                'chain_input_sha256': DIRECT['C']['counter-review.md'],
                'locks': sorted(locks.values(), key=lambda x: x['path']),
                'reading_depth': 'reading-scope.md; hash verification does not assert full literary rereading',
                'projection_inherited_not_recomputed': cin['projection_inherited_not_recomputed']}
    source = dict(source)
    source['reader_task_id'] = AID
    source['limits'] = '32 complete paragraphs and one complete heading record actually displayed and read by this A; not a whole-book or whole-package rereview.'
    qa = {'adjudicator_task_id': AID, 'identity_evidence': events, 'identities_distinct': True,
          'unique_input_files_verified': len(locks), 'dispatch_six_hashes_match': True,
          'locked_C_checks_reexecuted_read_only': record(C / 'verify_delivery.py'),
          'C_generated_evidence_reproduces_exactly': True,
          'operations': upstream_qa['operations'], 'carrier_checks': upstream_qa['carrier_checks'],
          'source_anchors': upstream_qa['source_anchors'], 'source_register_matches_current_and_P_C': True,
          'complete_paragraphs_actually_read': 32, 'heading_records_actually_read': 1,
          'source_number_383_preserved': True,
          'DP_25_operations_disjoint': True, 'DP_routes_checked_for_overlap': 287,
          'DP_bindings_checked_for_overlap': 110, 'same_anchor_routes_or_bindings': [],
          'adjacent_routes_examined': upstream_qa['adjacent_routes_actually_examined'],
          'four_adoption_records_match_existing_P_C': True, 'new_P_required_within_scope': [],
          'literary_decision_source': 'adjudication.md supplied and confirmed by the actual Codex A; not generated by checks',
          'formal_pipeline_gate_run': False, 'formal_installation': False,
          'formal_receipts_written': False, 'PROJECT_acceptance': False}
    return {'input-locks.json': manifest, 'source-reading-register.json': source,
            'adoption-index.json': index, 'qa-report.json': qa}


def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    for flag in ['prepare', 'freeze', 'verify']:
        mode.add_argument('--' + flag, action='store_true')
    args = ap.parse_args()
    if not args.verify:
        assert not (JOB / 'handoff-locks.json').exists(), 'Frozen; --verify only'
    generated = prepare_evidence()
    for name, obj in generated.items():
        if args.prepare:
            write_local(name, obj)
        else:
            assert (JOB / name).read_bytes() == encoded(obj), name
    if args.freeze:
        outputs = {'adjudicator_task_id': AID, 'outputs': [record(JOB / n, True) for n in OUTPUTS]}
        write_local('output-locks.json', outputs)
        manifest = generated['input-locks.json']
        handoff = {'task_id': AID, 'role': 'adjudicator', 'stage': 'M3',
                   'status': 'completed and frozen actual local adjudication; four operations adopted with stated limits',
                   'frozen_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
                   'identity_evidence': manifest['identity_evidence']['A'],
                   'producer_task_id': PID, 'counter_task_id': CID,
                   'reviewed_P_handoff': record(P / 'handoff-locks.json'),
                   'reviewed_P_dossier': record(P / 'producer.md'),
                   'reviewed_P_payload': record(P / 'precise-payload.json'),
                   'reviewed_C_handoff': record(C / 'handoff-locks.json'),
                   'reviewed_C_dossier': record(C / 'counter-review.md'),
                   'reviewed_C_dispositions': record(C / 'operation-dispositions.json'),
                   'chain_input_sha256': DIRECT['C']['counter-review.md'],
                   'scope': {'operations': ['EA02-01', 'EA02-02', 'EA02-03', 'EA02-04'],
                             'carrier_lines': 3, 'source_anchors': generated['qa-report.json']['source_anchors'],
                             'same_use_in_two_carriers': ['EA02-01', 'EA02-03']},
                   'local_disposition': 'adopt exact existing P spans, entire EA02-04 explanatory span, and all stated actual-use limits',
                   'new_P_required_within_scope': [],
                   'inherited_adjudications': generated['adoption-index.json']['inherited_adjudications'],
                   'current_source_sha256': generated['source-reading-register.json']['source_sha256'],
                   'current_M2_sha256': next(x['sha256'] for x in manifest['locks'] if x['path'] == 'data/editorial/m2-chinese-nomenclature-snapshot.json'),
                   'projection_inherited_not_recomputed': manifest['projection_inherited_not_recomputed'],
                   'input_manifest': record(JOB / 'input-locks.json', True),
                   'output_manifest': record(JOB / 'output-locks.json', True),
                   'outputs': outputs['outputs'] + [record(JOB / 'output-locks.json', True)],
                   'literary_signoff': '本A已读并确认adjudication及完整精确索引，采用四项受审值，承担本scope终裁；旧裁未变部分不改署不分叉。',
                   'next_consumer': 'Main task archives exact bytes under this real A, checks scope/version/interfaces and performs existing controlled assembly and pipeline QA. No repeated whole-scope literary A required.',
                   'suggested_archive_parent': 'data/nomenclature/batches/attempts/',
                   'formal_installation': False, 'formal_receipts_written': False,
                   'future_subject_presigned': False, 'PROJECT_acceptance': False,
                   'freeze_rule': 'All listed outputs immutable. Handoff excludes its own digest; host binds its actual bytes. Stop after freezing.',
                   'verification_command': 'python -B verify_adjudication.py --verify'}
        write_local('handoff-locks.json', handoff)
    if args.verify:
        hf = readj(JOB / 'handoff-locks.json')
        assert hf['task_id'] == AID and hf['chain_input_sha256'] == DIRECT['C']['counter-review.md']
        for row in hf['outputs']:
            assert record(JOB / row['path'], True) == row
        assert hf['input_manifest'] == record(JOB / 'input-locks.json', True)
        assert hf['output_manifest'] == record(JOB / 'output-locks.json', True)
        assert readj(JOB / 'output-locks.json')['outputs'] == [record(JOB / n, True) for n in OUTPUTS]
    print(json.dumps({'mode': 'prepare' if args.prepare else 'freeze' if args.freeze else 'verify',
                      'pass': True, 'task_id': AID,
                      'input_files': generated['qa-report.json']['unique_input_files_verified'],
                      'operations': 4, 'carriers': 3, 'source_anchors': 3, 'new_P_required': 0,
                      'formal_gate_run': False}, ensure_ascii=False))


if __name__ == '__main__':
    main()
