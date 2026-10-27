"""Last assigned interfaces and exact current bindings; no new literary decisions."""
import resume as r,current_checks as c,final_transfer as f
import json
from pathlib import Path
a=r.a
def run():
 out={'task_id':a.TASK}
 ck=[]
 for z in c.load(c.att('PLACES','places-final-exact-current-interface-delta.jsonl')):
  rows=c.load(c.att('PLACES',Path(z['candidate_asset']['path']).name))
  if 'json_pointer' in z:
   line,row=next((i,v) for i,v in enumerate(rows,1) if v['item_id']==z['item_id']);v=c.ptr(row,z['json_pointer']);expected=z['after'];ptr=z['json_pointer']
  else:
   line=z['aggregate_line_1_based'];v=rows[line-1]['current_content_utf8'].splitlines()[z['current_content_line_1_based']-1];expected=z['after_current_full_line'];ptr=f"/current_content_utf8/@line{z['current_content_line_1_based']}"
  ck.append({'item_id':z['item_id'],'current_line':line,'original_instruction':z,'pointer':ptr,'expected':expected,'actual':v,'equal':v==expected})
 out['PLACES_eight_exact_interfaces']=ck
 rules=c.load(c.att('FORMATIONS','formation-local-current-rules.jsonl'));cks=[]
 for i,z in enumerate(c.load(c.att('FORMATIONS','complete-package-condition-carriers.jsonl')),1):
  cks.append({'condition_line':i,'complete_15_rules_equal':z['current_complete_BC_local_rules']==rules,'explicit_BC_priority_present':'current_effective_priority' in z})
 out['FORMATIONS_all_five_inner_BC_chains']=cks
 # Source text fragments remain exact before/after instructions, not renamed prose.
 frag=[]
 for i,z in enumerate(c.load(c.att('FORMATIONS','complete-package-condition-carriers.jsonl')),1):
  src=z.get('historical_content_utf8_exact','')
  for x in z.get('current_text_fragment_projections',[]):
   frag.append({'condition_line':i,'full_instruction':x,'before_full_line_in_source':x.get('before_full_line','') in src})
 out['FORMATIONS_text_fragment_bindings']=frag
 # Eight retired source objects retain their approved destinations; only target
 # 2868 reads B-domain's already-dispatched exact v7 selection, without its chain.
 old=a.obj(a.PREV/'retired-active-routes.json');ret=[]
 base=a.BASE/'all-scopes-v7/candidate-root';table=f.data(base/'nomenclature/english-main-selections.tsv')
 for z in old:
  if 'source' not in z:continue
  sel=z['selection'];n=sel['package'].upper();target=z['target']['item_id']
  if n=='ARTIFACTS':
   current=next(v for v in table if v['item_id']==target);loc=str((base/'nomenclature/english-main-selections.tsv').relative_to(a.ROOT))
  else:
   current=next(v for v in a.obj(r.current(n))['item_records'] if v['item_id']==target)['exact_current_projection']['selection'];loc=r.current(n).relative_to(a.ROOT).as_posix()
  ret.append({'retired':z['source']['item_id'],'target':target,'current_source':loc,'current_english':current['english_main'],'same_as_inherited_destination':current['english_main']==sel['english_main'],'approved_Chinese_forms':z['forms'],'boundary':'Chinese identity route inherited from locked receipt; destination full literary/use chain inherited in assigned A package or remains B responsibility for 2868. No new retired rendering or alias.'})
 out['eight_retired_routes']=ret
 q=a.ROOT/'build/cli-construction/m3-final-delivery-two-scopes-sol-recovery-20261013/job-02/audit/cross-domain-explicit-interface-handoff.json';interfaces=[]
 for z in a.obj(q):
  n=z['target_package'].upper();p=a.obj(r.current(n)) if r.current(n).exists() else a.producer(n)
  cur=next(v for v in p['item_records'] if v['item_id']==z['target_item_id'])['exact_current_projection']['selection']['english_main']
  interfaces.append({'inherited_interface':z,'source_authority_unchanged':a.sha(z['source_authority_path'])==z['source_authority_sha256'],'current_target_english':cur,'same_as_dispatched_target':cur==z['target_current_english'],'target_version':a.sha(r.current(n)) if r.current(n).exists() else 'MATERIALS archive-v9; final signed successor not dispatched'})
 out['B_twelve_source_responsibility_interfaces']={'handoff_sha256':a.sha(q),'checks':interfaces}
 # These two older observations are explicitly disposed by the current AA P.
 glow=[];rows=c.load(c.att('MEASURES','actual-use-current.jsonl'))
 for i in [475,519]:
  pl=rows[i-1]['current_projection']['payload'];b=pl['current_inherited_AA_override'];source=f.data(b['authoritative_source']['path'])
  glow.append({'line':i,'anchor':pl['paragraph_id'],'preserved_lower_priority_projection':pl['projection'],'full_override':b['full_effective_override'],'source_equal':c.ptr(source,b['authoritative_pointer'])==b['full_effective_override'],'explicit_priority':pl['current_consumption_priority'],'disposition':'closed in exact current signed P; do not request another English choice'})
 out['two_old_Glow_observations']=glow
 # The single inherited R038 gap remains current-version-specific.
 oldgap=next(z for z in a.obj(r.OLD/'organization-overrides-and-inherited-current.json')['checks'] if z['P_line']==88)
 hits=[]
 for nm in ['actual-use-current.jsonl','additional-current-use-projections.jsonl','shared-additional-source-records.jsonl','shared-package-bounded-records.jsonl','shared-root-use-components.jsonl']:
  for i,z in enumerate(c.load(c.att('ORGANIZATIONS',nm)),1):
   if any(v=='SU-001195-P0028' for _,v in a.walk(z)):hits.append({'asset':nm,'line':i})
 out['ORGANIZATIONS_1195_R038']={'inherited_complete_source_check':oldgap,'current_producer_sha256':a.sha(r.current('ORGANIZATIONS')),'current_explicit_anchor_routes':hits,'boundary':'exact anchor/source unit missing in five current consumer assets; original full P/C/A remain reachable in archive. This is one consumption interface, not a new clan/name judgment.'}
 a.save('closing-interface-checks.json',out)
 print('PLACES8',len(ck),'mismatch',sum(not z['equal'] for z in ck))
 print('FORM5/15',len(cks),'mismatch',sum(not z['complete_15_rules_equal'] for z in cks),'fragment instructions',len(frag),'missing before',sum(not z['before_full_line_in_source'] for z in frag))
 print('retired8',len(ret),'destination changes',sum(not z['same_as_inherited_destination'] for z in ret))
 print('B12',len(interfaces),'target/source differences',sum(not z['same_as_dispatched_target'] or not z['source_authority_unchanged'] for z in interfaces))
 print('ORG1195 actual explicit routes',hits)
if __name__=='__main__':run()
