"""Invocation-local selection/binding compatibility for the frozen pure reader."""
import sys
sys.dont_write_bytecode=True
import collections, hashlib, json, re
from pathlib import Path

ROOT=Path('.')
JOB=Path(__file__).resolve().parent
BASE='build/native-construction/m3-final-combination-astra-20261013/'
READER='build/cli-construction/m3-next-reading-format-two-scopes-sol-20261013/job-01/prepare_reading.py'
LOCKS={
 'prepared-artifacts-rework-v24':'74C07D1E30266F270BFC720CE93B4E88C9EA58381D3191480FB8CB128F175D85',
 'prepared-hau-independent-packages-v25':'3A9933A53AAD26BCD4A9EA3D5AD53E3DE1BAF07B2FE4A963B4A2D77F52FBF7E9'}
COUNTS={'ARTIFACTS':316,'SPECIES':106,'ABILITIES':171,'MATERIALS':146,'OTHER':129}
NATIVE='build/native-construction/'
P_SPEC=NATIVE+'m3-p-species-artifacts-20261013/'
P_MAT=NATIVE+'m3-p-places-materials-20261013/'
P_CUL=NATIVE+'m3-p-culture-techniques-20261013/'
CLI='build/cli-construction/'
CORE={
 'ARTIFACTS':['m3-three-natural-packages-producer-20261007-w/job-03','m3-resume-natural-producers-20261007-ay/job-03','m3-three-local-and-artifacts-counters-20261007-br/job-04'],
 'SPECIES':['m3-materials-species-complete-producer-20261007-ac/job-02','m3-resume-natural-producers-20261007-ay/job-04','m3-species-persons-counters-20261007-bh/job-01'],
 'ABILITIES':['m3-abilities-formations-complete-producer-20261007-af/job-01','m3-resume-natural-producers-20261007-ay/job-02','m3-ready-independent-counters-20261007-bf/job-02'],
 'MATERIALS':['m3-materials-species-complete-producer-20261007-ac/job-01','m3-materials-complete-counter-20261007-an/job-01','m3-resume-review-rework-20261007-ax/job-06','m3-ready-literary-closures-20261007-bd/job-02','m3-bounded-closeout-20261007-bg/job-02','m3-final-clause-counters-20261007-bi/job-02'],
 'OTHER':['m3-final-natural-producers-20261007-bp/job-02','m3-ready-counters-species-local-20261007-by/job-01']}
SUCCESSORS={
 'ARTIFACTS':[P_SPEC+'bounded-repairs-20261015/artifacts-68-753-2290.md'],
 'SPECIES':[P_SPEC+'bounded-repairs-20261015/hau-species-190-and-abilities-48.md'],
 'ABILITIES':[P_SPEC+'bounded-repairs-20261015/hau-species-190-and-abilities-48.md'],
 'MATERIALS':[P_MAT+'material-owner-return-20261013/producer.md',P_MAT+'materials-hau-current-return-20261013/producer.md',P_MAT+'local-effective-successor-repairs-20261013/producer.md'],
 'OTHER':[P_CUL+'literary-rework-20261013/other-fields.md',P_CUL+'literary-rework-20261013/hau-nine-consumers.md']}
# Existing directly necessary effective local chains, not arbitrary archive history.
LOCAL={
 'ARTIFACTS':['M3-artifacts-20261007-local-final','M3-artifacts-20261007-local-issues','M3-artifacts-20261007-chinese-local-issues','M3-artifacts-20261011-chinese-partial','M3-artifacts-20261011-chinese-remaining','M3-artifacts-20261011-two-notes-final','M3-spirit-interfaces-20261011-final'],
 'SPECIES':['M3-species-20261007-local-final'],
 'ABILITIES':['M3-abilities-20261007-local-final','M3-spirit-interfaces-20261011-final','M3-consciousness-spirit-two-spans-20261011-final'],
 'MATERIALS':['M3-materials-20261007-local-rework','M3-materials-20261007-final-will','M3-other-20261011-local-final'],
 'OTHER':['M3-other-20261007-route-issue','M3-other-20261011-local-final']}
TECH_NAMES={'input-locks.json','output-locks.json','handoff-locks.json','input-manifest.json',
 'qa.json','checks.json','identity.json','identity-witness.json','identity-evidence.json',
 'verification-report.json','request.json','prompt.txt','result.md','input-qa.json',
 'applicable-qa.json','coverage-check.json','scope-check.json','source-units.jsonl','paragraphs.jsonl'}
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def dictionaries(v):
 if isinstance(v,dict):
  yield v
  for x in v.values():yield from dictionaries(x)
 elif isinstance(v,list):
  for x in v:yield from dictionaries(x)
def valid_literary(path):
 p=Path(path)
 return path.startswith(('build/','data/','docs/')) and p.suffix in {'.md','.json','.jsonl','.tsv','.txt'} and p.name not in TECH_NAMES and '/inputs/' not in path and p.name not in {'zh-critical.txt','source.txt','novel.txt','reading-log.jsonl','access-log.jsonl','read-log.jsonl'} and not p.name.endswith(('.py','.log'))
def directory_literary(path):
 p=Path(path);n=p.name
 if not valid_literary(path):return False
 if p.suffix=='.md':return True
 if p.suffix=='.tsv':return not any(t in n for t in ['coverage','retrieval','members','inventory','qa'])
 return n in {'adjudication.json','counter-review.json','findings.json','source-window-evidence.json',
  'specific-chinese-windows.json','precise-delta.json','source-context.jsonl','relations.json',
  'use-map.json','use-map.jsonl','supplement-use-map.jsonl','usage-map.json','usage-map.jsonl',
  'surface-uses.jsonl','use-trace.jsonl','local-use-decisions.json','source-evidence.jsonl',
  'use-adjudications.json','delta-adjudications.json','delta-dispositions.json','source-extracts.jsonl'}
def spec_data():
 out={}
 for v in LOCKS:
  q=json.loads((ROOT/(BASE+v+'/qa.json')).read_bytes())
  rows=q.get('packages')
  if rows is None:
   rows=[{**q,'batch':'ARTIFACTS','member_count':316,'prepared_producer_path':next(x['path'] for x in json.loads((ROOT/(BASE+v+'/output-locks.json')).read_bytes())['files'] if x['path'].endswith('.producer.json'))}]
  for row in rows:out[row['batch']]={**row,'version':v}
 return out

def prepare_scope(scope,lock,read_object,file_ref):
 info=spec_data()[scope];version=info['version']
 for v,h in LOCKS.items():
  lp=BASE+v+'/output-locks.json';lock(lp,h)
  for x in read_object(lp)['files']:lock(x['path'],x['sha256'])
 pp=info['prepared_producer_path'];pref=lock(pp,info['prepared_producer_sha256']);p=read_object(pp)
 assert len(p['item_records'])==COUNTS[scope] and p['subject_sha256']==info['subject_sha256']
 assert not p.get('producer_task_id') and p['mechanical_preparation']['final_producer_confirmed'] is False
 ar=p['complete_literary_evidence_archive'];lock(ar['candidate_local_path'],ar['sha256']);archive=read_object(ar['candidate_local_path'])
 by=collections.defaultdict(list)
 for x in archive['files']:
  by[x['original_path']].append(x);by[x['formal_target_path']].append(x)
 sources=[];seen={};resolved_cache={};technical=[];exceptions=[];chains=[]
 def add(path,role,expected=None):
  choices=by.get(path,[])
  if expected is None:
   hs={x['sha256'] for x in choices};assert len(hs)==1,('missing/ambiguous exact source',path,hs)
   expected=next(iter(hs))
  if (path,expected) in resolved_cache:return resolved_cache[(path,expected)]
  candidates=[path]+[x['candidate_local_path'] for x in choices if x['sha256']==expected]
  resolved=next((q for q in candidates if (ROOT/q).is_file() and sha((ROOT/q).read_bytes())==expected),None)
  assert resolved,('exact dependency unavailable',path,expected)
  resolved_cache[(path,expected)]=resolved
  ref=lock(resolved,expected)
  if resolved not in seen:
   seen[resolved]=len(sources);sources.append({**ref,'original_path':path,'role':role})
  return resolved
 def directory(prefix,role,complete_structured=False):
  found=[]
  for path in sorted(by):
   if path.startswith(prefix.rstrip('/')+'/') and (valid_literary(path) if complete_structured else directory_literary(path)):
    # Archived formal aliases would duplicate candidate-local directory trees.
    if '/evidence/' in path and not prefix.startswith('build/'):continue
    add(path,role);found.append(path)
  return found
 add(pp,'exact unsigned current P; no literary signature',pref['sha256'])
 attached={}
 for a in p['attachments']:
  path=a['candidate_local_path'];lock(path,a['sha256']);attached[a['formal_target_path']]=path
  add(path,'complete exact current attachment; historical before/current after retained',a['sha256'])
 prefix=pp.removesuffix('.producer.json')
 for path in SUCCESSORS[scope]:add(path,'complete original P bounded successor; unsigned final output still requires actual P confirmation')
 if scope!='ARTIFACTS':
  for path in [P_CUL+'hau-publisher-interface-20261015.md',P_SPEC+'hau-publisher-interface-confirmation-20261015.md']:
   add(path,'complete exact HAU shared-field coordination and separate access responsibilities')
 prior=p.get('actual_prior_adjudication_inheritance')
 if prior:
  oldpath=add(prior['actual_prior_P_path'],'actual locked predecessor P; no current signature',prior['actual_prior_P_sha256'])
  apath=add(prior['actual_A_path'],'actual closed A; entire unchanged reasons and limits retained',prior['actual_A_sha256'])
  old=read_object(oldpath);a=read_object(apath)
  cformal=prior['actual_A_path'].replace('-adjudication/adjudication.json','-counter/counter-review.json')
  cpath=add(cformal,'actual locked independent predecessor C',a['review_output_sha256']);c=read_object(cpath)
  assert a['producer_output_sha256']==sha((ROOT/oldpath).read_bytes()) and c['producer_output_sha256']==a['producer_output_sha256']
  for direct in [cformal.rsplit('/',1)[0],prior['actual_A_path'].rsplit('/',1)[0]]:
   directory(direct,'complete actual closed C/A substantive bundle and reading limits')
  chains.append({'original_producer_task_id':old['producer_task_id'],
   'original_counter_reviewer_task_id':c['counter_reviewer_task_id'],'original_adjudicator_task_id':a['adjudicator_task_id'],
   'exact_P':file_ref(oldpath),'exact_C':file_ref(cpath),'exact_A':file_ref(apath),
   'actual_A_disposition':a['disposition'],'full_reason_and_common_limit_sources':[x['original_path'] for x in sources if 'closed' in x['role']],
   'disposition_source':prior['actual_A_path']})
  assert len({chains[0][k] for k in ['original_producer_task_id','original_counter_reviewer_task_id','original_adjudicator_task_id']})==3
  # Old current-use and conditions must be exact, not inferred from counts.
  oldatt={x['formal_target_path']:x for x in old['attachments']}
  equal=[]
  for a0 in p['attachments']:
   key=a0['formal_target_path'];name=Path(key).name
   if key in oldatt and any(t in name for t in ['actual-use','conditional','additional-current','shared-']):
    before=oldatt[key];assert a0['sha256']==before['sha256'],('unchanged attachment drift',scope,key)
    equal.append({'current':a0,'previous':before,'byte_equal':True})
  olditems={x['item_id']:x for x in old['item_records']};changed=[];unchanged=[]
  for item in p['item_records']:
   (unchanged if item==olditems[item['item_id']] else changed).append(item['item_id'])
  expected={x['item_id'] for x in info.get('changed_items',info.get('changed_M3_items',[]))}
  assert set(changed)==expected,(scope,changed,expected)
  emit_local(scope+'/unchanged-equivalence.json',{'prior_P':file_ref(oldpath),'full_records_exactly_equal':unchanged,'changed_full_records':changed,'unchanged_attachment_byte_comparisons':equal,'limit':'Exact deterministic equality only, not literary adoption.'})
  # ABILITIES expressly inherits its previous complete 168/3 closed attempt.
  if scope=='ABILITIES':
   stem='data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013'
   add(stem+'.producer.json','earlier actual P explicitly inherited by E8AD P')
   directory(stem+'-counter','earlier actual full C explicitly inherited')
   directory(stem+'-adjudication','earlier actual full A/common limits explicitly inherited')
 else:
  # MATERIALS has no new actual closed N2/N4 chain. Its exact previous
  # materialization is used only for already-declared unchanged carriers.
  meta=p['historical_predecessor_delivery_metadata_not_current_signature']['exact_original_P_owner_successor']
  prev=meta['predecessor_producer_path'];lock(prev,meta['predecessor_producer_sha256']);old=read_object(prev)
  oldatt={Path(x['formal_target_path']).name:x for x in old['attachments']}
  equal=[]
  for declaration in meta['complete_current_use_and_representation_assets_byte_unchanged']:
   name=declaration['path'];now=next(x for x in p['attachments'] if Path(x['formal_target_path']).name==name)
   assert now['sha256']==declaration['sha256']==oldatt[name]['sha256']
   lock(oldatt[name]['candidate_local_path'],oldatt[name]['sha256'])
   equal.append({'current':now,'previous':oldatt[name],'byte_equal':True})
  emit_local(scope+'/unchanged-equivalence.json',{'prior_mechanical_P':file_ref(prev),'unchanged_attachment_byte_comparisons':equal,'limit':'Exact current carrier equivalence to declared predecessor only; predecessor metadata is historical, not current signature/acceptance.'})
  # The exact construction input is a record-comparison baseline only. Never
  # inherit its obsolete delivery/signature metadata into this current package.
  baseline=BASE+'standard-package-materials-v15/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-MATERIALS.final-20261013.producer.json'
  lock(baseline,'CA92D7BE9DC698DA8B9D4195F9D16039CBD41694DD140FA0662D521C211D43EF');records=read_object(baseline)['item_records'];byid={x['item_id']:x for x in records}
  unchanged=[x['item_id'] for x in p['item_records'] if x==byid[x['item_id']]]
  assert len(unchanged)==145 and {x['item_id'] for x in p['item_records']}-set(unchanged)=={'NOM-001525'}
  emit_local(scope+'/unchanged-item-records.json',{'comparison_baseline_only':file_ref(baseline),'full_records_exactly_equal':unchanged,'changed_record':'NOM-001525','old_changed_record_subject':byid['NOM-001525']['item_subject_sha256'],'current_changed_record_subject':next(x['item_subject_sha256'] for x in p['item_records'] if x['item_id']=='NOM-001525'),'old_metadata_not_current_input_signature':True})
 # Complete original package literary chain and required original P/C evidence.
 directory('data/nomenclature/batches/attempts/M3-'+scope.lower()+'-20261007-complete','complete effective original package P/C/A')
 for sub in CORE[scope]:directory(CLI+sub,'complete effective original P/C substantive evidence; technical corpus excluded')
 for package in LOCAL[scope]:
  directory('data/nomenclature/batches/attempts/'+package,'complete applicable locked local successor P/C/A',True)
 if scope=='MATERIALS':
  for path in [P_MAT+'local-effective-successor-repairs-20261013/source-rebinding.jsonl',P_MAT+'final-v6-carrier-return-20261013/producer.md']:
   add(path,'complete original P source-version binding/current priority explicitly requested')
  ap='data/nomenclature/batches/attempts/M3-materials-20261007-complete/adjudication.md'
  text=read_object(next(x['path'] for x in sources if x['original_path']==ap))['full_text']
  identities=[re.search(pattern,text).group(1) for pattern in [r'P为([0-9a-f-]{36})',r'独立双语C为([0-9a-f-]{36})',r'A为([0-9a-f-]{36})']]
  chains.append({'original_producer_task_id':identities[0],'original_counter_reviewer_task_id':identities[1],
   'original_adjudicator_task_id':identities[2],'identity_source_exact':ap,
   'disposition_source':ap,'full_reason_and_common_limit_sources':[x['original_path'] for x in sources if 'original package' in x['role'] or 'local successor' in x['role']],
   'limit':'Original materials base A is rework-required; applicable later exact local chains/current P carry priority. No current materialization signature/acceptance is inferred.'})
 if scope in {'MATERIALS','OTHER'}:
  for sub in ['m3-other-local-rework-20261007-cl/job-01','m3-other-allusions-chinese-counters-20261007-ct/job-01']:
   directory(CLI+sub,'complete tree soul/Essence effective local P/C and source limits')
 if scope=='ABILITIES':
  for sub in ['m3-two-consciousness-spirit-carriers-20261011-ef/job-01','m3-last-local-counter-adjudication-20261011-ei/job-01']:
   directory(CLI+sub,'complete active consciousness/original-spirit local-use P/C')
 # Follow exact explicit path/hash pairs in the selected literary records only.
 # This does not walk the whole archive or turn a generic input lock into scope.
 cursor=0
 while cursor<len(sources):
  source=sources[cursor];cursor+=1;obj=read_object(source['path'])
  if source['role'].startswith('complete exact current attachment') and Path(source['path']).name=='input-manifest.json':continue
  for node in dictionaries(obj):
   pairs=[('path','sha256'),('source_path','source_sha256'),('P_path','P_sha256'),('C_group_path','C_group_sha256'),('A_path','A_sha256'),('effective_package_A_path','effective_package_A_sha256')]
   for pk,hk in pairs:
    path,h=node.get(pk),node.get(hk)
    if isinstance(path,str) and isinstance(h,str) and re.fullmatch('[A-Fa-f0-9]{64}',h) and path in by and valid_literary(path) and Path(path).suffix=='.md' and (not path.startswith('data/') or path.startswith('data/nomenclature/batches/attempts/')):
     if '/candidate-combination/' in path or '/candidate-preparation/' in path:continue
     # Full unrelated packages are not made dependencies by an upstream path
     # mentioned in a complete scoped record. Exact record and pointer stay.
     if '/M3-materials-20261007-complete/' in path and scope!='MATERIALS':continue
     if '/M3-species-20261007-complete/' in path and scope!='SPECIES':continue
     if any(t in path for t in ['m3-materials-species-complete-producer-','m3-resume-natural-producers-']) and not any(path.startswith(CLI+d+'/') for d in CORE[scope]):continue
     # Shared bounded records retain other package pointers without wholesale expansion.
     if 'shared-package-bounded-records' in source['path'] and not any(t in path.lower() for t in [scope.lower(),'spirit-interfaces','two-notes','other-local']):continue
     add(path,'complete directly hash-bound substantive dependency',h)
 # Every whole selected object is kept; no per-template or substring deletion.
 emit_local(scope+'/selected-source-bindings.json',{'sources':sources,'chains':chains,'archive_index':ar,'boundary':'Exact current attachments plus selected complete effective chain only; archive index is a resolver, not a demand to read all archive history.'})
 reuse_paths=[ROOT/READER,ROOT/'build/cli-construction/m3-places-reading-titles-format-sol-20261015/job-01/prepare_titles_format.py']
 for path in reuse_paths:
  locked=read_object(path.parent/'output-locks.json');expected=next(x['sha256'] for x in locked['files'] if x['path']==path.relative_to(ROOT).as_posix())
  lock(path,expected);lock(path.parent/'output-locks.json')
 for path in [JOB/'five_scope.py',JOB/'prepare_reading.py',JOB/'format_review.py',JOB/'verify_handoff.py',JOB/'freeze_handoff.py',ROOT/'data/governance/schema.md']:lock(path)
 return pref,p,prefix,ar,sources,chains,technical,exceptions

def emit_local(name,obj):
 assert not (JOB/'output-locks.json').exists()
 p=JOB/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n','utf8',newline='')

def scoped_checks(scope,p,prefix):
 assert len(p['item_records'])==COUNTS[scope] and not p.get('producer_task_id')
 assert p['mechanical_preparation']['final_producer_confirmed'] is False
 byid={x['item_id']:x for x in p['item_records']}
 def at(obj,pointer):
  for k in pointer.lstrip('/').split('/'):
   k=k.replace('~1','/').replace('~0','~');obj=obj[int(k)] if isinstance(obj,list) else obj[k]
  return obj
 def attached(name):
  a=next(x for x in p['attachments'] if Path(x['candidate_local_path']).name==name)
  path=ROOT/a['candidate_local_path']
  return [json.loads(x) for x in path.read_text('utf8').splitlines()] if path.suffix=='.jsonl' else json.loads(path.read_bytes())
 if scope=='ARTIFACTS':
  ops=next(x for x in p['attachments'] if Path(x['candidate_local_path']).name=='exact-field-operations.jsonl')
  rows=[json.loads(x) for x in (ROOT/ops['candidate_local_path']).read_text('utf8').splitlines()]
  assert len(rows)==13
  for row in rows:assert at(p,row['pointer'])==row['after']
 if scope=='MATERIALS':
  owners=attached('original-P-owner-return-exact-owner-delta.jsonl');assert len(owners)==12
  for row in owners:assert at(p,row['pointer'])==row['after']
  rep=attached('current-effective-representations.jsonl')[0]
  payload=rep['full_effective_AX_BG_payload'];assert sum(len(x['english']) for x in payload['relations'])==37
  assert at(payload,rep['unique_BG_replacement']['json_pointer'])==rep['unique_BG_replacement']['new']
  assert len(payload['effective_replacements'])==10
  bindings=[json.loads(x) for x in (ROOT/(P_MAT+'local-effective-successor-repairs-20261013/source-rebinding.jsonl')).read_text('utf8').splitlines()]
  assert len(bindings)==5
  for row in bindings:
   slot,source=row['current_slot_after'],row['current_source']
   assert sha(source['zh_critical'].encode('utf8'))==source['critical_sha256']==slot['source_critical_sha256']
   assert slot['source_patch_ids']==source['patch_ids'] and slot['source_surface'] in source['zh_critical']
  assert all(x['current_slot_after']['clean_sentence_use'] and len(x['current_source']['patch_ids'])==1 for x in bindings[:4])
  last=bindings[-1]['current_slot_after'];assert last['english'] is None and last['full_phrase_english'] is None and last['clean_sentence_use'] is False and last['known_components']['modifier'] is None
 if scope=='OTHER':
  forbidden=attached('OTHER-exact-forbidden-operations.jsonl');assert len(forbidden)==2
  for row in forbidden:
   owner=next(x for x in byid[row['item_id']]['exact_current_projection']['promotion']['owner_rows'] if x.get('term_id')==row['owner_id'])
   assert owner['en_forbidden']==row['after']
 if scope!='ARTIFACTS':
  a=next(x for x in p['attachments'] if Path(x['candidate_local_path']).name=='HAU-full-original-P-requests-and-interface.json')
  o=json.loads((ROOT/a['candidate_local_path']).read_bytes());after=o['source_after']
  assert len(o['requests'])==3 and after['publisher_or_owner']=='HAU / University of Chicago Press'
  for req in o['requests']:
   for k in ['notes','allowed_use']:assert '['+req['producer_task_id']+'; '+req['scope']+'] '+req['fields'][k] in after[k]
  assert after['accessed_at']==o['source_before']['accessed_at']=='2026-08-26'
  ids={'SPECIES':['NOM-000190'],'ABILITIES':['NOM-000048'],'MATERIALS':['NOM-001525'],'OTHER':['NOM-001524','NOM-001526']}[scope]
  for iid in ids:
   item=byid[iid]['exact_current_projection']
   assert next(x for x in item['linked_sources'] if x['source_id']=='SRC-M3-HAU-SOUL')==after
   assert all(x['status']=='excluded' for x in item['english_precedents'] if x['source_id']=='SRC-M3-HAU-SOUL')
  for operation in attached('HAU-exact-ENPR-operations.jsonl'):assert at(p,operation['pointer'])==operation['after']
 return {'complete_current_items':len(byid),'all_new_C_decisions_generated':0,'unsigned_original_P':True,'exact_HAU_responsibility_labels_checked':scope!='ARTIFACTS',
  'exact_artifacts_after_fields':13 if scope=='ARTIFACTS' else None,
  'exact_materials_owner_fields':12 if scope=='MATERIALS' else None,
  'complete_AX_BG_relations':37 if scope=='MATERIALS' else None,
  'complete_AX_explanation_replacements':10 if scope=='MATERIALS' else None,
  'explicit_four_Chinese_bindings_and_unresolved_fifth':scope=='MATERIALS',
  'exact_OTHER_forbidden_after_fields':2 if scope=='OTHER' else None}

def inherit(scope,p,sources,chains,read_object):
 a=c=None
 if chains and 'exact_A' in chains[0]:
  a=read_object(chains[0]['exact_A']['path']);c=read_object(chains[0]['exact_C']['path'])
 ar={x['item_id']:x for x in a['item_adjudications']} if a else {}
 cr={x['item_id']:x for x in c['item_reviews']} if c else {}
 if scope=='MATERIALS':
  src=next(x['path'] for x in sources if x['original_path']=='data/nomenclature/batches/attempts/M3-materials-20261007-complete/counter-item-opinions.tsv')
  cr={x['item_id']:x for x in read_object(src)}
 return [{'item_id':x['item_id'],'current_item_subject_sha256':x['item_subject_sha256'],
   'current_full_record_pointer':f'/item_records/{i}', 'full_current_effective_chain':x['effective_inherited_literary_chain'],
   'full_historical_A_row_exact':ar.get(x['item_id']),'full_historical_C_row_exact':cr.get(x['item_id']),
   'original_complete_chain':chains,'current_actual_uses_exact':x['actual_uses'],
   'full_reason_and_condition_sources':[s for s in sources if 'attachment' in s['role'] or 'chain' in s['role'] or 'closed' in s['role']],
   'inheritance_limit':'Only unchanged valid substance retains original actual P/C/A and all complete conditions. Old rework/accepted applies to its exact old subject; no current or future C opinion or reading claim is generated.'} for i,x in enumerate(p['item_records'])]
