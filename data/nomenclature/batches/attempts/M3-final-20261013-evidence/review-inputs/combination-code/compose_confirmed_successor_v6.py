"""Apply only the three locked original-P successor payloads. No formal writes."""
import copy,json,shutil,sys
from collections import defaultdict,Counter
from pathlib import Path
from prepare_use_association import sha,sha_bytes,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import TABLE_KEYS,load_table,write_tsv
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
PRE=WORK/'all-scopes-v5';OUT=WORK/'all-scopes-v6';TASK='/root/m3_final_combination_astra'
N=ROOT/'build/native-construction/m3-p-names-titles-20261013'
NP=N/'carrier-source-confirmation-20261013';OP=N/'organizations-local-successor-20261013'
PP=ROOT/'build/native-construction/m3-p-places-materials-20261013/final-v6-carrier-return-20261013'
INPUTS=[(NP,'BC1D8435088513D53113578AE4FBE91BD333EA1878C973C886B797E2A8DAB17E'),(OP,'20ADD621AACC9EF4908C9449E7E20F0A2CBC6EEE12B429F09454394BF5A32081'),(PP,'E869960A78517ECC3F6ED092E69AFB742CC849329C11402A5B7DD08D8B20EE1C')]

def main():
 assert not OUT.exists()
 locks=[verify(PRE/'output-locks.json','D9AABF1E437243450C4B68C1AB142C715CB8C4D54BD42DF5B504BFDBB4325A95')]
 for d,h in INPUTS:
  locks.append(verify(d/'output-locks.json',h));locks.append(verify(d/'input-locks.json',sha(d/'input-locks.json')))
 data={k:load_table(PRE/'candidate-root'/k) for k in TABLE_KEYS};old=copy.deepcopy(data)
 idx={k:{r[TABLE_KEYS[k]]:r for r in v[1]} for k,v in data.items()};ledger=[];peritem=defaultdict(list)
 def apply(table,key,field,before,after,basis):
  row=idx[table][key];assert row[field] in (before,after),(table,key,field,row[field],before,after)
  record={'table':table,'row_key':{TABLE_KEYS[table]:key},'field':field,'before':row[field],'after':after,'basis':basis}
  ledger.append(record);row[field]=after
  if basis.get('item_id'):peritem[basis['item_id']].append(record)
 for f in [NP/'NAME-confirmations.jsonl',NP/'inherited-AO-field-deltas.jsonl',OP/'exact-field-deltas.jsonl',PP/'name-field-confirmations.jsonl']:
  for n,d in enumerate(jl(f),1):apply(d['table'],d['row_key'][TABLE_KEYS[d['table']]],d['field'],d['before'],d['after'],{'source_path':rel(f),'source_sha256':sha(f),'line_1_based':n,'item_id':d['item_id'],'full_P_operation':d})
 selections=idx['nomenclature/english-main-selections.tsv'];renders=idx['nomenclature/rendering-candidates.tsv']
 for n,d in enumerate(jl(PP/'exact-carrier-delta.jsonl'),1):
  target=d['standard_target'];table=target.get('table')
  if table=='materialization/english-main-selections.tsv':table='nomenclature/english-main-selections.tsv'
  if table:apply(table,target['row_key'][TABLE_KEYS[table]],target['field'],d['before'],d['after'],{'source_path':rel(PP/'exact-carrier-delta.jsonl'),'source_sha256':sha(PP/'exact-carrier-delta.jsonl'),'line_1_based':n,'item_id':d['item_id'],'full_P_operation':d})
  elif target['role']=='current raw selected expression':apply('nomenclature/english-main-selections.tsv',d['item_id'],'raw_selected_expression',d['before'],d['after'],{'item_id':d['item_id'],'full_P_operation':d})
  else:assert target['role']=='current standard P canonical rendering'
 # Source priority explicitly required by the P; no name inferred from source strings.
 priority=js(PP/'current-priority-requirements.json')
 tree=priority['NOM-001525'];sel=selections['NOM-001525']
 for field,value in [('selection_route','CL-D014-D017-effective-successor'),('selection_locator',tree['effective_local_P']+'#D014-D017'),('selection_source_sha256',sha(ROOT/tree['effective_local_P'])),('effective_A_path',tree['effective_local_A']),('effective_A_sha256',sha(ROOT/tree['effective_local_A']))]:
  apply('nomenclature/english-main-selections.tsv','NOM-001525',field,sel[field],value,{'item_id':'NOM-001525','exact_P_priority':tree})
 clar=jl(NP/'exact-scope-clarifications.jsonl')
 for d in clar:
  if d['item_id']=='NOM-002765':apply('nomenclature/english-main-selections.tsv',d['item_id'],'conditional_limit',d['before'],d['after'],{'item_id':d['item_id'],'full_P_clarification':d})
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for f in ('receipt-id-reservations.tsv','inherited-id-allocation-candidate.tsv','successor-id-allocation.jsonl'):shutil.copyfile(PRE/f,OUT/f)
 for table,(cols,rows) in data.items():write_tsv(dest/table,cols,rows)
 m=dest/'materialization';handoffs=jl(m/'exact-scope-P-handoffs.jsonl');hm={r['item_id']:r for r in handoffs}
 for item,ops in peritem.items():
  h=hm[item];h['predecessor_current_carriers']={k:copy.deepcopy(h[k]) for k in ('proposed_main','strategy','conditions','nature') if k in h}
  h['proposed_main']=copy.deepcopy(selections[item]) if isinstance(h['proposed_main'],dict) else selections[item]['english_main']
  h['strategy']=renders[selections[item]['rendering_id']]['strategy'];h['exact_current_selection']=copy.deepcopy(selections[item]);h['current_original_P_operations']=ops
  owner=selections[item]['standard_owner_id'];ot='termbase/terms.tsv' if owner.startswith('TERM-') else 'termbase/entities.tsv'
  h['current_owner_row']=copy.deepcopy(idx[ot][owner]);h['current_NAME_English_carriers']=[r for r in data['nomenclature/name-analysis.tsv'][1] if r['item_id']==item]
  if 'conditions' in h:
   for k in ('conditional_limit','conditional_constructions'):h['conditions'][k]=selections[item][k]
  h['current_carrier_authority']='Exact locked original-P successor operations; frozen_P_payloads and original before rows retain historical authorship and are not current signatures.'
 for d in clar:
  h=hm[d['item_id']];h['current_scope_clarification']=d
  if d['item_id']=='NOM-002765':
   for field in ('conditional_limit','complete_P_after'):
    assert h['conditions'][field] in (d['before'],d['after']);h['conditions'][field]=d['after']
  else:h['nature']=d['after']
 for item in ('NOM-001525','NOM-001390'):hm[item]['current_effective_priority']=priority[item]
 savejl(m/'exact-scope-P-handoffs.jsonl',handoffs)
 rows=jl(m/'current-use-payloads.jsonl');index=jl(m/'source-association-index.jsonl');bykey={r['source_key_sha256']:n for n,r in enumerate(index)}
 projections=jl(m/'current-use-projection-deltas.jsonl');newuses=[]
 oldsel={r['item_id']:r for r in old['nomenclature/english-main-selections.tsv'][1]};changedheads={i for i in selections if oldsel[i]['english_main']!=selections[i]['english_main']}
 def use(n,ptr,before,after,basis):
  obj,key=pointer(rows[n],ptr);assert obj[key] in (before,after),(n,ptr,obj[key],before,after)
  if obj[key]!=after:
   d={'aggregate_line_1_based':n+1,'source_key_sha256':index[n]['source_key_sha256'],'json_pointer':ptr,'before':obj[key],'after':after,'basis':basis};projections.append(d);newuses.append(d);obj[key]=after
 for n,r in enumerate(rows):
  if r.get('item_id') in changedheads:
   i=r['item_id'];use(n,'/selected_english_main',oldsel[i]['english_main'],selections[i]['english_main'],{'item_id':i,'role':'explicit structural current head only'})
  for pos,i in enumerate(r.get('associated_item_ids',[])):
   if i in changedheads:use(n,f'/associated_english_mains/{pos}',oldsel[i]['english_main'],selections[i]['english_main'],{'item_id':i,'role':'explicit associated item current head only'})
 for d in jl(OP/'exact-current-use-deltas.jsonl'):
  n=bykey[d['source_key_sha256']];ptr=d['pointer'].removeprefix('/current_projection');use(n,ptr,d['before'],d['after'],d)
  rows[n].setdefault('current_effective_author_bindings',[]).append({'json_pointer':ptr,'effective_author_task_id':d['effective_author_task_id'],'source':d['source'],'original_P_confirmation':d['producer_confirmation_task_id'],'historical_payload_author_fields_unchanged':True})
 savejl(m/'current-use-payloads.jsonl',rows);savejl(m/'current-use-projection-deltas.jsonl',projections)
 extra=jl(m/'additional-current-use-projections.jsonl');components=jl(OP/'inherited-R1-R2-use-components.jsonl');assert len(components)==37
 for d in components:
  override=d['source']['local_override'];source=d['source'];key=sha_bytes(json.dumps(source,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
  extra.append({'source_key_sha256':key,'original_source':source,'linked_item_ids':[],'interface_related_item_ids':d['related_items'],'packages':['organizations'],'current_projection':d['after_effective_record'],'full_locked_handoff_record':d,'effective_author_task_id':override['P_task_id'] if override else '01a115cd-de0c-7452-a7ac-7ee26fbe544e','scope':d['component'],'association_rule':'Shared exact root component, not a direct naming-use assignment to either related ID; preserve anchor/voice/conditions.'})
 savejl(m/'additional-current-use-projections.jsonl',extra)
 carriers=jl(m/'places-package-condition-carriers.jsonl');treecarrier=[r for r in carriers if r['package']=='materials'][1]
 treecarrier['historical_content_utf8_exact']=treecarrier.pop('content_utf8_exact');lines=treecarrier['historical_content_utf8_exact'].splitlines(keepends=True)
 spans=jl(PP/'tree-current-carrier-spans.jsonl')
 for d in spans:
  n=d['content_line_1_based']-1;assert lines[n].rstrip('\r\n')==d['before_line'];end=lines[n][len(lines[n].rstrip('\r\n')):];lines[n]=d['after_line']+end
 treecarrier['current_content_utf8']=''.join(lines);treecarrier['current_effective_overlays']=spans;treecarrier['current_effective_priority']=tree
 treecarrier['disposition']='Current attributed CL/CT/A successor text is current_content_utf8; historical_content_utf8_exact and source hash remain immutable original bytes. No new original-source hash is implied.'
 savejl(m/'places-package-condition-carriers.jsonl',carriers)
 for src,name in [(NP/'N2-pinyin-source-disposition.jsonl','N2-pinyin-source-dispositions.jsonl'),(NP/'exact-scope-clarifications.jsonl','current-scope-clarifications.jsonl'),(OP/'inherited-R1-R2-use-components.jsonl','organizations-shared-exact-use-components.jsonl'),(PP/'inherited-tree-operations.jsonl','tree-effective-operations.jsonl')]:shutil.copyfile(src,m/name)
 save(m/'current-P-priority-requirements.json',priority)
 # All current source records stay structurally associated; no English matching is used.
 assert len(rows)==43723 and len(index)==43723 and len(extra)==332
 for r in data['nomenclature/name-analysis.tsv'][1]:
  b=next(x for x in old['nomenclature/name-analysis.tsv'][1] if x['name_analysis_id']==r['name_analysis_id']);assert all(r[k]==b[k] for k in r if k not in ('recommended_strategy','pinyin_form'))
 assert data['research/sources.tsv']==old['research/sources.tsv']
 sys.path.insert(0,str(ROOT/'scripts'));import novel_pipeline as np
 tables={k:tsv(dest/'nomenclature'/f'{k}.tsv') for k in np.NOMENCLATURE_TABLE_SCHEMAS};tb={k:tsv(dest/'termbase'/f'{k}.tsv') for k in np.TERMBASE_TABLE_SCHEMAS};sources={r['source_id']:r for r in tsv(dest/'research/sources.tsv')}
 ot={k:tsv(PRE/'candidate-root/nomenclature'/f'{k}.tsv') for k in np.NOMENCLATURE_TABLE_SCHEMAS};ob={k:tsv(PRE/'candidate-root/termbase'/f'{k}.tsv') for k in np.TERMBASE_TABLE_SCHEMAS}
 owners={r['item_id']:r for r in tables['items']};oo={r['item_id']:r for r in ot['items']};members={r['item_id']:r['package'] for r in tsv(m/'m3-package-membership-after-reservations.tsv')}
 formal={k:tsv(ROOT/'data/nomenclature'/f'{k}.tsv') for k in ('items','forms','chinese-origins','name-analysis')};fo={r['item_id']:r for r in formal['items']};subjectchanges=[]
 for i,p in members.items():
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=fo,tables=formal),i
  before=np.nomenclature_item_subject_sha256(i,'M3',item_owners=oo,tables=ot,research_source_metadata=sources,termbase_tables=ob);after=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if before!=after:
   assert p in {'0080','persons','titles','organizations','0078','wanglin','formations','materials','measures','places'},(i,p)
   subjectchanges.append({'item_id':i,'package':p,'before':before,'after':after})
 savejl(OUT/'exact-field-application-ledger.jsonl',ledger);savejl(OUT/'current-use-application-ledger.jsonl',newuses);savejl(OUT/'changed-M3-item-subjects.jsonl',subjectchanges)
 save(OUT/'qa.json',{'mechanical_task_id':TASK,'all_M2_item_fingerprints_match_formal':len(members),'field_operations':len(ledger),'changed_M3_subjects':len(subjectchanges),'changed_subjects_by_package':dict(Counter(d['package'] for d in subjectchanges)),'all_other_subjects_unchanged':True,'raw_use_files_unchanged':all(sha(p)==sha(PRE/'candidate-root/materialization/raw-use'/p.name) for p in (m/'raw-use').iterdir() if p.is_file()),'current_aggregate_records':len(rows),'additional_records_not_unique_occurrences':len(extra),'organization_shared_components':37,'new_current_use_fields':len(newuses),'NAME_Chinese_notes_status_receipts_unchanged':True,'research_sources_unchanged':True,'receipt_rows_created':0,'new_IDs':0,'status':'unsigned current P confirmation candidate; not accepted or installed'})
 save(OUT/'input-locks.json',{'inputs':locks,'script_sha256':sha(Path(__file__))})
 for d,h in INPUTS:verify(d/'output-locks.json',h)
 save(OUT/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.rglob('*')) if p.is_file()]})
 print(json.dumps({'output':rel(OUT),'lock':sha(OUT/'output-locks.json'),'qa':js(OUT/'qa.json')},ensure_ascii=False))
if __name__=='__main__':main()
