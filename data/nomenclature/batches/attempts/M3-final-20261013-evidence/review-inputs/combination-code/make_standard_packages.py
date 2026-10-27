"""Prepare exact standard M3 producer-candidate dossiers using pipeline contracts.

No receipt is minted and no literary identity is asserted by this materializer.
The real scoped P confirms these exact bytes before its actual final production.
"""
from __future__ import annotations
import argparse
import csv
import json
import shutil
import sys
from collections import defaultdict
from pathlib import Path
from prepare_use_association import sha, sha_bytes, js, jl, tsv, save, savejl, rel, verify

ROOT=Path(__file__).resolve().parents[3]
WORK=Path(__file__).resolve().parent
USE=WORK/'use-association-v1'
ARCHIVE=WORK/'evidence-archive-v1'
TASK='/root/m3_final_combination_astra'
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
SCOPES={'culture-techniques':{'allusions','culture','other','techniques'},'species-artifacts':{'0079','abilities','artifacts','species'},'names-titles':{'persons','titles','organizations','0080'},'places-materials':{'0078','places','formations','materials','measures','wanglin'}}
PRODUCERS={'culture-techniques':'/root/m3_p_culture_techniques','species-artifacts':'/root/m3_p_species_artifacts','names-titles':'/root/m3_p_names_titles','places-materials':'/root/m3_p_places_materials'}

def extract_dependencies(value,pointer=''):
    edges=[]
    if isinstance(value,dict):
        for k,v in value.items():
            p=pointer+'/'+k.replace('~','~0').replace('/','~1')
            if k=='cross_package_dependencies':
                assert isinstance(v,list),(p,v)
                for i,x in enumerate(v):
                    assert isinstance(x,str) and x.startswith('NOM-'),(p,x)
                    edges.append({'item_id':x,'json_pointer':p+'/'+str(i),'edge_type':'explicit-cross-package-dependency-not-owner-or-direct-use'})
            else:edges.extend(extract_dependencies(v,p))
    elif isinstance(value,list):
        for i,v in enumerate(value):edges.extend(extract_dependencies(v,pointer+'/'+str(i)))
    return edges

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--candidate',required=True);ap.add_argument('--candidate-lock',required=True);ap.add_argument('--packages',required=True);ap.add_argument('--output',required=True);args=ap.parse_args()
    source=WORK/args.candidate;dest=source/'candidate-root';out=WORK/args.output
    assert not out.exists()
    requested=set(args.packages.split(','))
    lock=verify(source/'output-locks.json',args.candidate_lock)
    archive_lock=verify(ARCHIVE/'output-locks.json','CED986D62897936FC81FE8051A02ED55EC8567E0BA8A8AD2F0273DC84293BDD4')
    sys.path.insert(0,str(ROOT/'scripts'));import novel_pipeline as np
    assert sha(ROOT/'scripts/novel_pipeline.py')=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
    tables={name:tsv(dest/'nomenclature'/f'{name}.tsv') for name in np.NOMENCLATURE_TABLE_SCHEMAS}
    owners={r['item_id']:r for r in tables['items']}
    tb={name:tsv(dest/'termbase'/f'{name}.tsv') for name in np.TERMBASE_TABLE_SCHEMAS}
    sources={r['source_id']:r for r in tsv(dest/'research/sources.tsv')}
    selections={r['item_id']:r for r in tsv(dest/'nomenclature/english-main-selections.tsv')}
    members=tsv(dest/'materialization/m3-package-membership-after-reservations.tsv')
    package_by_item={r['item_id']:r['package'] for r in members};membership={r['item_id']:r for r in members}
    batch_by_package={p:'M3-N2N4-20261011-'+p.upper() for p in set(package_by_item.values())}
    assert requested<=set(batch_by_package)
    reservations=tsv(source/'receipt-id-reservations.tsv')
    rows=jl(dest/'materialization/current-use-payloads.jsonl')
    index=jl(dest/'materialization/source-association-index.jsonl')
    assert len(rows)==len(index)==43723
    dependencies=[]
    for n,(record,link) in enumerate(zip(rows,index),1):
        edges=extract_dependencies(record)
        for edge in edges:
            assert edge['item_id'] in package_by_item,(n,edge)
            edge.update(aggregate_line_1_based=n,source_key_sha256=link['source_key_sha256'],target_package=package_by_item[edge['item_id']])
            dependencies.append(edge)
    deps_by_line=defaultdict(list)
    for edge in dependencies:deps_by_line[edge['aggregate_line_1_based']].append(edge)
    out.mkdir(parents=True)
    if (source/'installation-root').is_dir():shutil.copytree(source/'installation-root',out/'installation-root',dirs_exist_ok=True)
    raw_target=out/'installation-root'/TARGET/'actual-use'
    raw_target.mkdir(parents=True)
    for src in (USE/'raw').iterdir():
        if src.is_file():shutil.copyfile(src,raw_target/src.name)
    savejl(raw_target/'explicit-cross-package-dependency-edges.jsonl',dependencies)
    save(out/'input-locks.json',{'mechanical_task_id':TASK,'candidate_lock':lock,'archive_lock':archive_lock,'pipeline_sha256':sha(ROOT/'scripts/novel_pipeline.py'),'script_sha256':sha(Path(__file__))})
    archive_index_path=ARCHIVE/'installation-root'/TARGET/'archive-index.json'
    reports=[]
    renderings_by_item=defaultdict(list);names_by_item=defaultdict(list);precedents_by_item=defaultdict(list)
    for r in tables['rendering-candidates']:renderings_by_item[r['item_id']].append(r)
    for r in tables['name-analysis']:names_by_item[r['item_id']].append(r)
    for r in tables['english-precedents']:precedents_by_item[r['item_id']].append(r)
    conditions={r['item_id']:r for r in jl(dest/'materialization/conditional-forms-and-local-limits.jsonl')}
    for package in sorted(requested):
        batch=batch_by_package[package];ids=sorted(i for i,p in package_by_item.items() if p==package)
        scope=next(s for s,packages in SCOPES.items() if package in packages)
        base=f'data/nomenclature/batches/attempts/{batch}.final-20261013'
        folder=out/'installation-root'/base;folder.mkdir(parents=True)
        package_uses=[];use_by_item=defaultdict(list);dependency_by_item=defaultdict(list)
        for n,(record,link) in enumerate(zip(rows,index),1):
            dep=[d for d in deps_by_line[n] if d['target_package']==package]
            if package not in link['packages'] and not dep:continue
            u={'association':link,'explicit_dependency_edges':deps_by_line[n],'current_projection':record,'raw_source':{'formal_target_path':TARGET+'/actual-use/actual-use-payloads.jsonl','aggregate_line_1_based':n,'raw_record_sha256':link['raw_record_sha256']},'current_scope_roles':([] if package not in link['packages'] else ['existing-structural-or-original-package-route'])+(['explicit-dependency-only-or-additional-interface'] if dep else [])}
            package_uses.append(u)
            for item in link['linked_item_ids']:
                if item in ids:use_by_item[item].append(link['source_key_sha256'])
            for edge in dep:dependency_by_item[edge['item_id']].append({'source_key_sha256':link['source_key_sha256'],'json_pointer':edge['json_pointer'],'edge_type':edge['edge_type']})
        savejl(folder/'actual-use-current.jsonl',package_uses)
        shared=[{'association':link,'current_projection':rows[link['aggregate_line_1_based']-1]} for link in index if 'shared' in link['packages']]
        savejl(folder/'shared-package-bounded-records.jsonl',shared)
        savejl(folder/'conditional-forms-and-local-limits.jsonl',[conditions[i] for i in ids if i in conditions])
        asset_refs=[{'formal_target_path':base+'/'+p.name,'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir()) if p.is_file()]
        # This public pipeline function invokes the real formal M1/M2 guard.
        # It is called anew per package; no minted/cross-call proof or fake cache.
        print('Computing current formal M2-bound manifest for '+batch,flush=True)
        input_hash=np.m3_n2n4_batch_input_manifest_sha256(batch,ids,item_owners=owners,tables=tables)
        snapshot=js(np.M2_NOMENCLATURE_SNAPSHOT_PATH)
        input_doc={'schema_version':1,'stage':'M3','batch_id':batch,'m2_snapshot_sha256':sha(np.M2_NOMENCLATURE_SNAPSHOT_PATH),'m2_chinese_projection_sha256':snapshot['chinese_projection_sha256'],'item_inputs':[{'item_id':i,'m2_item_subject_sha256':np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)} for i in ids]}
        assert np.canonical_payload_sha256(input_doc)==input_hash
        save(folder/'input-manifest.json',input_doc)
        item_records=[]
        for item in ids:
            selected=[r for r in renderings_by_item[item] if r['status']=='approved']
            assert len(selected)==1,(item,[r['rendering_id'] for r in selected])
            assert selected[0]['rendering_id']==selections[item]['rendering_id']
            pids={r['source_id'] for r in precedents_by_item[item] if r.get('source_id')}
            item_records.append({'item_id':item,'m2_item_subject_sha256':np.nomenclature_item_subject_sha256(item,'M2',item_owners=owners,tables=tables),'item_subject_sha256':np.nomenclature_item_subject_sha256(item,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb),'selected_rendering_id':selected[0]['rendering_id'],'n2_correspondence':None,'n3_rendering_design':{'candidate_ids':[r['rendering_id'] for r in renderings_by_item[item]],'selected_rendering_id':selected[0]['rendering_id']},'n4_system_review':{'canonical_owner_id':owners[item]['canonical_owner_id'],'canonical_rendering':selected[0]['english_form']},'exact_current_projection':{'item':owners[item],'selection':selections[item],'rendering_candidates':renderings_by_item[item],'name_analysis':names_by_item[item],'promotion':np.m3_item_promotion_projection(item,item_owners=owners,termbase_tables=tb),'english_precedents':precedents_by_item[item],'linked_sources':[sources[s] for s in sorted(pids)]},'effective_inherited_literary_chain':membership[item],'actual_uses':{'source_key_sha256s':use_by_item[item],'explicit_dependency_edges':dependency_by_item[item],'counts_are_aggregate_records_not_unique_occurrences':True,'current_use_asset':base+'/actual-use-current.jsonl','conditional_carrier':conditions.get(item),'shared_record_asset':base+'/shared-package-bounded-records.jsonl','scope_limit':'No absence-of-use conclusion from an empty structural item index. Full effective P/C/A use policies, package-bounded and shared records remain attached.'}})
        subject=np.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
        supplements=[{'formal_target_path':p.relative_to(out/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted((out/'installation-root'/TARGET/'lifecycle-successor-clarification').glob('*')) if p.is_file()]
        dossier={'schema_version':1,'dossier_type':'m3-n2-n4-naming-batch','stage':'M3','batch_id':batch,'input_manifest_sha256':input_hash,'subject_sha256':subject,'item_records':item_records,'candidate_state':'exact standard-shaped P confirmation candidate; no actual final producer confirmation, C/A receipt, or acceptance yet','mechanical_preparation':{'task_id':TASK,'literary_authorship':False,'intended_actual_producer_task_id':PRODUCERS[scope],'final_producer_confirmed':False},'input_manifest':{'formal_target_path':base+'/input-manifest.json','canonical_payload_sha256':input_hash,'file_sha256':sha(folder/'input-manifest.json')},'attachments':asset_refs,'complete_literary_evidence_archive':{'formal_target_path':TARGET+'/archive-index.json','candidate_local_path':rel(archive_index_path),'sha256':sha(archive_index_path),'outcome':'proposed archive only, not installed; exact original authorship and wording retained'},'same_P_lifecycle_supplement':supplements if scope=='species-artifacts' else [],'reserved_receipts_only':[r for r in reservations if r['batch_id']==batch],'limits':'Optional analytical fields are null when not separately expressed here; they are not mechanically invented. The exact inherited and current scoped P evidence carries the substantive reasoning and actual-use restrictions. Candidate approved field values describe the proposed subject, not accepted work.'}
        assert np.M3_N2N4_PRODUCER_REQUIRED_KEYS<=set(dossier)
        assert all(np.M3_N2N4_ITEM_RECORD_REQUIRED_KEYS<=set(r) for r in item_records)
        dossier_path=out/'installation-root'/f'{base}.producer.json';save(dossier_path,dossier)
        package_lock=out/f'{batch}.output-locks.json'
        paths=sorted(folder.iterdir())+[dossier_path]
        save(package_lock,{'status':'exact P confirmation candidate, no signature or acceptance','mechanical_task_id':TASK,'batch_id':batch,'candidate_root_output_lock_sha256':args.candidate_lock,'files':[{'path':rel(p),'formal_target_path':p.relative_to(out/'installation-root').as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in paths]})
        report={'batch_id':batch,'scope':scope,'members':len(ids),'input_manifest_sha256':input_hash,'subject_sha256':subject,'package_lock':rel(package_lock),'package_lock_sha256':sha(package_lock),'current_aggregate_records':len(package_uses),'explicit_dependency_edges':sum(len(v) for v in dependency_by_item.values()),'producer_confirmed':False}
        reports.append(report);print(json.dumps(report,ensure_ascii=False),flush=True)
    save(out/'qa.json',{'status':'standard P candidates with actual current M2 guard; no receipts or acceptance','packages':reports,'explicit_dependency_edge_count':len(dependencies),'dependency_owner_reclassification':False,'pipeline_sha256':sha(ROOT/'scripts/novel_pipeline.py')})
    save(out/'output-locks.json',{'mechanical_task_id':TASK,'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(out.rglob('*')) if p.is_file()]})
    print(json.dumps({'output':rel(out),'output_lock_sha256':sha(out/'output-locks.json')},ensure_ascii=False),flush=True)

if __name__=='__main__':main()
