"""Read-only upstream audit; writes its report only inside this job."""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/resume-m1-final-thirty-producer-20261003-a/job-01'
C = ROOT / 'build/cli-construction/resume-m1-final-thirty-counter-20261003-a/job-01'
OLD29 = ROOT / 'build/cli-construction/resume-m1-dependency-two-counter-20261003-a/job-02'
PKG = P / 'package'
PIPELINE_SHA = 'E595B2597F182D6238DCBD3DA540C9103BD518CED93F0D488A37FCCCA046BAD3'

def load(path):
    return json.loads(path.read_bytes())

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def table(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))

def put(path, value):
    assert path.resolve().is_relative_to(JOB)
    assert not (JOB / 'frozen-files.json').exists(), 'This job is frozen'
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2)+'\n').encode())

def main():
    expected = {
        P / 'producer.md': 'DF0862BA8F74D2A7C941CABBE03F3550C68670202C55ADC9DEF1BDBC333CE2BD',
        P / 'frozen-files.json': '39815A1DEC71EE9F3DC435614A473079CFDC0D33A205855ADF30CB792134EAE4',
        C / 'counter-review.md': 'BC9EB867B841296969720C14CA736B1852095B93EF687DD9A60D8EF54887DB05',
        C / 'frozen-files.json': '98CF75D070FBE887AC5E65756B4C570C2F33E7384FE8E27D3109BFAEF67DE3E2',
        C / 'delivery-index.json': '0FF41530DA6F8C6484573F0A10CF47BC4194362F7AA097B27A117ED2C27A38B2',
        PKG / 'isolated/scripts/novel_pipeline.py': PIPELINE_SHA,
        PKG / 'build/zh-critical.txt': 'D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00',
    }
    for path, digest in expected.items():
        assert sha(path) == digest, str(path)
    identities = {}
    for role, job, identity in [
        ('P', P, '01a101dc-83b5-7a00-baff-6673b965334a'),
        ('C', C, '01a101f2-84d8-7272-a48e-114c166c78eb'),
    ]:
        request = load(job / 'request.json')
        events = [json.loads(line) for line in (job/'stdout.jsonl').read_text('utf-8-sig').splitlines()]
        starts = [x['thread_id'] for x in events if x.get('type') == 'thread.started']
        assert starts == [identity] and request['task_id'] == identity
        assert request['status'] == 'completed' and request['exit_code'] == 0
        assert any(x.get('type') == 'turn.completed' for x in events)
        identities[role] = {'thread_started': identity, 'request_status': 'completed', 'exit_code': 0}
    frozen_counts = {}
    for job in [P, C, OLD29]:
        files = load(job/'frozen-files.json')['files']
        for row in files:
            path = job / row['path']
            assert path.stat().st_size == row.get('bytes', row.get('length')), str(path)
            assert sha(path) == row['sha256'], str(path)
        frozen_counts[job.relative_to(ROOT).as_posix()] = len(files)

    sys.path.insert(0, str(PKG/'isolated'))
    sys.path.insert(0, str(PKG/'isolated/scripts'))
    spec = importlib.util.spec_from_file_location('locked_m1_pipeline_for_A', PKG/'isolated/scripts/novel_pipeline.py')
    pipeline = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = pipeline
    spec.loader.exec_module(pipeline)
    rows = {r['scope_id']: r for r in load(PKG/'scope-payload-projection.json')}
    rows29 = {r['scope_id']: r for r in load(OLD29/'package/scope-payload-projection.json')}
    original = {r['scope_id']: pipeline.governed_subject_payload(r, exclude_status=False) for r in table(ROOT/'data/alignment/zh-review.tsv')}
    receipts = {r['receipt_id']: r for r in table(PKG/'prestate/registry.tsv')}
    pt = table(PKG/'candidate-producer-receipts.unbound.tsv')
    ct = table(C/'candidate-counter-receipts.unbound.tsv')
    pi = load(PKG/'batch-index.json')
    ci = load(C/'delivery-index.json')
    seen, batch_report, changed, old_unresolved = [], [], [], []
    assert len(pi) == len(ci['batches']) == len(pt) == len(ct) == 182
    for i, (pb, cb, pr, cr) in enumerate(zip(pi, ci['batches'], pt, ct, strict=True)):
        pd = load(PKG/'delivery'/pb['producer_path'])
        cd = load(C/'delivery'/cb['counter_review_path'])
        mapping = load(PKG/'delivery'/pb['mapping_path'])
        bid, sids = pb['batch_id'], pb['scope_ids']
        assert bid == cb['batch_id'] == pd['batch_id'] == cd['batch_id'] == pr['scope_id'] == cr['scope_id']
        assert sids == cb['scope_ids'] == [s['scope_id'] for s in pd['scope_records']] == [s['scope_id'] for s in cd['scope_reviews']]
        assert len(sids) == len(set(sids))
        assert sha(PKG/'delivery'/pb['producer_path']) == pb['producer_sha256'] == pr['output_sha256'] == cd['producer_output_sha256'] == cb['producer_output_sha256'] == cr['input_sha256']
        assert sha(C/'delivery'/cb['counter_review_path']) == cb['counter_review_sha256'] == cr['output_sha256']
        assert cd['producer_receipt_id'] == pr['receipt_id'] == cr['review_of_receipt_id'] == cb['producer_receipt_id_reserved'] == f'RCP-20261003-{4000+i}'
        assert cr['receipt_id'] == cb['counter_review_receipt_id_reserved'] == f'RCP-20261003-{5000+i}'
        assert pr['task_id'] == cr['task_id'] == ''
        assert [pr['status'], cr['status']] == ['completed', 'completed']
        assert pr['output_path'] == pb['producer_path'] and cr['output_path'] == cb['counter_review_path']
        assert pd['subject_sha256'] == cd['subject_sha256'] == cb['subject_sha256'] == pb['candidate_subject_sha256'] == pipeline.chinese_alignment_batch_subject_sha256(sids, rows)
        assert cd['readable_review']['sha256'] == sha(C/'counter-review.md') == sha(C/'delivery'/cd['readable_review']['path'])
        assert sha(PKG/'delivery'/pb['mapping_path']) == pb['mapping_sha256'] == pd['inheritance']['mapping_sha256']
        assert pd['inheritance']['mapping_path'] == pb['mapping_path']
        for label, manifest in mapping['manifests'].items():
            payload = load(PKG/'delivery'/manifest['path'])
            assert pipeline.canonical_payload_sha256(payload) == manifest['canonical_sha256']
            assert [s['scope_id'] for s in payload['scope_inputs']] == sids
            if label == 'final-30':
                assert pd['input_manifest_sha256'] == pr['input_sha256'] == manifest['canonical_sha256']
                for lock in payload['locked_inputs']:
                    assert sha(PKG/'isolated'/lock['path']) == lock['sha256']
        chain = mapping['original_chain_receipts_P_C_A']
        assert len(chain) == len({r['task_id'] for r in chain}) == 3
        assert [r['role'] for r in chain] == ['producer','counter-reviewer','adjudicator']
        assert [r['status'] for r in chain] == ['completed','completed','accepted']
        for receipt in chain:
            assert receipts[receipt['receipt_id']] == receipt
            assert sha(ROOT/receipt['output_path']) == receipt['output_sha256']
        for parent, child in zip(chain, chain[1:]):
            assert child['input_sha256'] == parent['output_sha256']
            assert child['review_of_receipt_id'] == parent['receipt_id']
        op = load(ROOT/chain[0]['output_path'])
        assert op['subject_sha256'] == mapping['original_subject_sha256'] == pipeline.chinese_alignment_batch_subject_sha256(sids, original)
        for oldscope in op['scope_records']:
            assert oldscope['scope_subject_sha256'] == pipeline.governed_subject_sha256(original[oldscope['scope_id']], exclude_status=False)
        for key in ['frozen_29_mapping_lock','frozen_29_producer_lock']:
            assert sha(ROOT/mapping[key]['path']) == mapping[key]['sha256']
        assert mapping['original_manifest']['availability'] == 'missing-body-in-locked-producer'
        diff = lambda before: [{'scope_id': sid, 'fields': {k: {'before': before[sid][k], 'after': rows[sid][k]} for k in rows[sid] if before[sid][k] != rows[sid][k]}} for sid in sids if before[sid] != rows[sid]]
        assert diff(original) == mapping['formal_to_final_scope_payload_changes']
        assert diff(rows29) == mapping['candidate29_to_final_scope_payload_changes']
        for ps, cs in zip(pd['scope_records'], cd['scope_reviews'], strict=True):
            row, old = rows[ps['scope_id']], original[ps['scope_id']]
            assert ps['scope_subject_sha256'] == cs['scope_subject_sha256'] == pipeline.governed_subject_sha256(row, exclude_status=False)
            for key in ['source_critical_sha256', 'review_status', 'notes']:
                assert ps[key] == row[key]
            assert cs['recommendation'] == ps['review_status']
            assert ps['issue_ids'] == list(filter(None,row['issue_ids'].split(';')))
            if row != old:
                changed.append(ps['scope_id'])
            if old['review_status'] == 'unresolvable':
                assert row == old
                old_unresolved.append(ps['scope_id'])
        seen.extend(sids)
        batch_report.append({'batch_id': bid, 'scope_count': len(sids), 'subject_sha256': pd['subject_sha256'], 'P_output_sha256': pr['output_sha256'], 'C_output_sha256': cr['output_sha256'], 'old_receipts': [r['receipt_id'] for r in chain], 'changed_scopes': [s for s in sids if rows[s] != original[s]]})
    assert len(seen) == len(set(seen)) == len(rows) == 2093
    assert set(seen) == {'PT-000001'} | {f'V{i:02}' for i in range(1,14)} | {f'SU-{i:06}' for i in range(1,2080)}
    assert len(changed) == 27 and sum(bool(b['changed_scopes']) for b in batch_report) == 13
    assert len(old_unresolved) == 50
    new_unresolved = sorted(s for s in seen if rows[s]['review_status'] == 'unresolvable' and original[s]['review_status'] != 'unresolvable')
    assert new_unresolved == ['SU-000949','SU-000951','SU-001006','SU-001008','SU-001024','SU-001056','SU-001086']
    counts = {s: sum(r['review_status'] == s for r in rows.values()) for s in ['approved','unresolvable']}
    assert counts == {'approved':2036,'unresolvable':57}
    authority = load(PKG/'delivery/data/alignment/carryover/r1-source-merge-30-20261003/authority-inheritance.json')
    groups = authority['frozen_29_authority_inheritance']['authorities'] + [authority['two_questions']]
    for group in groups:
        for lock in group['artifacts']:
            assert sha(ROOT/lock['path']) == lock['sha256']
    for note in load(PKG/'table-note-diff.json'):
        assert note['before'].removesuffix('仅隔离候选，现行正式表与范围接受状态未改。') == note['after'].removesuffix('该提案形成时尚未实施；现行处置以本次锁定补丁、生成文本及收据为准。')
    oldvol, newvol = table(ROOT/'data/editorial/translation-volume-plan.tsv'), table(PKG/'isolated/data/editorial/translation-volume-plan.tsv')
    diffs = [(a['volume_id'],k,a[k],b[k]) for a,b in zip(oldvol,newvol,strict=True) for k in a if a[k]!=b[k]]
    assert diffs == [('V12','zh_characters_reference','635602','635601')]
    assert sha(PKG/'isolated/data/editorial/translation-volume-plan.tsv') == '430FE60C09FAB0F7F4295632E9990685C63825787DF4A27D70BA89EC30D1C9B3'
    result = {'state':'passed-input-contract-audit', 'identity_checks':identities, 'frozen_file_counts':frozen_counts,
              'P_count':182,'C_count':182,'scope_count':2093,'scope_status_counts':counts,
              'recomputed_batch_subject_count':182,'recomputed_scope_subject_count':2093,
              'verified_canonical_manifest_count':546,'old_chain_output_locks_verified':546,
              'old_unresolvable_unchanged':50,'new_unresolvable_scopes':new_unresolved,
              'changed_scope_count':27,'changed_batch_count':13,'V12_only_difference':diffs,
              'pipeline_sha256':PIPELINE_SHA,'no_assembler_or_gate_run':True,
              'technical_test_results_inherited_not_rerun':True,'formal_acceptance':False,'batches':batch_report}
    put(JOB/'input-audit.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='batches'},ensure_ascii=False))

if __name__ == '__main__':
    main()
