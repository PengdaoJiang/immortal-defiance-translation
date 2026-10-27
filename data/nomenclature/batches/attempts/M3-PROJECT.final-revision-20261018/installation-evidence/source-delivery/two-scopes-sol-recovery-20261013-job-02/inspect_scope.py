from recovery_audit import *
mode=sys.argv[1]
if mode=='direct':
    paths=[
      'data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final',
      'data/nomenclature/batches/attempts/M3-artifacts-20261007-complete',
      'data/nomenclature/batches/attempts/M3-species-20261007-complete',
      'data/nomenclature/batches/attempts/M3-realms-20261011-two-roots-final',
      'build/cli-construction/m3-0079-literary-fields-producer-20261007-ba/job-01',
      'build/cli-construction/m3-trials-supplements-ready-counters-20261007-bf/job-03']
    for p in paths:
        if (ROOT/p).exists():
            print(p,[(f.name,f.stat().st_size) for f in (ROOT/p).iterdir() if f.suffix in ('.md','.jsonl','.json','.tsv') and f.name not in ('stdout.jsonl','request.json')])
elif mode=='retired':
    pc=obj(OLD/'audit/package-checks.json'); records={}
    for k in pc:
        d=obj('data/nomenclature/batches/attempts/M3-N2N4-20261011-'+k+'.final-20261013.producer.json');records.update({r['item_id']:(k,r) for r in d['item_records']})
    for row in obj(OLD/'audit/retired-carriers.json'):
        ids=__import__('re').findall('NOM-\\d{6}',row['item']['notes']); print(row['item']['item_id'],row['item']['zh_form'],'targets',ids)
        for iid in dict.fromkeys(ids):
            if iid in records:
                k,r=records[iid]; print(k,iid, json.dumps({a:r[a] for a in ('effective_inherited_literary_chain','n3_rendering_design','n4_system_review')},ensure_ascii=False));print('selection',json.dumps(r['exact_current_projection']['selection'],ensure_ascii=False));print('owner',json.dumps(r['exact_current_projection']['promotion'],ensure_ascii=False))
elif mode=='0079repair':
    p='build/native-construction/m3-p-species-artifacts-20261013/final-standard-0079-20261013/current-use-delta.json';d=obj(p)
    print('type',type(d).__name__,'keys',list(d) if isinstance(d,dict) else len(d));print(json.dumps(d,ensure_ascii=False)[:8500])
elif mode=='use_shapes':
    pc=obj(OLD/'audit/package-checks.json')
    for k in pc:
        d=obj('data/nomenclature/batches/attempts/M3-N2N4-20261011-'+k+'.final-20261013.producer.json')
        for a in d['attachments']:
            if Path(a['formal_target_path']).name=='actual-use-current.jsonl':
                rr=[json.loads(s) for s in read(a['candidate_local_path']).splitlines() if s];c=collections.Counter();samples={}
                for r in rr:
                    cp=r['current_projection']; tag=cp.get('payload',{}).get('record_type',cp.get('record_type',cp.get('record_kind',str(list(cp)[:5]))));c[tag]+=1;samples.setdefault(tag, r)
                print(k,dict(c))
                save('use-shapes-'+k+'.json',samples)
finish()
