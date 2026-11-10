"""Read fixed selected role metadata/current views only; never prepare actual A."""
import hashlib
import json
import pathlib
import re
import subprocess
import sys
HERE=pathlib.Path(__file__).resolve().parent
REPO=HERE.parent/'latest-main'
PIN='28f42ddb54a393a685d18bd22b137ce43982ad97'
AP='data/editorial/m6/v06/adjudication-538-553-continuation-20261110/output-locks.json'
prefix=sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and prefix and not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
reads=[]
def get(path):
    assert isinstance(path,str) and not path.startswith('/') and all(x not in ('','.','..') for x in path.split('/'))
    assert (path.startswith('data/editorial/m6/v06/') and path.endswith(('/input-locks.json','/output-locks.json'))) or path.endswith('.reading.json'), path
    raw=subprocess.check_output(['git','-C',str(REPO),'show',PIN+':'+path])
    row={'path':path,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'git_blob':hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest(),'commit':PIN}
    reads.append(row)
    return json.loads(raw),row

def same(x,y): return all(x[k]==y[k] if k!='sha256' else x[k].lower()==y[k].lower() for k in ('path','bytes','sha256'))
def exact_list(x,y):
    assert len(x)==len(y)
    xx={v['path']:v for v in x}; yy={v['path']:v for v in y}
    assert len(xx)==len(x) and len(yy)==len(y) and set(xx)==set(yy)
    assert all(same(xx[p],yy[p]) for p in xx)
    return True

a,ar=get(AP)
assert ar['bytes']==10296 and ar['sha256']=='67ab010d3bfe652e8dcf0109b16491f3b3a6875a2eaa7d72b7c058d5e2db4b9b'
air=next(row for row in a['outputs'] if row['path'].endswith('/input-locks.json'))
ai,aip=get(air['path']); assert same(air,aip)
assert len(a['candidate']['components'])==1
component=a['candidate']['components'][0]
assert component['accepted_change_pointers']==['/changes/'+str(i) for i in range(10)]
roles={g['role']:g for g in ai['direct_P_C_inputs']}
assert len(roles)==2 and set(roles)=={'producer','counter-reviewer'}
role_evidence={}
inputs={}
for role,field,root_field in (('producer','producer_task_id','producer_output_lock'),('counter-reviewer','counter_reviewer_task_id','counter_output_lock')):
    group=roles[role]
    assert group['task_id']==component[field] and same(group['root'],component[root_field])
    lock,lr=get(group['root']['path']); assert same(group['root'],lr)
    children=lock.get('outputs',lock.get('files'))
    exact_list(group['children'],children)
    ir=next(row for row in children if row['path'].endswith('/input-locks.json'))
    inp,ip=get(ir['path']); assert same(ir,ip)
    assert inp['role']==role and inp.get(field,inp.get('task_id'))==component[field]
    inputs[role]=inp
    role_evidence[role]={'task_id':group['task_id'],'root':lr,'input_manifest':ip,'complete_own_children_count':len(children),'group_children_match_root_outputs':True}
p=inputs['producer']; counter=inputs['counter-reviewer']; dep=ai['existing_exact_dependency_index']; cs=counter['selected_producer_manifest']
pm=role_evidence['producer']['input_manifest']
assert same(dep['locked_manifest'],pm) and same(ai['authenticated_ranges_reference']['locked_manifest'],pm)
assert ai['authenticated_ranges_reference']['pointer']=='/authenticated_ranges'
assert cs['path']==pm['path'] and cs['sha256'].lower()==pm['sha256']
assert dep['current_direct_inputs_pointer']=='/current_direct_inputs' and dep['historical_originals_pointer']=='/historical_selected_originals'
for field,key in (('current_direct_inputs','selected_current_indices'),('historical_selected_originals','selected_historical_indices')):
    assert all(type(x)is int for x in dep[key]) and dep[key]==list(range(len(p[field])))
    assert cs[field+'_selectors']==['/'+field+'/'+str(i) for i in range(len(p[field]))]
assert len(p['current_direct_inputs'])==59 and len(p['historical_selected_originals'])==4
for field in ('target_bases','source_inputs','interfaces'): exact_list(p[field],ai[field])
assert p['source_basis_guards']==ai['source_basis_guards']
assert cs['target_bases_selector']=='/target_bases/0 through /target_bases/15'
assert cs['interface_bases_selectors']==['/interfaces/0','/interfaces/1']
assert all(cs[field+'_selector']=='/'+field for field in ('source_inputs','source_basis_guards','authenticated_ranges'))
assert len({r['path'] for r in p['current_direct_inputs']})==59
view_rows=[(i,row) for i,row in enumerate(p['current_direct_inputs']) if row['path'].endswith('.reading.json')]
assert len(view_rows)==4
routes=[]
for i,row in view_rows:
    view,vp=get(row['path']); assert same(row,vp) and row['git_blob']==vp['git_blob']
    matches=[h for h in p['historical_selected_originals'] if same(h,view['original']) and h['commit']==view['source_git_commit']]
    assert len(matches)==1 and view['kind']=='literary-judgment-reading-v1'
    h=matches[0]; records=view['document']['item_records']
    assert type(records)is list
    for ptr in h['selected_record_pointers']:
        assert re.fullmatch(r'/item_records/(0|[1-9][0-9]*)',ptr) and int(ptr.rsplit('/',1)[1])<len(records)
    routes.append({'current_direct_input_index':i,'current_view':vp,'view_original':view['original'],'view_source_git_commit':view['source_git_commit'],'view_record_count':len(records),'historical_descriptor':h,'selected_record_pointers_in_bounds':True,'historical_git_blob_validated_by_this_audit':False})
assert len({r['historical_descriptor']['path'] for r in routes})==4
result={'status':'explicit actual selectors sufficient for bounded role reader; historical blob field is not independently authenticated by view metadata','fixed_commit':PIN,'actual_A':ar,'component_id':component['component_id'],'accepted_change_pointers':component['accepted_change_pointers'],'roles':role_evidence,'A_and_C_complete_current_selection_count':59,'A_and_C_complete_historical_descriptor_selection_count':4,'target_bases_count':len(ai['target_bases']),'source_inputs_count':len(ai['source_inputs']),'interfaces_count':len(ai['interfaces']),'source_guards_count':len(ai['source_basis_guards']),'A_P_source_target_interface_correspondence':True,'explicit_range_reader_correspondence':True,'current_selection_rows':p['current_direct_inputs'],'historical_routes':routes,'read_scope':{'metadata_or_current_views':reads,'total_bytes':sum(x['bytes'] for x in reads),'historical_original_payloads_read':0,'unselected_dependencies_read':0,'source_payloads_read':0,'actual_prepare_calls':0,'QA_calls':0,'install_calls':0}}
(HERE/'ACTUAL_SELECTION_EVIDENCE.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('current_selection_rows','historical_routes','roles','read_scope')},ensure_ascii=False,indent=2))
for route in routes: print(json.dumps({k:route[k] for k in ('current_direct_input_index','view_record_count','historical_git_blob_validated_by_this_audit')},ensure_ascii=False),route['historical_descriptor']['selected_record_pointers'])
print('Actual read objects:',len(reads),'bytes:',sum(x['bytes'] for x in reads))
