"""Emit narrowly enumerated current-use repairs from this P's already frozen choices."""
import csv,hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent;P=OUT.parent;ROOT=OUT.parents[3]
M=ROOT/'build/native-construction/m3-final-combination-astra-20261013';STD=M/'standard-packages-representations-v7';CR=M/'all-scopes-v5/candidate-root'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def j(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def jl(p):return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def rel(p):return p.relative_to(ROOT).as_posix()
def ids(s):return {f'NOM-{int(n):06d}' for n in s.split()}
def save(n,x,lines=False):
 b=(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in x) if lines else json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
 p=OUT/n
 if p.exists():assert p.read_bytes()==b,n
 else:p.write_bytes(b)
with (CR/'nomenclature/english-main-selections.tsv').open(encoding='utf-8-sig',newline='') as f:sel={r['item_id']:r for r in csv.DictReader(f,delimiter='\t')}
full=ids('9 667 668 669 671 2121 2506 3046 3285');tails=ids('491 2513 2997 3021');origins=ids('1207 1235 1295 1310 1402 1405 1414 2598 3068');elements=ids('1295 1768 1769 1770 1771 1772 2023 2755 2830 232 670 2753 2824 669');names=ids('1437 1765 2662')
needed=full|tails|origins|elements|names;assert len(needed)==37
keep=ids('936 3033 3042');keeps=[];repairs=[];composed={}
choices={r['item_id']:r for r in j(P/'strategy-supplement-20261013/carrier-and-root-choices.json')['changes']}
findings={r['item_id']:r for r in j(P/'final-candidate-check-20261013/allusion-truncation-findings.json')['findings']}
locks=[P/'output-locks.json',P/'strategy-supplement-20261013/supplement-bundle-lock.json',P/'final-candidate-check-20261013/output-locks.json']
lockrefs=[{'path':rel(p),'sha256':sha(p)} for p in locks]
for group in ['ALLUSIONS','CULTURE','OTHER','TECHNIQUES']:
 path=STD/'installation-root/data/nomenclature/batches/attempts'/('M3-N2N4-20261011-'+group+'.final-20261013')/'actual-use-current.jsonl'
 for packline,r in enumerate(jl(path),1):
  c=r['current_projection'];iid=c.get('item_id');inner=c.get('payload',{});target=sel.get(iid,{}).get('english_main');line=r['association']['aggregate_line_1_based']
  changes=[]
  if iid in keep and isinstance(inner.get('direct_selected_main_after'),dict):
   assert inner['direct_selected_main_after']['after']==target
   keeps.append({'item_id':iid,'aggregate_line_1_based':line,'field_kept':'/payload/direct_selected_main_after','value_kept':inner['direct_selected_main_after'],'reason':'typed historical before/after object; after already matches current selected head; no repair'})
  if iid in needed and isinstance(inner.get('english_main_after_exact_A_operations'),str):
   before=inner['english_main_after_exact_A_operations'];assert before!=target
   changes.append(('/payload/english_main_after_exact_A_operations',before,target))
  if iid in ids('1765 2662'):
   assert c['selected_english_main']!=target;changes.append(('/selected_english_main',c['selected_english_main'],target))
   for pos,associated in enumerate(c.get('associated_item_ids',[])):
    if associated==iid:
     assert c['associated_english_mains'][pos]!=target
     changes.append(('/associated_english_mains/'+str(pos),c['associated_english_mains'][pos],target))
  if not changes:continue
  nature=[]
  if iid in full:nature.append('restore full previously adjudicated expression; NOM669 Five Elements is separately the new P proposal')
  if iid in tails:nature.append('English/Chinese-note carrier separation, original expression and all conditions retained')
  if iid in origins:nature.append('inherit technical Origin root after effective cultural A; ordinary essence exceptions retained')
  if iid in names:nature.append('inherit exact established later A name root; no new English choice')
  if iid in elements:nature.append('same real P current local Five Elements proposal, not the old A wording; independent C/A pending')
  limits=choices.get(iid,{}).get('use_applicability',choices.get(iid,{}).get('retained_condition',findings.get(iid,{}).get('limits','')))
  if iid=='NOM-001765':limits='Plural consciousness fragments of Tusi; not souls or multiple complete selves. Do not transfer ownership from Wang Lin to Tusi merely because both have consciousness fragments.'
  if iid=='NOM-002662':limits='the cauldron spirit only after referent is established; spirit, cauldron and formation remain distinct; female-shaped does not mean a dead woman or permit premature naming of the unnamed female image.'
  basis={'producer_task_id':'/root/m3_p_culture_techniques','item_id':iid,'current_english_main':target,'decision_nature':nature,'effective_use_limits':limits,'locked_P_inputs':lockrefs,'historical_raw_record':r['raw_source'],'consumer_priority':'Only the listed current-head projection fields are superseded. Current compatibility key english_main_after_exact_A_operations now carries this expressly declared effective P composition, not a claim that old A chose a new Five Elements form. All quoted P/C/A text, before-fields, local speech/uncertainty/exclusions and unchanged lexical constructions remain historical evidence with their original identities and limits; no global replacement.','acceptance':'current P proposal/inheritance composition; not accepted'}
  common={'producer_task_id':'/root/m3_p_culture_techniques','item_id':iid,'package':group.lower(),'aggregate_line_1_based':line,'source_key_sha256':r['association']['source_key_sha256'],'standard_package_asset':rel(path),'standard_package_line_1_based':packline,'current_aggregate_file':rel(CR/'materialization/current-use-payloads.jsonl'),'raw_record_sha256':r['association']['raw_record_sha256'],'basis':basis,'status':'same-P exact current-use carrier successor; raw history unchanged; not materialized or accepted'}
  for pointer,before,after in changes:repairs.append({**common,'json_pointer':pointer,'before':before,'after':after})
  assert 'current_P_naming_composition' not in c
  repairs.append({**common,'json_pointer':'/current_P_naming_composition','before':None,'after':basis,'operation':'add explicit current-P projection provenance and conditions'})
  composed[line]=iid
assert len(composed)==39 and len(repairs)==84 and len(keeps)==3
assert len([r for r in repairs if r['json_pointer']=='/payload/english_main_after_exact_A_operations'])==37
save('current-use-exact-repairs.jsonl',repairs,True);save('current-use-explicit-noops.jsonl',keeps,True)
inputs=[STD/'output-locks.json',M/'all-scopes-v5/output-locks.json',OUT/'inspection-counts.json',OUT/'inner-use-observations.jsonl',OUT/'exact-field-and-binding-issues.jsonl',OUT/'current-use-carrier-disposition.md',Path(__file__),*locks]
save('current-use-repair-input-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in inputs]})
files=[OUT/n for n in ['current-use-carrier-disposition.md','current-use-exact-repairs.jsonl','current-use-explicit-noops.jsonl','current-use-repair-input-locks.json','make_current_use_repairs.py']]
save('current-use-repair-output-locks.json',{'producer_task_id':'/root/m3_p_culture_techniques','field_value_repairs':45,'exact_composition_explanations':39,'historical_typed_noops':3,'status':'same-P exact current-use successor requirements, not final package confirmation','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in files]})
print(json.dumps({'value_repairs':45,'composition_records':39,'explicit_noops':3,'output_lock_sha256':sha(OUT/'current-use-repair-output-locks.json')},ensure_ascii=False))
