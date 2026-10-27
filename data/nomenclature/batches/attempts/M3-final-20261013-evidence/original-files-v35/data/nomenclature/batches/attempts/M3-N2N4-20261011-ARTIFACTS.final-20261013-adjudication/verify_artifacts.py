"""Bounded artifact QA. Uses the existing pipeline's pure subject functions.
No registry fabrication, installation, M2 guard bypass, or literary decisions.
"""
import ast, collections, csv, hashlib, io, json, pathlib, sys
sys.dont_write_bytecode = True
from review_reader import ROOT, JOB, PP, CP, jd, read
if (JOB/'output-locks.json').exists():raise SystemExit('Frozen output exists; verify copies without rewriting this adjudication.')

def sha(b): return hashlib.sha256(b).hexdigest().upper()
def dump(p,x): (JOB/p).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def raw(p): return (ROOT/p).read_bytes()
errors=[];checks=[]
def check(name,yes,detail=None):
    checks.append({'check':name,'passed':bool(yes),'detail':detail})
    if not yes:errors.append(name)

p=jd(PP);c=jd(CP+'counter-review.json');ci=jd(CP+'input-locks.json');co=jd(CP+'output-locks.json')
P_SHA='E17D2F151A291AC4D15029E323C40CEB5ADC2771521BAE037C4D56F9312952B8'
C_SHA='9D1B616955DCC6AD743E38B0FDB6B8EF22DAA0F9161D8639673EC49C9BD277AF'
check('exact P bytes',sha(raw(PP))==P_SHA)
check('exact C bytes',sha(raw(CP+'counter-review.json'))==C_SHA)
check('exact C output lock',sha(raw(CP+'output-locks.json'))=='2B7011F68761C616FCBA1EE5734F791E87ED154F23816AC3AF65B82BF9CB1BBF')
first=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8').readline())
req=json.loads((JOB/'request.json').read_text(encoding='utf-8-sig'))
aid=first['thread_id']
check('own identity from thread.started',first['type']=='thread.started' and aid=='01a13484-7f6b-74d1-bffc-193e7e813594')
check('three distinct actual editorial identities',len({aid,p['producer_task_id'],c['counter_reviewer_task_id']})==3)
check('host launch model and effort',req['requested_model']=='gpt-6-astra' and req['requested_effort']=='xhigh')

pipeline=read('scripts/novel_pipeline.py');tree=ast.parse(pipeline)
fn_names={'sha256_bytes','sha256_text','canonical_payload_sha256','governed_subject_payload','m3_item_promotion_projection','nomenclature_item_subject_sha256','m3_n2n4_batch_subject_sha256'}
const_names={'SUBJECT_EXCLUDED_KEYS','M3_N2N4_ADJUDICATION_REQUIRED_KEYS','M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS'}
chosen=[]
for n in tree.body:
    if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name in fn_names:chosen.append(n)
    elif isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in const_names for t in n.targets):chosen.append(n)
env={'Any':object,'Sequence':list,'hashlib':hashlib,'json':json}
exec(compile('from __future__ import annotations\n'+ast.unparse(ast.Module(body=chosen,type_ignores=[])),'pipeline-selected-pure-functions','exec'),env)
canonical=env['canonical_payload_sha256']

ids=[r['item_id'] for r in p['item_records']]
check('316 unique subjects and C same ordered subjects',len(ids)==len(set(ids))==316 and ids==[r['item_id'] for r in c['item_reviews']])
subject_fail=[];selection_fail=[];c_fail=[]
for r,cr in zip(p['item_records'],c['item_reviews']):
    q=r['exact_current_projection'];pr=q['promotion'];item_id=r['item_id']
    tables={'english-precedents':q['english_precedents'],'rendering-candidates':q['rendering_candidates'],'name-analysis':q['name_analysis']}
    terms={pr['owner_table']:pr['owner_rows'],'aliases':pr['matching_alias_rows'],'term-variants':pr['matching_variant_rows'],'relations':pr['entity_relation_rows']}
    h=env['nomenclature_item_subject_sha256'](item_id,'M3',item_owners={item_id:q['item']},tables=tables,research_source_metadata={s['source_id']:s for s in q['linked_sources']},termbase_tables=terms)
    if h!=r['item_subject_sha256']:subject_fail.append(item_id)
    if cr['item_subject_sha256']!=h:c_fail.append(item_id)
    selected=r['selected_rendering_id'];cs=[x for x in q['rendering_candidates'] if x['rendering_id']==selected]
    if len(cs)!=1 or r['n3_rendering_design']['selected_rendering_id']!=selected or set(r['n3_rendering_design']['candidate_ids'])!={x['rendering_id'] for x in q['rendering_candidates']}:selection_fail.append(item_id)
check('316 M3 item hashes recomputed with pipeline functions',not subject_fail,subject_fail)
check('316 C item subjects match recomputed P',not c_fail,c_fail)
check('316 N3 candidate lists and selected IDs',not selection_fail,selection_fail)
sh=canonical([{'item_id':r['item_id'],'item_subject_sha256':r['item_subject_sha256']} for r in sorted(p['item_records'],key=lambda x:x['item_id'])])
check('batch subject recomputed',sh==p['subject_sha256']==c['subject_sha256']=='76D71EBE628344EEE0A52DF9AD467B2C404BAFCB21E747E57025D397A899C60F')

attachments=[]
for a in p['attachments']:
    path=a['candidate_local_path'];b=raw(path)
    check('attachment '+pathlib.Path(path).name,sha(b)==a['sha256'] and len(b)==a['bytes'])
    attachments.append({'path':path,'sha256':sha(b),'bytes':len(b)})
manifest=jd(p['attachments'][4]['candidate_local_path'])
check('manifest canonical hash',canonical(manifest)==p['input_manifest_sha256']=='CD35ED13336E3CE35A59FAC92D3FBFF3C5413FE7877DDF8AE5434566AA2AE6C4')
check('316 declared M2 input bindings',manifest['item_inputs']==[{'item_id':r['item_id'],'m2_item_subject_sha256':r['m2_item_subject_sha256']} for r in p['item_records']])
check('manifest exact file hash',sha(raw(p['attachments'][4]['candidate_local_path']))=='70040BCA06413372271F80A44ADE27AA9D9918BEFACA5EAA60C2F19A1B1D2E74')

drift=[]
for f in ci['files']:
    b=raw(f['path'])
    if sha(b)!=f['sha256'] or len(b)!=f['bytes']:drift.append(f['path'])
check('C 161 locked input byte bindings',len(ci['files'])==161 and not drift,drift)
od=[]
for f in co['files']:
    b=raw(CP+f['path'])
    if sha(b)!=f['sha256'] or len(b)!=f['bytes']:od.append(f['path'])
check('C 25 frozen output files',len(co['files'])==25 and not od,od)
pf=ci['files'][114]['path'];pl=jd(pf)
check('original P v10 output lock',sha(raw(pf))=='B7CA2F54C9784011FA7ABC4B0D9FD64500E65790413F35364DF2A07541CD37C0')
pfail=[]
for f in pl['files']:
    if sha(raw(f['path']))!=f['sha256']:pfail.append(f['path'])
check('same P v10 complete frozen outputs',not pfail,pfail)

archive_path=p['complete_literary_evidence_archive']['candidate_local_path'];archive=jd(archive_path)
check('exact archive index',sha(raw(archive_path))==p['complete_literary_evidence_archive']['sha256'])
archive_map=collections.defaultdict(list)
for r in archive['files']:archive_map[(r['original_path'],r['sha256'])].append(r)
bundles=jd(ci['files'][118]['path'])['rows'];bundle_fail=[];verified_bundle=[]
for r in bundles:
    if 'ARTIFACTS' not in r.get('applicable_scope','') and 'U4' not in r.get('applicable_scope','') and 'shared' not in r.get('applicable_scope','').lower():continue
    candidates=archive_map[(r['path'],r['sha256'])]
    good=[]
    for ar in candidates:
        ap=ar.get('candidate_local_path',ar.get('formal_target_path'))
        if ap and (ROOT/ap).is_file() and sha(raw(ap))==r['sha256']:good.append(ap);break
    if not good:bundle_fail.append(r['path'])
    else:verified_bundle.append({'original_path':r['path'],'sha256':r['sha256'],'resolved_path':good[0],'scope':r['applicable_scope']})
check('bounded ARTIFACTS and U4 direct bundle archive reachability',not bundle_fail,{'verified':len(verified_bundle),'missing':bundle_fail})
selection_archive_fail=[]
for r in p['item_records']:
    ch=r['effective_inherited_literary_chain'];loc=ch['selection_locator'].rsplit(':',1)[0]
    if not archive_map[(loc,ch['selection_source_sha256'])]:selection_archive_fail.append(r['item_id'])
check('316 literary selection references in archive',not selection_archive_fail,selection_archive_fail)

critical='build/zh-critical.txt';paragraphs=ci['files'][52]['path']
check('critical text exact bytes',sha(raw(critical))=='D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A')
check('paragraph manifest exact bytes',sha(raw(paragraphs))=='EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204')
windows={279:(58,58),772:(31,37),780:(67,77),786:(55,64),1276:(21,31)}
expected_windows=[]
for line in raw(paragraphs).decode('utf-8-sig').splitlines():
    r=json.loads(line);n=int(r['source_unit_id'].split('-')[1])
    if n in windows and windows[n][0]<=r['ordinal']<=windows[n][1]:expected_windows.append(r)
actual_windows=json.loads((JOB/'source-window-evidence.json').read_text(encoding='utf-8'))
cb=raw(critical)
check('40 exact source-window evidence records',actual_windows==expected_windows and len(actual_windows)==40 and all(sha(r['zh_critical'].encode('utf-8'))==r['critical_sha256'] and r['zh_critical'].encode('utf-8') in cb for r in actual_windows))
dictionary=json.loads((JOB/'text-dictionary.json').read_text(encoding='utf-8'))
blocks=[json.loads(l) for l in (JOB/'lossless-review.jsonl').read_text(encoding='utf-8').splitlines()]
def restore(v,variables):
    if isinstance(v,dict):
        if '$text' in v:
            s=dictionary[v['$text']]
            for k,w in variables.items():s=s.replace('⟪'+k+'⟫',w)
            return s
        return {k:restore(w,variables) for k,w in v.items()}
    if isinstance(v,list):return [restore(w,variables) for w in v]
    return v
check('316 reversible P/C reading records restore exact original objects',len(blocks)==316 and all(restore(b['record'],b['vars'])=={'P':pr,'C':cr} for b,pr,cr in zip(blocks,p['item_records'],c['item_reviews'])))
attachment_counts={pathlib.Path(a['candidate_local_path']).name:len(raw(a['candidate_local_path']).splitlines()) for a in p['attachments'] if a['candidate_local_path'].endswith('.jsonl')}
check('declared aggregate attachment structure only',attachment_counts=={'actual-use-current.jsonl':14,'additional-current-use-projections.jsonl':0,'conditional-forms-and-local-limits.jsonl':4,'exact-P-promotion-representations.jsonl':1,'shared-additional-source-records.jsonl':3,'shared-package-bounded-records.jsonl':47},attachment_counts)
check('only NOM-000138 has special N4 representation',[r['item_id'] for r in p['item_records'] if 'promotion_representation' in r['n4_system_review']]==['NOM-000138'])

identity={'task_id':aid,'identity_source':'first thread.started in this job stdout.jsonl','producer_task_id':p['producer_task_id'],'counter_reviewer_task_id':c['counter_reviewer_task_id'],'role':'independent final ARTIFACTS adjudicator','model':req['requested_model'],'effort':req['requested_effort'],'model_evidence':'host request exact launch configuration; no independent runtime model introspection claimed','context_policy':'full-context','context_meaning':'Actual visible project instructions, exact full substantive P/C, effective locked upstream P/C/A and explicitly bounded source windows. CLI separation does not mean a forced isolated policy.','reserved_receipts_only':{'producer':'RCP-20261013-6016','counter_review':'RCP-20261013-6017','adjudication':'RCP-20261013-6018'},'registry_written':False,'delegated_helpers':0,'new_web_visits':0}
dump('identity.json',identity)

if (JOB/'adjudication.json').exists():
    a=json.loads((JOB/'adjudication.json').read_text(encoding='utf-8'))
    check('standard A required root keys',env['M3_N2N4_ADJUDICATION_REQUIRED_KEYS']<=set(a))
    check('standard A exact root values',a['schema_version']==1 and a['dossier_type']=='m3-n2-n4-naming-adjudication' and a['stage']=='M3' and a['batch_id']==p['batch_id'] and a['producer_receipt_id']=='RCP-20261013-6016' and a['review_receipt_id']=='RCP-20261013-6017' and a['review_output_sha256']==C_SHA and a['subject_sha256']==sh and a['disposition']=='rework-required')
    afail=[]
    for r,ar in zip(p['item_records'],a['item_adjudications']):
        if not env['M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS']<=set(ar) or any(ar[k]!=r[k] for k in ('item_id','item_subject_sha256','selected_rendering_id')) or not ar.get('reason') or ar['disposition'] not in ('accepted','rework-required','unresolved'):afail.append(r['item_id'])
    check('316 standard A exact records and authored reasons',len(a['item_adjudications'])==316 and not afail,afail)
    counts=collections.Counter(ar['disposition'] for ar in a['item_adjudications'])
    check('A dispositions 313 adopted and 3 rework',counts=={'accepted':313,'rework-required':3},dict(counts))
    check('exact three A rework IDs',{ar['item_id'] for ar in a['item_adjudications'] if ar['disposition']=='rework-required'}=={'NOM-000068','NOM-000753','NOM-002290'})
    check('316 distinct substantive authored reasons',len({ar['reason'] for ar in a['item_adjudications']})==316)
    pointer_count=0
    for finding in a['findings']:
        for pointer in finding['current_pointers']:
            v=p
            for part in pointer.strip('/').split('/'):v=v[int(part)] if isinstance(v,list) else v[part]
            pointer_count+=1
    check('six minimum current-field finding pointers resolve',pointer_count==6)
    check('closed attempt and no acceptance of future bytes',a['attempt_status']=='closed-rework-required' and not a['future_bytes_accepted'] and not a['formal_registry_written'])

# The access log is a byte-access inventory only; literary scope is separately authored.
used={};access_log_fragments=[]
for line_no,l in enumerate((JOB/'access-log.jsonl').read_text(encoding='utf-8').splitlines(),1):
    try:r=json.loads(l)
    except json.JSONDecodeError:
        access_log_fragments.append({'line_1based':line_no,'raw_fragment':l});continue
    used[(r['path'],r['sha256'])]=r
# All C declared inputs were separately byte-verified above. Keep that inventory
# even if concurrent draft logging left an incomplete, non-evidentiary fragment.
for r in ci['files']:used[(r['path'],r['sha256'])]={'path':r['path'],'sha256':r['sha256'],'bytes':r['bytes']}
input_drift=[]
for r in used.values():
    if sha(raw(r['path']))!=r['sha256']:input_drift.append(r['path'])
check('all recorded input bytes remain unchanged',not input_drift,input_drift)
dump('input-locks.json',{'task_id':aid,'path_base':str(ROOT),'scope_warning':'Byte access and mechanically verified C input inventory, not proof of full literary reading. Actual personally read / inherited / metadata-only scope is in reading-boundary.md.','files':sorted(used.values(),key=lambda x:(x['path'],x['sha256'])),'draft_access_log_incomplete_fragments':access_log_fragments,'bounded_direct_archive_resolutions':verified_bundle})
dump('qa.json',{'task_id':aid,'status':'pass' if not errors else 'fail','errors':errors,'checks':checks,'input_file_version_count':len(used),'adjudication_schema_checked':(JOB/'adjudication.json').exists(),'pipeline_pure_functions_source_sha256':sha(pipeline.encode('utf-8')),'literary_disposition':'rework-required','literary_errors_remaining':3,'M2_guard_run':False,'full_registry_chain_validator_run':False,'independent_technical_31_tests_claimed':False,'formal_acceptance':False,'limits':['Existing pipeline pure hash functions and standard A required keys were used for bounded exact-artifact QA.','No receipt rows, installed final tables, or fake M2 proof were supplied to the full acceptance validator.','Byte integrity and schema success do not approve the three defective literary fields or confer batch/M3 acceptance.']})
print(json.dumps({'status':'pass' if not errors else 'fail','checks':len(checks),'errors':errors,'inputs':len(used),'direct_bundles':len(verified_bundle)},ensure_ascii=False))
