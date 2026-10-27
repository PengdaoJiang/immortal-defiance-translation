"""Read-only delivery evidence inspection; writes only this job's audit artifacts.

No pipeline guard, literary choice, identifier allocation or candidate mutation.
"""
import csv, hashlib, json, pathlib, sys

ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent
BASE = ROOT / 'build/native-construction/m3-final-combination-astra-20261013'
CURRENT = BASE / 'all-scopes-v7/candidate-root'
READS = json.loads((JOB/'observed-input-locks.json').read_text(encoding='utf-8')) if (JOB/'observed-input-locks.json').exists() else {}

def read(path):
    p = pathlib.Path(path)
    if not p.is_absolute(): p = ROOT / p
    data = p.read_bytes()
    READS[str(p.relative_to(ROOT)).replace('\\', '/')] = hashlib.sha256(data).hexdigest().upper()
    return data.decode('utf-8-sig')

def obj(path): return json.loads(read(path))
def lines(path): return [json.loads(x) for x in read(path).splitlines() if x.strip()]
def tsv(path): return list(csv.DictReader(read(path).splitlines(), delimiter='\t'))
def save(name, value):
    p = (JOB / name).resolve()
    if not p.is_relative_to(JOB) or p.name in {'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}:
        raise ValueError('outside authorized output')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def package_paths():
    h=obj(BASE/'handoff-names-places-v8-20261013.json')
    return [(p,ROOT / p.get('latest_producer_path', p['producer_path'])) for p in h['stable_packages']]
def short(value):
    if isinstance(value,dict): return {k:short(v) for k,v in value.items()}
    if isinstance(value,list): return {'length':len(value),'first':short(value[0]) if value else None}
    return value

def walk(value, pointer=''):
    yield pointer, value
    if isinstance(value,dict):
        for k,v in value.items(): yield from walk(v,pointer+'/'+k.replace('~','~0').replace('/','~1'))
    elif isinstance(value,list):
        for i,v in enumerate(value): yield from walk(v,pointer+'/'+str(i))

def digest(p):
    p=pathlib.Path(p)
    if not p.is_absolute(): p=ROOT/p
    data=p.read_bytes()
    key=str(p.relative_to(ROOT)).replace('\\','/')
    READS[key]=hashlib.sha256(data).hexdigest().upper()
    return READS[key]

def check_lock(path):
    data=obj(path)
    records=data.get('files',data.get('outputs',[]))
    if isinstance(records,dict): records=[{'path':k,'sha256':v} for k,v in records.items()]
    out=[]
    for record in records:
        if not isinstance(record,dict): continue
        name=record.get('path',record.get('candidate_local_path'))
        if not name: continue
        p=ROOT/name
        if not p.exists(): p=pathlib.Path(path).parent/name
        try: actual=digest(p)
        except FileNotFoundError: actual='MISSING'
        expected=record.get('sha256','')
        out.append({'path':name,'expected':expected,'actual':actual,'equal':expected==actual})
    return out

def refs(value):
    for pointer,node in walk(value):
        if not isinstance(node,dict): continue
        for key,v in node.items():
            if not isinstance(v,str): continue
            if key in {'path','source_path','resolved_file_path','candidate_local_path','effective_A_path'} or key.endswith('_path'):
                path=v.split(':')[0] if v.startswith(('build/','data/','docs/','scripts/')) else v
                if not path.startswith(('build/','data/','docs/','scripts/')): continue
                hashkeys={'path':['sha256','file_sha256'], 'source_path':['source_sha256','sha256'], 'candidate_local_path':['sha256'], 'effective_A_path':['effective_A_sha256']}.get(key,[key[:-5]+'_sha256','sha256'])
                sha=next((node[k] for k in hashkeys if isinstance(node.get(k),str) and len(node[k])==64),'')
                if sha: yield pointer+'/'+key,path,sha

def baseline_check():
    results={}
    for f in ['all-scopes-v7/output-locks.json','standard-packages-names-places-v8/output-locks.json','standard-package-materials-archive-v9/output-locks.json']:
        checks=check_lock(BASE/f)
        results[f]={'checked':len(checks),'differences':[x for x in checks if not x['equal']]}
    candidate_tables={}
    for folder in ['nomenclature','termbase','research']:
        for file in (CURRENT/folder).glob('*.tsv'): candidate_tables[folder+'/'+file.name]=tsv(file)
    current=lines(CURRENT/'materialization/current-use-payloads.jsonl')
    association=lines(CURRENT/'materialization/source-association-index.jsonl')
    by_key={x['source_key_sha256']:current[x['aggregate_line_1_based']-1] for x in association}
    additional=lines(CURRENT/'materialization/additional-current-use-projections.jsonl')
    additional_by_key={x.get('source_key_sha256'):x for x in additional}
    packages=[]
    for meta,path in package_paths():
        producer=obj(path)
        archive=obj(producer['complete_literary_evidence_archive']['candidate_local_path'])
        index={(x['original_path'],x['sha256']):x for x in archive['files']}
        attachments={pathlib.PurePosixPath(x['candidate_local_path']).name:x for x in producer['attachments']}
        problems=[]; counts={}; reference_results={}; foreign_dependencies=[]
        for name,att in attachments.items():
            sha=digest(ROOT/att['candidate_local_path'])
            if sha!=att['sha256']: problems.append({'kind':'attachment-lock','file':name,'expected':att['sha256'],'actual':sha})
            values=lines(att['candidate_local_path']) if name.endswith('.jsonl') else [obj(att['candidate_local_path'])]
            counts[name]=len(values)
            if name=='actual-use-current.jsonl':
                for number,row in enumerate(values,1):
                    key=row['association']['source_key_sha256']; expect=by_key.get(key)
                    if row.get('current_projection')!=expect:
                        problems.append({'kind':'package/global-current-difference','line':number,'source_key':key})
                    foreign_dependencies.extend(row.get('explicit_dependency_edges',[]))
            for number,row in enumerate(values,1):
                for pointer,name0,sha0 in refs(row):
                    key=(name0,sha0)
                    if key in reference_results: continue
                    mirror=index.get(key)
                    if mirror:
                        actual=digest(ROOT/mirror['candidate_local_path'])
                        disposition='archive-equal' if actual==sha0 else 'archive-mismatch'
                    else:
                        original=ROOT/name0
                        actual=digest(original) if original.exists() else 'MISSING'
                        disposition='original-only-equal' if actual==sha0 else 'unresolved'
                    reference_results[key]={'path':name0,'expected':sha0,'actual':actual,'disposition':disposition,'first_attachment':att['candidate_local_path'],'line':number,'pointer':pointer}
        # Compare full embedded table records, not only names/row counts.
        for number,item in enumerate(producer['item_records'],1):
            projection=item['exact_current_projection']
            fieldmap={'item':'nomenclature/items.tsv','selection':'nomenclature/english-main-selections.tsv','rendering_candidates':'nomenclature/rendering-candidates.tsv','name_analysis':'nomenclature/name-analysis.tsv','english_precedents':'nomenclature/english-precedents.tsv','linked_sources':'research/sources.tsv'}
            for field,table in fieldmap.items():
                rows=projection.get(field,[])
                if isinstance(rows,dict): rows=[rows]
                for row in rows:
                    if row not in candidate_tables[table]: problems.append({'kind':'item-current-table-difference','item':item['item_id'],'pointer':f'/item_records/{number-1}/exact_current_projection/{field}','table':table,'row':row})
            promotion=projection['promotion']
            table='termbase/'+promotion['owner_table']+'.tsv'
            for row in promotion.get('owner_rows',[]):
                if row not in candidate_tables[table]: problems.append({'kind':'owner-current-table-difference','item':item['item_id'],'table':table,'row':row})
            for field,table in [('matching_alias_rows','termbase/aliases.tsv'),('matching_variant_rows','termbase/term-variants.tsv'),('entity_relation_rows','termbase/relations.tsv')]:
                for row in promotion.get(field,[]):
                    if row not in candidate_tables[table]: problems.append({'kind':'relation-current-table-difference','item':item['item_id'],'table':table,'row':row})
        name=meta['batch_id'].rsplit('-',1)[-1]
        detail={'batch':meta['batch_id'],'producer_path':str(path.relative_to(ROOT)).replace('\\','/'),'producer_sha256':digest(path),'members':len(producer['item_records']),'attachments':counts,'problems':problems,'references':list(reference_results.values()),'explicit_cross_package_dependencies':foreign_dependencies,'boundary':'byte/row/source transfer only; complete P/C/A literary transmission not implied'}
        save('mechanical/'+name+'.json',detail)
        packages.append({'batch':meta['batch_id'],'members':detail['members'],'problems':len(problems),'references':len(reference_results),'unarchived':[r for r in reference_results.values() if r['disposition']!='archive-equal'],'detail':'mechanical/'+name+'.json'})
    save('mechanical-summary.json',{'locks':results,'packages':packages})
    print(json.dumps({'locks':results,'packages':[{**p,'unarchived_count':len(p['unarchived']),'unarchived':p['unarchived'][:3]} for p in packages]},ensure_ascii=False,indent=2))

def exact_successors():
    sources=[
        'm3-p-names-titles-20261013/carrier-source-confirmation-20261013/NAME-confirmations.jsonl',
        'm3-p-names-titles-20261013/carrier-source-confirmation-20261013/inherited-AO-field-deltas.jsonl',
        'm3-p-names-titles-20261013/organizations-local-successor-20261013/exact-field-deltas.jsonl',
        'm3-p-places-materials-20261013/final-v6-carrier-return-20261013/name-field-confirmations.jsonl',
        'm3-p-places-materials-20261013/final-v6-carrier-return-20261013/exact-carrier-delta.jsonl']
    tables={}; checks=[]
    for source in sources:
        source='build/native-construction/'+source
        for number,row in enumerate(lines(source),1):
            op=row.get('standard_target',row)
            table=op.get('table','')
            if not table: continue
            if table=='materialization/english-main-selections.tsv': table='nomenclature/english-main-selections.tsv'
            if table not in tables: tables[table]=tsv(CURRENT/table)
            matches=[x for x in tables[table] if all(x.get(k)==v for k,v in op['row_key'].items())]
            value=matches[0].get(op['field']) if len(matches)==1 else None
            checks.append({'source':source,'line_1_based':number,'item_id':row.get('item_id'),'table':table,'row_key':op['row_key'],'field':op['field'],'expected':row['after'],'actual':value,'equal':value==row['after']})
    shared_source='build/native-construction/m3-p-names-titles-20261013/organizations-local-successor-20261013/inherited-R1-R2-use-components.jsonl'
    expected_components=lines(shared_source)
    producer=next(obj(p) for m,p in package_paths() if m['batch_id'].endswith('ORGANIZATIONS'))
    delivered=lines(next(x['candidate_local_path'] for x in producer['attachments'] if x['candidate_local_path'].endswith('/shared-root-use-components.jsonl')))
    save('shared-components-delivery-view.json',delivered)
    shared=[]
    for i,source in enumerate(expected_components,1):
        candidates=[]
        for j,record in enumerate(delivered,1):
            for pointer,node in walk(record):
                if node==source or node==source['after_effective_record']:
                    candidates.append({'line':j,'pointer':pointer,'exact_full_component':node==source})
        shared.append({'source_line':i,'anchor':source['after_effective_record']['anchor'],'matches':candidates,'source_complete_component_found':any(x['exact_full_component'] for x in candidates)})
    result={'field_checks':checks,'field_differences':[x for x in checks if not x['equal']],'organization_shared_components':shared,'boundary':'Exact full source records and fields compared; not full-package literary clearance.'}
    save('exact-successor-checks.json',result)
    print(json.dumps({'fields':len(checks),'differences':result['field_differences'],'shared':len(shared),'incomplete':[x for x in shared if not x['source_complete_component_found']],'shared_schema':short(delivered[0])},ensure_ascii=False,indent=2))

def diff(expected,actual,pointer=''):
    if isinstance(expected,dict) and isinstance(actual,dict):
        for key in sorted(set(expected)|set(actual)):
            if key not in expected or key not in actual:
                yield {'pointer':pointer+'/'+key,'expected':expected.get(key),'actual':actual.get(key)}
            else: yield from diff(expected[key],actual[key],pointer+'/'+key)
    elif isinstance(expected,list) and isinstance(actual,list) and len(expected)==len(actual):
        for i,(old,new) in enumerate(zip(expected,actual)): yield from diff(old,new,pointer+'/'+str(i))
    elif expected!=actual: yield {'pointer':pointer,'expected':expected,'actual':actual}

def sources_to_current():
    cache={}; results=[]
    for meta,path in package_paths():
        producer=obj(path)
        attachment=next(x for x in producer['attachments'] if x['candidate_local_path'].endswith('/actual-use-current.jsonl'))
        comparisons=[]; differences=[]
        for line,row in enumerate(lines(attachment['candidate_local_path']),1):
            cp=row['current_projection']; source=cp['source_path']; number=cp['record_number']
            if source not in cache:
                text=read(source)
                if source.endswith('.jsonl'): cache[source]=[json.loads(x) for x in text.splitlines() if x.strip()]
                elif source.endswith('.tsv'): cache[source]=list(csv.DictReader(text.splitlines(),delimiter='\t'))
                elif source.endswith('.json'):
                    value=json.loads(text); cache[source]=value if isinstance(value,list) else [value]
                else: cache[source]=text.splitlines()
            values=cache[source]
            original=values[number-1] if isinstance(number,int) and 0<number<=len(values) else None
            deltas=list(diff(original,cp['payload']))
            record={'line':line,'source_key':row['association']['source_key_sha256'],'source_path':source,'record_number':number,'difference_count':len(deltas)}
            comparisons.append(record)
            if deltas: differences.append({**record,'differences':deltas})
        name=meta['batch_id'].rsplit('-',1)[-1]
        save('source-transfer/'+name+'.json',{'batch':meta['batch_id'],'records':comparisons,'differences':differences,'boundary':'all complete source payloads compared to current consumer payloads; source authority and explicit successor differences require readable disposition'})
        results.append({'package':name,'records':len(comparisons),'differences':len(differences),'changed_fields':sum(len(x['differences']) for x in differences),'source_files':len({x['source_path'] for x in comparisons})})
    save('source-transfer-summary.json',results)
    print(json.dumps(results,ensure_ascii=False,indent=2))

def chain_reachability():
    report=[]
    package_sets={}
    for meta,path in package_paths():
        p=obj(path)
        package_sets[meta['batch_id']]=sorted({x['exact_current_projection']['selection']['effective_A_path'] for x in p['item_records']})
        ar=obj(p['complete_literary_evidence_archive']['candidate_local_path'])
        bypath={(x['original_path'],x['sha256']):x for x in ar['files']}
        bysha={x['sha256']:x for x in ar['files']}
        checks=[]
        # Effective A's exact package siblings and explicitly locked P/C dependencies.
        requested={}
        for a_path in package_sets[meta['batch_id']]:
            folder=(ROOT/a_path).parent
            for file in folder.iterdir():
                if file.suffix not in {'.md','.tsv','.json','.jsonl'}: continue
                if any(word in file.name for word in ['qa','verification','reproduction','reading-register','identity']): continue
                name=str(file.relative_to(ROOT)).replace('\\','/')
                requested[name]=digest(file)
                if file.name=='input-locks.json':
                    lock=obj(file)
                    for pointer,name0,sha0 in refs(lock): requested[name0]=sha0
        for att in p['attachments']:
            value=lines(att['candidate_local_path']) if att['candidate_local_path'].endswith('.jsonl') else [obj(att['candidate_local_path'])]
            for row in value:
                for pointer,name0,sha0 in refs(row): requested[name0]=sha0
        for name,sha in requested.items():
            mirror=bypath.get((name,sha))
            disposition='exact-original-path'
            if not mirror:
                mirror=bysha.get(sha); disposition='same-byte-archive-mirror'
            if mirror:
                actual=digest(ROOT/mirror['candidate_local_path'])
                checks.append({'source':name,'expected':sha,'archive_path':mirror['candidate_local_path'],'actual':actual,'disposition':disposition if sha==actual else 'archive-corruption'})
            else:
                original=ROOT/name
                actual=digest(original) if original.is_file() else 'MISSING'
                checks.append({'source':name,'expected':sha,'actual':actual,'disposition':'no-archive-mirror','source_available_equal':actual==sha})
        name=meta['batch_id'].rsplit('-',1)[-1]
        save('chain-reachability/'+name+'.json',{'batch':meta['batch_id'],'entry_adjudications':package_sets[meta['batch_id']],'checks':checks,'boundary':'necessary chain files and explicit structured dependencies; arbitrary markdown links/whole-project history not certified'})
        unresolved=[x for x in checks if x['disposition'] in {'no-archive-mirror','archive-corruption'}]
        literary=[x for x in unresolved if x['source'].endswith(('.md','.tsv','.jsonl','.json')) and 'nomenclature' not in x['source'].split('/')[0] and x['source'] not in {'build/manifests/paragraphs.jsonl','data/nomenclature/items.tsv','data/nomenclature/rendering-candidates.tsv'} and not any(t in x['source'] for t in ['request.json','stdout.jsonl','report','QA','qa-','verification','paragraphs.jsonl','zh-critical','input-manifest','name-english-carrier-proposals'])]
        report.append({'batch':meta['batch_id'],'checked':len(checks),'missing_mirrors':len(unresolved),'literary_candidates_for_actual_disposition':literary})
    save('chain-reachability-summary.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__ == '__main__':
    command=sys.argv[1]
    if command=='inventory':
        result=[]
        for meta,path in package_paths():
            p=obj(path)
            result.append({'batch':meta['batch_id'],'producer':str(path.relative_to(ROOT)), 'keys':list(p),'attachments':p['attachments'],'archive':p['complete_literary_evidence_archive'],'input_manifest':short(p['input_manifest']),'first_item':short(p['item_records'][0])})
        save('package-inventory.json',result)
        print(json.dumps(result[:1],ensure_ascii=False,indent=2))
        print('All package inventory saved in package-inventory.json')
    elif command=='view':
        value=obj(sys.argv[2])
        for key in sys.argv[3:]: value=value[int(key)] if isinstance(value,list) else value[key]
        print(json.dumps(value,ensure_ascii=False,indent=2))
    elif command=='baseline': baseline_check()
    elif command=='successors': exact_successors()
    elif command=='source-transfer': sources_to_current()
    elif command=='chain-reachability': chain_reachability()
    elif command=='text':
        s=read(sys.argv[2]).splitlines()
        begin=int(sys.argv[3]) if len(sys.argv)>3 else 1
        end=int(sys.argv[4]) if len(sys.argv)>4 else len(s)
        print('\n'.join(f'{i+1}: {x}' for i,x in enumerate(s) if begin<=i+1<=end))
    save('observed-input-locks.json',READS)
