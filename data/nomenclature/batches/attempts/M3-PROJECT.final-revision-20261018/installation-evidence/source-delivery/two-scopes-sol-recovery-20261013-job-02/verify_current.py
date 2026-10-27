from recovery_audit import *
H=ROOT/'build/native-construction/m3-final-combination-astra-20261013'
M=H/'all-scopes-v7/candidate-root/materialization'
current=[json.loads(s) for s in read(M/'current-use-payloads.jsonl').splitlines() if s]
assoc=[json.loads(s) for s in read(M/'source-association-index.jsonl').splitlines() if s]
idx={a['source_key_sha256']:i for i,a in enumerate(assoc)}
def ptr(x,p):
    for k in p.strip('/').split('/'):
        k=k.replace('~1','/').replace('~0','~');x=x[int(k)] if isinstance(x,list) else x[k]
    return x
p=obj('build/native-construction/m3-p-species-artifacts-20261013/final-standard-0079-20261013/current-use-delta.json')
repairs=[];gg=[]
for g in p['groups']:
    f=g['field'].removeprefix('/current_projection'); gg.append({k:v for k,v in g.items() if k!='targets'}|{'targets_count':len(g['targets'])})
    for t in g['targets']:
        i=idx[t['source_key_sha256']];v=ptr(current[i],f)
        repairs.append({'source_key_sha256':t['source_key_sha256'],'aggregate_line_1based':i+1,'item_id':g['item_id'],'json_pointer':f,'expected':g['after'],'actual':v,'matches':v==g['after']})
save('0079-inner-repairs.json',repairs);save('0079-repair-groups.json',gg)
print('0079',len(repairs),'operations',len(set(r['source_key_sha256'] for r in repairs)),'records','mismatches',sum(not r['matches'] for r in repairs))
print(json.dumps(gg,ensure_ascii=False,indent=2))
pc=obj(OLD/'audit/package-checks.json');diagnostics=[];cross=[]
for pkg in pc:
    d=obj('data/nomenclature/batches/attempts/M3-N2N4-20261011-'+pkg+'.final-20261013.producer.json');records={r['item_id']:r for r in d['item_records']}
    for a in assoc:
        if pkg.lower() not in a['packages']:continue
        cp=current[idx[a['source_key_sha256']]];iid=cp.get('item_id');r=records.get(iid)
        if not r:continue
        q=r['exact_current_projection'];main=q['selection']['english_main']
        for f in ('selected_english_main','standard_rendering_id'):
            exp=main if f=='selected_english_main' else q['selection']['rendering_id']
            if cp.get(f) and cp[f]!=exp:diagnostics.append({'package':pkg,'source_key':a['source_key_sha256'],'item_id':iid,'pointer':'/'+f,'expected':exp,'actual':cp[f]})
        for j in a.get('explicit_dependency_edges',[]):cross.append({'source_package':pkg,'source_item':iid,'source_key':a['source_key_sha256'],'dependency':j})
save('current-head-diagnostics.json',diagnostics);save('cross-domain-source-dependencies.json',cross)
print('current-head-diagnostics',len(diagnostics),'cross',len(cross))
finish()
