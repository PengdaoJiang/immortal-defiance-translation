import sys
sys.dont_write_bytecode = True
import csv, json, hashlib, re
from datetime import datetime, timezone
# Mechanical verification routines reused from the locked C script; literary judgments are authored separately by this A.
from audit_read import ROOT, JOB, NEW, OLD, OA as A_DIR, OC as C_DIR, NC, PD as P_DIR, sha as digest, read, rows as lines

def diff(a,b,path=''):
    if type(a)!=type(b):return [{'path':path,'before':a,'after':b}]
    if isinstance(a,dict):
        out=[]
        for k in sorted(set(a)|set(b)):
            if k not in a or k not in b:out.append({'path':path+'/'+k,'before':a.get(k),'after':b.get(k)})
            else:out.extend(diff(a[k],b[k],path+'/'+k))
        return out
    if isinstance(a,list):
        if len(a)!=len(b):return [{'path':path,'before':a,'after':b}]
        return [v for i,(x,y) in enumerate(zip(a,b)) for v in diff(x,y,path+'/'+str(i))]
    return [] if a==b else [{'path':path,'before':a,'after':b}]

sys.path.insert(0, str(ROOT/'scripts'))
import novel_pipeline as pipeline

errors=[]; checks=[]; inputs={}; continuity=[]
def require(ok,label):
    checks.append({'check':label,'passed':bool(ok)})
    if not ok: errors.append(label)
def lock(path, expected=None, size=None, scope='mechanical byte/dependency verification only'):
    path=Path(path)
    if not path.is_absolute(): path=ROOT/path
    if not path.is_file():
        errors.append('missing '+str(path));return
    rel=path.relative_to(ROOT).as_posix()
    if rel not in inputs: inputs[rel]={'path':rel,'sha256':digest(path),'bytes':path.stat().st_size,'scopes':[]}
    row=inputs[rel]
    if scope not in row['scopes']:row['scopes'].append(scope)
    if expected and row['sha256']!=expected:errors.append('hash mismatch '+rel+' expected '+expected+' actual '+row['sha256'])
    if size is not None and row['bytes']!=size:errors.append('size mismatch '+rel)
    return row
from pathlib import Path
def ptr(x,p):
    for k in p.lstrip('/').split('/'):x=x[int(k)] if isinstance(x,list) else x[k]
    return x
def write(name,x): (JOB/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def output_bundle(d):
    path=d/'output-locks.json';lock(path)
    x=read(path)
    for f in x.get('outputs',x.get('files',[])):
        q=Path(f['path'])
        if not q.is_absolute():q=ROOT/q if (ROOT/q).is_file() else d/q
        lock(q,f['sha256'],f.get('bytes'))

if __name__=='__main__':
    if (JOB/'output-locks.json').exists():raise RuntimeError('Frozen output; use read-only verification instead')
    p,o=read(NEW),read(OLD);a=read(A_DIR/'adjudication.json');c=read(C_DIR/'counter-review.json')
    expected={NEW:'E8AD159149C849ECAB0800863865AEFAEE3589AF06061CEA672D34796A1995F1',OLD:'E3970E9CAB0DC5AE655DD35799744412AE0E53E72760122D9403EE966139E161',A_DIR/'adjudication.json':'206E33F43C09DE18CE66B43D6195C94DF006B3B51CAB538E12483F8819F2DF9D',C_DIR/'counter-review.json':'F2D2F199FDFB5D783ECEDC61B732E633526AD6C22EED56966F6DDE5DFBC41A13'}
    for path,h in expected.items():lock(path,h)
    final=ROOT/'build/native-construction/m3-p-species-artifacts-20261013/final-standard-abilities-rework-01-20261013'
    base=ROOT/'build/native-construction/m3-final-combination-astra-20261013/standard-package-abilities-rework-v13'
    lock(final/'confirmation.md','D0E13F6735055577BD519B3BB269C26517B198CD4605A293B0FDA825ACD92BB1',scope='full literary confirmation read')
    lock(final/'output-locks.json','80D546B275BB86B6ADD5ACD71F983F469E735ECA14791C7643CD1B2E63021871')
    lock(P_DIR/'producer-rework.md','CF4DC93C74695DC38627C1B409AC0088301025923CFE7AFCE313FDAA81D4EB3F',scope='full rework rationale read')
    lock(P_DIR/'output-locks.json','EE0EE4FBF83D4DDC63C14FF98B334D0B3B4D0FCE4A0F9951A76B48E1713730E5')
    lock(base/'output-locks.json','808D2A3CA310D1AE6E364D839451B074C2B94E2498E8D4666EFF384F38399A49')
    lock(base/'M3-N2N4-20261011-ABILITIES.rework-01.output-locks.json','ADC1A71782527DDFE4038876C5D354FAAD9B0D995DB045110DA74BDA72CC9653')
    for d in [A_DIR,C_DIR,P_DIR,final,base,ROOT/'build/native-construction/m3-final-combination-astra-20261013/evidence-archive-v11']: output_bundle(d)
    for f in read(base/'M3-N2N4-20261011-ABILITIES.rework-01.output-locks.json')['files']:lock(f['path'],f['sha256'],f.get('bytes'))
    for d in [A_DIR,C_DIR,P_DIR]:
        path=d/'input-locks.json';lock(path)
        dd=read(path);records=dd.get('inputs',dd.get('files',[]))
        for f in records:
            q=Path(f['path']);q=q if q.is_absolute() else ROOT/q
            actual=lock(q,f['sha256'],f.get('bytes'),scope='unchanged dependency from '+path.relative_to(ROOT).as_posix()+'; original reading not reattributed')
            continuity.append({'lock':path.relative_to(ROOT).as_posix(),'path':f['path'],'expected':f['sha256'],'actual':actual['sha256'] if actual else None})
    for f in read(final/'verification.json')['checked_files']:lock(f['path'],f['sha256'],f.get('bytes'),scope='independent recheck of P-named exact dependency; no literary rereading implied')
    combined_lock=ROOT/'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v8/output-locks.json'
    lock(combined_lock,'66C18B1D3A4735330E10E73438D5AAB6BF753321A7572A60278F891183ADAC74')
    candidate_tables={}
    for f in read(combined_lock)['files']:
        if f['path'].endswith('/termbase/terms.tsv') or f['path'].endswith('/nomenclature/items.tsv'):
            lock(f['path'],f['sha256'],f['bytes'],scope='read-only candidate TSV equality for this 171-item package only')
            with (ROOT/f['path']).open(encoding='utf-8-sig',newline='') as stream:candidate_tables[Path(f['path']).stem]=list(csv.DictReader(stream,delimiter='\t'))
    for f in p['attachments']+p['same_P_lifecycle_supplement']:
        lock(f['candidate_local_path'],f['sha256'],f.get('bytes'))
    archive_ref=p['complete_literary_evidence_archive'];lock(archive_ref['candidate_local_path'],archive_ref['sha256']);archive=read(ROOT/archive_ref['candidate_local_path'])
    amap={(x['original_path'],x['sha256']):x for x in archive['files']}
    oldref=o['complete_literary_evidence_archive'];lock(oldref['candidate_local_path'],oldref['sha256']);oldarchive=read(ROOT/oldref['candidate_local_path'])
    require(all((x['original_path'],x['sha256']) in amap for x in oldarchive['files']),'all old archive original-path/hash mappings retained')
    archive_resolutions=[]
    for f in read(P_DIR/'input-locks.json')['files']+read(P_DIR/'output-locks.json')['files']:
        if f['path']=='build/manifests/paragraphs.jsonl':continue
        z=amap.get((f['path'],f['sha256']));require(z is not None,'exact new bounded archive mapping '+f['path'])
        if z:lock(z['candidate_local_path'],z['sha256'],z.get('bytes'));archive_resolutions.append(z)
    nmap={x['item_id']:x for x in p['item_records']};omap={x['item_id']:x for x in o['item_records']};admap={x['item_id']:x for x in a['item_adjudications']}
    targets={'NOM-000036','NOM-000066','NOM-002695'}
    require(len(nmap)==len(p['item_records'])==171 and set(nmap)==set(omap)==set(admap),'171 exact unique item set')
    ds=diff(o['item_records'],p['item_records'],'/item_records');write('producer-differences.json',ds)
    require(len(ds)==28,'exactly 28 complete-record differences')
    unchanged=[]
    for item_id,x in nmap.items():
        y=omap[item_id]
        if item_id not in targets:
            require(x==y,'unchanged complete item '+item_id)
            require(admap[item_id]['disposition']=='accepted' and admap[item_id]['item_subject_sha256']==x['item_subject_sha256'] and admap[item_id]['selected_rendering_id']==x['selected_rendering_id'],'inherit actual A exact subject/rendering '+item_id)
            unchanged.append(item_id)
        for k in ['m2_item_subject_sha256','selected_rendering_id','n2_correspondence','n4_system_review','effective_inherited_literary_chain']: require(x[k]==y[k],item_id+' unchanged '+k)
        for k in ['item','selection','rendering_candidates','name_analysis','english_precedents','linked_sources']:require(x['exact_current_projection'][k]==y['exact_current_projection'][k],item_id+' unchanged projection '+k)
    require(len(unchanged)==168,'168 complete records inherited without re-adjudication')
    actual_terms={r['term_id']:r for r in candidate_tables['terms']}
    actual_items={r['item_id']:r for r in candidate_tables['items']}
    for item,x in nmap.items():
        require(actual_items[item]==x['exact_current_projection']['item'],item+' actual candidate item/M2 row exact')
        for owner in x['exact_current_projection']['promotion']['owner_rows']:
            require(actual_terms[owner['term_id']]==owner,item+' actual candidate term owner row exact')
    for filename,key in [('owner-field-delta.jsonl','producer_json_pointer'),('producer-binding-delta.jsonl','json_pointer')]:
        for op in lines(P_DIR/filename):
            require(ptr(o,op[key])==op['before'],filename+' exact before '+op[key])
            require(ptr(p,op[key])==op['after'],filename+' exact after '+op[key])
    assets={x['formal_target_path']:ROOT/x['candidate_local_path'] for x in p['attachments']}
    oldprefix='data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013/'
    newprefix='data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.rework-01-20261013/'
    cur=lines(assets[newprefix+'actual-use-current.jsonl']);oldcur=lines(assets[oldprefix+'actual-use-current.jsonl'])
    cond=lines(assets[newprefix+'conditional-forms-and-local-limits.jsonl']);oldcond=lines(assets[oldprefix+'conditional-forms-and-local-limits.jsonl'])
    shared=lines(assets[newprefix+'shared-package-bounded-records.jsonl']);oldshared=lines(assets[oldprefix+'shared-package-bounded-records.jsonl'])
    require(len(cur)==21 and len(oldcur)==18 and cur[:18]==oldcur,'21 current: entire old 18 preserved')
    require(len(cond)==8 and len(oldcond)==5 and cond[:5]==oldcond,'8 conditions: entire old 5 preserved')
    require(len(shared)==47 and shared==oldshared,'all 47 shared records preserved')
    require(assets[newprefix+'shared-package-bounded-records.jsonl'].read_bytes()==assets[oldprefix+'shared-package-bounded-records.jsonl'].read_bytes(),'shared full file byte identical')
    additions=lines(P_DIR/'current-use-additions.jsonl');additional=lines(assets[newprefix+'additional-current-use-projections.jsonl'])
    rawlines=(P_DIR/'current-use-additions.jsonl').read_text(encoding='utf-8-sig').splitlines()
    require(cond[5:]==lines(P_DIR/'conditional-carrier-additions.jsonl'),'new complete conditions equal P original payload')
    source_bindings=[]
    for i,original in enumerate(additions):
        item=original['item_id'];matches=[x for x in cur if x['current_projection'].get('item_id')==item and x['current_projection'].get('route')==original['route']]
        require(len(matches)==1,item+' unique direct new current record');r=matches[0];raw=r['raw_source'];tup=[original['route'],(P_DIR/'current-use-additions.jsonl').relative_to(ROOT).as_posix(),digest(P_DIR/'current-use-additions.jsonl'),i+1]
        key=hashlib.sha256(json.dumps(tup,ensure_ascii=False,separators=(',',':')).encode('utf-8')).hexdigest().upper()
        linehash=hashlib.sha256(rawlines[i].encode('utf-8')).hexdigest().upper()
        require(r['current_projection']==original,item+' full current projection equals original P payload')
        require(r['association']['source_tuple']==tup and r['association']['source_key_sha256']==key,item+' source tuple and compact hash')
        require(raw['original_path']==tup[1] and raw['file_sha256']==tup[2] and raw['source_line_1_based']==i+1 and raw['raw_record_sha256']==linehash==r['association']['raw_record_sha256'],item+' raw path/full file hash/line/line hash')
        require(r['association']['direct_item_ids']==[item] and r['association']['linked_item_ids']==[item],item+' exact direct association')
        use=nmap[item]['actual_uses'];require(use['source_key_sha256s']==use['additional_source_key_sha256s']==[key],item+' producer direct and additional indices')
        require(use['current_use_asset']==newprefix+'actual-use-current.jsonl' and use['additional_current_source_asset']==newprefix+'additional-current-use-projections.jsonl',item+' actual consuming asset references')
        extra=[x for x in additional if x['source_key_sha256']==key];require(len(extra)==1 and extra[0]['current_projection']==original and extra[0]['full_locked_handoff_record']==original,item+' complete additional projection and handoff')
        after=original['payload']['after']
        require(after['current_use_scope']==nmap[item]['n3_rendering_design']['current_use_scope'] and after['conditional_carrier']==use['conditional_carrier']==cond[5+i],item+' N3/condition/current full-value agreement')
        for f in after['current_owner_fields']:require(nmap[item]['exact_current_projection']['promotion']['owner_rows'][0][f['field']]==f['value'],item+' current owner agrees '+f['field'])
        z=amap.get((raw['original_path'],raw['file_sha256']));require(z is not None and z['formal_target_path']==raw['formal_target_path'],item+' raw archive resolution')
        source_bindings.append({'item_id':item,'source_key_sha256':key,'source_tuple':tup,'current_record_zero_based':cur.index(r),'producer_record_zero_based':list(nmap).index(item)})
    # Use the existing pipeline's canonical projection functions, not a replacement hash formula.
    owners={};tables={'rendering-candidates':[],'english-precedents':[],'name-analysis':[]};termbase={'terms':[],'entities':[],'aliases':[],'term-variants':[],'relations':[]};sources={}
    for x in p['item_records']:
        z=x['exact_current_projection'];owners[x['item_id']]=z['item']
        for src,dst in [('rendering_candidates','rendering-candidates'),('english_precedents','english-precedents'),('name_analysis','name-analysis')]:tables[dst].extend(z[src])
        for s in z['linked_sources']:sources[s['source_id']]=s
        pr=z['promotion']
        for dst,src in [(pr['owner_table'],'owner_rows'),('aliases','matching_alias_rows'),('term-variants','matching_variant_rows'),('relations','entity_relation_rows')]:
            for row in pr[src]:
                if row not in termbase[dst]:termbase[dst].append(row)
    m2tables={}
    for name in ['forms','chinese-origins','name-analysis']:
        path=ROOT/f'data/nomenclature/{name}.tsv';lock(path,scope='read-only canonical M2 fingerprint inputs')
        with path.open(encoding='utf-8-sig',newline='') as f:m2tables[name]=list(csv.DictReader(f,delimiter='\t'))
    for item,x in nmap.items():
        require(pipeline.nomenclature_item_subject_sha256(item,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=termbase)==x['item_subject_sha256'],item+' existing-pipeline M3 subject')
        require(pipeline.nomenclature_item_subject_sha256(item,'M2',item_owners=owners,tables=m2tables)==x['m2_item_subject_sha256'],item+' existing-pipeline M2 fingerprint')
    require(pipeline.m3_n2n4_batch_subject_sha256(list(nmap),item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=termbase)==p['subject_sha256'],'existing-pipeline batch subject')
    manifest=read(assets[newprefix+'input-manifest.json']);require(pipeline.canonical_payload_sha256(manifest)==p['input_manifest_sha256']==o['input_manifest_sha256'],'locked manifest canonical digest and old equality; not a new acceptance guard')
    guard=read(base/'guard-and-input-binding.json');require(guard['actual_function_return']==p['input_manifest_sha256'],'original real guard result binds exact manifest')
    sourcepath=ROOT/'build/manifests/paragraphs.jsonl';lock(sourcepath,'EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204',scope='version and 44 exact paragraph comparisons only')
    windows={x['paragraph_id']:x['zh_critical'] for x in lines(A_DIR/'source-2695-current.jsonl')};found={}
    with sourcepath.open(encoding='utf-8-sig') as f:
        for line in f:
            row=json.loads(line)
            if row.get('paragraph_id') in windows:found[row['paragraph_id']]=row.get('zh_critical')
    require(found==windows and len(found)==44,'all 44 A windows equal current generated Chinese')
    for event in lines(JOB/'reading-log.jsonl'):lock(event['path'],event['sha256'],scope='actual displayed reading scope '+json.dumps(event['displayed_scope'],ensure_ascii=False))
    for path,scope in [(ROOT/'AGENTS.md','full rules read'),(ROOT/'data/governance/schema.md','full contract read'),(ROOT/'docs/editorial/codex-governance.md','full governance read'),(ROOT/'scripts/novel_pipeline.py','applicable M3 required keys/validator and canonical projection functions read')]:lock(path,scope=scope)
    for d in [A_DIR,C_DIR]:
        for name in ['review.md' if d==C_DIR else 'adjudication.md','reading-scope.md']:lock(d/name,scope='full text read')
    require(set(unchanged)=={x['item_id'] for x in read(P_DIR/'unchanged-168-inheritance.json')['items']},'original P inheritance list exact')
    # Independently check this exact C's locks and all of its opinions.
    lock(NC/'counter-review.json','52A070CB31A8667AFBE8AC1F32BCC6A9117C5FE901C10356EC38F70C77A7D100')
    lock(NC/'output-locks.json','C10B49E66C864F9B4449112F6B40F5864168F8E62A372164B5D018578E4202F6')
    output_bundle(NC)
    cl=read(NC/'input-locks.json')['inputs']
    require(len(cl)==250,'current C locks 250 actual inputs')
    for f in cl:lock(f['path'],f['sha256'],f.get('bytes'),scope='independently checked C dependency continuity only; C reading not reattributed to A')
    nc=read(NC/'counter-review.json');cm={x['item_id']:x for x in nc['item_reviews']}
    require(len(cm)==len(nc['item_reviews'])==171 and set(cm)==set(nmap),'C exact unique 171-item coverage')
    require(nc['producer_output_sha256']==digest(NEW) and nc['subject_sha256']==p['subject_sha256'],'C exact new P/subject binding')
    require(nc['producer_receipt_id']=='RCP-20261013-6101' and nc['candidate_receipt_id']=='RCP-20261013-6102','current reserved P/C receipt bindings')
    oldmd=(A_DIR/'adjudication.md').read_text('utf-8-sig')
    require(oldmd in (NC/'inheritance.md').read_text('utf-8-sig'),'C inheritance carries complete exact old A readable ruling')
    c_templates=set()
    for item,x in cm.items():
        prior=admap[item]
        require(x['item_subject_sha256']==nmap[item]['item_subject_sha256'] and x['selected_rendering_id']==nmap[item]['selected_rendering_id'] and x['recommendation']=='accepted',item+' C current subject/REND/recommendation')
        if item in unchanged:
            require(x['inherited_adjudication_record']==prior,item+' C verbatim prior A record')
            require(x['inherited_adjudicator_task_id']==a['adjudicator_task_id'],item+' C retains actual old A identity')
            c_templates.add(x['reason'].replace(prior['reason'],'<EXACT-PRIOR-A-REASON>'))
            require(x['inheritance_evidence']['adjudication_sha256']==digest(A_DIR/'adjudication.json'),item+' C old A exact lock')
        else:
            require(x['prior_rework_disposition']['record']==prior,item+' C exact prior rework record')
    require(len(c_templates)==1,'all 168 C inheritance reasons are the read exact template plus the read old A reasons')
    print('ALL INHERITED C REASON TEMPLATE',next(iter(c_templates)))
    # Verify that the fully read lossless display was the exact old producer.
    templates={}
    def expand(x,variables):
        if isinstance(x,dict):
            if set(x)=={'$template'}:
                s=templates[x['$template']]
                for k,v in variables.items():s=s.replace('{{'+k+'}}',v)
                return s
            return {k:expand(v,variables) for k,v in x.items()}
        if isinstance(x,list):return [expand(v,variables) for v in x]
        return x
    views=lines(C_DIR/'producer-lossless-view.jsonl')
    require(len(views)==171,'lossless view exactly 171 records')
    for v,x in zip(views,o['item_records']):
        templates.update(dict(v['new_templates']))
        require(expand(v['record'],v['vars'])==x,x['item_id']+' exact lossless old producer expansion')
    delta={}
    for line in (C_DIR/'producer-delta-reading.txt').read_text('utf-8-sig').splitlines():
        if not line.startswith('T'):continue
        m=re.fullmatch(r'(T\d+) = (T\d+) with (.*)',line)
        if m:
            tag,base_tag,ops=m.groups();s=delta[base_tag];pieces=[];cursor=0
            for op in json.loads(ops):
                start,end=op['old_range'];require(s[start:end]==op['old'],tag+' lossless delta before assertion')
                pieces.extend([s[cursor:start],op['new']]);cursor=end
            pieces.append(s[cursor:]);delta[tag]=''.join(pieces)
        else:
            tag,s=line.split(' ',1);delta[tag]=s
    require(delta==templates,'all read exact character deltas expand to the complete original templates')
    # Source inventory and actual identity evidence. Whole live host files are not frozen.
    lock(ROOT/'build/zh-critical.txt','D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A',scope='source version only; 44 paragraphs actually read via locked extraction')
    lock(ROOT/'data/cli-construction/m3-final-remaining-adjudicators-common-20261013.txt',scope='full dispatched common instructions read')
    firstline=(JOB/'stdout.jsonl').read_bytes().splitlines()[0];first=json.loads(firstline);request=read(JOB/'request.json')
    identity=first['thread_id']
    require(first['type']=='thread.started' and identity=='01a1349a-163e-7e12-b1e2-22fbeb21460c','own genuine thread.started identity')
    require(request['requested_model']=='gpt-6-astra' and request['requested_effort']=='xhigh' and request['args'][request['args'].index('--model')+1]=='gpt-6-astra' and 'model_reasoning_effort="xhigh"' in request['args'],'explicit Astra/xhigh launch configuration')
    require(len({identity,p['producer_task_id'],nc['counter_reviewer_task_id']})==3,'three distinct actual current P/C/A identities')
    require(identity not in {a['adjudicator_task_id'],c['counter_reviewer_task_id']},'A is also distinct from prior C and prior A')
    write('identity-witness.json',{'adjudicator_task_id':identity,'identity_source':'own stdout.jsonl first thread.started record','thread_started_record':first,'thread_started_line_sha256':hashlib.sha256(firstline).hexdigest().upper(),'requested_model':request['requested_model'],'requested_effort':request['requested_effort'],'launch_args':request['args'],'model_evidence_limit':'Host launch arguments explicitly select gpt-6-astra/xhigh. thread.started gives actual task identity, not separate backend model attestation. No fallback selected.','context_policy':'full-context','context_rationale':'Complete effective locked P/C/A chain reconciled, with inherited actual old A judgments explicitly retained. CLI launch alone does not assert isolation.','producer_task_id':p['producer_task_id'],'counter_reviewer_task_id':nc['counter_reviewer_task_id'],'prior_adjudicator_task_id':a['adjudicator_task_id'],'reserved_adjudicator_receipt_id':'RCP-20261013-6103','registry_write_performed':False})
    write('dependency-continuity.json',{'adjudicator_task_id':identity,'checks':continuity,'independently_rechecked_current_C_inputs':len(cl),'current_C_locked_outputs':len(read(NC/'output-locks.json')['outputs']),'archive_resolutions':archive_resolutions,'old_archive_entries_preserved':len(oldarchive['files']),'note':'Dependency bytes and mappings only; not literary rereading or package-external acceptance.'})
    write('input-locks.json',{'schema_version':1,'adjudicator_task_id':identity,'producer_sha256':digest(NEW),'counter_review_sha256':digest(NC/'counter-review.json'),'subject_sha256':p['subject_sha256'],'inputs':sorted(inputs.values(),key=lambda x:x['path']),'limits':'Actual reading is stated separately in reading-scope.md. Dependency locks never reattribute old reading; live host files represented only by identity witness.'})
    write('input-qa.json',{'adjudicator_task_id':identity,'scope':'A-local exact chain, complete-item inheritance and three rework carrier verification; no formal receipt, promotion, new M2 guard or project acceptance','errors':errors,'checks':checks,'counts':{'items':len(nmap),'unchanged_inherited':len(unchanged),'changed':3,'record_differences':len(ds),'current_aggregate_records':len(cur),'condition_records':len(cond),'shared_aggregate_records':len(shared),'source_paragraphs_compared':len(found),'input_files':len(inputs),'prior_dependency_lock_entries':len(continuity),'current_C_input_locks':len(cl),'current_C_output_locks':len(read(NC/'output-locks.json')['outputs']),'lossless_templates':len(templates)},'new_source_bindings':source_bindings,'current_C_inheritance_reason_templates':sorted(c_templates)})
    print(json.dumps({'errors':errors,'checks':len(checks),'inputs':len(inputs),'new_source_bindings':source_bindings},ensure_ascii=False,indent=2))
    sys.exit(1 if errors else 0)
