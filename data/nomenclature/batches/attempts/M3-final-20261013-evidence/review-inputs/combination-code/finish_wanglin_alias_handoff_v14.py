"""Synchronize explicitly keyed current alias copies, preserving before arrays."""
import copy,json,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,save,savejl,rel,verify
from prepare_abilities_rework_v8 import files_lock
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
PRE=WORK/'all-scopes-v13';OUT=WORK/'all-scopes-v14'
P=ROOT/'build/native-construction/m3-p-places-materials-20261013/wanglin-five-alias-return-20261013'

def main():
 assert not OUT.exists();pl='A8E17B25B0E2E5A8BDFFA414E0AC15B6680EA010F0BB08B2EB49BD95E3068899'
 locks=[verify(PRE/'output-locks.json','C84EBC144C7A8A8B4755E02D4BD073EF0FA2B43C32C2913C43C02DEA057CB839'),verify(P/'output-locks.json',pl)]
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.glob('*.tsv'):shutil.copyfile(p,OUT/p.name)
 shutil.copyfile(PRE/'successor-id-allocation.jsonl',OUT/'successor-id-allocation.jsonl')
 edits={r['alias_id']:r for r in jl(P/'exact-alias-delta.jsonl')};assert len(edits)==5
 path=dest/'materialization/exact-scope-P-handoffs.jsonl';rows=jl(path);audit=[]
 for h in rows:
  affected=[(n,r) for n,r in enumerate(h.get('aliases',[])) if r.get('alias_id') in edits]
  if not affected:continue
  assert h['package']=='wanglin',h['item_id']
  h['historical_alias_array_before_five_exact_P_returns']=copy.deepcopy(h['aliases'])
  for n,r in affected:
   d=edits[r['alias_id']];assert r['entity_id']=='ENT-0001' and r['en_alias']==d['before'];r['en_alias']=d['after']
   audit.append({'handoff_item_id':h['item_id'],'json_pointer':'/aliases/'+str(n)+'/en_alias','before':d['before'],'after':d['after'],'alias_id':d['alias_id'],'exact_original_P_item_id':d['item_id'],'original_P_output_lock_sha256':pl})
  h['current_alias_copy_consumer_rule']='The five explicit alias_id/en_alias returns govern every copy of those same alias rows in this Wang Lin package handoff. Historical before array and old raw P payloads remain unchanged; entity primary name remains Wang Lin. Shared alias display is not direct per-item naming-use assignment.'
 savejl(path,rows);savejl(dest/'materialization/wanglin-exact-alias-handoff-copy-operations.jsonl',audit)
 for p in dest.rglob('*'):
  if p.is_file() and p!=path and p.name!='wanglin-exact-alias-handoff-copy-operations.jsonl':assert sha(p)==sha(PRE/'candidate-root'/p.relative_to(dest))
 save(OUT/'input-locks.json',{'locks':locks,'script_sha256':sha(Path(__file__))})
 save(OUT/'qa.json',{'mechanical_task_id':'/root/m3_final_combination_astra','original_P_fields':5,'current_handoff_field_copies':len(audit),'handoff_members':len({r['handoff_item_id'] for r in audit}),'all_naming_tables_and_M2_M3_subject_inputs_byte_unchanged':True,'all_current_use_and_raw_byte_unchanged':True,'all_non_WANGLIN_handoffs_unchanged':True,'no_new_guard_or_signature_claimed':True,'WANGLIN_standard_pending_original_P_remaining_scope':True});files_lock(OUT)
 print(json.dumps({'candidate_lock':sha(OUT/'output-locks.json'),'handoff_copies':len(audit),'members':len({r['handoff_item_id'] for r in audit})}),flush=True)

if __name__=='__main__':main()
