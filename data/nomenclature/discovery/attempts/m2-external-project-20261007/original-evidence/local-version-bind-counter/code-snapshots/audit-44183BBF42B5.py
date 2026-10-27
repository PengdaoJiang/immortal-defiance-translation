"""Read-only comparison of locked inputs; writes only this review job's reports."""
import csv, hashlib, json, sys
from pathlib import Path
from collections import Counter

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
PJOB = ROOT/'build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01'
CAND = PJOB/'build/candidate-root'
OLD = ROOT/'build/cli-construction/root-m2-combined-20261004-p'
OUT = JOB/'build'
OUT.mkdir(exist_ok=True)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter='\t'))
def save(name, value):
    (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def jdiff(a,b,path=''):
    if isinstance(a,dict) and isinstance(b,dict):
        return [d for k in sorted(a.keys()|b.keys()) for d in jdiff(a.get(k),b.get(k),path+'/'+k)]
    if isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
        return [d for i,(x,y) in enumerate(zip(a,b)) for d in jdiff(x,y,path+'/'+str(i))]
    return [] if a==b else [{'pointer':path,'before':a,'after':b}]
def tdiff(a,b):
    ar,br=rows(a),rows(b); key=next(iter(ar[0])); aa={r[key]:r for r in ar};bb={r[key]:r for r in br}
    changes=[{'id':k,'changes':jdiff(aa[k],bb[k])} for k in aa.keys()&bb.keys() if aa[k]!=bb[k]]
    return {'key':key,'before_rows':len(ar),'after_rows':len(br),'order_preserved':list(aa)==[k for k in bb if k in aa], 'added':[bb[k] for k in bb.keys()-aa.keys()], 'removed':[aa[k] for k in aa.keys()-bb.keys()], 'changes':sorted(changes,key=lambda x:x['id'])}

if __name__=='__main__':
    inp=read(ROOT/'data/nomenclature/discovery/m2-local-version-bind-20261007.inputs.json')
    locks=[]
    for f in inp['files']:
        actual=sha(ROOT/f['path'])
        locks.append({**f,'actual_sha256':actual,'match':actual==f['sha256']})
    hand=read(PJOB/'build/handoff-locks.json')
    for f in hand['diff_artifacts']:
        actual=sha(PJOB/f['path']);locks.append({**f,'actual_sha256':actual,'match':actual==f['sha256']})
    for path,expected in [('build/handoff-locks.json','CB3781E8EF8027F160A8330B35B48F69911D03A560CE237359ECA7E95F60328B'),('build/pre-review-validation.json',hand['qa_status']['prior_read_only_report_sha256']),('build/qa-status.json',hand['qa_status']['sha256'])]:
        actual=sha(PJOB/path);locks.append({'path':str((PJOB/path).relative_to(ROOT)),'sha256':expected,'actual_sha256':actual,'match':actual==expected})
    save('input-lock-verification.json',locks)
    tables={}
    for name in ['items','forms','chinese-origins','name-analysis','dossiers','n0-inventory-coverage']:
        tables[name]=tdiff(ROOT/f'data/nomenclature/{name}.tsv',CAND/f'nomenclature/{name}.tsv')
    tables['sources']=tdiff(ROOT/'data/research/sources.tsv',CAND/'research/sources.tsv')
    for name in ['english-precedents','rendering-candidates']:
        tables[name]={'byte_only':True,'official_sha256':sha(ROOT/f'data/nomenclature/{name}.tsv'),'candidate_sha256':sha(CAND/f'nomenclature/{name}.tsv')}
    save('actual-table-differences.json',tables)
    manifest=jdiff(read(ROOT/'data/nomenclature/manifest.json'),read(CAND/'nomenclature/manifest.json'))
    dispositions=jdiff(read(OLD/'nomenclature/input-dispositions.json'),read(CAND/'nomenclature/input-dispositions.json'))
    save('actual-json-differences.json',{'manifest':manifest,'dispositions':dispositions})
    registry=tdiff(ROOT/'data/governance/task-receipts.tsv',CAND/'task-receipts.tsv')
    save('actual-receipt-differences.json',registry)
    summary={'input_locks':len(locks),'mismatches':[x for x in locks if not x['match']], 'tables':{}, 'manifest_changes':len(manifest),'disposition_changes':len(dispositions),'registry':{'added':len(registry['added']),'removed':len(registry['removed']),'changes':[(r['id'],[d['pointer'] for d in r['changes']]) for r in registry['changes']]}}
    for name,d in tables.items():
        summary['tables'][name]= d if d.get('byte_only') else {'before':d['before_rows'],'after':d['after_rows'],'added':len(d['added']),'removed':len(d['removed']),'changed_rows':len(d['changes']),'fields':dict(Counter(c['pointer'] for r in d['changes'] for c in r['changes']))}
    save('comparison-summary.json',summary)
    print(json.dumps(summary,ensure_ascii=False,indent=2))
