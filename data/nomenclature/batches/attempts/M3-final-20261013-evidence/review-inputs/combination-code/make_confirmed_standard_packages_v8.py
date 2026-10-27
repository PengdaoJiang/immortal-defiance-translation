"""One real current guard per synchronous preparation, then exact pure manifests.

Uses the real guard read-set observer, but mints no pipeline reuse proof and
changes no pipeline function. All observed dependencies must remain unchanged.
"""
from __future__ import annotations
import argparse,copy,json,shutil,sys
from collections import defaultdict
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify
from make_standard_packages import extract_dependencies,SCOPES,PRODUCERS,TARGET

ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
ARCHIVE=WORK/'evidence-archive-v7';USE=WORK/'use-association-v1';TASK='/root/m3_final_combination_astra'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--candidate',required=True);ap.add_argument('--candidate-lock',required=True);ap.add_argument('--packages',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
    source=WORK/a.candidate;dest=source/'candidate-root';out=WORK/a.output
    assert not out.exists()
    candidate_lock=verify(source/'output-locks.json',a.candidate_lock)
    assert sha(ARCHIVE/'output-locks.json')=='C43546AD73F24AA90B73F7F9CD4E328CB688A9DC6853C3043CBCE6FBFC41C869'
    sys.path.insert(0,str(ROOT/'scripts'));import novel_pipeline as np
    from m3_m2_validation_reuse import M3M2GuardReadSet,assert_m3_m2_guard_dependencies_unchanged
    assert sha(ROOT/'scripts/novel_pipeline.py')=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
    code_paths=[ROOT/'scripts'/name for name in ('novel_pipeline.py','pipeline_governance.py','m2_recall_projection.py','m2_recovery_successor.py','m3_m2_validation_reuse.py')]
    code_paths=[p for p in code_paths if p.is_file()]
    before_locks={rel(p):sha(p) for p in code_paths+[np.M2_NOMENCLATURE_SNAPSHOT_PATH,ROOT/'data/governance/task-receipts.tsv',ROOT/'data/editorial/gates.json'] if p.is_file()}
    tables={name:tsv(dest/'nomenclature'/f'{name}.tsv') for name in np.NOMENCLATURE_TABLE_SCHEMAS}
    owners={r['item_id']:r for r in tables['items']};tb={name:tsv(dest/'termbase'/f'{name}.tsv') for name in np.TERMBASE_TABLE_SCHEMAS}
    sources={r['source_id']:r for r in tsv(dest/'research/sources.tsv')};selections={r['item_id']:r for r in tsv(dest/'nomenclature/english-main-selections.tsv')}
    membership={r['item_id']:r for r in tsv(dest/'materialization/m3-package-membership-after-reservations.tsv')};package_by_item={i:r['package'] for i,r in membership.items()}
    packages=list(dict.fromkeys(a.packages.split(',')));assert set(packages)<=set(package_by_item.values())
    formal_tables={name:tsv(ROOT/'data/nomenclature'/f'{name}.tsv') for name in ('items','forms','chinese-origins','name-analysis')};formal_owners={r['item_id']:r for r in formal_tables['items']}
    ids_by_package={p:sorted(i for i,x in package_by_item.items() if x==p) for p in packages}
    all_ids=sorted(i for p in packages for i in ids_by_package[p]);m2_hashes={}
    for item in all_ids:
        proposed=np.nomenclature_item_subject_sha256(item,'M2',item_owners=owners,tables=tables)
        actual=np.nomenclature_item_subject_sha256(item,'M2',item_owners=formal_owners,tables=formal_tables)
        assert proposed==actual,(item,'candidate M2 fingerprint differs from formal accepted base')
        m2_hashes[item]=proposed
    # The first result has a genuine current M1/M2 guard from the public function.
    first=packages[0];first_batch='M3-N2N4-20261011-'+first.upper()
    reads=M3M2GuardReadSet()
    print('Running one current formal guard for '+first_batch,flush=True)
    with reads:
        real_input_hash=np.m3_n2n4_batch_input_manifest_sha256(first_batch,ids_by_package[first],item_owners=owners,tables=tables)
    binding=reads.freeze()
    assert all(sha(ROOT/p)==h for p,h in before_locks.items())
    snapshot=js(np.M2_NOMENCLATURE_SNAPSHOT_PATH)
    def manifest(p):
        return {'schema_version':1,'stage':'M3','batch_id':'M3-N2N4-20261011-'+p.upper(),'m2_snapshot_sha256':sha(np.M2_NOMENCLATURE_SNAPSHOT_PATH),'m2_chinese_projection_sha256':snapshot['chinese_projection_sha256'],'item_inputs':[{'item_id':i,'m2_item_subject_sha256':m2_hashes[i]} for i in ids_by_package[p]]}
    assert np.canonical_payload_sha256(manifest(first))==real_input_hash
    rows=jl(dest/'materialization/current-use-payloads.jsonl');index=jl(dest/'materialization/source-association-index.jsonl');assert len(rows)==len(index)==43723
    deps=defaultdict(list)
    for n,(r,x) in enumerate(zip(rows,index),1):
        for edge in extract_dependencies(r):
            assert edge['item_id'] in package_by_item
            edge.update(aggregate_line_1_based=n,source_key_sha256=x['source_key_sha256'],target_package=package_by_item[edge['item_id']]);deps[n].append(edge)
    out.mkdir(parents=True)
    if (source/'installation-root').is_dir():shutil.copytree(source/'installation-root',out/'installation-root',dirs_exist_ok=True)
    common=out/'installation-root'/TARGET/'actual-use';common.mkdir(parents=True,exist_ok=True)
    for p in (USE/'raw').iterdir():
        if p.is_file():shutil.copyfile(p,common/p.name)
    savejl(common/'explicit-cross-package-dependency-edges.jsonl',[x for group in deps.values() for x in group])
    rbi=defaultdict(list);nbi=defaultdict(list);pbi=defaultdict(list)
    for r in tables['rendering-candidates']:rbi[r['item_id']].append(r)
    for r in tables['name-analysis']:nbi[r['item_id']].append(r)
    for r in tables['english-precedents']:pbi[r['item_id']].append(r)
    conditions={r['item_id']:r for r in jl(dest/'materialization/conditional-forms-and-local-limits.jsonl')};reserved=tsv(source/'receipt-id-reservations.tsv')
    archive_index=ARCHIVE/'installation-root'/TARGET/'archive-index-v6.json';reports=[]
    extra=jl(dest/'materialization/additional-current-use-projections.jsonl')
    handoffs=jl(dest/'materialization/exact-scope-P-handoffs.jsonl')
    package_carriers=jl(dest/'materialization/places-package-condition-carriers.jsonl')
    form_constructions=jl(dest/'materialization/additional-current-form-constructions.jsonl')
    prfile=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/final-standard-check-20261013/promotion-representation-deltas.jsonl'
    assert sha(prfile)=='47D276D650FF1BB83BEB0CAFBA954863769F30DCB44721377AF84CF99F0D121D'
    promotion_representations={r['item_id']:r['after'] for r in jl(prfile)}
    corefile=ROOT/'build/native-construction/m3-p-species-artifacts-20261013/nom138-representation-20261013/conditional-carrier-addition.jsonl'
    verify(corefile.parent/'output-locks.json','59F0E2CE809B49C0B1C8B690912C25C73715C8B6CC00A38CB0818003D548088D')
    core=jl(corefile);assert len(core)==1 and core[0]['item_id']=='NOM-000138'
    assert conditions['NOM-000138']==core[0]
    handoff_by_item={r['item_id']:r for r in handoffs}
    n2_by_item=defaultdict(list)
    for r in jl(dest/'materialization/N2-pinyin-source-dispositions.jsonl'):n2_by_item[r['item_id']].append(r)
    current_clarifications=jl(dest/'materialization/current-scope-clarifications.jsonl')
    shared_components=jl(dest/'materialization/organizations-shared-exact-use-components.jsonl')
    priorities=js(dest/'materialization/current-P-priority-requirements.json')
    savejl(common/'additional-current-use-projections.jsonl',extra)
    for package in packages:
        ids=ids_by_package[package];idset=set(ids);batch='M3-N2N4-20261011-'+package.upper();scope=next(s for s,ps in SCOPES.items() if package in ps)
        base=f'data/nomenclature/batches/attempts/{batch}.final-20261013';folder=out/'installation-root'/base;folder.mkdir(parents=True)
        uses=[];ubi=defaultdict(list);dbi=defaultdict(list)
        for n,(r,x) in enumerate(zip(rows,index),1):
            localdeps=[d for d in deps[n] if d['target_package']==package]
            if package not in x['packages'] and not localdeps:continue
            uses.append({'association':x,'explicit_dependency_edges':deps[n],'current_projection':r,'raw_source':{'formal_target_path':TARGET+'/actual-use/actual-use-payloads.jsonl','aggregate_line_1_based':n,'raw_record_sha256':x['raw_record_sha256']},'current_scope_roles':([] if package not in x['packages'] else ['existing-structural-or-original-package-route'])+(['explicit-dependency-only-or-additional-interface'] if localdeps else [])})
            for item in set(x['linked_item_ids'])&idset:ubi[item].append(x['source_key_sha256'])
            for d in localdeps:dbi[d['item_id']].append({'source_key_sha256':x['source_key_sha256'],'json_pointer':d['json_pointer'],'edge_type':d['edge_type']})
        savejl(folder/'actual-use-current.jsonl',uses)
        localextra=[r for r in extra if package in r['packages']]
        savejl(folder/'additional-current-use-projections.jsonl',localextra)
        savejl(folder/'shared-additional-source-records.jsonl',[r for r in extra if not r['packages']])
        package_handoffs=[r for r in handoffs if r['package']==package]
        savejl(folder/'exact-P-scope-handoffs.jsonl',package_handoffs)
        savejl(folder/'current-original-P-operations.jsonl',[{'item_id':h['item_id'],'operations':h.get('current_original_P_operations',[]),'scope_clarification':h.get('current_scope_clarification'),'effective_priority':h.get('current_effective_priority')} for h in package_handoffs if h.get('current_original_P_operations') or h.get('current_scope_clarification')])
        savejl(folder/'current-scope-clarifications.jsonl',[r for r in current_clarifications if r['item_id'] in idset])
        savejl(folder/'N2-pinyin-source-dispositions.jsonl',[r for i in ids for r in n2_by_item[i]])
        savejl(folder/'shared-root-use-components.jsonl',shared_components if package=='organizations' else [])
        savejl(folder/'complete-package-condition-carriers.jsonl',[r for r in package_carriers if r['package']==package])
        savejl(folder/'exact-current-form-constructions.jsonl',[r for r in form_constructions if r['item_id'] in idset])
        savejl(folder/'shared-package-bounded-records.jsonl',[{'association':x,'current_projection':rows[x['aggregate_line_1_based']-1]} for x in index if 'shared' in x['packages']])
        savejl(folder/'conditional-forms-and-local-limits.jsonl',[conditions[i] for i in ids if i in conditions])
        input_doc=manifest(package);input_hash=np.canonical_payload_sha256(input_doc);save(folder/'input-manifest.json',input_doc)
        items=[]
        for i in ids:
            selected=[r for r in rbi[i] if r['status']=='approved'];assert len(selected)==1 and selected[0]['rendering_id']==selections[i]['rendering_id'],i
            source_ids={r['source_id'] for r in pbi[i] if r.get('source_id')}
            items.append({'item_id':i,'m2_item_subject_sha256':m2_hashes[i],'item_subject_sha256':np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb),'selected_rendering_id':selected[0]['rendering_id'],'n2_correspondence':({'disposition':'proper-name-pinyin-route','source_ids':sorted({s for r in n2_by_item[i] for s in r['retain_source_ids']}),'source_applications':n2_by_item[i],'source_qualification_boundary':'Chinese institutional orthographic standard, not attested professional English full-name correspondence. Existing ENPR and source metadata preserved; historical access only.'} if n2_by_item[i] else None),'n3_rendering_design':{'candidate_ids':[r['rendering_id'] for r in rbi[i]],'selected_rendering_id':selected[0]['rendering_id']},'n4_system_review':{'canonical_owner_id':owners[i]['canonical_owner_id'],'canonical_rendering':selected[0]['english_form'],**({'promotion_representation':promotion_representations[i]} if i in promotion_representations else {})},'exact_current_projection':{'item':owners[i],'selection':selections[i],'rendering_candidates':rbi[i],'name_analysis':nbi[i],'promotion':np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb),'english_precedents':pbi[i],'linked_sources':[sources[s] for s in sorted(source_ids)]},'effective_inherited_literary_chain':({'historical_predecessor':membership[i],'current_original_P_operations':handoff_by_item[i].get('current_original_P_operations',[]),'current_effective_priority':priorities.get(i),'historical_authority_is_not_signature_for_current_bytes':True} if handoff_by_item.get(i,{}).get('current_original_P_operations') else membership[i]),'actual_uses':{'source_key_sha256s':ubi[i],'explicit_dependency_edges':dbi[i],'counts_are_aggregate_records_not_unique_occurrences':True,'current_use_asset':base+'/actual-use-current.jsonl','conditional_carrier':conditions.get(i),'additional_source_key_sha256s':[r['source_key_sha256'] for r in localextra if i in r['linked_item_ids']],'additional_current_source_asset':base+'/additional-current-use-projections.jsonl','exact_scope_handoff_asset':base+'/exact-P-scope-handoffs.jsonl','shared_additional_asset':base+'/shared-additional-source-records.jsonl','shared_root_interface_source_keys':[r['source_key_sha256'] for r in localextra if i in r.get('interface_related_item_ids',[])],'shared_root_interface_rule':'Related-item interface is not direct per-anchor ownership or a naming-use assignment','shared_root_component_asset':base+'/shared-root-use-components.jsonl','complete_package_condition_asset':base+'/complete-package-condition-carriers.jsonl','shared_record_asset':base+'/shared-package-bounded-records.jsonl','scope_limit':'An empty structural item index is not absence of use; full inherited P/C/A policies and source-bounded material remain attached.'}})
        subject=np.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
        assets=[{'formal_target_path':p.relative_to(out/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())]
        supplements=[{'formal_target_path':p.relative_to(out/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted((out/'installation-root'/TARGET/'lifecycle-successor-clarification').glob('*')) if p.is_file()]
        doc={'schema_version':1,'dossier_type':'m3-n2-n4-naming-batch','stage':'M3','batch_id':batch,'input_manifest_sha256':input_hash,'subject_sha256':subject,'item_records':items,'candidate_state':'standard P confirmation candidate; not signed, accepted or installed','mechanical_preparation':{'task_id':TASK,'literary_authorship':False,'intended_actual_producer_task_id':PRODUCERS[scope],'final_producer_confirmed':False},'input_manifest':{'formal_target_path':base+'/input-manifest.json','canonical_payload_sha256':input_hash,'file_sha256':sha(folder/'input-manifest.json')},'attachments':assets,'complete_literary_evidence_archive':{'formal_target_path':TARGET+'/archive-index-v6.json','candidate_local_path':rel(archive_index),'sha256':sha(archive_index),'outcome':'candidate exact-byte archive with effective P/C/A dependencies; no claim of new literary review; historical path notices retained in index'},'same_P_lifecycle_supplement':supplements if scope=='species-artifacts' else [],'reserved_receipts_only':[r for r in reserved if r['batch_id']==batch],'limits':'Optional analytical fields are not fabricated; exact attached historical and current P evidence carries literary reasoning. Candidate approved means proposed subject, not acceptance.'}
        assert np.M3_N2N4_PRODUCER_REQUIRED_KEYS<=doc.keys()
        path=out/'installation-root'/f'{base}.producer.json';save(path,doc)
        assert_m3_m2_guard_dependencies_unchanged(binding)
        assert all(sha(ROOT/p)==h for p,h in before_locks.items())
        plock=out/f'{batch}.output-locks.json';save(plock,{'status':'exact same-P confirmation candidate','mechanical_task_id':TASK,'batch_id':batch,'candidate_root_output_lock_sha256':a.candidate_lock,'files':[{'path':rel(p),'formal_target_path':p.relative_to(out/'installation-root').as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())+[path]]})
        report={'batch_id':batch,'scope':scope,'members':len(ids),'input_manifest_sha256':input_hash,'subject_sha256':subject,'package_lock':rel(plock),'package_lock_sha256':sha(plock),'current_aggregate_records':len(uses),'additional_current_source_records':len(localextra),'producer_confirmed':False};reports.append(report);print(json.dumps(report,ensure_ascii=False),flush=True)
    assert_m3_m2_guard_dependencies_unchanged(binding)
    assert all(sha(ROOT/p)==h for p,h in before_locks.items())
    # Verify the locked candidate again immediately before closing this synchronous preparation.
    verify(source/'output-locks.json',a.candidate_lock)
    save(out/'guard-and-input-binding.json',{'mechanical_task_id':TASK,'guard_mode':'first public m3_n2n4_batch_input_manifest_sha256 performed real formal guard; remaining canonical projections in same synchronous call, no proof minted and no cross-call cache','first_batch':first_batch,'actual_first_function_return':real_input_hash,'first_pure_projection_equal':True,'before_and_after_locks':before_locks,'actual_guard_observed_path_count':len(binding.dependencies),'actual_guard_glob_count':len(binding.glob_memberships),'observed_dependencies_unchanged':True,'all_candidate_M2_item_subjects_match_formal':len(all_ids),'candidate_output_lock_sha256':a.candidate_lock,'script_sha256':sha(Path(__file__))})
    save(out/'qa.json',{'status':'standard P candidates, not signed or accepted','packages':reports})
    save(out/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(out.rglob('*')) if p.is_file()]})
    print(json.dumps({'output':rel(out),'output_lock_sha256':sha(out/'output-locks.json')},ensure_ascii=False),flush=True)
if __name__=='__main__':main()




