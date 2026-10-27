"""Read-only, focused tests of the materialized successor and existing validators.

Path.open overlays represent candidate installation and negative fixtures. No
validator is replaced; no input, frozen artifact or host file is rewritten.
"""
from contextlib import contextmanager
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p

MODULE = 'scripts.m2_recovery_successor'
spec = importlib.util.spec_from_file_location(MODULE, JOB / 'corrected/m2_recovery_successor.py')
s = importlib.util.module_from_spec(spec)
sys.modules[MODULE] = s
spec.loader.exec_module(s)

MILESTONE = ROOT / 'data/editorial/milestones.json'
PARENT = ROOT / 'data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json'
PJOB = ROOT / 'build/cli-construction/resume-m2-four-retained-and-m3-list-20261004-i/job-02'
AFTER = (JOB / 'corrected/milestones.json').read_bytes()
BEFORE = (JOB / 'before/milestones.json').read_bytes()
CODE = (JOB / 'corrected/m2_recovery_successor.py').read_bytes()
FROZEN = json.loads((JOB / 'input-locks.json').read_bytes())
FORBIDDEN = {ROOT / 'data/termbase' / name for name in (
    'corpus-manifest.json', 'candidates.tsv', 'candidate-links.tsv')}
BASE = {MILESTONE: AFTER, ROOT / 'scripts/m2_recovery_successor.py': CODE}
RESULTS = []
original_open = Path.open
original_is_file = Path.is_file
READS = set()


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


@contextmanager
def overlay(changes=None, *, installed=True):
    changes = {**(BASE if installed else {}), **(changes or {})}

    def read(path, mode='r', *args, **kwargs):
        path = path.resolve()
        if path in FORBIDDEN:
            raise AssertionError('retired material body read forbidden: ' + str(path))
        if any(letter in mode for letter in 'wax+'):
            raise AssertionError('validators must be read-only: ' + str(path))
        READS.add(path)
        if path in changes:
            raw = changes[path]
            if raw is None:
                raise FileNotFoundError(str(path))
            if 'b' in mode:
                return io.BytesIO(raw)
            encoding = kwargs.get('encoding') or (args[1] if len(args) > 1 else 'utf-8')
            return io.StringIO(raw.decode(encoding), newline=kwargs.get('newline', None))
        return original_open(path, mode, *args, **kwargs)

    def is_file(path):
        path = path.resolve()
        if path in changes:
            return changes[path] is not None
        return original_is_file(path)

    with patch.object(Path, 'open', read), patch.object(Path, 'is_file', is_file):
        yield


def check(name, fn, *, rejects=False, changes=None, installed=True):
    try:
        with overlay(changes, installed=installed):
            details = fn()
    except (p.PipelineError, OSError, KeyError, ValueError) as exc:
        if not rejects:
            raise
        RESULTS.append({'name': name, 'pass': True, 'result': 'rejected',
                        'reason': type(exc).__name__ + ': ' + str(exc)})
    else:
        assert not rejects, name + ' unexpectedly accepted'
        RESULTS.append({'name': name, 'pass': True, 'result': details if details is not None else 'accepted'})
    print(name + ': PASS', flush=True)


def require(value, reason):
    if not value:
        raise p.PipelineError(reason)


def check_frozen_inputs():
    # Exact installation precondition, not a new runtime policy or milestone gate.
    for rel, digest in FROZEN.items():
        if sha((ROOT / rel).read_bytes()) != digest:
            raise p.PipelineError('installation locked before drifted: ' + rel)


def focused_locks(names):
    gate = p.load_json(p.GATE_PATH)
    decisions = p.validate_editorial_decisions(gate)
    subset = {**gate, 'artifact_locks': {name: gate['artifact_locks'][name] for name in names}}
    result = p._validate_artifact_locks(subset, decisions, decision_names=names,
                                      required_paths=p.DECISION_REQUIRED_LOCK_PATHS,
                                      document_label='gate.json')
    require(all(decisions[name] and result['verified'][name] for name in names), 'active M0/M1 gate lock drifted')
    return result


def main():
    check('all_input_locks_and_P_artifacts', check_frozen_inputs, installed=False)
    check('standard_milestone_contract_before', lambda: p.validate_milestone_contract(JOB / 'before/milestones.json')['plan_id'], installed=False)
    check('standard_milestone_contract_after', lambda: p.validate_milestone_contract()['plan_id'])
    expected = json.loads(BEFORE)
    for name in ('corpus-manifest.json', 'candidates.tsv', 'candidate-links.tsv'):
        expected['milestones'][3]['deliverables'].remove('data/termbase/' + name)
    assert json.loads(AFTER) == expected
    assert json.loads(AFTER) == json.loads((PJOB / 'candidate/milestones.json').read_bytes())
    assert b'\n' not in AFTER.replace(b'\r\n', b'')
    assert sha(AFTER) == '431772D89BB829A2677E6D07E2D11908C0DDEAA4568310F73B30C05B96FA4C72'
    assert len(BEFORE.splitlines()) - len(AFTER.splitlines()) == 3
    for name in ('entities', 'terms', 'aliases', 'relations', 'term-variants'):
        assert 'data/termbase/' + name + '.tsv' in expected['milestones'][3]['deliverables']
    RESULTS.append({'name': 'exact_three_CRLF_lines_only_and_five_tables_retained', 'pass': True,
                    'result': {'before_sha256': sha(BEFORE), 'after_sha256': sha(AFTER), 'bytes': len(AFTER)}})

    print('Validating existing receipt registry and rebuilding source audit with standard pipeline...', flush=True)
    with overlay(installed=False):
        receipts = p.validate_task_receipts()
        require(receipts['valid'], str(receipts['errors'][:3]))
        audit = s._legacy_rebuild_audit(p)
    assert audit['critical']['sha256'] == 'D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00'

    def runtime():
        report = s.m0_external_route_compatibility(p, audit, receipts)
        require(report['valid'], 'runtime returned invalid')
        require(report['new_literary_acceptance'] is False, 'new acceptance is prohibited')
        return {key: report[key] for key in ('binding', 'current_subject_sha256', 'accepted_historical_subject_sha256', 'adjudication_receipt_id')}

    check('existing_parent_live_path_still_valid', runtime, installed=False)
    check('actual_corrected_runtime_accepts_exact_after', runtime)
    check('public_pipeline_M0_resolution_accepts_after', lambda: require(p.resolve_m0_foundation_chain(audit, receipts)['valid'], 'public resolution rejected'))
    names = ('local_source_structure_policy_accepted', 'target_language_confirmed', 'intended_use_confirmed', 'full_text_alignment_completed')
    with overlay():
        locks = focused_locks(names)
        gate = p.load_json(p.GATE_PATH)
        # Reuse unchanged prior machine facts only; all active artifact locks and
        # the M0 compatibility chain are rechecked above. No M1 literary rereview.
        archived = p.load_json(ROOT / 'build/reports/milestones.json')
        assert archived['contract_sha256'] == sha(BEFORE)
        assert archived['source_sha256'] == audit['source']['sha256']
        assert archived['critical_sha256'] == audit['critical']['sha256']
        definitions = {r['milestone_id']: r for r in p.validate_milestone_contract()['milestones']}
        rows = {}
        for name in ('M0', 'M1'):
            prior = next(r for r in archived['milestones'] if r['milestone_id'] == name)
            assert prior['state'] == 'accepted'
            rows[name] = p._milestone_row(definitions[name], machine_checks=prior['machine_checks'],
                                         progress=prior['progress'], dependency_rows=rows,
                                         decisions=p.validate_editorial_decisions(gate), artifact_locks=locks, has_work=True)
            assert rows[name]['state'] == 'accepted'
    RESULTS.append({'name': 'M0_M1_existing_acceptance_inherited', 'pass': True,
                    'result': {'states': {k: v['state'] for k, v in rows.items()},
                               'receipt_count': receipts['receipt_count'],
                               'critical_sha256': audit['critical']['sha256'],
                               'archived_milestones_sha256': sha((ROOT / 'build/reports/milestones.json').read_bytes()),
                               'active_artifact_lock_states': locks['states'],
                               'method': 'existing machine facts + fresh active locks + actual compatibility and receipts; no M1 rereview'}})

    # Alter every milestone's content in turn, including M3 fields outside the list.
    for index, milestone in enumerate(expected['milestones']):
        changed = copy.deepcopy(expected)
        changed['milestones'][index]['title_zh'] += 'x'
        check('reject_other_' + milestone['milestone_id'] + '_field', runtime, rejects=True,
              changes={MILESTONE: (json.dumps(changed, ensure_ascii=False, indent=2) + '\r\n').encode()})
    check('reject_P_LF_candidate_as_live_after', runtime, rejects=True,
          changes={MILESTONE: (PJOB / 'candidate/milestones.json').read_bytes()})
    check('reject_other_byte_even_JSON_whitespace', runtime, rejects=True, changes={MILESTONE: AFTER + b' '})
    check('reject_missing_live_milestones', runtime, rejects=True, changes={MILESTONE: None})
    check('reject_fixed_parent_hash_drift', runtime, rejects=True, changes={PARENT: PARENT.read_bytes() + b' '})
    before_ref = ROOT / json.loads(PARENT.read_bytes())['file_transitions'][2]['candidate_copy']
    check('reject_parent_before_witness_drift', runtime, rejects=True, changes={before_ref: BEFORE + b' '})
    for label, raw in (('missing', None), ('fake', b'fake independent C\n')):
        check('reject_' + label + '_C_readable_evidence', runtime, rejects=True,
              changes={JOB / 'technical-review.md': raw})
    for label, raw in (('missing', None), ('same_as_P', json.dumps({'type': 'thread.started', 'thread_id': '01a1052f-6829-7372-8b01-6fa93db337a8'}).encode()),
                       ('fake_uuid', json.dumps({'type': 'thread.started', 'thread_id': '00000000-0000-4000-8000-000000000000'}).encode())):
        check('reject_' + label + '_C_runtime_identity', runtime, rejects=True, changes={JOB / 'stdout.jsonl': raw})
    check('reject_fake_P_readable_evidence', runtime, rejects=True, changes={PJOB / 'candidate/handoff.md': b'fake P\n'})
    failed = p.load_json(PJOB / 'request.json')
    failed['status'] = 'failed'
    check('reject_uncompleted_P', runtime, rejects=True, changes={PJOB / 'request.json': json.dumps(failed).encode()})

    # Exact install locks reject even harmless extra bytes, not merely semantic mutations.
    for rel in ('仙逆.txt', 'data/editorial/patches.json', 'data/governance/task-receipts.tsv', 'data/editorial/gate.json'):
        path = ROOT / rel
        check('install_rejects_any_other_bytes_' + path.name, check_frozen_inputs, rejects=True,
              changes={path: path.read_bytes() + b' '}, installed=False)
    check('standard_pipeline_rejects_source_mutation', lambda: p.read_and_validate_baseline(p.load_config()), rejects=True,
          changes={ROOT / '仙逆.txt': b'changed source'})
    check('standard_M1_lock_rejects_patch_bytes', lambda: focused_locks(('full_text_alignment_completed',)), rejects=True,
          changes={ROOT / 'data/editorial/patches.json': (ROOT / 'data/editorial/patches.json').read_bytes() + b' '})
    gate_bad = p.load_json(p.GATE_PATH)
    gate_bad['artifact_locks']['full_text_alignment_completed'][0]['sha256'] = '0' * 64
    check('standard_gate_rejects_M1_lock_mutation', lambda: focused_locks(('full_text_alignment_completed',)), rejects=True,
          changes={p.GATE_PATH: json.dumps(gate_bad).encode()})
    # Corrupt the historical accepted M0 row through the real receipt parser.
    authority = p.load_json(p.M2_RECOVERY_ROUTE_SUCCESSOR_PATH)['m0_authority']
    rid = authority['receipt_ids'][2]
    raw = (ROOT / 'data/governance/task-receipts.tsv').read_bytes()
    lines = raw.splitlines(keepends=True)
    pos = next(i for i, line in enumerate(lines) if line.startswith((rid + '\t').encode()))
    fields = lines[pos].decode().rstrip('\r\n').split('\t')
    fields[list(p.TASK_RECEIPT_HEADER).index('status')] = 'stale'
    lines[pos] = ('\t'.join(fields) + ('\r\n' if lines[pos].endswith(b'\r\n') else '\n')).encode()

    def altered_receipts():
        altered = p.validate_task_receipts()
        return s.m0_external_route_compatibility(p, audit, altered)

    check('actual_runtime_rejects_M0_receipt_mutation', altered_receipts, rejects=True,
          changes={ROOT / 'data/governance/task-receipts.tsv': b''.join(lines)})
    check('actual_runtime_rejects_stable_payload_drift', runtime, rejects=True,
          changes={ROOT / 'docs/editorial/source-policy.md': (ROOT / 'docs/editorial/source-policy.md').read_bytes() + b' '})
    check('mainline_still_matches_all_input_locks', check_frozen_inputs, installed=False)
    assert not READS & FORBIDDEN
    payload = {'valid': True, 'task_id': '01a10554-e400-7440-8bca-b92be55b6848',
               'candidate_code_sha256': sha(CODE), 'milestones_after_sha256': sha(AFTER),
               'technical_review_sha256': sha((JOB / 'technical-review.md').read_bytes()),
               'test_script_sha256': sha(Path(__file__).read_bytes()),
               'checks': RESULTS, 'check_count': len(RESULTS),
               'retired_bodies_read': False, 'mainline_written': False,
               'new_literary_acceptance': False}
    target = JOB / 'test-results.json'
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({'valid': True, 'checks': len(RESULTS), 'test_results_sha256': sha(target.read_bytes())}), flush=True)


if __name__ == '__main__':
    main()
