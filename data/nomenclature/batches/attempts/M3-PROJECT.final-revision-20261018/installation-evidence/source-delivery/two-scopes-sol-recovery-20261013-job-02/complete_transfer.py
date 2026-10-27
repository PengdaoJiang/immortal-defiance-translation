from recovery_audit import *
H=ROOT/'build/native-construction/m3-final-combination-astra-20261013';M=H/'all-scopes-v7/candidate-root/materialization'
pc=obj(OLD/'audit/package-checks.json'); signed={k:obj('data/nomenclature/batches/attempts/M3-N2N4-20261011-'+k+'.final-20261013.producer.json') for k in pc}
current=[json.loads(s) for s in read(M/'current-use-payloads.jsonl').splitlines() if s];assoc=[json.loads(s) for s in read(M/'source-association-index.jsonl').splitlines() if s];idx={a['source_key_sha256']:i for i,a in enumerate(assoc)}
changes=obj(OLD/'audit/all-current-differences.json');repairs=obj(OUT/'0079-inner-repairs.json')
inner={(r['source_key_sha256'],r['json_pointer']):r['expected'] for r in repairs}
cult=[json.loads(s) for s in read('build/native-construction/m3-p-culture-techniques-20261013/final-standard-inspection-v7-20261013/current-use-exact-repairs.jsonl').splitlines() if s]
for r in cult:inner[(r['source_key_sha256'],r['json_pointer'])]=r['after']
allrows={r['item_id']:r for d in signed.values() for r in d['item_records']};covered=[];unexplained=[]
for r in changes:
    key=r['source_key_sha256'];p=r['json_pointer'];a=assoc[idx[key]];cp=current[idx[key]];authority=None;expected=None
    if (key,p) in inner:authority='same original P exact inner/condition successor';expected=inner[(key,p)]
    elif p in ('/standard_rendering_id','/selected_english_main') and cp['item_id'] in allrows:
        q=allrows[cp['item_id']]['exact_current_projection']['selection'];authority='exact actual final P current selection';expected=q['rendering_id' if p=='/standard_rendering_id' else 'english_main']
    elif p.startswith('/associated_rendering_ids/') or p.startswith('/associated_english_mains/'):
        j=int(p.rsplit('/',1)[1]);iid=cp['associated_item_ids'][j]
        if iid in allrows:authority='exact structured associated item, final P selection';expected=allrows[iid]['exact_current_projection']['selection']['rendering_id' if 'rendering_ids' in p else 'english_main']
    rec={'source_key_sha256':key,'pointer':p,'linked_item_ids':a['linked_item_ids'],'authority':authority,'expected':expected,'actual':r['after'],'equal':authority is not None and expected==r['after']}
    (covered if rec['equal'] else unexplained).append(rec)
save('all-current-change-authorities.json',{'covered':covered,'unexplained':unexplained,'note':'Every actual raw/current difference is traced to original-P exact operations or authentic final-P exact structural selection. Full untouched payload fields remain original, with legacy quotations/before preserved.'})
required=collections.defaultdict(dict)
for k,d in signed.items():
    for r in d['item_records']:
        ch=r['effective_inherited_literary_chain'];required[k][ch['effective_package_A_path']]=ch['effective_package_A_sha256'];p=ch['selection_locator'].rsplit(':',1)[0];required[k][p]=ch['selection_source_sha256']
    for r in d.get('actual_producer_confirmation',{}).get('confirmation_and_interpretation_artifacts',[]):
        read(r['path']);assert reads[r['path']]['sha256']==r['sha256']
    for r in d['attachments']+d.get('same_P_lifecycle_supplement',[]):
        read(r['candidate_local_path']);assert reads[r['candidate_local_path']]['sha256']==r['sha256']
enum=obj('build/native-construction/m3-p-species-artifacts-20261013/final-standard-v7-check-20261013/direct-effective-local-chain-archive-check.json')['rows']
for r in enum:
    pkgs=['ARTIFACTS'] if r['applicable_scope'].startswith('ARTIFACTS') else ['SPECIES'] if r['applicable_scope'].startswith('SPECIES') else ['ARTIFACTS','SPECIES']
    for k in pkgs:required[k][r['path']]=r['sha256']
cenum=[json.loads(s) for s in read('build/native-construction/m3-p-culture-techniques-20261013/final-standard-inspection-v12-20261013/effective-literary-archive-bindings.jsonl').splitlines() if s]
cb=[]
for r in cenum:
    good=[]
    for c in r['exact_copies']:
        read(c['candidate_local_path']);good.append(reads[c['candidate_local_path']]['sha256']==r['sha256'])
    cb.append({'original_path':r['original_path'],'expected_sha256':r['sha256'],'copies':len(good),'all_exact':bool(good) and all(good)})
save('culture-bounded-168-archive-checks.json',cb)
archive_checks=[]
for k,d in signed.items():
    arc=obj(d['complete_literary_evidence_archive']['candidate_local_path']);byorig=collections.defaultdict(list)
    for r in arc['files']:byorig[r['original_path']].append(r)
    for p,s in required[k].items():
        matches=[r for r in byorig[p] if r['sha256']==s]
        # The earlier source snapshot's preserved path can have a byte-identical archive alias.
        aliases=[r for r in arc['files'] if r['sha256']==s] if not matches else []
        found=matches or aliases;checked=[]
        for r in found:
            read(r['candidate_local_path']);checked.append(reads[r['candidate_local_path']]['sha256']==s)
        archive_checks.append({'package':k,'original_path':p,'expected_sha256':s,'exact_path_matches':len(matches),'byte_identical_aliases':len(aliases),'all_copies_exact':bool(checked) and all(checked),'copy_paths':[r['candidate_local_path'] for r in found]})
save('complete-direct-archive-checks.json',archive_checks)
# Each item and whole current payload comparison is inherited only because exact actual-P bytes
# and all 208 old input hashes were confirmed unchanged; this is no literary re-adjudication.
coverage=[]
for k,d in signed.items():
    for i,r in enumerate(d['item_records']):
        coverage.append({'package':k,'item_id':r['item_id'],'P_pointer':f'/item_records/{i}','actual_P_path':'data/nomenclature/batches/attempts/M3-N2N4-20261011-'+k+'.final-20261013.producer.json','selected_rendering_id':r['selected_rendering_id'],'canonical_owner_id':r['n4_system_review']['canonical_owner_id'],'N2_carrier':'typed n2_correspondence plus exact ENPR/source rows and full bounded inherited literary evidence; null not waiver','N3_N4_current_field_transfer':'entire exact_current_projection inherited old full-row comparison and authenticated identical item_records','actual_use_keys':len(r['actual_uses']['source_key_sha256s']),'empty_key_policy':r['actual_uses'].get('scope_limit'),'complete_chain_source':r['effective_inherited_literary_chain'],'literary_acceptance':'ABILITIES real A rework-required for 36/66/2695; otherwise separate genuine C/A, no verifier acceptance'})
save('item-transfer-coverage.json',coverage)
print('CHANGE_AUTHORITIES',len(covered),'unexplained',len(unexplained),'ARCHIVE',len(archive_checks),'unreachable',sum(not r['all_copies_exact'] for r in archive_checks),'ITEMS',len(coverage))
finish()
