"""Serialize the reviewer's explicitly authored judgments; no literary classification."""
import audit_nav as n,json,csv,io,pathlib,collections,re,ast
TASK='01a13436-53e3-7c91-8b43-62db077869f2'
PSHA='51EEEA60290C2F1CEB057847EC2943C5759D31854241E7F35488A46B9823182C'
SUBJECT='1DDC8ECD7DF2AF5E971D806DDA6FAFC3AC422DD35104DE6AFF319744B90DD221'
M2='9C442980E2E612AB552DE628E1E3FE19979DB17D11825178C871378743B7C6F9'
def dump(name,x): (n.JOB/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def tab(p):return list(csv.DictReader(io.StringIO(p.read_text(encoding='utf-8-sig')),delimiter='\t'))
identity=json.loads((n.JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
assert identity=={'type':'thread.started','thread_id':TASK}
assert n.sha((n.ROOT/n.P_PATH).read_bytes())==PSHA
assert n.P['subject_sha256']==SUBJECT
assert n.P['actual_producer_confirmation']['input_manifest_sha256']==M2
notes={i:r['provisional_observation'] for i,r in enumerate(tab(n.JOB/'working-item-notes.tsv'))}
notes[17]='新Five-Element在土为遁行介质的语境能与五行属性相接，Arts保集合；支持当前新P选择并保CR体系/成员语法、伪土遁差异及未列五员。旧A选择Five Phases的事实不改。'
for r in tab(n.JOB/'authored-item-judgments.tsv'):
 i=int(r['index']);assert i not in notes;notes[i]=r['independent_reason']
assert sorted(notes)==list(range(445))
assert len(set(notes.values()))==445
use_by_item=collections.defaultdict(list)
for i,u in enumerate(n.USES):
 cp=u['current_projection']
 if cp.get('item_id'):use_by_item[cp['item_id']].append((i+1,cp))
findings=[{
 'finding_id':'F01','item_id':'NOM-001361','recommendation':'rework-required',
 'current_path':n.P_PATH,'json_pointer':'/item_records/132/exact_current_projection/promotion/owner_rows/0/en_forbidden',
 'observed':'Three Transformations of the Seven Hues; Three Seven-Colored Transformations',
 'conflict':'现行selected REND/en_preferred为Three Transformations of the Seven Hues，却被现行owner禁用栏同时禁用。不是旧rejected候选的保史问题。',
 'evidence':['同P /item_records/132/exact_current_projection/selection','同P /item_records/132/exact_current_projection/promotion/owner_rows/0/en_preferred','M3-techniques-20261011-local-final/P-usage-map.json:R5.items[5]','M3-techniques-20261011-local-final/C-delta-review.tsv:R5-N1361'],
 'minimum_rework':'仅从当前en_forbidden移除与主译完全相同的第一分支；保第二禁用式，保旧候选状态及原P/C/A字节。保三变黑白灰、魂铠、修为、同枪递变和九枪反事实条件。',
 'literary_name_disposition':'主译与当前实际用法支持；返修只限现行治理载体冲突。'}, {
 'finding_id':'F02','item_id':'NOM-001667','recommendation':'rework-required',
 'current_path':n.attachment('actual-use-current.jsonl'),'line_1based':653,
 'json_pointer':'/current_projection/payload/package_specific_actual_use_payload/effective_A_disposition_row/effective_local_limit',
 'observed':'清水噬死序列；first form不是第一次死亡，吞噬回称不并邪魔宗1557。',
 'conflict':'631—632三式的施术者为贪狼。872清水所授吞噬有另一来历；不能从吞噬动词同形认作清水噬死序列。旧BL曾将这种联系列作待核，BZ/CG/A继承的当前行仍留误归属。',
 'source_anchors':['SU-000631-P0016','SU-000631-P0030','SU-000632-P0006','SU-000872-P0003','SU-000872-P0004','SU-000872-P0005'],
 'direct_source_evidence':'source-window-1.json，含631P12–34、632P1–12、872P1–22、873P1–12的本次有限回读（以文件实际段清单为准）',
 'evidence':['BL producer.md:571 的未核关联','BZ selections.tsv:NOM-001667','CG item-review.tsv:NOM-001667','当前P item_records[193] 与实际用法653'],
 'minimum_rework':'在当前有效用法后继准确限定贪狼噬死三式，撤去未证清水同系关联；保First/Second/Third Form三项英文，山魂等受事及不并邪魔宗1557的边界。原P/C/A引文和raw保史不改，不把错误归属伪装为旧A已纠正。',
 'related_item_boundary':'NOM-001557的清水吞生机/噬死另线作排除两类他线可支持；消费时须分别理解清水吞噬与贪狼噬死，不能承接本误归属。NOM-001668/001670不因此重选主名。',
 'literary_name_disposition':'主名支持，当前施术者/同系关系须限定返修。'}]
assert n.P['item_records'][132]['exact_current_projection']['promotion']['owner_rows'][0]['en_forbidden']==findings[0]['observed']
assert n.USES[652]['current_projection']['payload']['package_specific_actual_use_payload']['effective_A_disposition_row']['effective_local_limit']==findings[1]['observed']
dump('findings.json',{'reviewer_task_id':TASK,'findings':findings})
items=[]
for i,p in enumerate(n.P['item_records']):
 q=p['exact_current_projection']; item_id=p['item_id']; uses=use_by_item[item_id]
 pl=next(cp['payload'] for line,cp in uses if 'package_specific_actual_use_payload' in cp['payload'])
 ar=pl['package_specific_actual_use_payload']['effective_A_disposition_row']
 fs=[f['finding_id'] for f in findings if f['item_id']==item_id]
 items.append({'item_id':item_id,'item_subject_sha256':p['item_subject_sha256'],
  'recommendation':'rework-required' if fs else 'accepted',
  'zh_form':q['item']['zh_form'],'english_main':q['selection']['english_main'],
  'independent_reason':notes[i], 'findings':fs,
  'source_anchor':q['item']['context_anchor'],
  'exact_P_projection_pointer':f'/item_records/{i}/exact_current_projection',
  'actual_use_lines_1based':[a for a,b in uses],
  'inherited_limit_exact':ar.get('effective_local_limit'),
  'inherited_limit_priority':'按当前P的明确后继及review.md指定局部优先级消费；F02所指错误归属不在本C支持范围。',
  'effective_A_locator':p['effective_inherited_literary_chain']['selection_locator']})
review={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3',
 'batch_id':n.P['batch_id'],'producer_receipt_id':'RCP-20261013-6046','producer_output_sha256':PSHA,
 'subject_sha256':SUBJECT,'reviewer_task_id':TASK,'reserved_review_receipt_id':'RCP-20261013-6047',
 'actual_producer_task_id':'/root/m3_p_culture_techniques','input_manifest_sha256':M2,
 'date':'2026-10-13','recommendation':'rework-required','status':'completed-counter-review-not-adjudication',
 'scope_statement':'445项全部逐项意见；443项建议采用、2项限定返修。accepted仅为C建议枚举，非正式接受。',
 'findings':findings,'item_reviews':items,'readable_review':'review.md','reading_scope':'reading-scope.md',
 'input_locks':'input-locks.json','identity':'identity.json','qa':'qa-report.json'}
dump('counter-review.json',review)
with (n.JOB/'item-review.tsv').open('w',encoding='utf-8',newline='') as f:
 keys=['item_id','item_subject_sha256','zh_form','english_main','recommendation','independent_reason','findings','source_anchor','actual_use_lines_1based','inherited_limit_exact','effective_A_locator']
 w=csv.DictWriter(f,fieldnames=keys,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader()
 for r in items:w.writerow({**r,'findings':';'.join(r['findings']),'actual_use_lines_1based':';'.join(map(str,r['actual_use_lines_1based']))})
dump('identity.json',{'task_id':TASK,'role':'counter-reviewer','identity_source':'host stdout.jsonl first thread.started event only','event':identity,'event_sha256_utf8_no_eol':n.sha((n.JOB/'stdout.jsonl').open('rb').readline().rstrip(b'\r\n')),'producer_task_id':'/root/m3_p_culture_techniques','adjudicator_task_id':None,'reserved_receipt_id':'RCP-20261013-6047','not_a_formal_receipt':True})
# Hash all supplied confirmation/archive binding files. Reading scope is separate.
checks={}
def lock(path,expected=None,kind='input'):
 key=(path,expected)
 if key in checks:return
 resolved=n.resolve(path,expected);b=(n.ROOT/resolved).read_bytes();actual=n.sha(b)
 checks[key]={'path':path,'readable_path':resolved,'expected_sha256':expected,'sha256':actual,'bytes':len(b),'matches':not expected or actual==expected,'check_kind':kind}
lock(n.P_PATH,PSHA,'exact-signed-P')
for a in n.P['attachments']:lock(a['candidate_local_path'],a['sha256'],'P-attachment')
lock(n.P['complete_literary_evidence_archive']['candidate_local_path'],n.P['complete_literary_evidence_archive']['sha256'],'archive-index-only')
for a in n.P['actual_producer_confirmation']['confirmation_and_interpretation_artifacts']:lock(a['path'],a['sha256'],'P-confirmation')
bindings='build/native-construction/m3-p-culture-techniques-20261013/final-standard-inspection-v12-20261013/effective-literary-archive-bindings.jsonl'
for row in [json.loads(s) for s in n.read(bindings).splitlines()]:lock(row['original_path'],row['sha256'],'supplied-archive-binding-mechanical-only-unless-reading-scope-listed')
root='build/native-construction/m3-p-culture-techniques-20261013/final-standard-techniques-20261013/'
lock(root+'output-locks.json','3F4BB148770411E8BBCB382DB16AF89BA1EFED145A792B91B74345274A437D4B')
def walk_locks(x):
 if isinstance(x,dict):
  if isinstance(x.get('path'),str) and re.fullmatch('[A-Fa-f0-9]{64}',x.get('sha256','')):lock(x['path'],x['sha256'],'P-local-lock')
  for v in x.values():walk_locks(v)
 elif isinstance(x,list):
  for v in x:walk_locks(v)
for p in (root+'output-locks.json',root+'input-locks.json'):walk_locks(json.loads(n.read(p)))
for p in ['AGENTS.md','data/cli-construction/m3-final-ready-counters-common-20261013.txt','data/governance/schema.md','docs/editorial/codex-governance.md','scripts/novel_pipeline.py','build/native-construction/m3-p-culture-techniques-20261013/producer-preparation.md','build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/producer-strategy-supplement.md','build/native-construction/m3-p-culture-techniques-20261013/strategy-supplement-20261013/five-elements-proposal-addendum.md','build/cli-construction/m3-title-technique-local-producers-20261011-dp/job-02/producer.md','build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01/review-decisions.json']:
 lock(p,kind='read-input-see-scope')
lock('build/zh-critical.txt','D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A','generated-text-hash-not-full-new-reading')
lock('build/manifests/paragraphs.jsonl','EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204','source-window-extraction')
dump('input-locks.json',{'reviewer_task_id':TASK,'files':list(checks.values()),'scope_warning':'Hash checks include the supplied four-package archive binding set; this is not a claim of literary review of all four packages. Exact literary reading/unchanged inheritance boundaries are in reading-scope.md.'})
# Use current pipeline's actual required-key constants without executing its guard or writer.
tree=ast.parse(n.read('scripts/novel_pipeline.py'));required={}
for st in tree.body:
 if isinstance(st,ast.Assign):
  for t in st.targets:
   if isinstance(t,ast.Name) and t.id in ('M3_N2N4_REVIEW_REQUIRED_KEYS','M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS'):required[t.id]=ast.literal_eval(st.value)
assert required['M3_N2N4_REVIEW_REQUIRED_KEYS']<=review.keys()
assert all(required['M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS']<=r.keys() for r in items)
assert len({r['item_id'] for r in items})==445
assert all(r['item_id']==p['item_id'] and r['item_subject_sha256']==p['item_subject_sha256'] for r,p in zip(items,n.P['item_records']))
assert all(r['matches'] for r in checks.values())
assert len(n.USES)==905
assert all(len(use_by_item[p['item_id']])==2 for p in n.P['item_records'])
ops=[json.loads(s) for s in n.read(n.attachment('current-P-use-carrier-operations.jsonl')).splitlines()]
n4=[json.loads(s) for s in n.read(n.attachment('exact-P-promotion-representations.jsonl')).splitlines()]
assert len(ops)==8 and len(n4)==7
operation_checks=[]
for op in ops:
 targets=[u for u in n.USES if u['association']['source_key_sha256']==op['source_key_sha256']]
 assert len(targets)==1
 value=targets[0]['current_projection']
 for part in op['json_pointer'].strip('/').split('/'):
  value=value[part.replace('~1','/').replace('~0','~')]
 assert value==op['after'],(op['item_id'],op['json_pointer'])
 operation_checks.append({'item_id':op['item_id'],'json_pointer':op['json_pointer'],'matches':True})
for r in n4:
 item=next(x for x in n.P['item_records'] if x['item_id']==r['item_id'])
 assert item['n4_system_review']['promotion_representation']==r['after']
all_sources=[]
for p in n.JOB.glob('source-window-*.json'):all_sources+=json.loads(p.read_text(encoding='utf-8'))
dump('qa-report.json',{'reviewer_task_id':TASK,'status':'passed-limited-format-and-linkage-checks','checked_input_locks':len(checks),'hash_mismatches':[],
 'item_count':445,'unique_item_count':445,'authored_distinct_opinion_count':445,'counts':dict(collections.Counter(r['recommendation'] for r in items)),
 'schema_constants_from_current_pipeline':{k:sorted(v) for k,v in required.items()},'item_subjects_match_exact_P':True,'exact_P_SHA256':PSHA,'M3_subject_SHA256':SUBJECT,'M2_manifest_SHA256':M2,
 'actual_use_records':905,'anchor_and_selection_records':890,'other_local_after_records':14,'techniques_root_record':1,'N4_explicit_representations':7,'current_P_carrier_operations':8,
 'current_P_operations_match_materialized_fields':operation_checks,'N4_exact_relationship_values_match':True,
 'direct_source_window_unique_paragraphs':len({r['paragraph_id'] for r in all_sources}),
 'checks_not_claimed':['full standard validator with formally registered P/C/A','new M2 guard or recomputed M2 acceptance','M3 subject regeneration from installed formal tables','literary correctness by deterministic code','M3 PROJECT acceptance','end-to-end verification of all 18 packages'],
 'findings_preserved':['F01','F02'],'limitations':'P receipt is supplied/reserved for formal registration; no fake registry, adjudicator or accepted receipt was created.'})
print(json.dumps({'items':445,'counts':dict(collections.Counter(r['recommendation'] for r in items)),'input_locks':len(checks),'unique_source_paragraphs':len({r['paragraph_id'] for r in all_sources})},ensure_ascii=False))
