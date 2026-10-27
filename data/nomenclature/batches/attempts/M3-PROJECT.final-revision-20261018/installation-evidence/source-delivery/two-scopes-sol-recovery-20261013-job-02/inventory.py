from recovery_audit import *
packs=obj(OLD/'audit/package-checks.json'); result={}
for k,v in packs.items():
    d=obj('data/nomenclature/batches/attempts/M3-N2N4-20261011-'+k+'.final-20261013.producer.json')
    a=obj(d['complete_literary_evidence_archive']['candidate_local_path'])
    refs=sorted({r['effective_inherited_literary_chain']['effective_package_A_path'] for r in d['item_records']})
    print(k,'A',[(p,len(read(p))) for p in refs])
    print('sample-chain',json.dumps(d['item_records'][0]['effective_inherited_literary_chain'],ensure_ascii=False))
    print('attachments',[(Path(x['formal_target_path']).name,x['candidate_local_path']) for x in d['attachments']])
    if k in ('SPECIES','ARTIFACTS','0079'):
        print('sample-uses',json.dumps(d['item_records'][0]['actual_uses'],ensure_ascii=False)[:1500])
    result[k]={'refs':refs,'attachments':d['attachments'],'archive_files':a['files']}
save('source-inventory.json',result);finish()
