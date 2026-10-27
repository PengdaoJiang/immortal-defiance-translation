"""Read-only B-domain transfer checks; all artifacts stay beside this script."""
import csv, hashlib, json, collections
from pathlib import Path
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
OUT=JOB/'audit'; OUT.mkdir(exist_ok=True)
reads={}; failures=[]; counts=collections.Counter()
representation_differences=[]
def path(p):
    p=Path(p); return p if p.is_absolute() else ROOT/p
def bytesof(p):
    p=path(p); b=p.read_bytes(); reads[p.relative_to(ROOT).as_posix()]={'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)}; return b
def obj(p):return json.loads(bytesof(p).decode('utf-8-sig'))
def lines(p):return [json.loads(s) for s in bytesof(p).decode('utf-8-sig').splitlines() if s.strip()]
def tsv(p):return list(csv.DictReader(bytesof(p).decode('utf-8-sig').splitlines(),delimiter='\t'))
def sha(p):return hashlib.sha256(bytesof(p)).hexdigest().upper()
def eq(a,b,where,kind):
    counts[kind]+=1
    if a!=b:failures.append({'kind':kind,'where':where,'expected':a,'actual':b})
def ptr(d,p):
    for s in p.strip('/').split('/'):
        s=s.replace('~1','/').replace('~0','~'); d=d[int(s)] if isinstance(d,list) else d[s]
    return d
def save(name,d): (OUT/name).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
H='build/native-construction/m3-final-combination-astra-20261013/'
h=obj(H+'handoff-bounded-species-culture-v12-20261013.json')
eq(sha(H+'handoff-bounded-species-culture-v12-20261013.json'),'D5687BF6CF15E67D7234643646694EAFF0321F4248A8B003947966430B49BDA3','handoff','entry-sha')
for k in ['latest_candidate','species_latest','culture_latest']:
    p=h[k]['directory']+'/output-locks.json'; eq(sha(p),h[k]['output_lock_sha256'],p,'lock-sha')
    for f in obj(p)['files']: eq(sha(f['path']),f['sha256'],f['path'],'file-sha')
P={k:(v['path'],obj(v['path'])) for k,v in h['protected_actual_P'].items()}
for k,v in h['protected_actual_P'].items():eq(sha(v['path']),v['sha256'],v['path'],'producer-sha')
for k in ('species_latest','culture_latest'):
    for v in h[k]['packages']:
        name=v['batch_id'].split('-')[-1]; P[name]=(v['producer_path'],obj(v['producer_path']));eq(sha(v['producer_path']),v['producer_sha256'],v['producer_path'],'producer-sha')
C=ROOT/H/'all-scopes-v7/candidate-root'; M=C/'materialization'; N=C/'nomenclature'
table={}
keys={'items':'item_id','english-main-selections':'item_id','rendering-candidates':'rendering_id','name-analysis':'name_analysis_id','english-precedents':'precedent_id','forms':'form_id'}
for name,key in keys.items():table[name]={r[key]:r for r in tsv(N/(name+'.tsv'))}
for name,key in [('entities','entity_id'),('terms','term_id'),('aliases','alias_id'),('term-variants','term_variant_id'),('relations','relation_id')]:table[name]={r[key]:r for r in tsv(C/'termbase'/(name+'.tsv'))}
table['sources']={r['source_id']:r for r in tsv(C/'research/sources.tsv')}
membership=tsv(M/'m3-package-membership-after-reservations.tsv')
save('membership-schema.json',membership[:1])
raw=lines(M/'actual-use-payloads.jsonl'); current=lines(M/'current-use-payloads.jsonl'); assoc=lines(M/'source-association-index.jsonl')
idx={a['source_key_sha256']:i for i,a in enumerate(assoc)}
direct={}; package_stats={}; archives={}; chain_refs=collections.defaultdict(set); source_checks=[]
for pkg,(p,d) in P.items():
    item_ids={r['item_id'] for r in d['item_records']}; direct[pkg]=item_ids
    arc=d['complete_literary_evidence_archive'];eq(sha(arc['candidate_local_path']),arc['sha256'],pkg+' archive','archive-sha'); archives[pkg]=obj(arc['candidate_local_path'])
    checks=collections.Counter(); linked=set(); uses={}; extra={}
    for a in d['attachments']+d.get('same_P_lifecycle_supplement',[]):
        eq(sha(a['candidate_local_path']),a['sha256'],pkg+' '+a['formal_target_path'],'attachment-sha')
        name=Path(a['formal_target_path']).name
        if name=='actual-use-current.jsonl':
            data=lines(a['candidate_local_path']); uses={r['association']['source_key_sha256']:r for r in data}
        if name=='additional-current-use-projections.jsonl':extra=lines(a['candidate_local_path'])
    required={a['source_key_sha256'] for a in assoc if pkg.lower() in a['packages']}
    eq(sorted(uses),sorted(required),pkg,'all-package-source-keys')
    for key,use in uses.items():
        i=idx[key];eq(use['current_projection'],current[i],pkg+' '+key,'entire-current-payload')
        oldassoc=use['association']; newassoc=assoc[i]
        if oldassoc!=newassoc and {**oldassoc,'explicit_dependency_edges':[]}==newassoc:
            representation_differences.append({'package':pkg,'source_key_sha256':key,'difference':'signed earlier association omits an empty explicit_dependency_edges array; source tuple, ownership, conditions and entire current payload identical'})
        else: eq(oldassoc,newassoc,pkg+' '+key,'entire-association')
        eq(use['raw_source']['raw_record_sha256'],assoc[i]['raw_record_sha256'],pkg+' '+key,'raw-hash-binding')
    for record in d['item_records']:
        iid=record['item_id'];q=record['exact_current_projection'];checks['items']+=1
        eq(q['item'],table['items'].get(iid),iid,'item-row')
        eq(q['selection'],table['english-main-selections'].get(iid),iid,'selection-row')
        for r in q['rendering_candidates']:eq(r,table['rendering-candidates'].get(r['rendering_id']),iid,'rendering-row')
        for r in q['name_analysis']:eq(r,table['name-analysis'].get(r['name_analysis_id']),iid,'NAME-row')
        for r in q['english_precedents']:eq(r,table['english-precedents'].get(r['precedent_id']),iid,'ENPR-row')
        for r in q['linked_sources']:eq(r,table['sources'].get(r['source_id']),iid,'linked-source-row')
        prom=q['promotion'];owner_tab=prom['owner_table']; ownerkey='entity_id' if owner_tab=='entities' else 'term_id'
        for r in prom['owner_rows']:eq(r,table[owner_tab].get(r[ownerkey]),iid,'owner-row')
        for field,tab,key in [('matching_alias_rows','aliases','alias_id'),('matching_variant_rows','term-variants','term_variant_id'),('entity_relation_rows','relations','relation_id')]:
            for r in prom[field]:eq(r,table[tab].get(r[key]),iid,field)
        eq(record['selected_rendering_id'],q['selection']['rendering_id'],iid,'N3-selection')
        eq(record['n3_rendering_design']['candidate_ids'],[r['rendering_id'] for r in q['rendering_candidates']],iid,'N3-all-candidates')
        eq(record['n4_system_review']['canonical_owner_id'],prom['owner_id'],iid,'N4-owner-binding')
        eq(record['n4_system_review']['canonical_rendering'],q['selection']['english_main'],iid,'N4-current-choice')
        expected=sorted(a['source_key_sha256'] for a in assoc if iid in a['linked_item_ids'])
        eq(sorted(record['actual_uses']['source_key_sha256s']),expected,iid,'all-item-source-keys')
        linked.update(expected)
        ch=record['effective_inherited_literary_chain'];chain_refs[pkg].add(ch['effective_package_A_path']);chain_refs[pkg].add(ch['selection_locator'].split(':')[0])
    package_stats[pkg]={'producer_path':p,'producer_sha256':sha(p),'subject':d['subject_sha256'],'manifest':d['input_manifest_sha256'],'signed':bool(d.get('producer_confirmation')),'items':len(item_ids),'aggregate_current_records':len(uses),'linked_source_keys':len(linked),'structural_items':sum(bool(r['actual_uses']['source_key_sha256s']) for r in d['item_records']),'additional_records':len(extra)}
save('package-checks.json',package_stats)
save('effective-chain-entrances.json',{p:sorted(s) for p,s in chain_refs.items()})
# Check exact original-P enumeration, rather than archive counts.
enum=obj('build/native-construction/m3-p-species-artifacts-20261013/final-standard-v7-check-20261013/direct-effective-local-chain-archive-check.json')['rows']
enum2=obj('build/native-construction/m3-p-culture-techniques-20261013/final-standard-inspection-v7-20261013/missing-effective-literary-attachments.json')['files']
reach=[]
for row in enum+enum2:
    orig=row.get('path',row.get('required_original_path')); expected=row['sha256']
    pkgs=(['ARTIFACTS','SPECIES'] if 'applicable_scope' in row else [s.upper() for s in row['packages']])
    for pkg in pkgs:
        matches=[f for f in archives[pkg]['files'] if f['original_path']==orig and f['sha256']==expected]
        if not matches:failures.append({'kind':'direct-archive-missing','where':pkg,'original_path':orig,'expected_sha256':expected})
        for f in matches:
            eq(sha(f['candidate_local_path']),expected,orig,'direct-literary-file-sha')
        reach.append({'package':pkg,'original_path':orig,'expected_sha256':expected,'exact_index_matches':len(matches),'required_role':row.get('required_role','direct literary attachment')})
save('direct-archive-checks.json',reach)
# Inspect all records from this domain and enumerate actual differences, not keyword hits.
owned=set().union(*direct.values()); diffs=[]
def differences(a,b,p=''):
    if type(a)!=type(b):yield p,a,b
    elif isinstance(a,dict):
        for k in a.keys()|b.keys():
            s=p+'/'+k.replace('~','~0').replace('/','~1')
            if k not in a or k not in b:yield s,a.get(k),b.get(k)
            else:yield from differences(a[k],b[k],s)
    elif isinstance(a,list):
        if len(a)!=len(b):yield p,a,b
        else:
            for i,(x,y) in enumerate(zip(a,b)):yield from differences(x,y,p+'/'+str(i))
    elif a!=b:yield p,a,b
for i,a in enumerate(assoc):
    if owned.intersection(a['linked_item_ids']) or any(s.upper() in P for s in a['packages']):
        for pointer,before,after in differences(raw[i],current[i]):diffs.append({'source_key_sha256':a['source_key_sha256'],'aggregate_line_1_based':i+1,'packages':a['packages'],'linked_item_ids':a['linked_item_ids'],'json_pointer':pointer,'before':before,'after':after})
save('all-current-differences.json',diffs)
# Original-P culture exact forty-five scalar changes and thirty-nine conditions.
for r in lines(M/'culture-current-use-exact-repairs.jsonl'):
    i=idx[r['source_key_sha256']];eq(ptr(current[i],r['json_pointer']),r['after'],r['source_key_sha256']+r['json_pointer'],'culture-P-exact-after')
for k in ['ABILITIES','0079']:
    pass
retired=['NOM-'+str(i).zfill(6) for i in (147,222,223,227,289,560,746,968,1084,1189,1199,1240)]
official={r['item_id']:r for r in tsv('data/nomenclature/items.tsv')}; retired_view=[]
for iid in retired:
    eq(table['items'][iid],official[iid],iid,'retired-complete-row-preservation')
    eq(any(iid in ids for ids in direct.values()),False,iid,'retired-not-active')
    retired_view.append({'item':table['items'][iid],'forms':[r for r in table['forms'].values() if r.get('item_id')==iid]})
save('retired-carriers.json',retired_view)
save('representation-differences.json',representation_differences)
save('failures.json',failures);save('counts.json',counts);save('input-locks.json',{'task_id':json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())['thread_id'],'files':[{'path':p,**v} for p,v in sorted(reads.items())]})
print(json.dumps({'counts':counts,'differences':len(diffs),'failures':len(failures),'representation_only':len(representation_differences)},ensure_ascii=False))
