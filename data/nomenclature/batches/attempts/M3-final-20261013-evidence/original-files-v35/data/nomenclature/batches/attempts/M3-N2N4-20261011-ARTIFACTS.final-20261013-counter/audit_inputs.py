"""Read-only, bounded audit of the exact delivered P; no guard/receipt simulation."""
import sys, json, hashlib, pathlib, importlib.util, collections
import read_support as s
J=s.JOB; R=s.ROOT; D=s.D
def digest(p):
    b=(R/p).read_bytes(); return hashlib.sha256(b).hexdigest().upper(),len(b)
def lock(p):
    h,n=digest(p); return {'path':p,'sha256':h,'bytes':n}
errors=[]; checks=[]; checked_files={}
def checkfile(p,h,n=None):
    try:
        actual,size=digest(p)
        if actual!=h.upper() or (n is not None and n!=size): errors.append({'path':p,'expected':h,'actual':actual,'expected_bytes':n,'bytes':size})
        checked_files[p]={'path':p,'sha256':actual,'bytes':size}
        return actual==h.upper() and (n is None or size==n)
    except OSError as e: errors.append({'path':p,'error':str(e)}); return False
checkfile(s.PP,'E17D2F151A291AC4D15029E323C40CEB5ADC2771521BAE037C4D56F9312952B8',2923179)
checkfile('build/zh-critical.txt','D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A')
checkfile('build/manifests/paragraphs.jsonl','EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204')
ar=D['complete_literary_evidence_archive']; idx=s.jd(ar['candidate_local_path'])
checkfile(ar['candidate_local_path'],'3F55C063E5B91FCED21ED6D9D59F524B8C0D4C5264BC9564304E1DD4F596194D')
for a in D['attachments']: checkfile(a['candidate_local_path'],a['sha256'],a['bytes'])
base='build/native-construction/m3-p-species-artifacts-20261013/final-standard-artifacts-v10-20261013/'
checkfile(base+'output-locks.json','B7CA2F54C9784011FA7ABC4B0D9FD64500E65790413F35364DF2A07541CD37C0')
for rec in s.jd(base+'output-locks.json')['files']: checkfile(rec['path'],rec['sha256'],rec['bytes'])
v=s.jd(base+'verification.json')
req=v['required_archive_files']
archive_results=[]
for rec in req:
    matches=[f for f in idx['files'] if f['original_path']==rec['original_path'] and f['sha256'].upper()==rec['expected_sha256'].upper() and f['bytes']==rec['expected_bytes']]
    if not matches:
        errors.append({'missing_exact_archive_record':rec['original_path']}); continue
    # One exact original-path copy proves reachability; additional copies are redundant.
    f=matches[0]; ok=checkfile(f['candidate_local_path'],f['sha256'],f['bytes'])
    original_ok=checkfile(rec['original_path'],rec['expected_sha256'],rec['expected_bytes'])
    archive_results.append({'original_path':f['original_path'],'candidate_local_path':f['candidate_local_path'],'sha256':f['sha256'],'bytes':f['bytes'],'archive_ok':ok,'original_ok':original_ok})
# Use the actual unmodified canonical functions, only on the exact P's embedded data.
codepath='scripts/novel_pipeline.py'; code_lock=lock(codepath)
sys.path.insert(0,str(R))
spec=importlib.util.spec_from_file_location('audit_pipeline',R/codepath); pipe=importlib.util.module_from_spec(spec);sys.modules[spec.name]=pipe;spec.loader.exec_module(pipe)
arts={pathlib.PurePosixPath(a['formal_target_path']).name:a for a in D['attachments']}
manifest=s.jd(arts['input-manifest.json']['candidate_local_path'])
if pipe.canonical_payload_sha256(manifest)!=D['input_manifest_sha256']: errors.append('M2 manifest canonical hash differs')
if manifest['item_inputs']!=[{'item_id':x['item_id'],'m2_item_subject_sha256':x['m2_item_subject_sha256']} for x in D['item_records']]: errors.append('M2 declared per-item bindings differ')
subjects=[]; n3_errors=[]
for x in D['item_records']:
    p=x['exact_current_projection']; it=x['item_id']; pro=p['promotion']; tables={'english-precedents':p['english_precedents'],'rendering-candidates':p['rendering_candidates'],'name-analysis':p['name_analysis']}
    tb={pro['owner_table']:pro['owner_rows'],'aliases':pro['matching_alias_rows'],'term-variants':pro['matching_variant_rows'],'relations':pro['entity_relation_rows']}
    h=pipe.nomenclature_item_subject_sha256(it,'M3',item_owners={it:p['item']},tables=tables,research_source_metadata={z['source_id']:z for z in p['linked_sources']},termbase_tables=tb)
    if h!=x['item_subject_sha256']: errors.append({'item_id':it,'expected':x['item_subject_sha256'],'recomputed':h})
    subjects.append({'item_id':it,'item_subject_sha256':h})
    if x['selected_rendering_id']!=p['selection']['rendering_id'] or x['n3_rendering_design']['selected_rendering_id']!=x['selected_rendering_id'] or set(x['n3_rendering_design']['candidate_ids'])!={r['rendering_id'] for r in p['rendering_candidates']}: n3_errors.append(it)
if pipe.canonical_payload_sha256(sorted(subjects,key=lambda x:x['item_id']))!=D['subject_sha256']: errors.append('Overall M3 subject differs')
if n3_errors: errors.append({'n3_reference_errors':n3_errors})
def jl(name): return [json.loads(l) for l in s.read(arts[name]['candidate_local_path']).splitlines()]
actual=jl('actual-use-current.jsonl'); shared=jl('shared-package-bounded-records.jsonl')
aset={r['association']['source_key_sha256']:r for r in actual}; itemset={r['item_id'] for r in D['item_records']}
scopes=[]
for i,r in enumerate(shared):
    a=r['association']; cp=r['current_projection']; key=a['source_key_sha256']; pl=cp['payload']
    ids=a['linked_item_ids']; duplicate=key in aset
    payload_equal=False
    if duplicate:
        other=json.loads(json.dumps(aset[key]))
        expected_raw={'formal_target_path':'data/nomenclature/batches/attempts/M3-final-20261013-evidence/actual-use/actual-use-payloads.jsonl','aggregate_line_1_based':a['aggregate_line_1_based'],'raw_record_sha256':a['raw_record_sha256']}
        if other.pop('raw_source',None)!=expected_raw or other.pop('explicit_dependency_edges',None)!=[] or other.pop('current_scope_roles',None)!=['existing-structural-or-original-package-route'] or other['association'].pop('explicit_dependency_edges',None)!=[]:
            errors.append({'unexpected_duplicate_wrapper':i})
        payload_equal=(r==other)
        if not payload_equal: errors.append({'shared_substantive_payload_differs':i,'key':key})
    scopes.append({'index_zero_based':i,'source_key_sha256':key,'linked_item_ids':ids,'this_package_item_ids':sorted(set(ids)&itemset),'same_source_key_as_current':duplicate,'exact_payload_equal_after_checked_wrapper_additions':payload_equal,'stream':pl.get('stream'),'operation':pl.get('A_operation_id',pl.get('op_id')),'record_type':pl.get('record_type'),'A_path':pl.get('A_path')})
if digest(codepath)!=(code_lock['sha256'],code_lock['bytes']):errors.append('Pipeline changed during audit')
checked_files[codepath]=code_lock
out={'reviewer_task_id':'01a1342e-03b3-7542-b21d-23c1af660349','exact_producer':checked_files[s.PP], 'pipeline_used':code_lock,'status':'pass' if not errors else 'differences','errors':errors,'item_count':len(subjects),'recomputed_M3_item_subjects':len(subjects),'M2_manifest_declaration_and_canonical_hash_verified':True,'M2_guard_run':False,'formal_registry_validation_run':False,'archive_required_files_checked':len(archive_results),'archive_scope':'The exact v10 confirmation required-file list; species-only files are hash/reachability checked, not literary-reviewed. No recursive whole-history audit.','archive_results':archive_results,'attachment_counts':{n:len(jl(n)) for n in arts if n.endswith('.jsonl')},'shared_record_scopes':scopes,'checked_files':list(checked_files.values()),'limits':'No mechanical result asserts literary correctness or M3 acceptance. Checks use embedded exact P, not a future installed state.'}
(J/'input-audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in out.items() if k in ['status','errors','item_count','recomputed_M3_item_subjects','archive_required_files_checked','attachment_counts','pipeline_used']},ensure_ascii=False,indent=1))
print('Shared duplicates with exact substantive payload equality:',sum(x['exact_payload_equal_after_checked_wrapper_additions'] for x in scopes))
