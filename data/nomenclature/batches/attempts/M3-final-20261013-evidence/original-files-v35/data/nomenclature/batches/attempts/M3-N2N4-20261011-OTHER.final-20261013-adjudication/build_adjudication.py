"""Serialize this A's authored dispositions; bounded read-only checks, no project writes."""
import sys
sys.dont_write_bytecode = True
import csv, hashlib, importlib.util, json, pathlib, re
from collections import Counter
from read_evidence import R, J, P, PP, CP, B, read, sha, resolve, walk

AID = '01a13471-b674-7bf1-9ad2-02b3fee81c18'
PID = '/root/m3_p_culture_techniques'
CID = '01a13436-53f5-7a70-8230-a8267fe9de00'
PSHA = '382EBA0395137F678E10BE9346EB96E9118AF8F4FBA4740E85BE285F77F744F2'
CSHA = '23E4579C650AE34F19E9089BE4D8A24BF2113C1DECA83CA63B1FF7ECEC94BE58'
SUBJECT = 'A1D596F083588711F9223083353063BE9590A306FAADEDDD8450B4527474ED00'
MANIFEST = 'B949E5C8BB718432572DBD9DF9B953422FAB09C8DF3ADB12843DD4DE0B72212D'
errors = []; checks = {}; inputs = {}

def check(ok, detail):
    if not ok: errors.append(detail)

def dump(name, obj):
    p = J/name
    assert p.parent == J and not (J/'output-locks.json').exists(), 'Frozen output exists'
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def lock(p, use, expected=None):
    if not p.is_absolute(): p=R/p
    if not p.exists():
        errors.append('Missing input: '+str(p)); return
    h=sha(p); key=p.relative_to(R).as_posix()
    if expected: check(h==expected.upper(), 'Input drift: '+key)
    if key not in inputs: inputs[key]={'path':key,'sha256':h,'bytes':p.stat().st_size,'uses':[]}
    elif inputs[key]['sha256'] != h: errors.append('Input changed during run: '+key)
    if use not in inputs[key]['uses']: inputs[key]['uses'].append(use)

first=json.loads(read(J/'stdout.jsonl').splitlines()[0]); req=json.loads(read(J/'request.json'))
check(first.get('type')=='thread.started' and first.get('thread_id')==AID,'Identity mismatch')
check(len({AID,PID,CID})==3,'Identity not distinct')
check(req['requested_model']=='gpt-6-astra' and req['requested_effort']=='xhigh','Requested model mismatch')
check('gpt-6-astra' in str(req['args']) and 'xhigh' in str(req['args']),'Invocation mismatch')
identity={'task_id':AID,'role':'adjudicator','context_policy':'full-context',
 'identity_source':{'path':'stdout.jsonl','event':first,'line_1_based':1,'host_owned_mutable_file_not_whole_file_frozen':True},
 'model_evidence':{'requested_model':req['requested_model'],'requested_effort':req['requested_effort'],
 'invocation_args':req['args'],'limit':'Requested and explicit invocation verified. No independent server-side effective-model telemetry is present; no evidence of fallback.'},
 'producer_task_id':PID,'counter_reviewer_task_id':CID,'reserved_adjudicator_receipt_id':'RCP-20261013-6036',
 'receipt_written':False,'host_owner_or_inherited_environment_id_used_as_signature':False}
dump('identity.json',identity)

lock(R/PP,'exact signed current P, full substantive reading',PSHA)
C=json.loads(read(R/CP/'counter-review.json'))
lock(R/CP/'counter-review.json','exact current C, all 129 item opinions read',CSHA)
lock(R/CP/'output-locks.json','exact archived C frozen lock','76F7FAE99B719C7EA51426683A4D3955C73B6D183DC1F9AFC7DDBBC992056782')
clocks=json.loads(read(R/CP/'output-locks.json'))
for x in clocks['files']: lock(R/CP/x['path'],'C frozen output integrity; reading only as separately declared',x['sha256'])
cin=json.loads(read(R/CP/'input-locks.json'))
for x in cin['files']: lock(R/x['path'],'C dependency integrity only unless separately read',x['sha256'])
checks['C_archive_integrity']={'outputs':len(clocks['files']),'inputs':len(cin['files']), 'not_a_claim_to_read_all_inputs':True}

pdir=R/'build/native-construction/m3-p-culture-techniques-20261013/final-standard-other-20261013'
lock(pdir/'output-locks.json','original P frozen output lock')
plock=json.loads(read(pdir/'output-locks.json'))
check(sha(pdir/'output-locks.json').startswith('837A'),'Wrong original P output lock')
for x in plock['files']: lock(R/x['path'],'original P final output integrity',x['sha256'])
for x in P['actual_producer_confirmation']['confirmation_and_interpretation_artifacts']:
    lock(R/x['path'],'exact P confirmation/bindings; literary scope separately declared',x['sha256'])
assets={pathlib.PurePosixPath(x['formal_target_path']).name:R/x['candidate_local_path'] for x in P['attachments']}
for x in P['attachments']:lock(R/x['candidate_local_path'],'exact signed P attachment; full substantive contents except mechanical manifest',x['sha256'])

logrows=[json.loads(s) for s in read(J/'reading-log.jsonl').splitlines()]
for x in logrows: lock(R/x['path'],'A display log scope: '+json.dumps(x['display_scope'],ensure_ascii=False),x['sha256'])
for path, scope in [
 ('AGENTS.md','Full workspace rules read; unchanged version inherited after that reading'),
 ('data/governance/schema.md','Full governance schema read for actual identity, receipts and locked editorial chains'),
 ('docs/editorial/codex-governance.md','Full editorial responsibility contract read'),
 (CP+'/review.md','Current C review read fully'),
 (CP+'/use-review.md','Current C complete use review read fully'),
 (CP+'/n2-review.md','Current C complete N2 review read fully'),
 (CP+'/findings.json','Current C both findings, exact pointers and values read fully'),
 (CP+'/reading-scope.md','Current C complete reading statement read; not substituted for A reading'),
 (CP+'/identity.json','Current C identity and model-evidence limits inspected'),
]:
    lock(R/path,scope)
view=json.loads(read(J/'lossless-view-map.json'))
for x in view['files']:lock(R/x['path'],'complete substantive scalar reading through reversible exact references; chunks 00-23',x['sha256'])
for a in view['seeds']:lock(resolve(a),'seed prose read completely; exact repeated strings reference these lines')
for x in view['records']:
    s=''.join(y if isinstance(y,str) else view['values'][y['ref']][y['start']:y['start']+y['length']] for y in x['encoded'])
    check(s==view['values'][x['n']],'Lossless reconstruction failed')
maps={x['loc']:x for x in view['mapping']}
for f in view['files']:
    p=R/f['path']; data=[json.loads(s) for s in read(p).splitlines()] if p.suffix=='.jsonl' else json.loads(read(p))
    for ptr,v in walk(data):
        z=maps[f['path']+'#'+ptr]; actual=view['values'][z['reference']] if 'reference' in z else z['value']
        check(v==actual,'Exact value map differs: '+f['path']+'#'+ptr)
checks['reading_view_integrity']={'sources':len(view['files']),'seed_strings':view['seed_count'],
 'new_display_records':len(view['records']),'chunk_count':24,'all_scalars_reconstruct_exactly':True,
 'limit':'Proof of lossless representation, not automated proof of literary reading.'}

sys.path[:0]=[str(R),str(R/'scripts')]
spec=importlib.util.spec_from_file_location('adjudication_canonical_pipeline',R/'scripts/novel_pipeline.py')
pipeline=importlib.util.module_from_spec(spec);sys.modules[spec.name]=pipeline;spec.loader.exec_module(pipeline)
lock(R/'scripts/novel_pipeline.py','read relevant M3 adjudication constants and complete validate_m3_n2n4_batch_artifacts; use canonical helpers only')
lock(R/'scripts/m3_m2_validation_reuse.py','read-only import dependency; no guard invocation')

reasons={}
for row in csv.reader(read(J/'authored-item-reasons.tsv').splitlines(),delimiter='\t'):
    check(len(row)==2,'Malformed authored reason'); iid='NOM-'+row[0].zfill(6)
    check(iid not in reasons,'Duplicate authored reason'); reasons[iid]=row[1]
ids=[x['item_id'] for x in P['item_records']]
check(len(ids)==129 and set(ids)==set(reasons),'129 authored reasons coverage')
opinions={x['item_id']:x['independent_reason'] for x in csv.DictReader(read(R/CP/'item-opinions.tsv').splitlines(),delimiter='\t')}
check(opinions=={x['item_id']:x['independent_reason'] for x in C['item_reviews']},'C TSV and JSON opinions differ')
rework={
 'NOM-001352':{'finding_id':'F01','json_pointer':'/item_records/43/exact_current_projection/promotion/owner_rows/0/en_forbidden','owner_id':'TERM-0697','before':'Soul of the Celestial Bull','required_successor_value':'','reason':'Current ban excludes the selected name itself; sentence/title case alone does not distinguish a rendering. Remove only this current banned entry; preserve old candidates and reasons as history.'},
 'NOM-001526':{'finding_id':'F02','json_pointer':'/item_records/50/exact_current_projection/promotion/owner_rows/0/en_forbidden','owner_id':'TERM-0759','before':'Principal Soul; Sovereign Soul; Zhuhun','required_successor_value':'Sovereign Soul; Zhuhun','reason':'Remove only the conflicting Principal Soul component; preserve the other bans. Current 466 is chief soul, while the old occupancy explanation remains historical.'}}
origin={1207,1235,1295,1310,1402,1405,1414,2598,3068}; elements={1295,1768,1769,1770,1771,1772,2023,2755,2830}
records=[]; recomputed=[]; strategies=Counter()
for x in P['item_records']:
    iid=x['item_id'];q=x['exact_current_projection'];pro=q['promotion'];sel=q['selection']
    candidates=q['rendering_candidates']; chosen=[r for r in candidates if r['rendering_id']==x['selected_rendering_id']]
    check(len(chosen)==1 and chosen[0]['english_form']==sel['english_main'],'Selected rendering mismatch '+iid)
    r=chosen[0]; strategies[r['strategy']]+=1
    check(sel['standard_owner_id']==q['item']['canonical_owner_id'],'Owner mismatch '+iid)
    h=pipeline.nomenclature_item_subject_sha256(iid,'M3',item_owners={iid:q['item']},
      tables={'english-precedents':q['english_precedents'],'rendering-candidates':candidates,'name-analysis':q['name_analysis']},
      research_source_metadata={z['source_id']:z for z in q['linked_sources']},
      termbase_tables={pro['owner_table']:pro['owner_rows'],'aliases':pro['matching_alias_rows'],'term-variants':pro['matching_variant_rows'],'relations':pro['entity_relation_rows']})
    check(h==x['item_subject_sha256'],'Item subject mismatch '+iid)
    recomputed.append({'item_id':iid,'item_subject_sha256':h})
    if iid in rework:check(pro['owner_rows'][0]['en_forbidden']==rework[iid]['before'],'Rework pointer drift '+iid)
    rec={'item_id':iid,'item_subject_sha256':h,'disposition':'rework-required' if iid in rework else 'accepted',
      'selected_rendering_id':x['selected_rendering_id'],'english_main_adjudicated':sel['english_main'],
      'strategy_adjudicated':r['strategy'],'canonical_owner_id':q['item']['canonical_owner_id'],
      'independent_reason':reasons[iid],'counter_opinion_disposition':'adopt F01/F02 only within the exact field boundary' if iid in rework else 'adopt with the complete effective inherited and current use limits',
      'candidate_effects':[{'rendering_id':z['rendering_id'],'english_form':z['english_form'],'locked_candidate_status':z['status'],
        'current_effect':('selected naming design retained; item requires exact forbidden-field rework' if iid in rework else 'sole current selected naming design adopted') if z['rendering_id']==x['selected_rendering_id'] else 'historical comparison only; no competing current rendering or whole-name attestation inferred'} for z in candidates],
      'technical_Origin_inherited_from_effective_chain':int(iid[-6:]) in origin,
      'Five_Elements_adopted_as_current_new_P_judgment':int(iid[-6:]) in elements,
      'actual_use_source_keys':x['actual_uses']['source_key_sha256s'],
      'conditions_and_literary_scope':'Full exact effective P/C/A use limits retained, as disposed in use-adjudication.md; N2 source scope in n2-adjudication.md. No approval of future bytes or neighboring packages.',
      'finding_ids':[rework[iid]['finding_id']] if iid in rework else []}
    records.append(rec)
check(pipeline.canonical_payload_sha256(sorted(recomputed,key=lambda x:x['item_id']))==SUBJECT,'Batch subject differs')
manifest=json.loads(read(assets['input-manifest.json']))
check(pipeline.canonical_payload_sha256(manifest)==MANIFEST,'M2 manifest canonical mismatch')
check({x['item_id']:x['m2_item_subject_sha256'] for x in manifest['item_inputs']}=={x['item_id']:x['m2_item_subject_sha256'] for x in P['item_records']},'M2 fingerprints differ')

document={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':P['batch_id'],
 'producer_receipt_id':'RCP-20261013-6034','review_receipt_id':'RCP-20261013-6035',
 'review_output_sha256':CSHA,'subject_sha256':SUBJECT,'disposition':'rework-required','item_adjudications':records,
 'adjudicator_task_id':AID,'producer_task_id':PID,'counter_reviewer_task_id':CID,'context_policy':'full-context',
 'producer_output_sha256':PSHA,'input_manifest_sha256':MANIFEST,'reserved_adjudicator_receipt_id':'RCP-20261013-6036',
 'disposition_counts':dict(Counter(x['disposition'] for x in records)),
 'attempt_closure':'This exact 382E/23E attempt is closed as rework-required, not conditionally accepted. No signature applies to future bytes.',
 'rework_requirements':[dict(item_id=i,**x) for i,x in rework.items()],
 'successor_responsibility':{'producer_task_id':PID,'scope':'Only the two named current forbidden-field components require literary rework. Preserve the two selected names, all unrelated bans, old candidate/history bytes, and full use limits. Bind any changed representations and subjects to a new exact signed successor; distinct independent C/A must examine that successor. Unchanged 127 accepted judgments may be inherited with this exact chain and conditions.'},
 'literary_artifacts':['adjudication.md','item-adjudications.md','use-adjudication.md','n2-adjudication.md'],
 'formal_acceptance_or_installation_claimed':False,'full_project_guard_claimed':False,'M3_passage_claimed':False}
errors.extend(pipeline._required_object_keys(document,pipeline.M3_N2N4_ADJUDICATION_REQUIRED_KEYS,label='A root'))
pipeline._records_by_declared_item_set(records,ids,label='A members',errors=errors)
for x in records:
    errors.extend(pipeline._required_object_keys(x,pipeline.M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS,label=x['item_id']))
    check(x['disposition'] in {'accepted','rework-required','unresolved'},'Invalid disposition')
check(document['disposition_counts']=={'accepted':127,'rework-required':2},'Disposition counts differ')
dump('adjudication.json',document)

lines=['# 129项完整逐项终裁意见','',f'A `{AID}`；准确P `{PSHA}`、C `{CSHA}`、subject `{SUBJECT}`。','',
 '每行明确当前唯一主选、策略、owner、候选效力及独立理由；两个rework项仅主名设计保留，整项尚未接受。所有未变实际用法和N2限度必须与另两篇处分合读，不能孤立拿主头替换全文。','',
 '| item／中文 | 当前主选／REND／strategy／owner | disposition及理由 | 全部候选效力 |','| --- | --- | --- | --- |']
for x,p in zip(records,P['item_records']):
    hist='；'.join(z['rendering_id']+' '+z['english_form']+'（'+('所选' if z['rendering_id']==x['selected_rendering_id'] else '历史比较，非现行主选')+'；原status='+z['locked_candidate_status']+'）' for z in x['candidate_effects'])
    cells=[x['item_id']+' '+p['exact_current_projection']['item']['zh_form'],x['english_main_adjudicated']+' / '+x['selected_rendering_id']+' / '+x['strategy_adjudicated']+' / '+x['canonical_owner_id'],x['disposition']+'：'+x['independent_reason'],hist]
    lines.append('| '+' | '.join(s.replace('|','\\|').replace('\n',' ') for s in cells)+' |')
(J/'item-adjudications.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

use=[json.loads(s) for s in read(assets['actual-use-current.jsonl']).splitlines()]
counts={n:len(read(p).splitlines()) for n,p in assets.items() if p.suffix=='.jsonl'}
expected={'actual-use-current.jsonl':304,'additional-current-use-projections.jsonl':0,'conditional-forms-and-local-limits.jsonl':2,'current-P-explicit-historical-noops.jsonl':3,'current-P-use-carrier-operations.jsonl':50,'exact-P-promotion-representations.jsonl':9,'shared-additional-source-records.jsonl':3,'shared-package-bounded-records.jsonl':47}
check(counts==expected,'Attachment cardinalities differ')
keys={x['association']['source_key_sha256'] for x in use};check(len(keys)==304,'Duplicate aggregate source key')
for x in P['item_records']:check(set(x['actual_uses']['source_key_sha256s'])<=keys,'Unbound use '+x['item_id'])
ops=[json.loads(s) for s in read(assets['current-P-use-carrier-operations.jsonl']).splitlines()]
def pointer(d,p):
    for bit in p.strip('/').split('/'):
        bit=bit.replace('~1','/').replace('~0','~'); d=d[int(bit)] if isinstance(d,list) else d[bit]
    return d
for x in ops:
    row=use[x['standard_package_line_1_based']-1]
    check(row['association']['source_key_sha256']==x['source_key_sha256'],'Operation source key drift')
    check(pointer(row['current_projection'],x['json_pointer'])==x['after'],'Operation after not present')
check(sum(x['json_pointer']=='/current_P_naming_composition' for x in ops)==22,'Composition count')
heads=[json.loads(s) for s in read(pdir/'lineage-head-interpretations.jsonl').splitlines()]
check(len(heads)==23,'Historical heads count')
checks['coverage_and_bindings']={**counts,'historical_head_interpretations':23,'operations':{'value_changes':28,'P_compositions':22},'strategy_counts':dict(strategies),'meaning_is_not_proved_by_counts':True}

paragraphs={x['paragraph_id']:x for x in map(json.loads,read(R/'build/manifests/paragraphs.jsonl').splitlines())}
units={x['source_unit_id']:x for x in map(json.loads,read(R/'build/manifests/source-units.jsonl').splitlines())}
source_seen=set(); head_seen=set()
for row in use[:129]:
    z=row['current_projection']['payload'];a=z['context_anchor']
    if z['anchor_type']=='novel-paragraph':
        check(z['zh_critical']==paragraphs[a]['zh_critical'],'Anchor text drift '+a);source_seen.add(a)
    else:
        unit=units[z['source_unit_id']]
        check(z['zh_critical'] in unit.values(),'Heading text drift '+a);head_seen.add(a)
    check(hashlib.sha256(z['zh_critical'].encode()).hexdigest().upper()==z['critical_text_sha256'],'Anchor text hash drift')
window_seen=set()
for p in sorted((R/CP).glob('source-window-*.jsonl')):
    for z in map(json.loads,read(p).splitlines()):
        check(z==paragraphs[z['paragraph_id']],'Window source drift');window_seen.add(z['paragraph_id'])
extra=[json.loads(s) for s in read(J/'source-extra.jsonl').splitlines()]
for z in extra:check(z==paragraphs[z['paragraph_id']],'Extra window source drift')
extra_seen={z['paragraph_id'] for z in extra}
check(sha(R/'build/zh-critical.txt')=='D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A','Critical source drift')
check(sha(R/'build/manifests/paragraphs.jsonl')=='EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204','Paragraph manifest drift')
lock(R/'build/zh-critical.txt','source version hash only, not whole-book reading')
lock(R/'build/manifests/source-units.jsonl','15 current headings verified, not all headings read')
lock(R/'data/editorial/patches.json','only current1265P37/1406P24 patch dependency, no modification')
checks['source_checks']={'current_main_anchor_records':129,
 'paragraph_anchor_records':sum(x['current_projection']['payload']['anchor_type']=='novel-paragraph' for x in use[:129]),
 'heading_anchor_records':sum(x['current_projection']['payload']['anchor_type']=='source-unit-heading' for x in use[:129]),
 'unique_paragraph_anchors':len(source_seen),'unique_heading_anchors':len(head_seen),
 'C_windows_independently_displayed_by_A':len(window_seen),'extra_rows_displayed':len(extra_seen),
 'unique_direct_paragraphs_including_anchors':len(source_seen|window_seen|extra_seen),'independent_novel_occurrences_not_claimed':True}
checks['canonical_subjects']={'item_count':129,'batch_sha256':SUBJECT,'M2_manifest':MANIFEST,'M2_fingerprint_count':129,'new_M2_guard_run':False}

scope={'task_id':AID,'context_policy':'full-context','signed_P_sha256':PSHA,'C_sha256':CSHA,
 'complete_current_substantive_read':{'P_item_records':129,'C_item_reviews':129,'actual_use_aggregate_records':304,'conditional_carriers':2,'N4':9,'operations':50,'noops':3,'historical_heads':23,'shared_records':47,'shared_additional':3},
 'exact_reading_log':'reading-log.jsonl','lossless_map':'lossless-view-map.json','display_chunks':[f'read-chunk-{i:02d}.txt' for i in range(24)],
 'deduplication_limit':'Only identical strings or exact substring references to already read literal text. All distinct prose and conditions preserved; hashes, paths and IDs mechanically bound, not counted as literary rereading.',
 'source_checks':checks['source_checks'],'main_paragraph_ids':sorted(source_seen),'main_heading_ids':sorted(head_seen),
 'window_paragraph_ids':sorted(window_seen),'extra_paragraph_ids':sorted(extra_seen),
 'inherited_scope':'Upstream whole-book P/C reading and external visits retain their real identities, dates, versions and limits; no new whole-book, exclusion-pool, TP or N0 rereading claimed.',
 'unread_domain':'Unrelated portions of the four-package archive, source payload neighboring packages, old full source-recall collections, whole-book excluded hits and future/out-of-scope P/C are not newly read or accepted. Hash integrity is not literary reading.',
 'truncation_repair':'Lossless chunks00-23 read in full. Prior combined displays07/08 and10/11 had omitted middle text; #1727-1736 and #2077-2091 were separately displayed. Other initially truncated P/C text was completed through the lossless views and individual document reads. The later verbose 50-operation display was truncated but all exact operations were already included in the complete view and then fully redisplayed as pointer/before/after/limit rows.',
 'incidental_reading':'A mistaken CG/job01 lines43-73 display concerns techniques; it is not the Changzun counter dependency and confers no adjudication. Correct CG/job02 lines43-73 was subsequently read. Cross-package passages displayed within current P common confirmations retain their assigned scopes.'}
dump('reading-scope.json',scope)
dump('input-locks.json',{'task_id':AID,'scope_id':P['batch_id'],'policy':'Exact locks plus actual reading scopes; integrity-only references are not full literary reading. Host stdout/request are represented by the exact identity event and invocation metadata, not frozen as mutable whole files.','files':sorted(inputs.values(),key=lambda x:x['path'])})
checks['standard_A_schema']={'valid_required_keys_and_members':True,'allowed_dispositions':['accepted','rework-required','unresolved'],'actual_counts':document['disposition_counts'],
 'full_acceptance_validator_run':False,'reason':'validate_m3_n2n4_batch_artifacts is an accepted-batch validator requiring accepted root/items and formal receipt linkage. This exact attempt is deliberately closed as rework-required. Canonical helpers and required-key/member checks are used without changing formal data or installing compatibility code.'}
for x in inputs.values():check(sha(R/x['path'])==x['sha256'],'Input changed before output: '+x['path'])
qa={'task_id':AID,'valid':not errors,'errors':errors,'checks':checks,'limits':['No full-project guard, formal receipt validation, installation or M3 passage claimed.','This QA does not decide literary meaning; authored reasons and the explicit adjudication do.','Accepted per-item dispositions do not conditionally accept the whole rework-required attempt.']}
dump('applicable-qa.json',qa)
print(json.dumps({'valid':qa['valid'],'errors':errors,'inputs':len(inputs),'counts':document['disposition_counts'],'source':checks['source_checks'],'P_output_lock':sha(pdir/'output-locks.json')},ensure_ascii=False))
if errors:sys.exit(1)
