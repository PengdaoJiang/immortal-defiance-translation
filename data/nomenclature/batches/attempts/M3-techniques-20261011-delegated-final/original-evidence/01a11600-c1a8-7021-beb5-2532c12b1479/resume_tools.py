"""Job-local navigation and byte locks; no editorial acceptance or root writes."""
from pathlib import Path
import json, hashlib, sys
import re
import csv, datetime
ROOT=Path(r'.')
JOB=Path(__file__).resolve().parent
OLD=ROOT/'build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-01'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def lock():
    identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert identity['type']=='thread.started'
    old_identity=json.loads((OLD/'stdout.jsonl').open(encoding='utf-8').readline())
    paths=['producer.md','n2-sources.md','input-locks.json','reader.py','scope-inputs.json','candidate-passages.jsonl','supplement-passages.jsonl','supplement-overlaps.jsonl','supplement-queries.json','variant-passages.jsonl']
    paths += [p.relative_to(OLD).as_posix() for p in sorted((OLD/'english-evidence').rglob('*')) if p.is_file()]
    records=[dict(path=p.relative_to(ROOT).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in [OLD/x for x in paths]]
    inherited=json.loads((OLD/'input-locks.json').read_text(encoding='utf-8-sig'))
    checked=[dict(**r,current_sha256=sha(ROOT/r['path']),matches=sha(ROOT/r['path'])==r['sha256']) for r in inherited]
    out=dict(producer_task_id=identity['thread_id'],identity_evidence='stdout.jsonl:first thread.started',inherited_producer_task_id=old_identity['thread_id'],inherited_status='incomplete; stopped at 7200-second deadline, 2026-10-07 18:51 +08:00',inherited_outputs=records,inherited_input_check=checked)
    (JOB/'resume-input-locks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(identity=identity,old_identity=old_identity,files=len(records),drift=[r for r in checked if not r['matches']]),ensure_ascii=False))
def oldread(start,chars):
    s=(OLD/'producer.md').read_text(encoding='utf-8')
    end=min(start+chars,len(s))
    print(s[start:end]); print('OLD CHARS',start,end,'TOTAL',len(s),'NEXT',end)
def sread(start,chars):
    total=0;last=start-1
    for line in (OLD/'supplement-passages.jsonl').read_text(encoding='utf-8').splitlines()[start-1:]:
        x=json.loads(line); out=f"[S{x['n']}] {x['anchor']} {'/'.join(h['form'] for h in x['hits'])}\n{x['text']}\n"
        if total+len(out)>chars and total: break
        print(out);total+=len(out);last=x['n']
    print('END',last,'NEXT',last+1,'CHARS',total)
def auditlog():
    events=[json.loads(s) for s in (OLD/'stdout.jsonl').read_text(encoding='utf-8').splitlines()]
    rows=[]; seen=set()
    for e in events:
        item=e.get('item',{}); out=item.get('aggregated_output','')
        if e['type']!='item.completed' or item.get('type')!='command_execution': continue
        nums=[int(n) for n in re.findall(r'^\[S(\d+)\]',out,re.M)]
        if nums:
            seen.update(nums); rows.append(dict(event_id=item['id'],first=min(nums),last=max(nums),count=len(set(nums)),truncation=('truncated' in out),command=item.get('command','')))
    notes=(OLD/'producer.md').read_text(encoding='utf-8')
    noted=set()
    for a,b in re.findall(r'S(\d+)—(\d+)(?:已完整展示并读|完整读)',notes):noted.update(range(int(a),int(b)+1))
    report=dict(old_log_path=(OLD/'stdout.jsonl').relative_to(ROOT).as_posix(),old_log_sha256=sha(OLD/'stdout.jsonl'),old_task_id=events[0]['thread_id'],supplement_commands=rows,displayed_count=len(seen),missing_display=sorted(set(range(1,4409))-seen),saved_notes_covered=len(noted),missing_saved_notes=sorted(set(range(1,4409))-noted),limits='Output markers alone are not a reading claim. Inheritance is supported jointly by saved literary notes and full tool-output records; uncertain or truncated regions require inspection.')
    (JOB/'inherited-reading-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='supplement_commands'},ensure_ascii=False));print('\n'.join(str({k:v for k,v in r.items() if k!='command'}) for r in rows))
def coverage():
    events=[json.loads(s) for s in (OLD/'stdout.jsonl').read_text(encoding='utf-8').splitlines()]
    outputs='\n'.join(e.get('item',{}).get('aggregated_output','') for e in events if e['type']=='item.completed' and e.get('item',{}).get('type')=='command_execution').replace('\r','')
    reports=[]; union=set()
    for name in ['candidate-passages.jsonl','supplement-passages.jsonl','supplement-overlaps.jsonl','variant-passages.jsonl']:
        rs=[json.loads(s) for s in (OLD/name).read_text(encoding='utf-8').splitlines()]
        missing=[]
        for r in rs:
            union.add(r['anchor'])
            if r['text'].strip().replace('\r','') not in outputs:missing.append({'anchor':r['anchor'],'n':r.get('n'),'text_chars':len(r['text'])})
        reports.append(dict(path=name,records=len(rs),literal_full_text_found=len(rs)-len(missing),not_literal_found=missing))
    out=dict(method='Exact full-paragraph text in completed command outputs, CR normalized; proves actual returned text only, not independent literary reading. Read attribution remains in producer.md.',reports=reports,unique_navigation_anchors=len(union))
    (JOB/'display-coverage-audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(out,ensure_ascii=False))
def interface_locks():
    paths=['data/nomenclature/batches/attempts/M3-abilities-20261007-complete/adjudication.md','data/nomenclature/batches/attempts/M3-abilities-20261007-local-final/adjudication.md','data/nomenclature/batches/attempts/M3-formations-20261007-local-final/adjudication.md','data/nomenclature/batches/attempts/M3-N2N4-0079-20261007-three-route-final/adjudication.md','data/nomenclature/batches/attempts/M3-abilities-20261007-complete/counter-item-review.md','data/nomenclature/batches/attempts/M3-abilities-20261007-complete/counter-form-review.md','data/nomenclature/batches/attempts/M3-abilities-20261007-complete/producer-continuation.md','build/cli-construction/m3-resume-natural-producers-20261007-ay/job-05/handoff-locks.json','build/cli-construction/m3-resume-natural-producers-20261007-ay/job-05/producer.md','build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-01/producer.md']
    # The af absolute path is obtained from the established handoff if differently named.
    records=[]
    for rel in paths:
        p=ROOT/rel
        if p.exists():records.append(dict(path=rel,sha256=sha(p),reading_scope='A full; P/C only exact roots and cross-package interfaces; inherited P contact retains original authorship'))
        else:print('unresolved path, not locked',rel)
    (JOB/'interface-locks.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('interface locks',len(records))
def evidence():
    ranges=[(873,37,37),(2007,35,57),(1474,1,14),(1409,27,42),(592,19,28),(1200,1,12),(823,19,20),(1844,40,57),(1857,13,32),(1252,58,61),(1818,35,48),(1828,30,35),(1976,20,28),(2006,20,55),(2007,1,34),(1475,24,40),(1858,25,46),(2023,43,55),(2056,35,65),(2057,1,14)]
    singles=[(718,21),(718,23),(977,26),(979,30),(1820,12),(1849,36),(1880,20),(1701,32),(2046,3)]
    selected={f'SU-{u:06d}-P{n:04d}' for u,a,b in ranges for n in range(a,b+1)}|{f'SU-{u:06d}-P{n:04d}' for u,n in singles}
    allrows=[json.loads(s) for s in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()]
    for r in allrows:
        if r['paragraph_id'].startswith(('SU-001280-','SU-001532-','SU-001525-')) and any(w in r['zh_critical'] for w in ['辰','皇','斗','法轮','役灵印']):selected.add(r['paragraph_id'])
    out=[dict(anchor=r['paragraph_id'],text=r['zh_critical'],source_line=r['source_line'],source='build/manifests/paragraphs.jsonl',reader_task_id='01a11600-c1a8-7021-beb5-2532c12b1479') for r in allrows if r['paragraph_id'] in selected]
    assert len(out)==len(selected)
    (JOB/'local-source-evidence.json').write_text(json.dumps(dict(source_sha256=sha(ROOT/'build/manifests/paragraphs.jsonl'),scope='Only exact paragraphs actually displayed and read in this continuation; some were first read from the stopped producer last tool event. Not a full-corpus new-reading claim.',passages=out),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('new task exact source passages saved',len(out))
def qa(write=False):
    d=json.loads((OLD/'scope-inputs.json').read_text(encoding='utf-8'))
    def tab(p):return list(csv.DictReader(p.open(encoding='utf-8-sig'),delimiter='\t'))
    rs=tab(JOB/'selections.tsv'); fs=tab(JOB/'forms.tsv'); ds=tab(JOB/'discovered-surfaces.tsv')
    assert len(rs)==445 and len({r['item_id'] for r in rs})==445
    assert {r['item_id'] for r in rs}=={r['item_id'] for r in d['items']}
    current=[r for r in tab(ROOT/'data/nomenclature/items.tsv') if r['kind']=='technique' and r['research_status']!='deprecated']
    assert {r['item_id'] for r in current}=={r['item_id'] for r in rs}
    assert len(fs)==134 and len({r['form_id'] for r in fs})==134
    assert {r['form_id'] for r in fs}=={r['form_id'] for r in d['forms']}
    for r in rs+fs+ds:assert None not in r and all(v is not None and v!='' for v in r.values()),r
    for r in rs:
        assert r['profile'] in {'G','M','A','C','R','W','E','S','T'}
        assert all(v in {'L','DAO','WARD','INCANTATION','FACE','QIXI','VAJRA','STEMS','BDK','WANGWEI','ASURA','GU','MANDATE','POWER','MOVE','SPEAR'} for v in r['n2_basis'].split(';'))
    for r,key in [(r,'english_main') for r in rs]+[(r,'english_surface') for r in fs]+[(r,'english') for r in ds]:
        assert re.search('[A-Za-z]',r[key]) and not re.search('[\u3400-\u9fff]',r[key]),r
        assert not re.search(r'divine sense|Origin power|Heavenly.Demon|Ancient Demon',r[key],re.I),r
    for r in ds:
        assert all(i in {x['item_id'] for x in rs} or i=='INTERFACE' for i in r['item_or_interface'].split(';')),r
    locks=json.loads((JOB/'resume-input-locks.json').read_text(encoding='utf-8'))
    for r in locks['inherited_outputs']:assert sha(ROOT/r['path'])==r['sha256'],r['path']
    for r in locks['inherited_input_check']:assert sha(ROOT/r['path'])==r['sha256'],r['path']
    for r in json.loads((JOB/'interface-locks.json').read_text(encoding='utf-8')):assert sha(ROOT/r['path'])==r['sha256'],r['path']
    assert json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())['thread_id']==locks['producer_task_id']=='01a11600-c1a8-7021-beb5-2532c12b1479'
    audit=json.loads((JOB/'display-coverage-audit.json').read_text(encoding='utf-8'))
    assert all(not r['not_literal_found'] for r in audit['reports'])
    result=dict(scope_exact=445,forms_exact=134,discovered_surface_or_construct_rules=len(ds),source_paragraphs_new_task=len(json.loads((JOB/'local-source-evidence.json').read_text(encoding='utf-8'))['passages']),input_locks_unchanged=True,english_roots_consistent=True,identity='01a11600-c1a8-7021-beb5-2532c12b1479',literary_limits='Mechanical integrity only; no bilingual counter-review, adjudication, root merge, receipts, future subjects, M3 acceptance or translation.')
    if write:(JOB/'qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
def labels():
    d=json.loads((OLD/'scope-inputs.json').read_text(encoding='utf-8'))
    for file,kind,key in [('selections.tsv','items','item_id'),('forms.tsv','forms','form_id')]:
        p=JOB/file
        with p.open(encoding='utf-8',newline='') as f:
            reader=csv.DictReader(f,delimiter='\t');names=list(reader.fieldnames);rs=list(reader)
        metadata={r[key]:r for r in d[kind]}
        added=['zh_form','source_entry_anchor']+(['item_id'] if kind=='forms' else [])
        names=[key]+added+[n for n in names if n not in added and n!=key]
        for r in rs:
            r['zh_form']=metadata[r[key]]['zh_form'];r['source_entry_anchor']=metadata[r[key]]['context_anchor']
            if kind=='forms':r['item_id']=metadata[r[key]]['item_id']
        with p.open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=names,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rs)
    print('source labels attached, literary English unchanged')
def freeze():
    identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert identity=={'type':'thread.started','thread_id':'01a11600-c1a8-7021-beb5-2532c12b1479'}
    report=json.loads((JOB/'qa.json').read_text(encoding='utf-8'))
    assert report['scope_exact']==445 and report['forms_exact']==134 and report['input_locks_unchanged']
    names=['producer.md','selections.tsv','forms.tsv','discovered-surfaces.tsv','use-rules.md','n2-sources.md','local-chinese-needs.md','local-source-evidence.json','resume-input-locks.json','interface-locks.json','inherited-reading-audit.json','display-coverage-audit.json','qa.json','resume_tools.py']
    outputs=[dict(path=(JOB/n).relative_to(ROOT).as_posix(),sha256=sha(JOB/n),bytes=(JOB/n).stat().st_size) for n in names]
    extra=['data/cli-construction/m3-techniques-complete-producer-20261007.txt','data/cli-construction/m3-techniques-resume-complete-producer-20261007.txt',str((OLD/'request.json').relative_to(ROOT)).replace('\\','/'),str((OLD/'stdout.jsonl').relative_to(ROOT)).replace('\\','/')]
    inputs=[dict(path=p,sha256=sha(ROOT/p)) for p in extra]
    out=dict(artifact_type='literary-producer-handoff-only',producer_task_id=identity['thread_id'],identity_evidence=dict(path='stdout.jsonl',event='first thread.started',value=identity),inherited_producer_task_id='01a1158f-57ad-7b42-b957-86a869552d37',inherited_stop='2026-10-07T18:51:18+08:00; host timeout after 7200 seconds, no completed handoff',status='complete-literary-proposal-for-independent-counter-review',frozen=True,accepted=False,frozen_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),path_base=str(ROOT),outputs=outputs,additional_inputs=inputs,input_manifests=['resume-input-locks.json','interface-locks.json'],source_binding=dict(critical='B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',paragraphs='4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',m2_snapshot='D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',chinese_projection='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'),scope=report,effective_order=['Current job exact local usage decisions and complete phrases','Current forms.tsv / discovered-surfaces.tsv','Current selections.tsv and shared profiles','Locked original producer readable judgments and source/N2 evidence, with original attribution'],reading=dict(inherited_normative_candidates=8963,inherited_supplement_queries=198,inherited_supplement_new=4408,inherited_supplement_overlap=5132,inherited_variant_total=238,inherited_variant_new=97,inherited_unique_navigation_anchors=13468,new_task_source_paragraphs=report['source_paragraphs_new_task'],limit='Candidate counts are not true uses. Inherited literary reading remains old P; raw command text confirms display only. Last old tool event was read and judged in this continuation.'),handoff_requirements=['Independent bilingual C examines this frozen effective P and its inherited judgments','Applicable independent A after real C; no simulated or inherited signatures','Root handles the pinpointed NOM-003122 Chinese construction explanation before approving its English, retaining scope and old hashes','Root handles semantic mechanical projection, actual subjects/receipts, cross-package interfaces and standard M3 QA on actual bytes'],no_authority_for=['formal table writes','receipts','future subjects','M3 project acceptance','M4/TP5','pilot or full translation','publication or push'])
    (JOB/'handoff-locks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('FROZEN',sha(JOB/'handoff-locks.json'))
if __name__=='__main__':
    if (JOB/'handoff-locks.json').exists():
        assert sys.argv[1]=='qa' and '--write' not in sys.argv,'Frozen outputs must not be rewritten.'
    if sys.argv[1]=='lock':lock()
    elif sys.argv[1]=='oldread':oldread(int(sys.argv[2]),int(sys.argv[3]))
    elif sys.argv[1]=='sread':sread(int(sys.argv[2]),int(sys.argv[3]))
    elif sys.argv[1]=='auditlog':auditlog()
    elif sys.argv[1]=='coverage':coverage()
    elif sys.argv[1]=='interfaces':interface_locks()
    elif sys.argv[1]=='evidence':evidence()
    elif sys.argv[1]=='qa':qa('--write' in sys.argv)
    elif sys.argv[1]=='labels':labels()
    elif sys.argv[1]=='freeze':freeze()
