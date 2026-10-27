"""Read-only upstream checks. Writes reports only beside this script, before freeze."""
import sys
sys.dont_write_bytecode=True
from read_review import *
from collections import Counter
import copy, re
sys.path.insert(0,str(ROOT))
from scripts import novel_pipeline as np
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def write(n,v):
 assert not (JOB/'output-locks.json').exists(), 'frozen'
 (JOB/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
checks=[];locks={}
def check(name,ok,detail=None):checks.append({'check':name,'passed':bool(ok),'detail':detail})
def lock(p,expected=None,role='mechanical dependency'):
 p=pathlib.Path(p);h=sha(p);locks[str(p.relative_to(ROOT)).replace('\\','/')]={'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':h,'bytes':p.stat().st_size,'scope':role}
 if expected:check('hash:'+str(p.relative_to(ROOT)),h==expected)
 return h
check('producer exact bytes',lock(P)== '3E80CF0CD822CB2F03873AFEEC0874E56CD251B36F50C4FF7678DE62BDE9BEA5')
for a in D['attachments']:lock(ROOT/a['candidate_local_path'],a['sha256'],'attached payload')
for b in B:lock(ROOT/b['candidate_local_path'],b['sha256'],'exact archive dependency; literary read scope separately declared')
for n,h in [('output-locks.json','9E4B9069523E8C77ED1EAAF4808EADEC9005349D58E5280E8A03C72330C625D1'),('input-locks.json','75508D3A61D892F8FCE40E21565CBF19711A51A9A3E959F696CE1555EF8EA1F1')]:lock(PF/n,h)
for n in ['confirmation.md','inherited-full-confirmation-reading.md','current-use-reading-groups.jsonl','archive-bindings.jsonl']:lock(PF/n,role='read complete, with exact semantic dedup where declared')
for n in ['AGENTS.md','data/governance/schema.md','docs/editorial/codex-governance.md','scripts/novel_pipeline.py']:lock(ROOT/n)
for x in D['actual_producer_confirmation']['confirmation_and_interpretation_artifacts']:lock(ROOT/x['path'],x['sha256'])
idx=ROOT/D['complete_literary_evidence_archive']['candidate_local_path'];lock(idx,D['complete_literary_evidence_archive']['sha256']);archive=json.loads(idx.read_text())
for i in [2588,2595,2565]:
 x=archive['files'][i];lock(ROOT/x['candidate_local_path'],x['sha256'],'full effective literary dependency read')
ao=ROOT/'build/cli-construction/m3-projected-producer-confirmation-20261007-ao/job-01'
lock(ao/'producer.md','1C1EBC424A62A441F9A35C4ACCFA748ECED16DB43B2BA112FD7B98B26E76D49F','full P read')
lock(ao/'precise-delta.json','48F5D60193BA58A1E8D9254A2E84AF2351C2AC0966845B414FA2C5EBE28F7300')
manifest=json.loads(asset('input-manifest.json').read_text())
check('canonical manifest digest',np.canonical_payload_sha256(manifest)==D['input_manifest_sha256'])
check('accepted M2 snapshot bound',manifest['m2_snapshot_sha256']=='423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53')
check('M2 item manifest exact',manifest['item_inputs']==[{k:x[k] for k in ['item_id','m2_item_subject_sha256']} for x in D['item_records']])
check('declared item-subject aggregation via standard canonical function',np.canonical_payload_sha256([{'item_id':x['item_id'],'item_subject_sha256':x['item_subject_sha256']} for x in D['item_records']])==D['subject_sha256'])
meta={'source_critical_sha256','source_map_path','source_map_line','representation_lineage','source_record','candidate_status','predecessor_english_surface','source_unit_id','source_use_id','paragraph_id','source_kind','selected_rendering_id','source_record_key','source_sha256','path','sha256','line','task_id','start','end'}
def semantic(v):
 if isinstance(v,dict):return {k:semantic(x) for k,x in v.items() if k not in meta}
 if isinstance(v,list):return [semantic(x) for x in v]
 return v
actual=[json.loads(x) for x in asset('actual-use-current.jsonl').read_text().splitlines()]
groups=[json.loads(x) for x in (PF/'current-use-reading-groups.jsonl').read_text().splitlines()]
payloads=[r['current_projection']['payload'].get('after',r['current_projection']['payload']) for r in actual]
check('2046 aggregate rows',len(actual)==2046)
check('308 exact semantic groups',len(groups)==308 and len({json.dumps(semantic(p),sort_keys=True,ensure_ascii=False) for p in payloads})==308)
check('group coverage all rows once',sorted(n for g in groups for n in g['aggregate_lines_1_based'])==list(range(1,2047)))
check('all group fields exact',all(semantic(payloads[n-1])==g['exact_current_semantic_fields'] for g in groups for n in g['aggregate_lines_1_based']))
carriers=[json.loads(x) for x in asset('complete-package-condition-carriers.jsonl').read_text().splitlines()]
embedded={pathlib.Path(x['source']['path']).name:x['content_utf8_exact'] for x in carriers}
for x in carriers:check('embedded exact:'+pathlib.Path(x['source']['path']).name,hashlib.sha256(x['content_utf8_exact'].encode()).hexdigest().upper()==x['source']['sha256'])
at=ROOT/'build/cli-construction/m3-0078-confirmed-delta-materialization-20261007-at/job-01/packages/0078'
for n,h in [('producer-candidate.json','738DF06A912C091D7776A6FCD513954F4A2940F92050C812FB4324534D685F57'),('effective-uses.jsonl','4A15326CE0C142B1F749CC2BCC08A20B3B27EC73E32E2BF6D77310846EFBFDEA'),('row-diff.jsonl','E4F88F3F1F89576956E68CA6547C6F237651DB6992AF7F9F56837885F933777F'),('effective-use-line-diff.jsonl','A9F4A618AB9C9EA4F791F38C7C820E825829C8BE3BECEC49DA4B3AFFF9063FD8')]:
 lock(at/n,h,'exact AT bytes; literary content consumed through the effective attached carrier')
 if n in embedded and n!='producer-candidate.json':check('AT equals attached content:'+n,(at/n).read_bytes()==embedded[n].encode())
at_use='build/cli-construction/m3-0078-confirmed-delta-materialization-20261007-at/job-01/packages/0078/effective-uses.jsonl'
bk_use='build/cli-construction/m3-0078-reproduction-20261007-bk/job-01/packages/0078/effective-uses.jsonl'
check('AT candidate equivalent only through nineteen exact use-path replacements',embedded['producer-candidate.json'].count(bk_use)==19 and embedded['producer-candidate.json'].replace(bk_use,at_use).encode()==(at/'producer-candidate.json').read_bytes())
uses=[json.loads(x) for x in embedded['effective-uses.jsonl'].splitlines()]
diff=[json.loads(x) for x in embedded['effective-use-line-diff.jsonl'].splitlines()]
mainids={x['item_id'] for x in D['item_records']}
primary=[x for x in uses if x['item_id'] in mainids];interface=[x for x in uses if x['item_id'] not in mainids]
check('2040 + one interface',len(primary)==2040 and len(interface)==1 and interface[0]['item_id']=='NOM-001080')
canon=lambda x:json.dumps(x,sort_keys=True,ensure_ascii=False)
check('2046 equals 2040 current + six after',Counter(map(canon,payloads))==Counter(map(canon,primary+[x['after'] for x in diff])))
base=[json.loads(x) for x in readbind(1).splitlines()]
delta=json.loads((ao/'precise-delta.json').read_text());expected=copy.deepcopy(base)
for op in delta['use_field_updates']:
 p=expected[op['selector']['line_1based']-1]
 check('AO before:'+str(op['selector']['line_1based']),all(p.get(k)==v for k,v in op['assert_before'].items()))
 p.update(op['set'])
 for k in op['remove_fields']:p.pop(k,None)
check('AO six changes precisely materialized',expected==uses)
check('after rows already present not new occurrences',all(x['after'] in uses for x in diff))
rowdiff=[json.loads(x) for x in embedded['row-diff.jsonl'].splitlines()]
check('96 historical operations',len(rowdiff)==96)
currentrows=[]
for x in D['item_records']:
 p=x['exact_current_projection'];currentrows += [p['item']]+p['rendering_candidates']+p['name_analysis']+p['promotion']['owner_rows']+p['english_precedents']+p['linked_sources']
check('five final ENPR exact',all(op['row'] in currentrows for op in delta['table_row_inserts']))
for op in delta['table_field_updates']:
 check('AO current field:'+str(op['key']),any(all(r.get(k)==v for k,v in (op['key']|op['set']).items()) for r in currentrows))
handoffs=[json.loads(x) for x in asset('exact-P-scope-handoffs.jsonl').read_text().splitlines()]
for item,h in zip(D['item_records'],handoffs):
 p=item['exact_current_projection'];id=item['item_id']
 check(id+' final handoff carriers',h['item_id']==id and h['current_owner_row']==p['promotion']['owner_rows'][0] and h['current_NAME_English_carriers']==p['name_analysis'] and h['exact_current_selection']==p['selection'])
 check(id+' inherited selected and N2',h['full_inherited_P_line']['full_record']['selected_english']==p['selection']['english_main'] and h['full_inherited_P_line']['full_record']['n2_correspondence']['disposition']=='proper-name-pinyin-route')
 check(id+' rendering set exact',set(item['n3_rendering_design']['candidate_ids'])=={r['rendering_id'] for r in p['rendering_candidates']} and [r['rendering_id'] for r in p['rendering_candidates'] if r['status']=='approved']==[item['selected_rendering_id']])
 check(id+' actual-use membership',set(item['actual_uses']['source_key_sha256s'])=={r['association']['source_key_sha256'] for r in actual if id in r['association']['direct_item_ids']})
be=json.loads(readbind(18));owner=json.loads(asset('complete-owner-chain-interface.json').read_text())
check('complete BE payload preserved',len(be['item_field_updates'])==171 and len(be['entity_operations'])==171)
for x in owner['ten_exact_current_interfaces']:
 check(x['item_id']+' owner exact',x['full_locked_BE_item_update']==be['item_field_updates'][int(x['BE_item_update_pointer'].split('/')[-1])] and x['full_locked_BE_entity_operation']==be['entity_operations'][int(x['BE_entity_operation_pointer'].split('/')[-1])] and x['current_candidate_entity_row']==x['full_locked_BE_entity_operation']['new'])
paragraphs=ROOT/'build/manifests/paragraphs.jsonl';critical=ROOT/'build/zh-critical.txt'
lock(paragraphs,'EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204');lock(critical,'D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A')
ps={x['paragraph_id']:x for x in map(json.loads,paragraphs.read_text().splitlines())}
source_errors=[]
def spans(v):
 if isinstance(v,dict):
  if all(k in v for k in ['start','end','surface']):yield v
  for k,x in v.items():
   if k not in ['representation_lineage','source_record']:yield from spans(x)
 elif isinstance(v,list):
  for x in v:yield from spans(x)
for n,u in enumerate(uses,1):
 p=ps[u['paragraph_id']]
 if p['critical_sha256']!=u.get('source_critical_sha256'):source_errors.append([n,'hash'])
 for s in spans(u):
  if p['zh_critical'][s['start']:s['end']]!=s['surface']:source_errors.append([n,'span',s])
check('2041 current-source hashes and all local spans',not source_errors,source_errors)
selected=set()
for gn in [48,60,64,102,117,160,167,170,177,219,244,247,251,252,295,296,297,302,306,308]:
 selected.update(payloads[n-1]['paragraph_id'] for n in groups[gn-1]['aggregate_lines_1_based'])
for unit,para in [(98,31),(98,32),(98,35),(136,32),(136,34),(136,37),(145,47),(151,4),(151,6),(766,52),(849,34),(852,52),(861,20),(871,21),(903,38),(1472,58),(1476,18),(1476,31),(1477,12),(1477,17),(431,55),(1916,59),(291,65),(209,81),(210,17),(1412,61),(1412,62),(1412,63),(783,1),(1916,58)]:selected.add(f'SU-{unit:06}-P{para:04}')
for pn in range(45,52):selected.add(f'SU-001757-P{pn:04}')
for pn in [28,30]:selected.add(f'SU-001410-P{pn:04}')
write('source-reading.json',[ps[k] for k in sorted(selected)])
write('input-locks.json',{'files':list(locks.values()),'note':'Hash checking is not literary reading; see reading-scope.json and review.md.'})
write('qa.json',{'status':'pre-freeze local checks only','passed':all(c['passed'] for c in checks),'checks':checks,'readable_source_paragraphs_prepared':len(selected),'use_counts':dict(Counter(u['item_id'] for u in uses)),'not_run':['complete M3 receipt-chain validator (no adjudicator/receipts exist for this attempt)','M2 acceptance guard','formal installation or registry mutation']})
print(json.dumps({'passed':all(c['passed'] for c in checks),'checks':len(checks),'failed':[c for c in checks if not c['passed']],'prepared_paragraphs':len(selected)},ensure_ascii=False,indent=2))
