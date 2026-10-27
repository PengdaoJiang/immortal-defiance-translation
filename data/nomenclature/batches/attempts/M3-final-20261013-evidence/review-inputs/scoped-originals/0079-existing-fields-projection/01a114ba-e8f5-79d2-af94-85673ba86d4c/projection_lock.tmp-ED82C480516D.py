import csv,hashlib,json,re,sys
from pathlib import Path
R=Path(r'.')
J=R/'build/cli-construction/m3-0079-existing-fields-projection-20261007-ap/job-01'
V=R/'build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01'
N=R/'build/cli-construction/m3-reviewed-representation-20261007-n/job-02'
sys.path.insert(0,str(R))
from scripts import novel_pipeline as p
def h(x):return hashlib.sha256(Path(x).read_bytes()).hexdigest().upper()
def jr(x):return json.loads(Path(x).read_text(encoding='utf-8'))
def tr(x):
    with Path(x).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
base=jr(V/'packages/0079/producer-candidate.json');candidate=jr(J/'packages/0079/producer-candidate.json');remaining=jr(J/'packages/0079/remaining-fields.json')
newrows=tr(J/'packages/0079/row-diff.tsv');oldrows=tr(V/'candidate/nomenclature/rendering-candidates.tsv')
if len(newrows)!=1 or newrows[0]['rendering_id']!='REND-003601' or newrows[0]['status']!='proposed':raise RuntimeError('row diff is not the expected one-row proposal')
renderings=oldrows+newrows
def cand_or_formal(rel):
    q=V/'candidate'/rel
    return tr(q if q.exists() else R/'data'/rel)
owners={x['item_id']:x for x in tr(V/'candidate/nomenclature/items.tsv')}
tables={k:cand_or_formal(Path('nomenclature')/(k+'.tsv')) for k in ['forms','chinese-origins','name-analysis','english-precedents','dossiers']};tables['rendering-candidates']=renderings
tb={k:tr(V/'candidate/termbase'/(k+'.tsv')) for k in ['entities','terms','aliases','term-variants','relations']}
sources={x['source_id']:x for x in tr(V/'candidate/research/sources.tsv')}
ids=[x['item_id'] for x in candidate['item_records']]
item_hashes={i:p.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb) for i in ids}
batch_hash=p.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
if batch_hash!=candidate['subject_sha256']:raise RuntimeError('candidate standard subject mismatch')
for rec in candidate['item_records']:
    if rec['item_subject_sha256']!=item_hashes[rec['item_id']]:raise RuntimeError('item subject mismatch '+rec['item_id'])
if [i for i in ids if item_hashes[i]!=next(x['item_subject_sha256'] for x in base['item_records'] if x['item_id']==i)]!=['NOM-000053']:raise RuntimeError('unexpected changed item set')
formal_dossiers=tr(R/'data/nomenclature/dossiers.tsv')
members=p.m3_n2n4_batches(owners,formal_dossiers)
seven=next((x['item_ids'] for x in members if x['batch_id']=='M3-N2N4-0079'),[])
if seven and set(seven)!=set(ids):raise RuntimeError('unexpected partial formal package membership')
vlocks=jr(V/'handoff-locks.json');nlocks=jr(N/'handoff-locks.json')
snapshot=R/'data/editorial/m2-chinese-nomenclature-snapshot.json'
if h(snapshot)!=vlocks['current_m2_snapshot_sha256']:raise RuntimeError('M2 snapshot hash mismatch')
route=N/'derived-use-routing.jsonl';routesha=h(route);routecount=len(route.read_text(encoding='utf-8').splitlines())
if routesha!=base['whole_book_use_summary']['route_sha256']:raise RuntimeError('usage route hash mismatch')
if vlocks['current_m2_chinese_projection_sha256']!='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C':raise RuntimeError('M2 projection mismatch')
def num(s):
    try:return int(s.rsplit('-',1)[1])
    except:return None
def used(path,field,lo,hi):return [x[field] for x in tr(path) if x.get(field) and num(x[field]) is not None and lo<=num(x[field])<=hi]
range_specs=[('ENPR',1801,2300,R/'data/nomenclature/english-precedents.tsv',V/'candidate/nomenclature/english-precedents.tsv','precedent_id'),('REND',3601,4100,R/'data/nomenclature/rendering-candidates.tsv',V/'candidate/nomenclature/rendering-candidates.tsv','rendering_id'),('TERM',801,1000,R/'data/termbase/terms.tsv',V/'candidate/termbase/terms.tsv','term_id'),('ENT',801,850,R/'data/termbase/entities.tsv',V/'candidate/termbase/entities.tsv','entity_id')]
range_results=[]
for name,lo,hi,a,b,col in range_specs:
    fa=used(a,col,lo,hi);vb=used(b,col,lo,hi)
    if fa or vb:raise RuntimeError(f'ID range collision {name}: {fa[:2]} {vb[:2]}')
    range_results.append({'prefix':name,'range':[lo,hi],'formal_occupied':0,'v_candidate_occupied':0})
du=used(R/'data/nomenclature/dossiers.tsv','dossier_id',8101,8300)
if du:raise RuntimeError('DOS range collision')
range_results.append({'prefix':'DOS','range':[8101,8300],'formal_occupied':0,'v_candidate_occupied':0})
missing_sources=[x['source_id_alias'] for x in remaining['source_registry_gaps']]
if any(re.fullmatch(r'SRC-[A-Z0-9-]+',s) for s in missing_sources):raise RuntimeError('source alias expected to be unresolved')
standard={
 'schema_version':1,'status':'projection checks passed; not full M3 QA or acceptance',
 'm2_binding':{'snapshot_sha256':h(snapshot),'chinese_projection_sha256':vlocks['current_m2_chinese_projection_sha256'],'source_critical_sha256':candidate['current_m2_binding']['source_critical_sha256'],'frozen_v_gate':vlocks['current_m2_gate'],'gate_called_in_this_job':False,'method':'reuse the exact v proof for unchanged D82B/F0CA/B571; no M2 proof recreated'},
 'standard_functions':{'functions_called':['nomenclature_item_subject_sha256','m3_n2n4_batch_subject_sha256','m3_n2n4_batches'],'baseline_subject_sha256':base['subject_sha256'],'projected_subject_sha256':batch_hash,'projected_item_subject_sha256':item_hashes,'changed_item_ids':['NOM-000053'],'locked_candidate_item_count':len(ids),'formal_package_membership_count':len(seven),'formal_0079_package_installed':bool(seven),'input_manifest_sha256_preserved':candidate['input_manifest_sha256']},
 'id_ranges':range_results,'new_id':{'rendering_id':'REND-003601','item_id':'NOM-000053','status':'proposed'},
 'row_validation':{'row_count':len(newrows),'strategy_controlled':newrows[0]['strategy'] in p.NOMENCLATURE_RENDERING_STRATEGIES,'status_valid':newrows[0]['status']=='proposed','old_REND_000135_remains_rejected':next(x for x in renderings if x['rendering_id']=='REND-000135')['status']=='rejected','unfilled_fields':remaining['NOM-000053_remaining_fields']['missing_fields'],'no_existing_row_changed':True},
 'source_validation':{'unresolved_aliases':missing_sources,'source_rows_added':0,'reason':'N2E-* aliases fail the standard SRC-[A-Z0-9-]+ source_id contract; no reviewed canonical alias mapping is locked.','external_browsing':False},
 'owner_validation':{'blank_count':len(remaining['canonical_owner_blanks']),'owner_ids_assigned':0},'coverage':remaining['counts'],
 'nonclaims':['No formal M3 acceptance, accepted rendering, receipt, formal table write, full M3 QA, or M3 assembly.','No package 0078/0080 changes.','No M4, TP5, pilot, full translation, publication, or push.']
}
(J/'standard-checks.json').write_text(json.dumps(standard,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
files=[
(V/'handoff-locks.json','frozen v lock'),(V/'packages/0079/producer-candidate.json','frozen v 0079 candidate'),(V/'projection-gaps.json','frozen v gap inventory'),(V/'standard-function-checks.json','frozen v standard checks'),(V/'source-version-impact.json','frozen v source binding'),(V/'owner-projection-inventory.jsonl','frozen owner inventory'),
(V/'candidate/nomenclature/items.tsv','subject: items'),(V/'candidate/nomenclature/forms.tsv','subject: forms'),(V/'candidate/nomenclature/chinese-origins.tsv','subject: Chinese origins'),(V/'candidate/nomenclature/name-analysis.tsv','subject: name analysis'),(V/'candidate/nomenclature/english-precedents.tsv','subject: English precedents'),(V/'candidate/nomenclature/rendering-candidates.tsv','subject: existing rendering candidates'),
(V/'candidate/termbase/entities.tsv','subject: entities'),(V/'candidate/termbase/terms.tsv','subject: terms'),(V/'candidate/termbase/aliases.tsv','subject: aliases'),(V/'candidate/termbase/term-variants.tsv','subject: term variants'),(V/'candidate/termbase/relations.tsv','subject: relations'),(V/'candidate/research/sources.tsv','subject: source metadata'),
(R/'data/nomenclature/dossiers.tsv','active 0079 membership and DOS collisions'),(R/'data/nomenclature/rendering-candidates.tsv','formal REND collision check'),(R/'data/nomenclature/english-precedents.tsv','formal ENPR collision check'),(R/'data/termbase/terms.tsv','formal TERM collision check'),(R/'data/termbase/entities.tsv','formal ENT collision check'),(R/'data/editorial/m2-chinese-nomenclature-snapshot.json','accepted M2 binding'),
(N/'handoff-locks.json','locked P/C/A lineage'),(N/'item-choices.jsonl','94 choices and comparisons'),(N/'derived-use-routing.jsonl','whole-book usage routes'),(N/'representation.md','six-test inheritance and 14 forms'),(R/'build/cli-construction/m3-bounded-literary-counters-20261007-i/job-01/source-limits.md','reviewed source limits'),(R/'data/nomenclature/schema.md','M3 schema'),(R/'data/governance/schema.md','receipt and identity contract'),(R/'scripts/novel_pipeline.py','standard hash and source ID functions'),(R/'AGENTS.md','workspace rules')]
input_locks=[];seen=set()
for path,role in files:
    rel=path.relative_to(R).as_posix()
    if rel not in seen:seen.add(rel);input_locks.append({'path':rel,'sha256':h(path),'role':role})
chains=nlocks['decision_chains_by_scope'];lineage={}
for key in ['original_0079_chain','D_current_chain','J_exact_override_chain']:
    x=chains[key];lineage[key]={k:x.get(k) for k in ['scope','producer','decisions','counter_reviewer','adjudicator','selector'] if k in x}
outputs=[J/'projection.md',J/'packages/0079/row-diff.tsv',J/'packages/0079/producer-candidate.json',J/'packages/0079/remaining-fields.json',J/'standard-checks.json']
handoff={'schema_version':1,'artifact':'M3-N2N4-0079 existing-fields projection candidate','job_directory':str(J),'role':'mechanical projection only; not literary P/C/A; no receipt signed','status':'job-local draft locked for review; not accepted','scope':{'package_id':'M3-N2N4-0079','items':94,'forms':14,'route_rows':routecount},'current_binding':{'M1':'B571','source_critical_sha256':candidate['current_m2_binding']['source_critical_sha256'],'m2_snapshot_sha256':h(snapshot),'m2_chinese_projection_sha256':vlocks['current_m2_chinese_projection_sha256'],'route_sha256':routesha,'m2_gate_reused':True,'m2_gate_called_this_job':False},'upstream_locks':{'v_handoff_sha256':h(V/'handoff-locks.json'),'v_0079_candidate_sha256':h(V/'packages/0079/producer-candidate.json'),'v_gaps_sha256':h(V/'projection-gaps.json'),'n_handoff_sha256':h(N/'handoff-locks.json'),'n_choices_sha256':h(N/'item-choices.jsonl'),'n_routes_sha256':h(N/'derived-use-routing.jsonl')},'literary_lineage':{'source_handoff':'build/cli-construction/m3-reviewed-representation-20261007-n/job-02/handoff-locks.json','locked_chains':lineage,'lineage_is_provenance_not_receipt_or_acceptance':True},'projection':{'existing_exact_rows':9,'new_proposed_rows':1,'selected_English_without_complete_row':84,'source_rows_added':0,'owner_assignments':0,'new_rendering_id':'REND-003601','baseline_batch_subject_sha256':base['subject_sha256'],'projected_batch_subject_sha256':batch_hash,'input_manifest_sha256':candidate['input_manifest_sha256']},'id_range_checks':range_results,'input_artifacts':input_locks,'outputs':[{'path':x.relative_to(J).as_posix(),'sha256':h(x),'bytes':x.stat().st_size} for x in outputs],'nonclaims':standard['nonclaims'],'self_hash_policy':'This handoff-locks.json does not self-hash. Host-maintained prompt.txt, request.json, stdout.jsonl, stderr.log and result.md were not modified. No task identity was serialized; current identity remains the host thread.started record.'}
(J/'handoff-locks.json').write_text(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'projected_subject':batch_hash,'output_hashes':{x.relative_to(J).as_posix():h(x) for x in outputs+[J/'handoff-locks.json']}},ensure_ascii=False,indent=2))
