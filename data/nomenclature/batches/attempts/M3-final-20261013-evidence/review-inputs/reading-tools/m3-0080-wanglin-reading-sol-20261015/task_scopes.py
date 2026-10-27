"""Exact two-package parameters for the established lossless reading mechanism.

This module selects locked dependencies; it does not decide literary priority.
"""
import collections, hashlib, json, re
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
NAMES = 'build/native-construction/m3-p-names-titles-20261013/'
PLACES = 'build/native-construction/m3-p-places-materials-20261013/'
ATT = 'data/nomenclature/batches/attempts/'
CONFIG = {
    '0080': {
        'directory': NAMES+'final-standard-0080-rework-01-20261015/',
        'sha256': '16E16E4869F1A7B61721235254DBCA01D3C1743205D403C6724814DCAD27C061',
        'subject': '68CDA8A581FD767F934F47EB87F46933AAC520B8271059B093FBAB7EE81B2703',
        'manifest': '3D2F45881A78A068B1E007D0155384D7F456DCC77E6F0B04B765A373950DFFC2',
        'producer': '/root/m3_p_names_titles', 'items': 280, 'attachments': 36,
    },
    'WANGLIN': {
        'directory': PLACES+'final-standard-wanglin-v22-20261015/',
        'sha256': '76CEB12AE2E87B13040ACCABAD94E03A23E888C487C9D97834B0585D3275DC3E',
        'subject': '3FC536B279DE1EC603BB3E61297C473EDE8327560F64DA6F28DFF5C7F65B21D7',
        'manifest': '540B50495D03487D4BF6D7E5AF5C638C931AABA2A9B7FC656E27EE83B127A52B',
        'producer': '/root/m3_p_places_materials', 'items': 15, 'attachments': 21,
    },
}
SPECS = {k: (k, v['sha256']) for k,v in CONFIG.items()}

# These are the effective 0080 chains named in the locked current/previous P.
# No sibling package or recursive archive traversal is a reading prerequisite.
NAMES_PREFIXES = [ATT+x+'/' for x in [
    'M3-N2N4-0080-20261006', 'M3-N2N4-0080-20261007-bounded',
    'M3-N2N4-0080-20261007-local-final', 'M3-N2N4-0080-20261007-representation',
    'M3-N2N4-20261011-0080.final-20261013-counter',
    'M3-N2N4-20261011-0080.final-20261013-adjudication',
]] + ['build/cli-construction/'+x+'/' for x in [
    'm3-han-names-naming-20261006-c/job-01',
    'm3-han-names-uses-20261006-b/job-01',
    'm3-han-uses-continue-20261006-g/job-01',
    'm3-han-uses-continue-20261006-g/job-02',
    'm3-literary-rework-and-persons-20261006-o/job-02',
    'm3-0080-literary-counter-20261006-ab/job-01',
    'm3-0080-bounded-rework-producer-20261006-ah/job-01',
    'm3-0080-counter-resume-20261007-e/job-01',
    'm3-0080-local-followup-producer-20261007-h/job-01',
    'm3-bounded-literary-counters-20261007-i/job-02',
    'm3-reviewed-representation-20261007-n/job-03',
    'm3-projected-producer-confirmation-20261007-ao/job-02',
    'm3-resume-review-rework-20261007-ax/job-04',
    'm3-final-artifacts-0080-0078-astra-20261013/job-02',
]]

def sha(b): return hashlib.sha256(b).hexdigest().upper()

def walk(v, ptr=''):
    if isinstance(v, dict):
        for k,x in v.items():
            yield from walk(x, ptr+'/'+str(k).replace('~','~0').replace('/','~1'))
    elif isinstance(v,list):
        for i,x in enumerate(v): yield from walk(x,ptr+'/'+str(i))
    else: yield ptr,v

def substantive(path):
    q=Path(path); name=q.name
    if q.suffix not in {'.md','.json','.jsonl','.tsv'}: return False
    if any(x in path for x in ['/inputs/','/read-packets/','/source-evidence/']): return False
    return not (name in {'identity.json','qa.json','binding-qa.json','coverage-inspection.json',
        'use-candidates.jsonl','item-census.jsonl','reading-coverage.jsonl',
        'all-source-paragraphs.jsonl','reading-extracts.jsonl',
        'coverage-check.json','scope-check.json','checks.json','source-version-binding.json',
        'shard12-display-audit.json','verification.json','archive-input-correspondence.json',
        'read-log.jsonl','reading-log.jsonl','reading-ledger.json','read-manifest.json'}
        or name.endswith(('-locks.json','-lock.json')) or name in {'input-locks.json','output-locks.json'}
        or name.endswith('.py') or name.startswith(('verification-','read-status','read-progress')))

def prepare_scope(scope,lock,read_object,file_ref):
    c=CONFIG[scope]; directory=c['directory']; pp=directory+'producer.json'
    pref=lock(pp,c['sha256']); p=read_object(pp)
    assert p['producer_task_id']==c['producer']
    assert p['subject_sha256']==c['subject'] and p['input_manifest_sha256']==c['manifest']
    assert p['mechanical_preparation']['final_producer_confirmed'] is True
    assert len(p['item_records'])==c['items'] and len(p['attachments'])==c['attachments']
    archive_ref=p['complete_literary_evidence_archive']
    lock(archive_ref['candidate_local_path'],archive_ref['sha256'])
    archive=read_object(archive_ref['candidate_local_path'])
    bypath=collections.defaultdict(list)
    for x in archive['files']:
        for k in ['original_path','formal_target_path','candidate_local_path']:
            if k in x: bypath[x[k]].append(x)
    il=lock(directory+'input-locks.json'); ol=lock(directory+'output-locks.json')
    exact={x['path']:x['sha256'] for x in read_object(il['path'])['files']}
    for x in read_object(ol['path'])['files']: exact[x['path']]=x['sha256']
    sources=[];seen=set();technical=[];scoped={};chains=[]
    def add(path,role,expected=None):
        choices=bypath.get(path,[]); expected=expected or exact.get(path)
        if not expected and choices:
            hs={x['sha256'].upper() for x in choices};assert len(hs)==1,(path,hs)
            expected=next(iter(hs))
        assert expected,('missing exact input binding',scope,path)
        candidates=[path]+[x['candidate_local_path'] for x in choices if x['sha256'].upper()==expected.upper()]
        resolved=next((q for q in candidates if (ROOT/q).is_file() and sha((ROOT/q).read_bytes())==expected.upper()),None)
        assert resolved,('exact dependency unavailable',scope,path,expected)
        ref=lock(resolved,expected)
        if resolved not in seen:
            seen.add(resolved);sources.append({**ref,'original_path':path,'role':role})
        else: next(x for x in sources if x['path']==resolved).setdefault('additional_roles',[]).append(role)
        return resolved
    add(pp,'exact signed original P; not unsigned preparation or installation',c['sha256'])
    # Confirmations and all attachments are complete, including empty files.
    add(directory+'confirmation.md','complete actual original-P final confirmation',exact[directory+'confirmation.md'])
    attached={}
    for x in p['attachments']:
        add(x['candidate_local_path'],'complete exact signed-P attachment; formal path '+x['formal_target_path'],x['sha256'])
        attached[x['formal_target_path']]=x['candidate_local_path']
    prefix=next(x['candidate_local_path'].rsplit('/',1)[0] for x in reversed(p['attachments']) if Path(x['candidate_local_path']).name=='input-manifest.json')
    if scope=='WANGLIN':
        plan_path=add(directory+'confirmation-plan.json','complete exact original-P confirmation plan',exact[directory+'confirmation-plan.json'])
        for x in p['actual_producer_confirmation']['confirmation_and_interpretation_artifacts']:
            lock(x['path'],x['sha256'])
            if Path(x['path']).name not in {'archive-bindings.jsonl','input-locks.json'}:
                add(x['path'],'complete original-P confirmation and interpretation',x['sha256'])
        plan=read_object(plan_path);prefixes=plan['archive_prefixes']
        successors=['wanglin-five-alias-return-20261013','local-effective-successor-repairs-20261013',
                    'local-five-carrier-repairs-20261013','final-v6-carrier-return-20261013','strategy-supplement-20261013']
        bindings=read_object(directory+'archive-bindings.jsonl')
        for x in bindings:
            assert any(y['sha256']==x['sha256'] and y['candidate_local_path']==x['candidate_local_path'] for y in bypath[x['original_path']])
    else:
        prefixes=NAMES_PREFIXES
        successors=['local-0080-A-five-rework-20261013','carrier-source-confirmation-20261013',
                    'strategy-supplement-20261013']
        for key in ['prior_P','actual_C','actual_A']:
            x=p['actual_prior_adjudication_inheritance'][key]
            add(x['path'],'complete actual closed prior '+key+'; retain all 275/5 dispositions',x['sha256'])
        # The prior C/A complete substantive suite is bound directly by current P.
        for path,h in list(exact.items()):
            if any(q in path for q in ['0080.final-20261013-counter/','m3-final-artifacts-0080-0078-astra-20261013/job-02/']) and substantive(path):
                add(path,'complete actual prior 0080 review/adjudication suite',h)
    # Read only the named effective chain prefix, never whole archive payloads.
    for path in sorted(bypath):
        if any(path.startswith(q) for q in prefixes) and substantive(path):
            add(path,'complete effective locked P/C/A component; historical voice, limits and responsibility unchanged')
    # Shared successor packets: full prose; exact records selected by current IDs.
    ids={x['item_id'] for x in p['item_records']}
    parent=NAMES if scope=='0080' else PLACES
    for dn in successors:
        out=parent+dn+'/output-locks.json'
        if not (ROOT/out).exists():
            # 0080 partial rework is already a complete attached markdown.
            assert dn=='local-0080-A-five-rework-20261013';continue
        outref=lock(out,exact.get(out)); packet=read_object(outref['path'])
        for x in packet['files']:
            path=x['path'] if '/' in x['path'] else parent+dn+'/'+x['path']
            lock(path,x['sha256'])
            if not substantive(path): continue
            obj=read_object(path)
            if isinstance(obj,list):
                selected=[]
                for n,row in enumerate(obj):
                    rowids={v for ptr,v in walk(row) if ptr.rsplit('/',1)[-1]=='item_id' and isinstance(v,str)}
                    if rowids and not ids.intersection(rowids):continue
                    selected.append({'original_json_pointer':'/'+str(n),'record':row})
                if len(selected)!=len(obj):
                    if not selected:continue
                    scoped[path]={'exact_original_records':selected}
            add(path,'complete necessary original-P successor; shared structured file restricted by exact item IDs',x['sha256'])
    chains.append({'scope':scope,'exact_P':pref,
        'actual_producer_task_id':p['producer_task_id'],
        'inherited_chain_containers':[{'item_id':x['item_id'],'pointer':'/item_records/'+str(i)+'/effective_inherited_literary_chain'} for i,x in enumerate(p['item_records'])],
        'complete_effective_chain_prefixes':prefixes,
        'source_roles_and_real_identities':'Complete original artifacts retain their own actual task IDs; no new P/C/A assigned by this preparation.',
        'precedence':'Full signed P and its actual confirmation govern current successors; before/old values remain history. No new literary priority is decided here.'})
    # Keep all exact input bindings available, without making their unselected
    # content a literary-reading obligation.
    for path,h in exact.items():
        if (ROOT/path).is_file():lock(path,h)
    for name in ['task_scopes.py','prepare_reading.py','make_reader_copy.py','verify_handoff.py','format_review.py']:
        lock(JOB/name)
    return pref,p,prefix,archive_ref,sources,chains,technical,[],scoped

def scoped_checks(scope,p,prefix):
    c=CONFIG[scope]
    assert p['subject_sha256']==c['subject'] and p['input_manifest_sha256']==c['manifest']
    assert len(p['item_records'])==c['items'] and len(p['attachments'])==c['attachments']
    def obj(n):
        q=ROOT/(prefix+'/'+n)
        return [json.loads(x) for x in q.read_text('utf-8-sig').splitlines() if x] if q.suffix=='.jsonl' else json.loads(q.read_bytes())
    actual=obj('actual-use-current.jsonl')
    if scope=='0080':
        assert len(actual)==1566
        interpretations=obj('0080-rework-current-interpretations.jsonl')
        uses=obj('0080-rework-nine-current-uses.jsonl')
        assert len(interpretations)==5 and len(uses)==9
        assert {x['item_id'] for x in interpretations}=={'NOM-000951','NOM-001847','NOM-002266','NOM-003061','NOM-003272'}
        return {'items':280,'all_attachments':36,'current_records_not_distinct_occurrences':1566,
                'full_current_interpretations':5,'full_local_surface_returns':9,'new_C_decisions':0}
    assert len(actual)==51 and len(obj('additional-current-use-projections.jsonl'))==58
    assert len(obj('complete-package-condition-carriers.jsonl'))==5
    assert len(obj('wanglin-five-alias-return.jsonl'))==5
    assert len(obj('wanglin-exact-alias-handoff-copy-operations.jsonl'))==70
    return {'items':15,'all_attachments':21,'current_records':51,'additional_bindings':58,
            'complete_conditions':5,'alias_returns':5,'same_ID_copies_not_new_uses':70,'new_C_decisions':0}

def container_shapes(v,ptr=''):
    out=[]
    if isinstance(v,(dict,list)):
        out.append({'pointer':ptr,'type':'object' if isinstance(v,dict) else 'array',
                    'keys':list(v) if isinstance(v,dict) else None,'length':len(v)})
        for k,x in (v.items() if isinstance(v,dict) else enumerate(v)):
            out.extend(container_shapes(x,ptr+'/'+str(k).replace('~','~0').replace('/','~1')))
    return out

def make_inherited(scope,p,prefix,sources,read_object):
    handoffs=read_object(prefix+'/exact-P-scope-handoffs.jsonl')
    assert [x['item_id'] for x in handoffs]==[x['item_id'] for x in p['item_records']]
    historical={}
    if scope=='0080':
        for key in ['actual_C','actual_A']:
            ref=p['actual_prior_adjudication_inheritance'][key]
            source=next(x for x in sources if x['sha256']==ref['sha256'])
            obj=read_object(source['path'])
            historical[key]={'path':source['path'],'sha256':source['sha256'],
                'item_records':obj.get('item_reviews',obj.get('item_adjudications',[]))}
    result=[]
    for i,(item,h) in enumerate(zip(p['item_records'],handoffs)):
        old={}
        for key,group in historical.items():
            rows=group['item_records']
            selected=[(n,x) for n,x in enumerate(rows) if x.get('item_id')==item['item_id']]
            assert len(selected)==1,(key,item['item_id'],len(selected))
            n,row=selected[0]
            old[key]={'path':group['path'],'sha256':group['sha256'],'array_index':n,'full_exact_record':row}
        result.append({'item_id':item['item_id'],'current_item_subject_sha256':item['item_subject_sha256'],
            'current_full_record_pointer':'/item_records/'+str(i),
            'full_current_effective_chain':item['effective_inherited_literary_chain'],
            'current_actual_uses_exact':item['actual_uses'],
            'full_current_scope_handoff_exact':h,
            'full_current_scope_handoff_pointer':'/'+str(i),
            'actual_prior_C_A_exact':old,
            'inheritance_limit':'Historical dispositions and full original reasons remain at their exact source, with current signed P successor priority. No new C reading, judgment or signature is generated.'})
    return result
