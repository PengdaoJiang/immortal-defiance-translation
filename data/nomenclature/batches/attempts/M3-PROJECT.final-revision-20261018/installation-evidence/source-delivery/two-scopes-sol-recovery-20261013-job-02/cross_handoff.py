from recovery_audit import *
base=ROOT/'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v7/candidate-root'
sel={r['item_id']:r for r in csv.DictReader(read(base/'nomenclature/english-main-selections.tsv').splitlines(),delimiter='\t')};links=[]
for targets,source,source_items,limit in [
((1335,3126),'build/native-construction/m3-p-species-artifacts-20261013/producer-preparation.md',(3125,),'same-referent Green Demon root; no Scorpion disclosure in the roar at first use'),
((603,1842,1897,1294,2773,2779,2765),'build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/producer-strategy-supplement.md',(232,670,2753,2824),'explicit neighboring five-elements interfaces named by source P; new P choice is not old A or global replacement'),
((1525,),'data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md',(1524,),'same Mountain-and-Sea Tree source; soul/wood Origin/resource Essence are distinct; seven/six/later counts remain local'),
((617,),'data/nomenclature/batches/attempts/M3-spirit-interfaces-20261011-final/adjudication.md',(2534,),'I5 is expressly a bounded original-spirit-component preview. Its exact old P quote Qing Shuang must not override current names Qingshuang if the whole sentence is later consumed; preserve Hu Juan reported speech and three clues. No alteration of the historical quote is requested.'),
((945,),'build/native-construction/m3-p-culture-techniques-20261013/final-standard-culture-20261013/confirmation.md',(2997,),'source proverb retains full School of Return to the Source; only established local referent permits the school; no free Guiyuan abbreviation')]:
    read(source)
    for n in targets:
        iid='NOM-'+str(n).zfill(6);r=sel[iid]
        links.append({'source_item_ids':['NOM-'+str(m).zfill(6) for m in source_items],'source_authority_path':source,'source_authority_sha256':reads[source]['sha256'],'target_item_id':iid,'target_package':r['package'],'target_pointer':f'nomenclature/english-main-selections.tsv[item_id={iid}]/english_main','target_current_english':r['english_main'],'source_limit':limit,'verification_boundary':'target exact current value read only; peer-domain chain and final C/A remain its assigned domain/main task; no new literary adjudication here'})
save('cross-domain-explicit-interface-handoff.json',links);print(json.dumps(links,ensure_ascii=False,indent=2));finish()
