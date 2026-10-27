"""Finite read-only upstream QA; --freeze locks existing local files once.

This is a local dossier check, not the project pipeline, assembler or receipt writer.
"""
import argparse
import datetime
import json
from collections import Counter
from prepare_evidence import ROOT, JOB, W, P, C, digest, lock, write_json

PAYLOADS = [
    'revision.md','local-delta.json','handoff.md','input-locks.json',
    'local-input-extract.json','source-rereads.jsonl','surface-navigation.json',
    'reading-scope.json','prepare_evidence.py','build_delta.py',
    'write_reading_scope.py','validate_freeze.py',
]

def local_lock(name):
    return lock((JOB/name).relative_to(ROOT).as_posix())

def validate():
    identity = json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
    assert identity == {'type':'thread.started','thread_id':'01a115ea-4433-7bd2-bcae-6aa360ae4624'}
    inp = json.loads((JOB/'input-locks.json').read_text(encoding='utf-8'))
    assert inp['task_id'] == identity['thread_id']
    assert identity['thread_id'] not in ['01a1154b-0640-72b3-b212-bcfdd2a063ce','01a115c1-c299-7bc0-b1a0-d63764bdba0c','01a1146c-1b29-79a3-9173-53f6d0323b1d','01a0b8cd-4168-7bb2-a7fd-afa33b150d85']
    input_checks=[]
    for category in ('top_handoffs','checked_direct_handoff_dependencies','additional_read_inputs'):
        for rec in inp[category]:
            got=lock(rec['path'])
            assert got == rec, rec['path']
            input_checks.append(got)
    delta=json.loads((JOB/'local-delta.json').read_text(encoding='utf-8'))
    assert delta['scope'] == ['NOM-001107','NOM-002309']
    ops=delta['operations']
    assert [x['operation_id'] for x in ops] == ['R1-backlink','R1-final-row','R2-final-row']
    assert Counter(x['item_id'] for x in ops) == {'NOM-001107':2,'NOM-002309':1}
    assert delta['producer_task_id'] == identity['thread_id']
    before={x['source_path']:(ROOT/x['source_path']).read_bytes() for x in ops}
    after=before.copy()
    op_checks=[]
    for op in ops:
        b=before[op['source_path']]
        assert digest(b)==op['source_sha256']
        assert op['old'].encode('utf-8') in b.splitlines()[op['source_line']-1]
        old=op['old'].encode('utf-8'); new=op['new'].encode('utf-8')
        assert digest(old)==op['old_utf8_sha256']
        assert digest(new)==op['new_utf8_sha256']
        assert b.count(old)==1 and b.count(new)==0
        assert after[op['source_path']].count(old)==1
        after[op['source_path']]=after[op['source_path']].replace(old,new,1)
        op_checks.append({'operation_id':op['operation_id'],'old_count':1,'line':op['source_line'],'old_new_hashes_verified':True})
    changed_lines={}
    for path in before:
        a=before[path].splitlines(keepends=True);b=after[path].splitlines(keepends=True)
        assert len(a)==len(b)
        changed_lines[path]=[i+1 for i,(x,y) in enumerate(zip(a,b)) if x!=y]
    assert changed_lines=={W+'artifact-naming.md':[374,397],P+'artifact-naming.md':[184]}
    # A reversal proves that all other source bytes survive the overlay, including line endings.
    reversed_bytes=after.copy()
    for op in reversed(ops):
        reversed_bytes[op['source_path']]=reversed_bytes[op['source_path']].replace(op['new'].encode('utf-8'),op['old'].encode('utf-8'),1)
    assert reversed_bytes==before
    assert b'Thunder-Slaying Mirror' not in after[W+'artifact-naming.md']
    assert '朱雀圣甲'.encode('utf-8') not in after[P+'artifact-naming.md']
    for gone in ['圣甲名的尊崇由神兽名/传承上下文承，不另堆Holy','圣字未逐词另译属本P明确文学取舍，C须核']:
        assert gone.encode('utf-8') not in after[P+'artifact-naming.md']
    source_rows=[json.loads(x) for x in (JOB/'source-rereads.jsonl').read_text(encoding='utf-8').splitlines()]
    source_map={x['anchor']:x for x in source_rows}
    assert len(source_rows)==len(source_map)==186
    matched=set()
    for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        j=json.loads(line)
        if j['paragraph_id'] in source_map:
            own=source_map[j['paragraph_id']]
            assert own['text']==j['zh_critical']
            assert own['critical_sha256']==j['critical_sha256']==digest(own['text'].encode('utf-8'))
            matched.add(j['paragraph_id'])
    assert matched==set(source_map)
    reading=json.loads((JOB/'reading-scope.json').read_text(encoding='utf-8'))
    assert reading['unique_continuous_paragraphs']==186
    assert reading['by_issue']=={'R2':124,'R1':62}
    assert len(reading['source_windows_actually_read'])==13
    for w in reading['source_windows_actually_read']:
        unit=w['first_anchor'].split('-P')[0]
        start=int(w['first_anchor'].split('-P')[1]); end=int(w['last_anchor'].split('-P')[1])
        assert end-start+1==w['paragraph_count']
        for n in range(start,end+1): assert f'{unit}-P{n:04d}' in source_map
    nav=json.loads((JOB/'surface-navigation.json').read_text(encoding='utf-8'))
    assert len(nav['hits'])==15 and nav['no_hit_surface']==['朱雀圣甲']
    for hit in nav['hits']:
        assert hit['anchor'] in source_map
        assert hit['text']==source_map[hit['anchor']]['text']
        assert hit['critical_sha256']==source_map[hit['anchor']]['critical_sha256']
    local=json.loads((JOB/'local-input-extract.json').read_text(encoding='utf-8'))
    assert {x['item_id']:x['zh_form'] for x in local['items']}=={'NOM-001107':'雷杀镜','NOM-002309':'朱雀铠甲'}
    assert {x['form_id']:x['zh_form'] for x in local['forms']}=={'FORM-000402':'朱雀之甲','FORM-000407':'朱雀铠','FORM-000502':'朱雀火铠'}
    dossier=(JOB/'revision.md').read_text(encoding='utf-8')
    assert 'Mirror of Deadly Thunder—break through everything!' in dossier
    assert 'Sacred armor!' in dossier and 'SU-001343-P0001–0007' in dossier
    # No write here: transformed upstream bytes never leave memory.
    return {
        'status':'passed-finite-mechanical-checks-not-literary-acceptance',
        'task_id':identity['thread_id'],'input_files_verified':input_checks,
        'operations':op_checks,'changed_source_lines_in_memory_only':changed_lines,
        'all_other_upstream_bytes_preserved_in_reversible_overlay':True,
        'source_paragraphs_verified':186,'source_windows':13,
        'exact_surface_hit_paragraphs_covered':15,
        'active_item_ids':['NOM-001107','NOM-002309'],
        'registered_forms':['FORM-000402','FORM-000407','FORM-000502'],
        'source_write':False,'formal_subject_write':False,'formal_receipt_write':False,
        'project_assembler_run':False,'formal_pipeline_run':False,
        'literary_acceptance':False,'m3_acceptance':False,
        'limits':'Hash/anchor/line checks do not approve the name or assess literary value. Chinese projection is inherited through verified snapshot and handoffs; not recomputed project-wide.',
    }

def main():
    p=argparse.ArgumentParser();p.add_argument('--freeze',action='store_true');args=p.parse_args()
    frozen=JOB/'handoff-locks.json'
    if frozen.exists():
        assert not args.freeze, 'Already frozen; cannot replace lock'
        document=json.loads(frozen.read_text(encoding='utf-8'))
        for rec in document['outputs']:
            assert lock(rec['path'])==rec,rec['path']
        report=validate()
        print(json.dumps({'frozen_outputs_verified':len(document['outputs']),'input_and_scope_qa':report['status'],'handoff_sha256':digest(frozen.read_bytes())}))
        return
    report=validate()
    if not args.freeze:
        print(json.dumps({'status':report['status'],'operations':len(report['operations']),'paragraphs':186,'written':False}))
        return
    assert all((JOB/name).is_file() for name in PAYLOADS)
    write_json('qa-report.json',report)
    identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
    inputs=json.loads((JOB/'input-locks.json').read_text(encoding='utf-8'))
    write_json('handoff-locks.json', {
        'status':'frozen-local-revision-producer-for-counter-review-not-accepted',
        'task_id':identity['thread_id'],'role':'producer','stage':'M3',
        'identity_evidence':{'source':'this job stdout.jsonl first thread.started; host maintained, not whole-file locked','observed_event':identity},
        'frozen_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'scope':['NOM-001107','NOM-002309'],
        'direct_producer_task_id':'01a1154b-0640-72b3-b212-bcfdd2a063ce',
        'direct_counter_reviewer_task_id':'01a115c1-c299-7bc0-b1a0-d63764bdba0c',
        'prior_producer_task_id':'01a1146c-1b29-79a3-9173-53f6d0323b1d',
        'direct_handoffs':inputs['top_handoffs'],
        'input_manifest':local_lock('input-locks.json'),
        'chinese_projection_sha256':inputs['chinese_projection_sha256'],
        'consumption':'Keep effective W first ten batches plus AY final production; overlay only the three literal operations in local-delta.json, with revision.md use conditions. Old W batch 11 stays superseded. U1 is outside this P.',
        'canonical_exact_delta':local_lock('local-delta.json'),
        'readable_reasoning':local_lock('revision.md'),
        'outputs':[local_lock(name) for name in PAYLOADS+['qa-report.json']],
        'unresolved_outside_scope':['U1 元神 root selection and synchronization by another P/root','complete artifact package adjudication and M3 acceptance'],
        'next_action':'A distinct real C must review these frozen bytes, then an eligible distinct A adjudicates; this producer does not dispatch or sign either role.',
        'formal_subject_or_receipt':False,'m3_accepted':False,
    })
    print(json.dumps({'status':'frozen','handoff_sha256':digest(frozen.read_bytes()),'outputs_locked':len(PAYLOADS)+1}))

if __name__=='__main__':main()
