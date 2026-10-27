from pathlib import Path
import json, hashlib

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT/'build/cli-construction/m3-final-natural-producers-20261007-bp/job-01'
C = ROOT/'build/cli-construction/m3-ready-counters-species-local-20261007-by/job-02'
TP = ROOT/'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03'
TC = ROOT/'build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01'
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def record(p):
    b=p.read_bytes()
    return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(b),'bytes':len(b)}
def write(name,value):
    (JOB/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if __name__ == '__main__':
    assert not (JOB/'handoff-locks.json').exists(), 'frozen'
    audit=[]
    locks=[(P,'B3CA4069DAE8939323421FA475A0D9CA5C947042B008BA750FEF2942BDBF8F5F'),(C,'E04A3DE78B17E953EBD6C6FF38639368376BB2BF0BFACDBACBEC642C3FEC5119'),(TP,'A54706D15CFACE098A2CD5255BB5C853B21D4B34C3B6C95CCAE94210B64D50A3'),(TC,None)]
    for d,expected in locks:
        h=d/'handoff-locks.json'; r=record(h)
        if expected: assert r['sha256']==expected
        obj=json.loads(h.read_text('utf-8-sig')); assert obj['frozen']
        audit.append(r|{'read_scope':'identity, source binding, output locks; not whole-package literary rereading'})
        for out in obj['outputs']:
            p=(ROOT if out['path'].startswith('build/') else d)/out['path']
            a=record(p); assert a['sha256']==out['sha256'], str(p)
            audit.append(a|{'read_scope':'hash verification only unless listed in rework.md'})
    for out in json.loads((C/'handoff-locks.json').read_text('utf-8-sig'))['reviewed_producer']['literary_files']:
        assert record(P/out['path'])['sha256']==out['sha256']
    ap=ROOT/'data/nomenclature/batches/attempts/M3-allusions-20261007-local-issues/adjudication.md'
    assert record(ap)['sha256']=='728C19DF0E5434696D97FA266F8F9A29E22EBAEA0654A0B0C49A499685066FE1'
    audit.append(record(ap)|{'read_scope':'complete'})
    for f in ['AGENTS.md','data/governance/schema.md','build/zh-critical.txt','build/manifests/paragraphs.jsonl','build/manifests/source-units.jsonl','build/manifests/paratext.jsonl','data/editorial/m2-chinese-nomenclature-snapshot.json','data/nomenclature/items.tsv','data/nomenclature/forms.tsv']:
        audit.append(record(ROOT/f))
    source_locks=json.loads((C/'handoff-locks.json').read_text('utf-8-sig'))['source_locks']
    assert record(ROOT/'build/zh-critical.txt')['sha256']==source_locks['critical_sha256']
    assert record(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')['sha256']==source_locks['m2_snapshot_sha256']
    write('input-audit.json',{'scope':'direct locks and listed bytes only; mechanical checks do not certify reading','source_locks':source_locks,'files':audit})
    windows=[('R1',674,48,69),('R2',932,51,62),('R2',933,1,16),('R4',1389,45,55),('R5',1344,1,10),('R5',858,1,9),('R5',717,50,57),('R5',167,94,101),('R5',1478,54,60),('R5',1077,54,61),('R5',2030,1,6),('R6',973,41,55),('R6',974,34,41),('R6',1058,23,30),('R6',1058,46,53),('R6',1059,1,9),('R6',1060,1,10),('R6',1061,31,39),('R6',1062,1,7),('R6',1230,19,34),('R6',1244,43,54),('R6',1868,1,18),('R6',1868,30,52),('R6',1869,1,16),('R7',1471,21,32)]
    paras=[json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text('utf-8-sig').splitlines()]
    by_id={r['paragraph_id']:r for r in paras}
    selected=[]
    for issue,su,start,end in windows:
        for n in range(start,end+1):
            k=f'SU-{su:06}-P{n:04}'
            if k not in by_id: continue
            r=by_id[k]; assert sha(r['zh_critical'].encode())==r['critical_sha256']
            selected.append({'issue':issue,'window':f'SU-{su:06}-P{start:04}..P{end:04}','anchor':k,'source_sha256':source_locks['critical_sha256'],'text_sha256':r['critical_sha256'],'text':r['zh_critical']})
    units=[json.loads(l) for l in (ROOT/'build/manifests/source-units.jsonl').read_text('utf-8-sig').splitlines()]
    for r in units:
        n=r['ordinal']
        if n in [674,1389,1868] or 2013<=n<=2023:
            selected.append({'issue': 'R3' if 2013<=n<=2023 else {674:'R1',1389:'R4',1868:'R6'}[n],'anchor':r['source_unit_id']+'#heading','source_sha256':source_locks['critical_sha256'],'text_sha256':sha(r['heading_critical'].encode()),'text':r['heading_critical']})
    write('source-evidence.json',{'source_manifest':record(ROOT/'build/manifests/paragraphs.jsonl'),'heading_manifest':record(ROOT/'build/manifests/source-units.jsonl'),'records':selected})
    hits=[{'anchor':r['paragraph_id'],'text':r['zh_critical'],'text_sha256':r['critical_sha256']} for r in paras if '海日' in r['zh_critical']]
    write('sea-sun-hits.json',{'scope':'paragraphs containing 海日, current generated manifest; not all Waning Night uses','hits':hits})
    print(json.dumps({'verified_input_files':len(audit),'source_records':len(selected),'sea_sun_hits':len(hits)},ensure_ascii=False))
