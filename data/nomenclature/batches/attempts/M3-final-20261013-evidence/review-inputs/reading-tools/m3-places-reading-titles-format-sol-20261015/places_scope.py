"""PLACES-only exact dependency selection for the existing two-scope reader.

No naming decisions. No recursive corpus/history collection. All current P
attachments remain complete; explicitly inherited chain text stays unchanged.
"""
import ast, collections, hashlib, json, re
from pathlib import Path

ROOT=Path('.')
PDIR='build/native-construction/m3-p-places-materials-20261013/'
CONFIRM=PDIR+'final-standard-places-v20-20261015/'
PRODUCER=CONFIRM+'producer.json'
P_SHA='C4B6B37B905779781D87397EA01C8441B1622D0220EEBFBDE98337B029FFC9A3'
SUBJECT='8D551B0763372462B2C8F944B5B8A7F0E3636E5AB9F5D0375EC1C0D3FC8BF27C'
MANIFEST='FEA0101D6D54183B25140AD0A0D1D833D6B088FED16CB4FAE5C9F41DA4B10C92'
BASE_READER='build/cli-construction/m3-next-reading-format-two-scopes-sol-20261013/job-01/prepare_reading.py'
A_DIR='data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/'
SUCCESSORS=['supplement-rendering-fields-20261013','strategy-supplement-20261013',
 'local-five-carrier-repairs-20261013','final-v6-carrier-return-20261013',
 'places-owner-and-current-interface-return-20261013',
 'current-consumption-priority-return-20261013','local-bull-and-1518-rebinding-20261013']
# Substantive original files in exactly the P-confirmed chain directories.
# Technical locks, code, read logs, M2/full-novel input copies are not read views.
KEEP={
 'producer.md','counter-review.md','sources.md','sources-review.md','use-review.md',
 'review-index.md','additional-uses.md','chinese-context-read.jsonl',
 'adjudication.md','additional-adjudication.tsv','delta-adjudications.json',
 'item-form-adjudication.tsv','use-adjudication-index.tsv','use-adjudications.json',
 'reading-scope.md','reading-scope.json','precise-delta.json','source-context.jsonl',
 'use-bindings.json','delta-dispositions.json','review-source-context.jsonl','use-review.tsv',
 'nie-use-bindings.json','heading-heads.json','title-inventory.json','review-index.json',
 'findings.json','interface-dispositions.md','item-adjudication.tsv','form-adjudication.tsv',
 'delta-adjudication.json','usage-routing.md','affected-use-routing.json','combined-preview.json',
 'source-extracts.jsonl','route-successor-delta.json','delta-review.md','delta-review.json',
 'preview-review.json','route-review.json','sources-and-limits.md','c-reading-windows.json','c-source-read.json'}

def sha(b): return hashlib.sha256(b).hexdigest().upper()
def walk_dict(v):
    if isinstance(v,dict):
        yield v
        for x in v.values(): yield from walk_dict(x)
    elif isinstance(v,list):
        for x in v: yield from walk_dict(x)

def prepare_scope(lock,read_object,file_ref):
    pref=lock(PRODUCER,P_SHA);p=read_object(PRODUCER)
    assert p['producer_task_id']=='/root/m3_p_places_materials'
    assert p['subject_sha256']==SUBJECT and p['input_manifest_sha256']==MANIFEST
    assert p['mechanical_preparation']['final_producer_confirmed'] is True
    archive_ref=p['complete_literary_evidence_archive']
    lock(archive_ref['candidate_local_path'],archive_ref['sha256'])
    archive=read_object(archive_ref['candidate_local_path'])
    bypath=collections.defaultdict(list)
    for x in archive['files']:
        bypath[x['original_path']].append(x);bypath[x['formal_target_path']].append(x)
    input_index=read_object(CONFIRM+'input-locks.json')
    exact={x['path']:x['sha256'] for x in input_index['files']}
    sources=[];existing=set();technical=[];exceptions=[]
    def add(path,role,expected=None):
        choices=bypath.get(path,[])
        expected=expected or exact.get(path)
        if not expected and choices:
            hs={x['sha256'] for x in choices}
            assert len(hs)==1,('ambiguous directly needed version',path,hs)
            expected=next(iter(hs))
        assert expected,('no existing exact lock for selected source',path)
        candidates=[path]+[x['candidate_local_path'] for x in choices if x['sha256']==expected]
        resolved=next((q for q in candidates if (ROOT/q).is_file() and sha((ROOT/q).read_bytes())==expected),None)
        assert resolved,('required exact source unavailable',path,expected)
        ref=lock(resolved,expected)
        if resolved in existing:
            next(x for x in sources if x['path']==resolved).setdefault('additional_roles',[]).append(role)
            return
        existing.add(resolved);sources.append({**ref,'original_path':path,'role':role})
    add(PRODUCER,'exact signed original P; not formal installation',P_SHA)
    for x in p['actual_producer_confirmation']['confirmation_and_interpretation_artifacts']:
        lock(x['path'],x['sha256'])
        if Path(x['path']).name not in {'input-locks.json','archive-bindings.jsonl'}:
            add(x['path'],'complete actual P confirmation/interpretation',x['sha256'])
    for name in ['confirmation-plan.json','output-locks.json']:
        lock(CONFIRM+name)
    # confirmation-plan.json is locked by the actual P output lock.
    outlock=read_object(CONFIRM+'output-locks.json')
    for x in outlock['files']:
        lock(x['path'],x['sha256'])
    expected_plan=next(x['sha256'] for x in outlock['files'] if x['path']==CONFIRM+'confirmation-plan.json')
    add(CONFIRM+'confirmation-plan.json','complete exact P confirmation plan',expected_plan)
    plan=read_object(CONFIRM+'confirmation-plan.json')
    attached={}
    for x in p['attachments']:
        lock(x['candidate_local_path'],x['sha256']);attached[Path(x['candidate_local_path']).name]=x['candidate_local_path']
        add(x['candidate_local_path'],'complete current P attachment: '+Path(x['candidate_local_path']).name,x['sha256'])
    prefix=attached['input-manifest.json'].rsplit('/',1)[0]
    bindings=read_object(CONFIRM+'archive-bindings.jsonl')
    # Preserve all original archive relationships as a mechanical mapping.
    for x in bindings:
        assert any(y['original_path']==x['original_path'] and y['sha256']==x['sha256'] and y['candidate_local_path']==x['candidate_local_path'] for y in bypath[x['original_path']])
        if '/inputs/' in x['original_path']: continue
        if Path(x['original_path']).name in KEEP:
            add(x['original_path'],'complete P-bound effective historical P/C/A; exact original role and limits retained',x['sha256'])
    # Actual identities, priority and all applicable archived earlier local
    # dispositions come from the effective A's own locked handoff, not labels.
    ahpath=A_DIR+'handoff-locks.json'
    ahsha=next(x['sha256'] for x in bindings if x['original_path']==ahpath)
    add(ahpath,'exact original A identity/direct-chain/inheritance contract',ahsha)
    ah=read_object(next(x['path'] for x in sources if x['original_path']==ahpath))
    for package,group in ah['inherited_adjudications'].items():
        for x in group['archived_files']:
            lock(x['path'],x['sha256'])
            if 'handoff' not in Path(x['path']).name:
                add(x['path'],'exact prior local P/C/A explicitly inherited by original A: '+package,x['sha256'])
    chains=[{'package':'M3-places-20261011-delegated-final',
        'original_adjudicator_task_id':ah['adjudicator_task_id'],
        'original_direct_review_chains_exact':ah['direct_review_chains'],
        'original_inherited_adjudications_exact':ah['inherited_adjudications'],
        'full_reason_and_common_limit_sources':[x['original_path'] for x in sources if 'historical P/C/A' in x['role'] or 'prior local P/C/A' in x['role']],
        'disposition_source':A_DIR+'adjudication.md'}]
    # Include necessary original-P frozen successors. Their shared prose is
    # complete; shared structured records are selected only by existing item IDs.
    ids={x['item_id'] for x in p['item_records']}
    scoped_views={}
    excluded={'coverage-check.json','scope-check.json','checks.json','archive-input-correspondence.json',
      'actual-title-bindings.jsonl','inherited-title-operations.jsonl','title-use-rules.jsonl',
      'formation-local-current-rules.jsonl'}
    for directory in SUCCESSORS:
        lp=PDIR+directory+'/output-locks.json'
        lock(lp,exact.get(lp)); packet=read_object(lp)
        for x in packet['files']:
            if '/' not in x['path']:
                x={**x,'path':PDIR+directory+'/'+x['path']}
            name=Path(x['path']).name
            if name=='input-locks.json':
                lock(x['path'],x['sha256']);continue
            if name in excluded or Path(name).suffix not in {'.md','.json','.jsonl','.tsv'}:continue
            obj=read_object(x['path'])
            if isinstance(obj,list) and directory in {'strategy-supplement-20261013','final-v6-carrier-return-20261013','supplement-rendering-fields-20261013','local-five-carrier-repairs-20261013'}:
                records=[]
                for n,row in enumerate(obj):
                    row_ids={v for node in walk_dict(row) for k,v in node.items() if k=='item_id' and isinstance(v,str)}
                    if row_ids and not row_ids.intersection(ids):continue
                    records.append({'original_json_pointer':'/'+str(n),'record':row})
                if len(records)!=len(obj):
                    if not records: lock(x['path'],x['sha256']);continue
                    scoped_views[x['path']]={'exact_original_records':records}
            add(x['path'],'complete actual original-P successor; current/historical priority remains its written judgment',x['sha256'])
    # Direct prose dependencies of the actual signed P and current attachments
    # remain complete, without following whole-corpus or unrelated file graphs.
    for obj in [p]+[read_object(x['candidate_local_path']) for x in p['attachments']]:
        for node in walk_dict(obj):
            for pk,hk in [('path','sha256'),('source_path','source_sha256'),('P_path','P_sha256'),('C_group_path','C_group_sha256'),('A_path','A_sha256'),('effective_package_A_path','effective_package_A_sha256')]:
                path,h=node.get(pk),node.get(hk)
                if isinstance(path,str) and path.endswith('.md') and isinstance(h,str) and re.fullmatch('[A-Fa-f0-9]{64}',h):
                    own_dependency=any(path.startswith(dr) for dr in plan['archive_prefixes']) or any(path.startswith(PDIR+dr+'/') for dr in SUCCESSORS)
                    formal_A=path.startswith('data/nomenclature/batches/attempts/')
                    existing_places_copy='/effective-use-after/places/sources/' in path
                    if not (own_dependency or formal_A or existing_places_copy):
                        technical.append({'path':path,'sha256':h,'relationship':'Original pointer retained in complete P attachment, including its exact scoped P operation/record. This unrelated whole upstream package is not an additional reading prerequisite.'})
                        continue
                    add(path,'complete directly locked prose/necessary interface dependency',h)
    for f in ['places_scope.py','make_places_copy.py']:
        lock(Path(__file__).parent/f)
    lock(ROOT/BASE_READER)
    lock(ROOT/(PDIR+'final-six-confirmation-20261013/freeze_confirmed.py'))
    return pref,p,prefix,archive_ref,sources,chains,technical,exceptions,scoped_views

def scoped_checks(scope,p,prefix):
    assert scope=='PLACES'
    def obj(name):
        q=ROOT/(prefix+'/'+name)
        if q.suffix=='.jsonl':return [json.loads(x) for x in q.read_text('utf-8-sig').splitlines() if x]
        return json.loads(q.read_bytes())
    def at(v,pointer):
        for k in pointer.lstrip('/').split('/'):
            k=k.replace('~1','/').replace('~0','~');v=v[int(k)] if isinstance(v,list) else v[k]
        return v
    assert len(p['item_records'])==369 and p['producer_task_id']=='/root/m3_p_places_materials'
    owners=obj('places-final-exact-owner-delta.jsonl');locs=obj('places-final-owner-locator-resolutions.jsonl')
    assert len(owners)==len(locs)==77
    for op,loc in zip(owners,locs):
        assert op['item_id']==loc['item_id'] and op['json_pointer']==loc['exact_P_pointer']
        assert at(p,op['json_pointer'])==op['after']
        assert loc['actual_table']=='termbase/entities.tsv' and loc['actual_row_key']['entity_id']==op['row_key']['term_id']
    byid={x['item_id']:x for x in p['item_records']}
    assert byid['NOM-001313']['exact_current_projection']['selection']['english_main']=='Celestial Bull Province'
    assert byid['NOM-001514']['exact_current_projection']['selection']['english_main']=='the Seven Caverns of the Celestial Bull'
    actual=obj('actual-use-current.jsonl');bindings=obj('places-nie-current-bindings.jsonl')
    assert len(actual)==253 and len(bindings)==175
    current={x['association']['source_key_sha256']:x for x in actual}
    for binding in bindings:
        assert at(current[binding['current_source_key_sha256']],binding['current_payload_pointer'])['current_consumption_binding']==binding
    # Reuse exact original P grouping function and metadata exclusions; it is
    # only an index. Full raw records remain in the complete current attachment.
    source=ROOT/(PDIR+'final-six-confirmation-20261013/freeze_confirmed.py')
    tree=ast.parse(source.read_text('utf8'))
    nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='semantic' or isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='meta' for t in x.targets)]
    env={};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source),'exec'),env)
    groups=[json.loads(x) for x in (ROOT/(CONFIRM+'current-use-reading-groups.jsonl')).read_text('utf8').splitlines()]
    assert len(groups)==253
    covered=[]
    for group in groups:
        for n in group['aggregate_lines_1_based']:
            payload=actual[n-1]['current_projection']['payload'];payload=payload.get('after',payload)
            assert env['semantic'](payload)==group['exact_current_semantic_fields'];covered.append(n)
    assert sorted(covered)==list(range(1,254))
    rebound=obj('bull-source-rebinding.jsonl');assert len(rebound)==1
    binding=rebound[0];after=binding['after'];source=binding['current_source']
    assert actual[-1]['current_projection']['payload']==binding
    assert source['critical_sha256']==after['critical_sha256']==sha(source['zh_critical'].encode('utf8'))
    start,end=after['span_zero_based'];assert [start,end]==[23,40]
    assert source['zh_critical'][start:end]==after['source_surface']
    assert source['patch_ids']==['PATCH-M3-1518P10-BOUNDARY-0001']
    assert binding['before']['current_B571_consumable_proposal'] is False
    return {'signed_P_items':369,'exact_owner_after_and_locator_resolutions':77,
      'Bull_selected_heads_preserved':2,'complete_current_aggregate_bindings':253,
      'full_exact_CR_consumption_bindings':175,'original_P_semantic_groups_exactly_reused':253,
      'exact_1518_source_rebinding_records_retained':len(rebound),
      'literary_choices_or_recommendations_generated':0}
