"""Finite identity/lock/anchor/coverage QA, without literary adjudication."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json, hashlib, re, collections
from inspect_scope import ROOT, JOB, AY, BX, TASK, sha, dump

def check_all():
    checks=[]
    def check(label,ok,detail=None):
        checks.append({'check':label,'pass':bool(ok),'detail':detail})
    identity=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8').splitlines()[0])
    check('own thread.started identity',identity=={'type':'thread.started','thread_id':TASK})
    manifest=json.loads((JOB/'input-locks.json').read_text(encoding='utf-8'))
    for x in manifest['inputs']:
        check('input hash unchanged',sha(ROOT/x['path'])==x['sha256'],x['path'])
    snap=json.loads((ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json').read_text(encoding='utf-8'))
    check('snapshot Chinese projection binding',snap['chinese_projection_sha256']=='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C')
    delta=json.loads((JOB/'precise-delta.json').read_text(encoding='utf-8'))
    check('finite eight carrier overlays',len(delta['operations'])==8)
    for i,o in enumerate(delta['operations']):
        p=ROOT/o['path'];t=p.read_text(encoding='utf-8').splitlines()[o['selector']['line_1_based']-1]
        check('delta old exact line',t==o['old'] and sha(p)==o['file_sha256'],i)
        check('delta old line hash',hashlib.sha256(t.encode()).hexdigest().upper()==o['selector']['line_sha256'],i)
        rebuilt=t
        for c in reversed(o['change_spans']):
            a,z=c['span_0_based'];check('delta substring old',t[a:z]==c['old'],i)
            rebuilt=rebuilt[:a]+c['new']+rebuilt[z:]
        check('delta new reproducible',rebuilt==o['new'],i)
        check('new judgment identity not ancestor',o['new_judgment_producer_task_id']==TASK,i)
    bxd=json.loads((BX/'precise-delta.json').read_text(encoding='utf-8'))
    check('all 54 BX operations retained',len(delta['bx_operations_retained'])==len(bxd['operations'])==54)
    for i,x in enumerate(delta['bx_operations_retained']):
        h=hashlib.sha256(json.dumps(bxd['operations'][i],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper()
        check('BX operation exact retention',x['record_sha256']==h,i)
    carrier=json.loads((JOB/'carrier-inventory.json').read_text(encoding='utf-8'))
    for x in carrier:
        if 'file_sha256' in x:check('carrier unchanged',sha(ROOT/x['path'])==x['file_sha256'],x['path'])
    ps=[json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8')]
    byid={p['paragraph_id']:p for p in ps}
    check('1194 locator actual bound',max(p['ordinal'] for p in ps if p['source_unit_id']=='SU-001194')==52)
    check('1195 real unresolved surface','掌尊会' in byid['SU-001195-P0001']['zh_critical'])
    read=[]
    for fn in ['source-context.json','source-context-supplement.json','bare-name-read-paragraphs.json']:
        for x in json.loads((JOB/fn).read_text(encoding='utf-8')):
            p=byid[x['anchor']];check('read excerpt exact',x['text']==p['zh_critical'] and x['source_sha256']==p['critical_sha256'],[fn,x['anchor']]);read.append(x['anchor'])
    check('distinct declared reread count',len(set(read))==487)
    u=json.loads((JOB/'use-bindings.json').read_text(encoding='utf-8'));bucket=collections.defaultdict(list)
    for i,b in enumerate(u):
        p=byid[b['anchor']];a,z=b['span_0_based'];bucket[b['anchor']].append((a,z,i))
        check('use anchor/span/hash exact',p['zh_critical'][a:z]==b['surface'] and p['critical_sha256']==b['source_sha256'],i)
        if b['item_ids'] and 'NOM-000831' in b['item_ids']:
            check('831 active unit has chosen root','Changzun' in b['new'] and 'Elder Venerables' not in b['new'],i)
        if b['surface']=='掌尊会':check('no covert palm-surface identity adoption',b['item_ids']==[] and b['new']=='the Assembly of the Presiding Venerable',i)
    for pid,spans in bucket.items():
        spans.sort()
        check('nonoverlapping emission spans',all(x[1]<=y[0] for x,y in zip(spans,spans[1:])),pid)
    for term in ['长尊会','掌尊会','大司','云落','长尊']:
        n=0
        for p in ps:
            for m in re.finditer(term,p['zh_critical']):
                n+=1;hits=[i for a,z,i in bucket[p['paragraph_id']] if a<=m.start() and m.end()<=z]
                check('finite literal occurrence has one disposition',len(hits)==1,[term,p['paragraph_id'],m.start()])
        check('literal census',n=={'长尊会':92,'掌尊会':2,'大司':106,'云落':124,'长尊':93}[term],[term,n])
    bxb=json.loads((BX/'dasi-use-bindings.json').read_text(encoding='utf-8'))
    for i,b in enumerate(bxb):
        hits=[x for x in u if any(y['array_index']==i for y in x['bx_exact_inputs'])]
        check('BX span one effective continuation',len(hits)==1,i)
        if len(hits)==1:
            x=hits[0];e=x['bx_exact_inputs'][0]
            check('BX exact old rendering/span',e['old_english']==b['new'] and e['old_span']==b['span_0_based'] and e['old_surface']==b['surface'],i)
            check('BX rendering retained or two explicit expansions',x['new']==b['new'] or (x['anchor'] in ['SU-001353-P0050','SU-001389-P0037'] and x['surface']=='长尊会的云落大司' and x['new']=='Grand Diviner Yunluo of the Changzun Council'),i)
    cv=json.loads((JOB/'coverage.json').read_text(encoding='utf-8'))
    check('87 inherited AY anchor routes',len(cv['AY_831_anchor_routes'])==87)
    for x in cv['AY_831_anchor_routes']:check('AY route valid indices',all(u[i]['anchor']==x['AY_use_map_anchor'] for i in x['CE_use_binding_indices']),x['AY_use_map_anchor'])
    check('no institution added to 97 short title spans',sum(b['disposition']=='inherit unchanged BX title/name phrase' for b in u)==97 and all('Council' not in b['new'] for b in u if b['disposition']=='inherit unchanged BX title/name phrase'))
    check('nine complete institution-office spans',sum(b['surface'].startswith('长尊会') and b['surface']!='长尊会' for b in u)==9)
    return {'producer_task_id':TASK,'role':'producer','stage':'M3','status':'finite mechanical QA only; no literary acceptance',
        'counts':{'checks':len(checks),'failed':sum(not c['pass'] for c in checks),'input_files':len(manifest['inputs']),'carrier_changes':8,'BX_operations_retained':54,'use_records':len(u),'reread_unique_paragraphs':len(set(read))},
        'checks':checks,'limits':['Does not establish literary quality, identity co-reference, cultural claims or M3 acceptance.','Verifies locked input bytes, not the entire unrelated repository.','No novel_pipeline mutation command was needed: this job proposes a review overlay, not a source or formal table transformation.']}

if __name__=='__main__':
    report=check_all()
    if not (JOB/'handoff-locks.json').exists():dump('verification.json',report)
    print(json.dumps(report['counts'],ensure_ascii=False))
    for c in report['checks']:
        if not c['pass']:print(json.dumps(c,ensure_ascii=False))
    raise SystemExit(1 if report['counts']['failed'] else 0)
