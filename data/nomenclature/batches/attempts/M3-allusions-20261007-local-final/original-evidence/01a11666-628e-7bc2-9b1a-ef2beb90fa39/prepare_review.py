from pathlib import Path
import json, hashlib, collections

JOB=Path(__file__).resolve().parent
ROOT=Path('.')
P=ROOT/'build/cli-construction/m3-allusions-local-rework-20261007-cn/job-01'
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def rec(p):
    b=p.read_bytes(); return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(b),'bytes':len(b)}
def j(p): return json.loads(p.read_text('utf-8-sig'))
def write(n,o): (JOB/n).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

assert not (JOB/'handoff-locks.json').exists()
event=json.loads((JOB/'stdout.jsonl').read_bytes().splitlines()[0])
assert event=={'type':'thread.started','thread_id':'01a11666-628e-7bc2-9b1a-ef2beb90fa39'}
assert sha((P/'handoff-locks.json').read_bytes())=='56D2739DD2F8FECB54B26142B4A720B19175EEB87C8CBF1FACE0DA769B53D982'
lock=j(P/'handoff-locks.json'); files=[rec(P/'handoff-locks.json')]
for f in lock['outputs']:
    r=rec(P/f['path']); assert r['sha256']==f['sha256'],f['path']; files.append(r)
payload=j(P/'replacement-payload.json'); changes=payload['changes']; groups=collections.defaultdict(list)
diff=(P/'payload-diff.md').read_text('utf-8')
for e in changes:
    p=ROOT/e['source_path']; b=p.read_bytes(); a=e['locator']['byte_start_0based']; z=e['locator']['byte_end_exclusive']
    assert sha(b)==e['source_sha256']
    assert b[a:z].decode()==e['old'] and b[:a].count(b'\n')+1==e['locator']['line_1based']
    assert b.decode().count(e['old'])==1
    assert e['old'] in diff and e['new'] in diff
    groups[p].append(e)
for p,es in groups.items():
    b=p.read_bytes(); last=len(b)
    for e in sorted(es,key=lambda x:x['locator']['byte_start_0based'],reverse=True):
        a=e['locator']['byte_start_0based']; z=e['locator']['byte_end_exclusive']; assert z<=last; last=a
        b=b[:a]+e['new'].encode()+b[z:]
    view=next((v for v in j(P/'effective-views.json')['views'] if v['source']['path']==p.relative_to(ROOT).as_posix()),None)
    if view: assert b==(P/view['path']).read_bytes() and sha(b)==view['sha256']
    files.append(rec(p))
for s in ['AGENTS.md','data/governance/schema.md','build/zh-critical.txt','build/manifests/paragraphs.jsonl','build/manifests/source-units.jsonl','data/editorial/m2-chinese-nomenclature-snapshot.json','data/nomenclature/batches/attempts/M3-allusions-20261007-local-issues/adjudication.md']:
    files.append(rec(ROOT/s))
assert sha((ROOT/'build/zh-critical.txt').read_bytes())==lock['source_locks']['critical_sha256']
assert sha((ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json').read_bytes())==lock['source_locks']['m2_snapshot_sha256']
assert j(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')['chinese_projection_sha256']==lock['source_locks']['chinese_projection_sha256']
paras={r['paragraph_id']:r for r in map(json.loads,(ROOT/'build/manifests/paragraphs.jsonl').read_text('utf-8-sig').splitlines())}
heads={r['source_unit_id']+'#heading':r for r in map(json.loads,(ROOT/'build/manifests/source-units.jsonl').read_text('utf-8-sig').splitlines())}
records=[]
for r in j(P/'source-evidence.json')['records']:
    a=r['anchor']; t=heads[a]['heading_critical'] if '#heading' in a else paras[a]['zh_critical']
    assert t==r['text'] and sha(t.encode())==r['text_sha256']
    records.append({'issue':r['issue'],'anchor':a,'text':t,'text_sha256':sha(t.encode()),'read_origin':'independently extracted from current manifests, P windows for navigation only'})
# Additional local windows are demanded by changed source withdrawals or modality review.
extra=[('R5-before',857,45,99),('R8-2030',41,24,32),('R8-2506',962,1,12),('R8-2723',191,106,114),('R8-3046',1580,40,52),('R8-2838',715,29,42),('R8-2838',806,24,36),('R8-1297',1729,44,60)]
seen={r['anchor'] for r in records}
for issue,su,start,end in extra:
    for n in range(start,end+1):
        a=f'SU-{su:06}-P{n:04}'
        if a in paras and a not in seen:
            t=paras[a]['zh_critical']; records.append({'issue':issue,'anchor':a,'text':t,'text_sha256':sha(t.encode()),'read_origin':'independent extra continuous window'});seen.add(a)
write('source-reading.json',{'source_locks':lock['source_locks'],'records':records,'note':'Extraction does not assert reading; actual read coverage reported after displayed reading.'})
for issue in dict.fromkeys(r['issue'] for r in records):
    (JOB/('read-'+issue+'.txt')).write_text('\n\n'.join(r['anchor']+'\n'+r['text'] for r in records if r['issue']==issue)+'\n',encoding='utf-8')
write('input-audit.json',{'counter_task_id':event['thread_id'],'producer_task_id':lock['producer_task_id'],'source_locks':lock['source_locks'],'files':files,'scope':'hash verification only; reading is separately recorded'})
write('payload-index.json',[{k:v for k,v in e.items() if k not in ['old','new']} for e in changes])
print(json.dumps({'counter':event['thread_id'],'locked_P_outputs':len(lock['outputs']),'exact_changes':len(changes),'source_records':len(records),'windows':dict(collections.Counter(r['issue'] for r in records))},ensure_ascii=False))
