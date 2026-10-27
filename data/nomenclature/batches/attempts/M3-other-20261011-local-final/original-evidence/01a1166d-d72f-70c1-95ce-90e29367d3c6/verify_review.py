"""Finite read-only input QA; reports may be saved only inside this C job."""
import sys
sys.dont_write_bytecode = True
import json
from collections import Counter, defaultdict
from review_support import ROOT, JOB, P, EXPECTED, sha_bytes, load, save, get_corpus

C_TASK = '01a1166d-d72f-70c1-95ce-90e29367d3c6'
P_TASK = '01a1164e-53a9-7fe1-99a7-9195b72b8018'
A_TASK = '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'
P_HANDOFF = 'E12D9AE751AF5FE71C5E9FE3D252E8E5A2AE997B110EE5F3EFBDFE6C39D220E9'
M2 = 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'
PROJECTION = 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'

def verify(write_reports=False):
    checks=[]
    failures=[]
    inputs={}
    def check(ok, label):
        if not ok: failures.append(label)
    def filecheck(path, expected, kind):
        path=Path(path)
        if not path.is_absolute(): path=ROOT/path
        actual=sha_bytes(path.read_bytes())
        rel=path.relative_to(ROOT).as_posix()
        checks.append({'path':rel,'expected':expected,'actual':actual,'kind':kind,'equal':actual==expected})
        inputs[rel]={'path':rel,'sha256':actual,'verification_only_unless_read_scope_declares_otherwise':True}
        check(actual==expected,kind+' '+rel)
    from pathlib import Path
    filecheck(P/'handoff-locks.json',P_HANDOFF,'dispatch P handoff')
    handoff=load(P/'handoff-locks.json')
    for rec in handoff['output_files_relative_to_job']:
        filecheck(P/rec['path'],rec['sha256'],'frozen P output')
        check((P/rec['path']).stat().st_size==rec['bytes'],'P length '+rec['path'])
    for rec in load(P/'input-locks.json')['files']:
        filecheck(rec['path'],rec['sha256'],'P locked input')
    for name in ['input-verification.json','interface-verification.json']:
        for rec in load(P/name)['checks']:
            filecheck(rec['path'],rec['expected'],name)
    filecheck(ROOT/'build/zh-critical.txt',EXPECTED,'critical text')
    filecheck(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json',M2,'M2 snapshot')

    identity={}
    for label,job,tid in [('counter',JOB,C_TASK),('producer',P,P_TASK)]:
        with (job/'stdout.jsonl').open(encoding='utf-8-sig') as stream:
            line=stream.readline().rstrip('\r\n')
        event=json.loads(line)
        check(event=={'type':'thread.started','thread_id':tid},label+' runtime identity')
        identity[label]={'path':(job/'stdout.jsonl').relative_to(ROOT).as_posix(),'selector':'first thread.started line','event':event,'selected_line_sha256_without_newline':sha_bytes(line.encode())}
    check(len({C_TASK,P_TASK,A_TASK})==3,'P C A distinct')

    delta=load(P/'precise-delta.json')['operations']
    intervals=defaultdict(list)
    for o in delta:
        sel=o['selector']; path=ROOT/o['path']; lines=path.read_text(encoding='utf-8-sig').splitlines()
        line=lines[sel['line_number']-1]
        check(sha_bytes(path.read_bytes())==o['file_sha256'],'delta file '+o['operation_id'])
        check(line==sel['line_text'] and lines.count(line)==1,'delta unique row '+o['operation_id'])
        check(sha_bytes(line.encode())==sel['line_sha256'],'delta row hash '+o['operation_id'])
        check(line.count(o['old'])==1,'delta old occurrence '+o['operation_id'])
        check(sha_bytes(o['old'].encode())==o['old_span_sha256'],'delta old hash '+o['operation_id'])
        check(sha_bytes(o['new'].encode())==o['new_span_sha256'],'delta new hash '+o['operation_id'])
        start=line.index(o['old']); end=start+len(o['old']); key=(o['path'],sel['line_number'])
        for a,b,oid in intervals[key]: check(end<=a or start>=b,'overlapping spans '+oid+' '+o['operation_id'])
        intervals[key].append((start,end,o['operation_id']))
        for rec in o.get('identical_archive_carriers',[]):
            check(sha_bytes((ROOT/rec['path']).read_bytes())==rec['sha256']==o['file_sha256'],'archive '+o['operation_id'])
    previews=load(P/'combined-preview.json')
    byid={o['operation_id']:o for o in delta}
    preview_operations=[]
    for r in previews:
        s=r['old_line']
        for oid in r['operations']:
            o=byid[oid]; check(s.count(o['old'])==1,'preview compose '+oid)
            s=s.replace(o['old'],o['new'],1); preview_operations.append(oid)
        check(s==r['new_line_preview'],'preview '+str((r['path'],r['line'])))
    check(Counter(preview_operations)==Counter(byid.keys()),'all operations once in previews')

    corpus=get_corpus()
    source={r.paragraph_id:r.zh_critical for r in corpus.paragraphs}
    source.update({r.paragraph_id:r.zh_critical for r in corpus.paratext_paragraphs})
    source.update({u.source_unit_id+'#heading':u.heading_critical for u in corpus.units})
    p_excerpts=[json.loads(l) for l in (P/'source-extracts.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    c_excerpts=load(JOB/'c-source-read.json')
    for label,rows in [('P mechanical only',p_excerpts),('C actual independent read',c_excerpts)]:
        for r in rows:
            check(source.get(r['anchor'])==r['text'],label+' anchor '+r['anchor'])
            check(sha_bytes(r['text'].encode())==r['text_sha256'],label+' text digest '+r['anchor'])
    routes=load(P/'affected-use-routing.json')['uses_and_explicit_exclusions']
    for i,r in enumerate(routes,1):check(r['anchor'] in source,'route anchor '+str(i))
    check(len(delta)==62 and len(previews)==50 and len(routes)==260,'declared review cardinalities')
    check(all(not r['naming_use_in_this_scope'] for r in routes if r['group']=='B1'),'B1 no English adoption')
    check(not routes[149]['naming_use_in_this_scope'] and routes[149]['anchor']=='SU-000192-P0177','Wang Lin fragments exclusion')
    # This verifies the presence of the reviewed defect; it does not approve it.
    check(routes[137]['anchor']=='SU-001847-P0040' and routes[137]['naming_use_in_this_scope'] is True,'C01 exact defective route still bound')
    check('原本阳光明媚' in source['SU-001847-P0040'],'C01 exact source evidence')
    if (JOB/'delta-review.json').exists():
        reviewed=load(JOB/'delta-review.json')['operations']
        check([r['operation_id'] for r in reviewed]==list(byid),'62 C dispositions')
        for r in reviewed:
            o=byid[r['operation_id']]
            check(r['new_span_sha256']==o['new_span_sha256'] and r['old_span_sha256']==o['old_span_sha256'],'C exact span binding '+r['operation_id'])
    if (JOB/'route-review.json').exists():
        reviewed=load(JOB/'route-review.json')['rows']
        check(len(reviewed)==260,'260 C route dispositions')
        for i,r in enumerate(reviewed,1):
            check(r['route_ordinal_1_based']==i and r['producer_route']==routes[i-1],'C route byte-content binding '+str(i))
        check(reviewed[137]['c_disposition']=='return_exact_route','C01 not marked support')
    if (JOB/'preview-review.json').exists():
        reviewed=load(JOB/'preview-review.json')['rows']
        check(len(reviewed)==50,'50 C preview dispositions')
        for a,b in zip(reviewed,previews):check(a['new_line_sha256']==sha_bytes(b['new_line_preview'].encode()),'C preview hash '+str(a['preview_ordinal_1_based']))

    pa={r['anchor'] for r in p_excerpts}; ca={r['anchor'] for r in c_excerpts}
    summary={'frozen_P_outputs':len(handoff['output_files_relative_to_job']),'P_locked_inputs':len(load(P/'input-locks.json')['files']),
        'upstream_reference_checks':len(load(P/'input-verification.json')['checks']),'interface_reference_checks':len(load(P/'interface-verification.json')['checks']),
        'unique_verified_input_paths':len(inputs),'exact_operations':len(delta),'combined_previews':len(previews),'route_rows':len(routes),
        'distinct_route_anchors':len({r['anchor'] for r in routes}),'P_source_excerpts_mechanically_verified':len(p_excerpts),
        'C_source_paragraphs_independently_read':len(ca),'C_read_overlap_with_P_excerpts':len(ca&pa),'C_read_outside_P_excerpt_set':len(ca-pa),
        'P_excerpts_not_claimed_as_C_read':len(pa-ca),'standard_pipeline_reproduced_sha256':EXPECTED,'M2_snapshot_sha256':M2,
        'Chinese_projection_sha256_host_declared_only':PROJECTION}
    report={'counter_task_id':C_TASK,'role':'counter-reviewer','stage':'M3','mechanical_status':'passed' if not failures else 'failed',
        'literary_recommendation':'support_62_exact_deltas_with_one_route_return_C01_not_accepted','failures':failures,'summary':summary,'input_checks':checks,
        'limits':'Read-only finite QA. No whole-project validation, repository writes, receipt, acceptance, future subject signature, or source-change installation. Hash checks are not literary reading.'}
    if write_reports:
        save('identity-evidence.json',identity)
        save('input-locks.json',{'counter_task_id':C_TASK,'primary_review_input':{'path':(P/'handoff-locks.json').relative_to(ROOT).as_posix(),'sha256':P_HANDOFF},
            'files':sorted(inputs.values(),key=lambda r:r['path']),'reading_authority':'reading-scope.md; checks alone do not establish reading','source_binding':summary})
        save('qa.json',report)
    print(json.dumps({'mechanical_status':report['mechanical_status'],'failures':failures,'summary':summary,'literary_recommendation':report['literary_recommendation']},ensure_ascii=False))
    if failures:raise SystemExit(1)
    return report

if __name__=='__main__':verify('--save' in sys.argv)
