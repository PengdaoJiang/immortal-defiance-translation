from pathlib import Path
import json, hashlib, sys
R=Path(__file__).resolve().parents[4];D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
if not (D/'output-locks.json').exists():
 old=R/'build/native-construction/m3-p-places-materials-20261013/final-standard-0078-20261013'
 plan=json.loads((old/'confirmation-plan.json').read_text(encoding='utf-8'))
 plan['candidate_sha256']='E3428CBBA002F9F574BE6C96F6E5F82343BE0B1348E9C6401C4A6508E88B37C8'
 plan['candidate_path']='build/native-construction/m3-final-combination-astra-20261013/standard-packages-places-local-v14/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-0078.final-20261013.producer.json'
 gap=R/'build/native-construction/m3-p-places-materials-20261013/0078-owner-archive-gap-20261013/missing-owner-chain.json'
 for x in json.loads(gap.read_text(encoding='utf-8'))['files']:
  assert sha(R/x['path'])==x['sha256'];plan['exact_inputs'].append(x['path'])
 plan['exact_inputs']+=['build/native-construction/m3-final-combination-astra-20261013/standard-packages-places-local-v14/qa.json','build/native-construction/m3-p-places-materials-20261013/final-six-confirmation-20261013/freeze_confirmed.py',gap.relative_to(R).as_posix(),(old/'confirmation.md').relative_to(R).as_posix()]
 plan['exact_inputs']=list(dict.fromkeys(plan['exact_inputs']))
 (D/'confirmation-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (D/'inherited-full-confirmation-reading.md').write_bytes((old/'confirmation.md').read_bytes())
 pp=R/plan['candidate_path'];new=json.loads(pp.read_text(encoding='utf-8'))
 oldp=R/'build/native-construction/m3-final-combination-astra-20261013/standard-packages-names-places-v8/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-0078.final-20261013.producer.json';base=json.loads(oldp.read_text(encoding='utf-8'))
 for a,b in zip(base['item_records'],new['item_records']):
  b=json.loads(json.dumps(b));del b['actual_uses']['complete_owner_chain_interface_asset'];assert a==b
 for a in base['attachments']:
  b=next(b for b in new['attachments'] if Path(b['candidate_local_path']).name==Path(a['candidate_local_path']).name);assert a['sha256']==b['sha256']
 folder=pp.parent/pp.name.removesuffix('.producer.json');it=json.loads((folder/'complete-owner-chain-interface.json').read_text(encoding='utf-8'));be=json.loads((R/it['direct_full_owner_payload']['path']).read_text(encoding='utf-8'))
 for x in it['ten_exact_current_interfaces']:
  assert x['full_locked_BE_item_update']==be['item_field_updates'][int(x['BE_item_update_pointer'].split('/')[-1])]
  assert x['full_locked_BE_entity_operation']==be['entity_operations'][int(x['BE_entity_operation_pointer'].split('/')[-1])]
  assert x['full_current_0078_item_record']==base['item_records'][int(x['current_0078_producer_pointer'].split('/')[-1])]
  assert x['current_candidate_entity_row']==x['full_locked_BE_entity_operation']['new']
 for f in ['current-effective-representations.jsonl','current-legacy-prose-priority.jsonl','exact-current-operation-copy-map.jsonl']:assert (folder/f).read_bytes()==b''
template=R/'build/native-construction/m3-p-places-materials-20261013/final-six-confirmation-20261013/freeze_confirmed.py'
source=template.read_text(encoding='utf-8')
source=source.replace("pp=ROOT/b.get('latest_producer_path',b['producer_path']);o=json.loads(pp.read_text('utf-8'))","pp=ROOT/plan['candidate_path'];o=json.loads(pp.read_text('utf-8'))")
sys.argv=[str(__file__),D.relative_to(R).as_posix()]
exec(compile(source,str(__file__),'exec'))
