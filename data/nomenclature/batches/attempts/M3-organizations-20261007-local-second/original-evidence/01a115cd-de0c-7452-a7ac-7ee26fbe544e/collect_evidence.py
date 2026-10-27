"""Read-only evidence slicing and hash checks; never writes upstream or assembles a subject."""
from pathlib import Path
import hashlib, json, re

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01'
C = ROOT / 'build/cli-construction/m3-organizations-counter-20261007-bm/job-01'
A = ROOT / 'data/nomenclature/batches/attempts/M3-organizations-20261007-local-issues/adjudication.md'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def main():
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen job'
    expected = {P/'handoff-locks.json':'9DF851EB73F5F78C2283EFF3BB77B82D920C97F01918EA2AB0A47140073327E8', C/'handoff-locks.json':'05C195232C1BAC0F301ADFDA49FD6DA206E4EBEA42C77D56D6E0FE44AB0E2BDC'}
    for p, h in expected.items():
        assert sha(p) == h, str(p)
    plock = json.loads((P/'handoff-locks.json').read_text(encoding='utf-8'))
    clock = json.loads((C/'handoff-locks.json').read_text(encoding='utf-8'))
    manifests = {}
    for base, doc in [(P,plock),(C,clock)]:
        for group in ['artifacts','inputs','reviewed_inputs']:
            for entry in doc.get(group,[]):
                if isinstance(entry,dict) and 'path' in entry and 'sha256' in entry:
                    q=Path(entry['path'])
                    if not q.is_absolute(): q=base/q
                    manifests[str(q.resolve())]=entry['sha256'].upper()
    files=[ROOT/'AGENTS.md', A, P/'handoff-locks.json',C/'handoff-locks.json',P/'handoff.md',C/'handoff.md',C/'counter-review.md']
    texts=['producer.md','use-review.md','use-decisions.tsv','choices.tsv','use-map.tsv','additional-surfaces.tsv','n2-sources.md','build/inherited/producer.md','build/inherited/use-review.md','build/inherited/use-decisions.tsv','build/inherited/additional-surfaces.tsv','build/inherited/n2-sources.md']
    files += [P/x for x in texts]
    files += [P/'build/inputs'/x for x in ['forms.tsv','items.tsv','chinese-origins.tsv','paragraphs.jsonl','zh-critical.txt','m2-chinese-nomenclature-snapshot.json']]
    files += [ROOT/'build/zh-critical.txt',ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json']
    locks=[]
    for p in files:
        h=sha(p); bound=manifests.get(str(p.resolve()),expected.get(p))
        if bound: assert h==bound,(str(p),h,bound)
        locks.append({'path':p.as_posix(),'sha256':h,'bytes':p.stat().st_size,'prior_handoff_sha256':bound,'verified_against_prior_handoff':bool(bound)})
    assert sha(ROOT/'build/zh-critical.txt') == plock['fixed_versions']['critical_sha256']
    assert sha(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json') == plock['fixed_versions']['m2_snapshot_sha256']
    event=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
    assert event['type']=='thread.started'
    out={'identity_event':event,'identity_source':'host-maintained stdout.jsonl first record','fixed_versions':plock['fixed_versions'],'projection_verification':'F0CA is inherited from the locked M2 snapshot and P handoff; no fresh all-project projection recomputation','inputs':locks}
    (JOB/'input-locks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    # Exact windows chosen for R1-R4, not a new exhaustive organizational reading.
    windows={391:[(53,58)],874:[(12,18)],930:[(23,30)],931:[(36,45)],1191:[(16,22)],1194:[(1,7),(18,37),(50,53)],1195:[(1,18)],1296:[(14,21)],1307:[(52,57)],1308:[(19,23)],1309:[(25,37),(48,52)],1310:[(1,12)],1313:[(1,8)],1386:[(25,33)],1447:[(1,7)],1506:[(29,37),(54,59)]}
    selected=[]; all_hits=[]
    for line in (P/'build/inputs/paragraphs.jsonl').open(encoding='utf-8'):
        r=json.loads(line); su=int(r['source_unit_id'].split('-')[1]); n=r['ordinal']
        if '月噬' in r['zh_critical'] or '人仙道' in r['zh_critical']:
            all_hits.append({'anchor':r['paragraph_id'],'text':r['zh_critical']})
        if any(lo<=n<=hi for lo,hi in windows.get(su,[])):
            selected.append(r)
    critical=(ROOT/'build/zh-critical.txt').read_text(encoding='utf-8')
    for r in selected:
        assert r['zh_critical'] in critical,r['paragraph_id']
        assert hashlib.sha256(r['zh_critical'].encode()).hexdigest().upper()==r['critical_sha256']
    (JOB/'source-evidence.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in selected),encoding='utf-8')
    (JOB/'source-evidence.md').write_text('# 本次直接回源的连续窗口\n\n来自固定 paragraphs.jsonl；每段 critical 文本逐字存在于根 B571 读本。分组窗口外内容不冒称重读。\n\n'+'\n\n'.join(r['paragraph_id']+'\n\n'+r['zh_critical'] for r in selected)+'\n',encoding='utf-8')
    (JOB/'source-hit-inventory.json').write_text(json.dumps(all_hits,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    pattern=re.compile(r'Moon-Devour|Moon-Eater|Renxiandao|Rendaoxian|河族|人仙道|primordial immortal clans|Primordial Immortal Clan|月噬')
    matches=[]
    for f in texts:
        for n,line in enumerate((P/f).read_text(encoding='utf-8').splitlines(),1):
            if pattern.search(line): matches.append({'file':f,'line':n,'text':line})
    (JOB/'affected-field-inventory.json').write_text(json.dumps(matches,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'task_id':event['thread_id'],'verified_inputs':len(locks),'direct_source_paragraphs':len(selected),'source_units':len(windows),'moon_hit_paragraphs':sum('月噬' in x['text'] for x in all_hits),'renxiandao_hit_paragraphs':sum('人仙道' in x['text'] for x in all_hits),'field_inventory_matches':len(matches)},ensure_ascii=False))

if __name__=='__main__': main()
