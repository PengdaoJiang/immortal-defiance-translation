"""Read-only input inspection; local M3 evidence, never a source transform."""
from pathlib import Path
import json, hashlib, re, sys

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
AY = ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01'
BM = ROOT/'build/cli-construction/m3-organizations-counter-20261007-bm/job-01'
BX = ROOT/'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02'
TASK = '01a1161c-b448-7dc0-a222-1cd94c6b4898'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def dump(name, obj):
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen: no more writes'
    (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

action = sys.argv[1] if __name__ == '__main__' and len(sys.argv)>1 else None
if action=='init':
    identity = json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8').splitlines()[0])
    assert identity == {'type':'thread.started','thread_id':TASK}
    dump('identity-evidence.json', {'event':identity,'source':'this job host-maintained stdout.jsonl, first line','role':'producer'})
    checked=[]
    for folder,expected in [(AY,'9DF851EB73F5F78C2283EFF3BB77B82D920C97F01918EA2AB0A47140073327E8'),(BM,'05C195232C1BAC0F301ADFDA49FD6DA206E4EBEA42C77D56D6E0FE44AB0E2BDC'),(BX,'6B628AF414CD44A384987C46CD147063337470A17D6DBE0F351B73D62B504EE4')]:
        f=folder/'handoff-locks.json'; assert sha(f)==expected
        checked.append({'path':f.relative_to(ROOT).as_posix(),'sha256':expected,'kind':'dispatch-lock'})
        lock=json.loads(f.read_text(encoding='utf-8'))
        for key in ('inputs','reviewed_inputs','artifacts','outputs'):
            for item in lock.get(key,[]):
                p=Path(item['path']); p = p if p.is_absolute() else ((ROOT/p) if str(p).replace('\\','/').startswith('build/cli-construction/') else folder/p)
                assert sha(p)==item['sha256'],str(p)
                checked.append({'path':p.relative_to(ROOT).as_posix(),'sha256':item['sha256'],'kind':key})
    # All BX dependencies already locked by its input manifest are checked without claiming they were read.
    for item in json.loads((BX/'input-locks.json').read_text(encoding='utf-8'))['inputs']:
        p=ROOT/item['path']; assert sha(p)==item['sha256'],str(p)
        checked.append({'path':item['path'],'sha256':item['sha256'],'kind':'BX-dependency-hash-only-unless-reading-declared'})
    for rel in ['AGENTS.md','data/governance/schema.md','data/nomenclature/batches/attempts/M3-organizations-20261007-complete/adjudication.md','build/zh-critical.txt','build/manifests/paragraphs.jsonl','data/editorial/m2-chinese-nomenclature-snapshot.json']:
        p=ROOT/rel; checked.append({'path':rel,'sha256':sha(p),'kind':'direct'})
    unique={v['path']:v for v in checked}
    dump('input-locks.json',{'producer_task_id':TASK,'inputs':list(unique.values()),'limits':'Hashes bind input bytes; neither full reading nor adoption of every dependency is claimed. Host current-entry text was supplied in prompt; continuation page/history not re-read.'})
    ps=[json.loads(s) for s in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8')]
    selected=set(); reasons={}
    for i,p in enumerate(ps):
        if re.search('长尊|掌尊会',p['zh_critical']):
            for j in range(max(0,i-1),min(len(ps),i+2)):
                selected.add(j);reasons.setdefault(j,[]).append('institution occurrence plus complete adjacent paragraphs')
    ranges={930:[(21,36)],1195:[(1,4)],1387:[(54,74)],1388:[(1,9)],1506:[(28,75)],1513:[(20,29)],1517:[(8,34)],1518:[(10,16)],1524:[(1,30)],1643:[(1,60)],1680:[(1,6)]}
    for i,p in enumerate(ps):
        unit=int(p['source_unit_id'].split('-')[1]);n=p['ordinal']
        if any(a<=n<=b for a,b in ranges.get(unit,[])):
            selected.add(i);reasons.setdefault(i,[]).append('explicit continuous local reread: office/command/transmission/body/authority')
    rows=[]
    critical=(ROOT/'build/zh-critical.txt').read_text(encoding='utf-8')
    for i in sorted(selected):
        p=ps[i]; assert hashlib.sha256(p['zh_critical'].encode()).hexdigest().upper()==p['critical_sha256'];assert p['zh_critical'] in critical
        rows.append({'anchor':p['paragraph_id'],'source_sha256':p['critical_sha256'],'text':p['zh_critical'],'reason':sorted(set(reasons[i]))})
    dump('source-context.json',rows)
    print(json.dumps({'verified_input_files':len(unique),'context_paragraphs':len(rows),'context_characters':sum(len(x['text']) for x in rows)},ensure_ascii=False))
elif action=='read':
    rows=json.loads((JOB/'source-context.json').read_text(encoding='utf-8'))
    start,end=map(int,sys.argv[2:4])
    for i,p in enumerate(rows[start-1:end],start): print(f"[{i}] {p['anchor']} {p['text']}")
elif action=='supplement':
    ranges={431:[(54,56)],1354:[(16,27)],1393:[(14,24)],1402:[(10,24)],1414:[(49,60)],1415:[(1,5)],1516:[(14,18)],1517:[(35,40)],1651:[(1,9)]}
    rows=[]
    for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        p=json.loads(line);unit=int(p['source_unit_id'].split('-')[1]);n=p['ordinal']
        if any(a<=n<=b for a,b in ranges.get(unit,[])):
            rows.append({'anchor':p['paragraph_id'],'source_sha256':p['critical_sha256'],'text':p['zh_critical'],'reason':['retreat/failed inference/body aftermath/self-reference and one known cross-word false positive']})
    dump('source-context-supplement.json',rows)
    for p in rows: print(p['anchor'],p['text'])
