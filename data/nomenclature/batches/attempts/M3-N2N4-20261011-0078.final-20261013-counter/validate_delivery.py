"""Applicable final C delivery QA only; never fabricate or register an A receipt."""
import sys
sys.dont_write_bytecode=True
from read_review import *
sys.path.insert(0,str(ROOT))
from scripts import novel_pipeline as np
assert not (JOB/'output-locks.json').exists(), 'frozen'
def read(n):return json.loads((JOB/n).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
q=read('qa.json');q['checks']=[c for c in q['checks'] if not c['check'].startswith('delivery:')]
def check(n,ok,detail=None):q['checks'].append({'check':'delivery:'+n,'passed':bool(ok),'detail':detail})
r=read('counter-review.json');scope=read('reading-scope.json');extras=read('additional-scope-reviews.json')
errors=np._required_object_keys(r,np.M3_N2N4_REVIEW_REQUIRED_KEYS,label='C')
indexed=np._records_by_declared_item_set(r['item_reviews'],[x['item_id'] for x in D['item_records']],label='C item_reviews',errors=errors)
for i in r['item_reviews']:errors+=np._required_object_keys(i,np.M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS,label=i['item_id'])
check('standard required keys and exact item set',not errors,errors)
expected={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':'M3-N2N4-20261011-0078','producer_receipt_id':'RCP-20261013-6001','producer_output_sha256':sha(P),'subject_sha256':D['subject_sha256'],'input_manifest_sha256':D['input_manifest_sha256'],'context_policy':'isolated-context'}
check('exact standard root and input fields',all(r.get(k)==v for k,v in expected.items()))
thread=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8').splitlines()[0]);task=thread['thread_id']
check('actual thread identity and direct P distinct',thread['type']=='thread.started' and r['reviewer_task_id']==scope['reviewer_task_id']==task and task!=D['producer_task_id'])
req=read('request.json');args=req['args'];mi=args.index('--model')
check('model effort explicit launch evidence',req['requested_model']=='gpt-6-astra' and req['requested_effort']=='xhigh' and args[mi+1]=='gpt-6-astra' and 'model_reasoning_effort="xhigh"' in args)
check('18 subjects selections owners exact',len(r['item_reviews'])==18 and all(c['item_id']==p['item_id'] and c['item_subject_sha256']==p['item_subject_sha256'] and c['selected_rendering_id']==p['selected_rendering_id'] and c['canonical_owner_id']==p['exact_current_projection']['promotion']['owner_rows'][0]['entity_id'] for c,p in zip(r['item_reviews'],D['item_records'])))
check('all26 candidate ids and forms accounted',sum(len(c['all_candidate_reviews']) for c in r['item_reviews'])==26 and all({(v['rendering_id'],v['english_form']) for v in c['all_candidate_reviews']}=={(v['rendering_id'],v['english_form']) for v in p['exact_current_projection']['rendering_candidates']} for c,p in zip(r['item_reviews'],D['item_records'])))
check('all18 substantive reasons and C-only recommendations',all(c['recommendation'] in {'accepted','unresolved','rework-required'} and len(c['reason'])>50 for c in r['item_reviews']) and r['receipt_registration_performed'] is False)
check('18 NAME current carrier exact',all(any(n['status']=='approved' and n['name_analysis_id']==c['NAME_review']['current_name_analysis_id'] and all(n[k]==c['NAME_review'][k] for k in ['surname_zh','given_name_zh','pinyin_form','recommended_strategy']) for n in p['exact_current_projection']['name_analysis']) for c,p in zip(r['item_reviews'],D['item_records'])))
orig=[json.loads(s) for s in (PF/'current-use-reading-groups.jsonl').read_text().splitlines()]
current=[json.loads(s) for s in (JOB/'reviewed-use-groups.jsonl').read_text().splitlines()]
check('308 full semantic groups retained exactly',len(current)==308 and all(all(a[k]==b[k] for k in ['group','aggregate_lines_1_based','exact_current_semantic_fields']) for a,b in zip(orig,current)))
check('2046 group row map exact complete',sorted(n for g in current for n in g['aggregate_lines_1_based'])==list(range(1,2047)))
fr=read('form-reviews.json')['form_reviews'];formmap={g['group']:g for g in current}
check('100 forms map308 groups once',len(fr)==100 and sorted(g for f in fr for g in f['groups'])==list(range(1,309)) and all(all(formmap[g]['item_id']==f['item_id'] and formmap[g]['exact_current_semantic_fields']['english_surface_proposal']==f['english_surface'] for g in f['groups']) for f in fr))
check('17 attachment scopes bound and no omissions',{a['filename'] for a in scope['attachment_reading']}==set(A) and all(a['sha256']==A[a['filename']]['sha256'] and a['candidate_local_path']==A[a['filename']]['candidate_local_path'] for a in scope['attachment_reading']))
check('49 archive references exact reading labels',len(scope['archive_bindings_reading'])==49 and all(all(a[k]==b[k] for k in b) for a,b in zip(scope['archive_bindings_reading'],B)))
check('8 headings14 contexts4 unresolved retained',len(extras['title_reviews'])==8 and len(extras['context_reviews'])==14 and len(extras['unresolved_title_reviews'])==4 and [x['source_record'] for x in extras['title_reviews']]==[json.loads(s) for s in readbind(3).splitlines()] and [x['source_record'] for x in extras['context_reviews']]==[json.loads(s) for s in readbind(5).splitlines()] and [x['source_record'] for x in extras['unresolved_title_reviews']]==[json.loads(s) for s in readbind(4).splitlines()])
check('1080 remains separate interface',extras['NOM_001080_interface']['item_id']=='NOM-001080' and 'NOM-001080' not in {x['item_id'] for x in r['item_reviews']})
ps={x['paragraph_id']:x for x in map(json.loads,(ROOT/'build/manifests/paragraphs.jsonl').read_text().splitlines())}
src=read('source-reading.json')
check('57 declared full source paragraphs exact',len(src)==57 and len({x['paragraph_id'] for x in src})==57 and all(x==ps[x['paragraph_id']] for x in src) and scope['semantic_group_reading']['new_paragraph_count']==57)
locks=read('input-locks.json')['files'];stale=[x['path'] for x in locks if sha(ROOT/x['path'])!=x['sha256']]
check('all locked input bytes unchanged at close',not stale,stale)
check('referenced review files exist',all((JOB/n).is_file() for n in r['review_artifacts']) and (JOB/'additional-scope-reviews.json').is_file())
q['passed']=all(c['passed'] for c in q['checks']);q['status']='final applicable C delivery QA; no formal acceptance';q['reviewer_task_id']=task;q['counter_review_sha256']=sha(JOB/'counter-review.json');q['number_of_checks']=len(q['checks']);q['input_file_count']=len(locks)
q['limits']=['Standard helper functions validate review keys and declared item set; complete acceptance validator not run because a real final A and registered receipts are absent.','Item subject aggregation uses the standard canonical function over the exact declared item subjects; this does not recompute all governed ledgers or run M2 guard.','Hash/coverage/anchor checks do not decide literary quality.','Transient development mistakes in local checks (AO insert key and AT/BK path comparison) were corrected before freeze; no P bytes changed.']
(JOB/'qa.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':q['passed'],'checks':len(q['checks']),'failed':[x for x in q['checks'] if not x['passed']],'input_files':len(locks),'counter_review_sha256':q['counter_review_sha256']},ensure_ascii=False,indent=2))
if not q['passed']:raise SystemExit(1)
