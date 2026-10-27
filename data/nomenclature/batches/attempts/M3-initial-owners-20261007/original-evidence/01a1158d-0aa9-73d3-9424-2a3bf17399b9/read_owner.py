"""Read-only field display for the bounded C; no source text is fetched here."""
import json, sys
from pathlib import Path
R=Path('.')
P=R/'build/cli-construction/m3-initial-owner-promotion-producer-20261007-be/job-01'
p=json.loads((P/'owner-promotion.json').read_text('utf-8'))
es=[json.loads(s) for s in (P/'owner-evidence.jsonl').read_text('utf-8').splitlines()]
updates={x['key']['item_id']:x for x in p['item_field_updates']}
ops={x['item_id']:x for x in p['entity_operations']}
def out(label,value): print(label+' '+json.dumps(value,ensure_ascii=False,separators=(',',':')))
compact='--compact' in sys.argv
seen=set()
def unique(value):
 if isinstance(value,dict): return {k:unique(v) for k,v in value.items()}
 if isinstance(value,list): return [unique(v) for v in value]
 if isinstance(value,str) and len(value)>45:
  if value in seen: return '[exact text already displayed in this batch]'
  seen.add(value)
 return value
def compact_out(label,value): out(label,unique(value))
start,stop=map(int,sys.argv[1:3])
for n,e in enumerate(es[start:stop],start+1):
 iid=e['item']['item_id']; u=updates[iid]; op=ops[iid]; l=e['candidate_record']['locked_literary_record']; na=e['name_analysis']
 print('\n###',n,iid,e['item']['zh_form'])
 if compact:
  compact_out('update',{k:u[k] for k in ['old','new','package','candidate_owner_precondition','context_anchor']})
  compact_out('entity-all-fields',op['new'])
  assert op['new']['description']==u['identity_reason'] or u['package']=='0078'
  if u['package']=='0078': compact_out('identity-reason',u['identity_reason'])
  compact_out('Chinese-item',e['item']['notes'])
  compact_out('identity-evidence',{k:na[k] for k in ['structure_type','surname_zh','given_name_zh','relationship_scope','disclosure_constraint','status','notes']})
  compact_out('forms',e['forms'])
  compact_out('locked-identity',{k:l[k] for k in ['local_relationship_scope','disclosure_boundary','local_use_overrides','locked_short_form_decisions','m2_claim_limits'] if k in l})
  continue
 out('update',{k:v for k,v in u.items() if k not in ['before_row_sha256','evidence_selector','table','key','identity_reason']})
 out('entity-all-fields',op['new'])
 out('identity-reason',u['identity_reason'])
 out('Chinese-item',e['item']['notes'])
 out('name-analysis',{k:v for k,v in na.items() if k not in ['name_analysis_id','item_id','review_receipt_id','pinyin_form','recommended_strategy']})
 out('forms',e['forms'])
 if 'six_literary_tests' in l: out('locked-literary',l)
 else:
  out('locked-identity',{k:l[k] for k in ['local_relationship_scope','disclosure_boundary','local_use_overrides','locked_short_form_decisions','m2_claim_limits'] if k in l})
  out('locked-six-tests',l['six_tests'])
  extras={k:v for k,v in l.items() if k not in ['local_relationship_scope','disclosure_boundary','local_use_overrides','locked_short_form_decisions','m2_claim_limits','six_tests','producer_task_id','producer_model','artifact_status','item_id','item_surface_zh','canonical_owner_id_locator_only','accepted_m2_name_split','n3_candidate_assessed','producer_selected_english','decision','producer_reason','n2_type','n2_sources','pronunciation_review','meaningful_alternatives','current_registered_forms','m2_selected_claim_ids','whole_book_use_binding','inherited_from','source_explanation_revision']}
  if extras: out('literary-additional-fields',extras)
