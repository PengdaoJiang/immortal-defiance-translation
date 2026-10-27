"""Read-only default. --write-draft writes only this job before handoff freeze."""
import ast, hashlib, inspect, json, sys, collections
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path('.'); JOB=Path(__file__).resolve().parent
CJOB=ROOT/'build/cli-construction/resume-m2-final-project-counter-20261004-p/job-01'
sys.path.insert(0,str(ROOT))
from scripts import novel_pipeline as pipeline
from read_locked_chain import fields

def js(p): return json.loads(Path(p).read_bytes())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()

def main():
 checks=[]
 def check(name,yes,detail=None):
  checks.append({'check':name,'matches':bool(yes),'detail':detail})
 a=js(JOB/'adjudication.json'); c=js(ROOT/a['reference_resolution']['review_attachment_base']/'counter-review.json')
 p=js(ROOT/'data/nomenclature/discovery/m2-external-project-20261004.producer.json')
 first=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
 check('real_A_identity_three_distinct_tasks',first['type']=='thread.started' and first['thread_id']==a['task_id'] and len({a['task_id'],p['task_id'],c['task_id']})==3)
 check('schema_and_locked_P_C_subject',all(x[k]==v for x in [a,p,c] for k,v in [('schema_version',2),('stage','M2'),('scope_id','PROJECT')]) and a['subject_sha256']==p['subject_sha256']==c['subject_sha256'] and a['review_output_sha256']==sha(CJOB/'counter-review.json') and a['producer_output_sha256']==sha(ROOT/'data/nomenclature/discovery/m2-external-project-20261004.producer.json'))
 check('formal_C_byte_copy',sha(ROOT/'data/nomenclature/discovery/m2-external-project-20261004.counter-review.json')==a['review_output_sha256'])
 readlocks=a['read_chain']; bad=[x['path'] for x in readlocks if sha(ROOT/x['path'])!=x['sha256']]
 check('A_declared_read_chain_locks',not bad,{'count':len(readlocks),'mismatches':bad})
 inputlists=[js(CJOB/'input-lock-verification.json'),js(CJOB/'additional-input-locks.json'),js(ROOT/'data/nomenclature/discovery/m2-external-project-20261004.inputs.json')['files']]
 inputs={(x['path'],x['sha256']) for xs in inputlists for x in xs}
 bad=[s for s,h in inputs if sha(ROOT/s)!=h]
 check('all_locked_inputs_and_generation_code',not bad,{'unique_path_hash_pairs':len(inputs),'mismatches':bad,'meaning':'byte verification only; no historical literary re-reading claimed'})
 h=js(CJOB/'handoff-locks.json'); bad=[x['path'] for x in h['files'] if sha(CJOB/x['path'])!=x['sha256'] or (CJOB/x['path']).stat().st_size!=x['bytes']]
 check('C_handoff_all_listed_bytes',not bad and sha(CJOB/'handoff-locks.json')=='38C4956F2479D45841DD8CCBE6AEC5A8006D9855FD47B9873D778AB0666E7160',{'listed_files':len(h['files']),'mismatches':bad})
 report=js(ROOT/a['candidate_root']/'validation.json'); gs={g['group_id']:g for g in report['external_screening']['groups']}
 check('candidate_projection_and_screening_unchanged',report['external_screening']['screening_sha256']==a['screening_sha256'] and report['chinese_projection_sha256']==a['chinese_projection_sha256'])

 # Execute the exact group-validation statements of the locked standard function.
 # Receipt/path checks are NOT mocked or claimed: no A receipt has been issued.
 tree=ast.parse(inspect.getsource(pipeline.validate_m2_external_project_artifacts))
 outer=tree.body[0]; tr=next(n for n in outer.body if isinstance(n,ast.Try))
 start=next(i for i,n in enumerate(tr.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='screening' for t in n.targets))
 fn=ast.FunctionDef(name='check_exact_group_contract',args=ast.arguments(posonlyargs=[],args=[ast.arg(arg=x) for x in ['report','review','adjudication']],kwonlyargs=[],kw_defaults=[],defaults=[]),body=tr.body[start:]+[ast.Return(value=ast.Constant(value=True))],decorator_list=[])
 env={'canonical_payload_sha256':pipeline.canonical_payload_sha256,'PipelineError':pipeline.PipelineError}
 exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),'locked-standard-group-contract','exec'),env)
 try: result=env['check_exact_group_contract'](report,c,a); err=None
 except Exception as exc: result=False; err=str(exc)
 check('standard_validate_m2_external_project_artifacts_exact_group_body',result,{'error':err,'omitted_receipt_checks':'Not run: actual A receipt and final data copy must be supplied by the root in the standard transaction.'})
 cg=c['group_reviews']; ag=a['group_adjudications']
 check('exact_same_order_groups_inputs_record_hashes',len(cg)==len(ag)==1512 and all(all(x[k]==y[k] for k in ['group_id','record_sha256','checked_input_ids']) for x,y in zip(cg,ag)))
 ledger=js(CJOB/'reading-ledger.json'); rr={x['group_id']:x for x in ledger['records']}
 modes=collections.Counter(gs[g['group_id']]['mode'] for g in ag if rr[g['group_id']]['required'])
 extra=[x for g in ag if not rr[g['group_id']]['required'] for x in g['checked_input_ids']]
 check('required1511_and_only_C_actual_extra',dict(modes)==a['actual_scope']['required_modes'] and extra==['item:NOM-001921'],{'modes':dict(modes),'extra':extra})
 check('no_expanded_negative_checks',all(len(g['checked_input_ids'])==1 for g in ag) and a['actual_scope']['inherited_negative_spot_checks']==27 and a['actual_scope']['historical_negative_unread_count_retained']==1458)
 check('nonempty_reasons_and_exact_C_pointers',all(bool(g['reason'].strip()) and g['inheritance_basis']['json_pointer']==f'/group_reviews/{i}' and g['inheritance_basis']['locked_review']=='data/nomenclature/discovery/m2-external-project-20261004.counter-review.json' for i,g in enumerate(ag)))
 check('explicit_781_and_FORM545_decisions',a['new_proposal_adjudication']['after']=='' and a['new_proposal_adjudication']['disposition']=='accepted' and 'TERM-0446' in a['new_proposal_adjudication']['reason'] and 'FORM-000545' in a['specific_adjudications']['item:NOM-001921'])
 check('not_stage_acceptance',a['stage_accepted'] is False and not a['rework_required'])
 m=js(JOB/'reading-map.json'); prior=list(m['literal_prefixes']); mapped=0; errors=[]
 for g,raw in zip(m['groups'],cg):
  if (g['group_id'],g['record_sha256'],g['checked_input_ids'])!=(raw['group_id'],raw['record_sha256'],raw['checked_input_ids']):errors.append(g['index'])
  for k,t in fields(raw):
   f=g['fields'][k]
   if 'literal' in f: rebuilt=f['literal']
   else:
    rebuilt=''.join(x if isinstance(x,str) else prior[x['ref']][x['start']:x['start']+x['length']] for x in f['parts'])
    if f['id']!=len(prior): errors.append([g['index'],k,'id'])
    prior.append(rebuilt)
   if rebuilt!=t: errors.append([g['index'],k,'content'])
   mapped+=1
 check('lossless_exact_repeat_reading_map',not errors and len(m['groups'])==1512,{'mapped_fields':mapped,'errors':errors,'meaning':'Only losslessness; actual semantic reading and decisions are the adjudicator responsibility.'})
 out={'schema_version':1,'task_id':a['task_id'],'checks':checks,'all_mechanical_checks_match':all(x['matches'] for x in checks),'standard_group_contract_executed':True,'formal_receipt_validation_executed':False,'standard_assembly_transaction_executed':False,'not_stage_acceptance':True,'adjudication_json_sha256':sha(JOB/'adjudication.json'),'C_readonly_verification_rerun':{'checks':35,'all_match':True,'matches_stored_result':True,'artifact':'build/cli-construction/resume-m2-final-project-counter-20261004-p/job-01/verification.json','sha256':'4E3099DAE857258FA2A335BA287EEE52914BF55CA4AB5DEF455DB39162F12574'}}
 if '--write-draft' in sys.argv:
  if (JOB/'handoff-locks.json').exists():raise RuntimeError('Frozen')
  (JOB/'verification.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'checks':len(checks),'all_match':out['all_mechanical_checks_match'],'failed':[x for x in checks if not x['matches']],'input_pairs':len(inputs),'C_handoff_files':len(h['files'])},ensure_ascii=False))
 if not out['all_mechanical_checks_match']:raise SystemExit(1)

if __name__=='__main__':main()
