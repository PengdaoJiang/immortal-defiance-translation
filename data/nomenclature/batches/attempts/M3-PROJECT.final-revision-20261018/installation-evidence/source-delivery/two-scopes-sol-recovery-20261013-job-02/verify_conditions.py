from recovery_audit import *
H=ROOT/'build/native-construction/m3-final-combination-astra-20261013';base=H/'all-scopes-v7/candidate-root'
pc=obj(OLD/'audit/package-checks.json');p={k:obj('data/nomenclature/batches/attempts/M3-N2N4-20261011-'+k+'.final-20261013.producer.json') for k in pc};rr={r['item_id']:(k,r) for k,d in p.items() for r in d['item_records']}; checks=[]
src='build/native-construction/m3-p-culture-techniques-20261013/final-standard-check-20261013/promotion-representation-deltas.jsonl'
for r in [json.loads(s) for s in read(src).splitlines() if s]:
    pkg,rec=rr[r['item_id']];actual=rec['n4_system_review']['promotion_representation'];checks.append({'item_id':r['item_id'],'package':pkg,'source':src,'n4_after_exact':actual==r['after'],'after':actual})
for pkg in ('0079','ARTIFACTS'):
    a=next(a for a in p[pkg]['attachments'] if Path(a['formal_target_path']).name=='exact-P-promotion-representations.jsonl')
    for r in [json.loads(s) for s in read(a['candidate_local_path']).splitlines() if s]:
        rec=rr[r['item_id']][1];checks.append({'item_id':r['item_id'],'package':pkg,'source':a['candidate_local_path'],'n4_after_exact':rec['n4_system_review']['promotion_representation']==r['after'],'after':r['after']})
save('exact-47-N4-representation-checks.json',checks)
four=[]
for n in (491,2513,2997,3021):
    iid='NOM-'+str(n).zfill(6);r=rr[iid][1];q=r['exact_current_projection'];selected=next(x for x in q['rendering_candidates'] if x['rendering_id']==r['selected_rendering_id']);four.append({'item_id':iid,'english':q['selection']['english_main'],'selection_condition':q['selection']['conditional_limit'],'selected_REND_notes':selected['notes'],'two_current_condition_fields_identical':q['selection']['conditional_limit']==selected['notes']})
save('four-cultural-tail-conditions.json',four)
print('N4',len(checks),'exact',sum(r['n4_after_exact'] for r in checks));print(json.dumps(four,ensure_ascii=False,indent=2))
sel={r['item_id']:r for r in csv.DictReader(read(base/'nomenclature/english-main-selections.tsv').splitlines(),delimiter='\t')}
cross=[]
for n in (1335,3126):
    iid='NOM-'+str(n).zfill(6);cross.append({'source_domain_item':'NOM-003125','dependency_target_id':iid,'target_package':sel[iid]['package'],'target_current_main':sel[iid]['english_main'],'source_authority':'species original P producer-preparation section5; in-book same-reference link retained. Read target exact value only; no A-domain literary adjudication by this task.'})
save('cross-domain-explicit-interface-handoff.json',cross)
print('CROSS',json.dumps(cross,ensure_ascii=False))
finish()
