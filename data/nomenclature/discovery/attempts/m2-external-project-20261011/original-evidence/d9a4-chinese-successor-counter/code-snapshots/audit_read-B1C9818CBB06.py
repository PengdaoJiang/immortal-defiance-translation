"""Read-only inspection of the locked M2 candidate; writes only job audit records."""
import csv, hashlib, json, pathlib, sys
ROOT = pathlib.Path(r'.')
JOB = pathlib.Path(__file__).resolve().parent
PJOB = ROOT / 'build/cli-construction/m2-d9a4-producer-and-chinese-verification-20261011-eo/job-01'
CAND = PJOB / 'build/candidate-root'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def read(p):
    p = pathlib.Path(p)
    if not p.is_absolute(): p = ROOT / p
    raw = p.read_bytes()
    rec = {'path':p.relative_to(ROOT).as_posix(), 'sha256':hashlib.sha256(raw).hexdigest().upper()}
    log = JOB / 'build/read-locks.jsonl'; log.parent.mkdir(exist_ok=True)
    with log.open('a',encoding='utf-8') as f: f.write(json.dumps(rec,ensure_ascii=False)+'\n')
    return raw.decode('utf-8-sig')
def js(p): return json.loads(read(p))
def rows(p): return list(csv.DictReader(read(p).splitlines(),delimiter='\t'))
def lines(p): return [json.loads(s) for s in read(p).splitlines() if s]
def emit(x): print(json.dumps(x,ensure_ascii=False,indent=2))
def para_map():
    pp=lines('build/manifests/paragraphs.jsonl')
    return {x.get('paragraph_id',x.get('id')):x for x in pp}
if __name__ == '__main__':
    mode=sys.argv[1]
    if mode=='p':
        p=js('data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.json')
        start,end=map(int,sys.argv[2:4])
        emit(p['chinese_production_decisions'][start:end])
    elif mode=='read':
        print(read(sys.argv[2]))
    elif mode=='structure':
        for s in sys.argv[2:]:
            d=js(s); print(s); emit({k:[type(v).__name__,len(v) if hasattr(v,'__len__') else v] for k,v in d.items()})
    elif mode=='check-locks':
        il=js(PJOB/'build/input-locks.json'); ol=js(PJOB/'build/output-locks.json'); hl=js(PJOB/'build/handoff-locks.json')
        results=[]
        for kind, rr, base in [('input',il['inputs'],ROOT),('output',ol['files'],CAND)]:
            for x in rr:
                q=base/x['path']; actual=sha(q) if q.exists() else 'MISSING'
                results.append({'kind':kind,'path':q.relative_to(ROOT).as_posix(),'expected':x['sha256'],'actual':actual,'ok':actual==x['sha256']})
        for key in ['producer_json','producer_markdown','input_locks','output_locks','standard_check','delivery']:
            x=hl[key]; q=(ROOT if x['path'].startswith('data/') else PJOB)/x['path']; a=sha(q)
            results.append({'kind':key,'path':q.relative_to(ROOT).as_posix(),'expected':x['sha256'],'actual':a,'ok':a==x['sha256']})
        report={'handoff_sha256':sha(PJOB/'build/handoff-locks.json'),'checks':results}
        (JOB/'build/lock-verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        emit({'checks':len(results),'failures':[r for r in results if not r['ok']],'handoff_sha256':report['handoff_sha256']})
    elif mode=='org-paras':
        p=js('data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.json')
        pm=para_map(); anchors=sorted({y['anchor'] for x in p['chinese_production_decisions'] for y in x['local_anchor_locks']})
        start,end=map(int,sys.argv[2:4]); print('TOTAL',len(anchors))
        for anchor in anchors[start:end]: print(anchor,pm[anchor]['zh_critical'])
    elif mode=='paras':
        pm=para_map()
        for token in sys.argv[2:]:
            if ':' in token:
                left,right=token.split(':'); prefix=left.rsplit('P',1)[0]+'P'
                aa=[f'{prefix}{i:04d}' for i in range(int(left.rsplit('P',1)[1]),int(right)+1)]
            else: aa=[token]
            for anchor in aa: print(anchor,pm[anchor]['zh_critical'])
    elif mode=='diff':
        diff=lines(CAND/'chinese-successors/field-diff.jsonl'); start,end=map(int,sys.argv[2:4])
        for i,x in enumerate(diff[start:end],start):
            print(i,x['table'],x['row_key'],x['field']); print('OLD',x['old']); print('NEW',x['new'])
    elif mode=='table-delta':
        table,key=sys.argv[2:4]; old={r[key]:r for r in rows(ROOT/'data/nomenclature'/table)}; new={r[key]:r for r in rows(CAND/'nomenclature'/table)}
        dd=[]
        for rid,r in new.items():
            if rid not in old: dd.append({'id':rid,'added':r})
            else:
                changes={k:{'old':old[rid].get(k),'new':v} for k,v in r.items() if old[rid].get(k)!=v}
                if changes: dd.append({'id':rid,'changes':changes})
        report={'table':table,'old_count':len(old),'new_count':len(new),'removed':sorted(set(old)-set(new)),'deltas':dd}
        (JOB/'build'/('delta-'+table+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        emit({'table':table,'old_count':len(old),'new_count':len(new),'removed':report['removed'],'deltas':[(d['id'],list(d.get('changes',{'added':1}))) for d in dd]})
