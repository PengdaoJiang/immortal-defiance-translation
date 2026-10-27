"""Serialize this C's authored judgments and perform bounded format/link QA.
No literary decisions are inferred by this script; no project files are written.
"""
import inspect_review as s
import ast,csv,json,collections,re,pathlib
if (s.JOB/'output-locks.json').exists():raise SystemExit('Frozen job: no rewrite allowed')
TASK='01a13436-53b0-74d2-8d44-ff6f210a82e1'
B='build/native-construction/m3-p-culture-techniques-20261013/'
CONF=B+'final-standard-allusions-20261013/'
P_SHA='67711EDED337A9741A81C05CB1536DF44A24E10C262DF9CADC92BDF03E1C0599'
ARCH_SHA='9320A8DE35906347F083D75333DCA62BB7C4464CA02CA2AD6F38DC1319483169'
def write(name,obj):
 (s.JOB/name).write_text(s.dump(obj)+'\n',encoding='utf-8')
def ptr(v,p):
 for x in p.strip('/').split('/'):
  if x:v=v[int(x)] if isinstance(v,list) else v[x]
 return v
checks=[]
def check(name,ok,detail=None):
 checks.append({'check':name,'pass':bool(ok),'detail':detail})
 if not ok:raise AssertionError(name+': '+str(detail))
first=json.loads((s.JOB/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0])
check('real thread.started',first.get('type')=='thread.started' and first.get('thread_id')==TASK,first)
check('distinct P/C',TASK!=s.P['producer_task_id'])
check('exact signed P SHA',s.sha((s.ROOT/s.P_PATH).read_bytes())==P_SHA)
check('exact archive-index-v9 SHA',s.sha((s.ROOT/s.P['complete_literary_evidence_archive']['candidate_local_path']).read_bytes())==ARCH_SHA)
check('original P output-lock',s.sha((s.ROOT/(CONF+'output-locks.json')).read_bytes())=='7312AF4B9FDDB1B4DF9B1EC80DA6633937EA0C52EF3D5906A479D3F1AAABF03D')
inputs={}
def lock(path,expected=None,role='read input'):
 b=(s.ROOT/path).read_bytes();h=s.sha(b)
 if expected:check('input '+path,h==expected,{'expected':expected,'actual':h})
 inputs[path]={'path':path,'sha256':h,'bytes':len(b),'use':role}
 return b
for p in ['AGENTS.md','data/cli-construction/m3-final-ready-counters-common-20261013.txt','data/governance/schema.md','docs/editorial/codex-governance.md','data/nomenclature/schema.md','scripts/novel_pipeline.py',s.P_PATH]:lock(p)
lock(CONF+'output-locks.json')
for fn in ['input-locks.json','output-locks.json']:
 doc=json.loads(s.read(CONF+fn))
 for key in ['files','shared_confirmation_files']:
  for f in doc.get(key,[]):lock(f['path'],f['sha256'],'exact P confirmation input/output binding; hash verification, reading scope separate')
for a in s.P['attachments']:lock(a['candidate_local_path'],a['sha256'],'complete current attachment; JSON metadata mechanical and unique literary text read')
lock(s.P['complete_literary_evidence_archive']['candidate_local_path'],ARCH_SHA,'archive lookup, not whole archive reading')
# Only the effective ALLUSIONS P/C/A and directly consumed readable dependencies.
arcids=[605,4918,4919,4920,4921,4922,4923,4924,4925,4926,4794,4795,4796,4797,4798,777,778,779,782,785,791,1264,1265,1266,1267,1531,4928]
for n in arcids:
 a=s.ARCH['files'][n];lock(a['candidate_local_path'],a['sha256'],'effective chain exact copy: '+a['original_path'])
for p in [B+'producer-preparation.md',B+'external-reading-note.md',B+'strategy-supplement-20261013/producer-strategy-supplement.md',B+'strategy-supplement-20261013/five-elements-proposal-addendum.md',B+'final-candidate-check-20261013/producer-candidate-check.md',B+'final-candidate-check-20261013/669-current-producer-disposition.md','build/manifests/paragraphs.jsonl','build/cli-construction/m3-final-natural-producers-20261007-bp/job-01/n2-contact/analects.html']:
 lock(p,role='bounded applicable section / recorded window; see reading-scope.md')
check('current Chinese paragraph version',inputs['build/manifests/paragraphs.jsonl']['sha256']=='EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204')
auth=list(csv.DictReader((s.JOB/'authored-item-opinions.tsv').open(encoding='utf-8'),delimiter='\t'))
authmap={'NOM-%06d'%int(r['item_number']):r for r in auth}
items=s.P['item_records'];itemmap={x['item_id']:x for x in items}
check('174 authored unique opinions',len(auth)==len(authmap)==174 and set(authmap)==set(itemmap))
manifest=json.loads(s.read(s.attachment('input-manifest.json')))
canonical=s.sha(json.dumps(manifest,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
check('canonical M2 manifest SHA',canonical==s.P['input_manifest_sha256'],canonical)
check('M2 item bindings',manifest['item_inputs']==[{'item_id':i['item_id'],'m2_item_subject_sha256':i['m2_item_subject_sha256']} for i in items])
uses=s.lines(s.attachment('actual-use-current.jsonl'))
check('348 aggregate records: exactly two carriers per item',len(uses)==348 and collections.Counter(u['current_projection']['item_id'] for u in uses)==collections.Counter({k:2 for k in itemmap}))
usebindings=[]
for n,u in enumerate(uses,1):
 cp=u['current_projection'];i=itemmap[cp['item_id']]
 check('current main carrier '+str(n),cp['selected_english_main']==i['exact_current_projection']['selection']['english_main'])
 usebindings.append({'line_1_based':n,'item_id':i['item_id'],'source_key_sha256':u['association']['source_key_sha256'],'aggregate_line_1_based':u['association']['aggregate_line_1_based'],'payload_type':'source-anchor' if n<=174 else 'selection-and-complete-usage','raw_record_sha256':u['raw_source']['raw_record_sha256']})
ops=s.lines(s.attachment('current-P-use-carrier-operations.jsonl'))
check('nine field operations and nine current P provenance additions',len(ops)==18)
for op in ops:
 u=uses[op['standard_package_line_1_based']-1]
 check('exact current operation '+op['item_id']+op['json_pointer'],ptr(u['current_projection'],op['json_pointer'])==op['after'])
n4=s.lines(s.attachment('exact-P-promotion-representations.jsonl'))
check('five explicit N4 representations',len(n4)==5)
for n in n4:check('N4 '+n['item_id'],itemmap[n['item_id']]['n4_system_review']['promotion_representation']==n['after'])
check('shared47/shared3',len(s.lines(s.attachment('shared-package-bounded-records.jsonl')))==47 and len(s.lines(s.attachment('shared-additional-source-records.jsonl')))==3)
# Compare complete old/new payload against its readable dossier, then reproduce the three effective documents in memory.
payload=json.loads(s.read(s.ARCH['files'][1531]['candidate_local_path']))
diff=s.read(s.ARCH['files'][4920]['candidate_local_path'])
check('38 old/new readable complete',len(payload['changes'])==38 and all(c['old'] in diff and c['new'] in diff for c in payload['changes']))
for oldid,newid in [(4922,605),(4923,4918),(4924,4919)]:
 a=s.ARCH['files'][oldid];raw=(s.ROOT/a['candidate_local_path']).read_bytes();cs=[c for c in payload['changes'] if c['source_path']==a['original_path']]
 for c in sorted(cs,key=lambda c:c['locator']['byte_start_0based'],reverse=True):
  p=c['locator'];start=p['byte_start_0based'];end=p['byte_end_exclusive']
  check(c['change_id']+' exact old bytes',raw[start:end]==c['old'].encode())
  raw=raw[:start]+c['new'].encode()+raw[end:]
 check('BP plus CN reproduces effective '+str(newid),s.sha(raw)==s.ARCH['files'][newid]['sha256'])

# Authored, narrow evidence findings. Script locates exact current fields; it does not decide their merits.
findings_authored={
10:(['ENPR-000015'],'Owen鹊巢/离骚/李白宴序这一通用定位没有指到相忘的所列整句。有效N2 E03只沿Legge完整相关段作水域/相互比较；不能把另一自拟措辞写成已核Owen原句。','E03 / item10'),
439:(['ENPR-000535'],'当前hear the Way at dawn and die at dusk是对Legge IV.8的改写；已存analects.html原句为If a man in the morning hear the right way, he may die in the evening without regret。可作分析比较，非该英文串的精确attestation。小说主选born保持不变。','E04 / item439-440'),
440:(['ENPR-000537'],'当前one who hears the Way at dawn may die at dusk是Legge句的改写而非原字串，且小说朝生不等经典朝闻。有效链已明确这一比较限度，attested标签须准确表示。','E04 / item439-440'),
496:(['ENPR-000605'],'所挂SRC-M3-DMU-IDIOM-DICT的allowed_use明确仅出版/检索域，notes明确no individual entry claimed here；它不能为usurp another\'s nest提供当前标称的精确已核单条词目。','item496；P内linked_sources的allowed_use/notes'),
500:(['ENPR-000609'],'当前our Ways differ不是已存Legge XV.39的Those whose courses are different cannot lay plans for one another；current locator写15.40，还须与本电子版39的分章准确对应。有效P仅以道路不同作比较并不补小说后半。应分别记录自拟短式与专业原句。','E04 / item500'),
581:(['ENPR-000702','ENPR-000703'],'HKBU实际是Sorby 2014博士论文Translating Western Musicals into Chinese: Texts, Networks, Consumers，E15限于其dimmed lights/回首解释。当前SRC却记为另一题名的peer-reviewed-research/journal-article；Owen鹊巢/离骚/宴序定位也未定位本英句。','E15 / item581'),
782:(['ENPR-000916'],'LOC Chinese Romanization Guidelines只支拼音，当前source.allowed_use也明确not semantic translation evidence；不能把Ancestor Peng列为该源精确attested语义译例。Pengzu主选与传闻限制保留。','E03 / item782；LOC allowed_use'),
839:(['ENPR-000974','ENPR-000975'],'有效N2 item839明确未得到可核的专业整句英语，herd boy/points/afar由P自拟；现行两行仍称direct-precedent/attested/verified，且Owen通用定位没有本句。须给出真实已锁精确见证或将这些未采用线索退出当前已核资格。','item839'),
890:(['ENPR-001028'],'当前把over boundless desert, lonely smoke rises straight列为Owen Anthology精确译例，却仅给鹊巢/离骚/宴序定位。有效N2 E11/E12是另一Owen书High Tang及Yip的具体诗学窗口；那些比较不等于该源/该串已核。','E11/E12 / item890'),
975:(['ENPR-001118'],'Owen当前通用定位只列鹊巢/离骚/李白宴序，未指长恨歌的此整句。有效N2 E09实际采用Giles长恨歌相关段作动作/美的比较；不能据此给另一来源的自由措辞补精确见证。','E09 / item975'),
1065:(['ENPR-001209'],'SRC-M3-LEGGE-MENCIUS仍把Gutenberg3100署作Works of Mencius并挂II.A.2；有效N2 E05及失败史已明确该页实为Prolegomena、采用Van Norden局部。当前attested/verified和错误书目须继承该处分。','E05 / item1065 / N2失败记录'),
1154:(['ENPR-001303'],'所挂SEP Daoism的定位与allowed_use仅为道的guide/way及修持概念；不能担保our fleeting life resembles a dream这一诗句串的精确见证。有效N2 E09/E10明确仅共享梦生意象而非桃花园序完整对译。','E09/E10 / item1154；SEP Dao allowed_use'),
1201:(['ENPR-001352'],'SEP Metaphysics所给定位仅道气阴阳五行卦天的术语范围，不支持age, creeping on, is about to reach me整行的精确诗译见证。有效N2 E13采用Hawkes渐老段；P自己的节奏调整不能改署给该概念页。','E13 / item1201；SEP Metaphysics locator'),
1456:(['ENPR-001618','ENPR-001619'],'与581共享的HKBU来源被误题为辛词译介期刊文章，而实际E15为Sorby博士论文里的解释。另列Owen鹊巢/离骚/宴序定位并不指all at once, looking back；须准确区分解释参证与已核原字串。','E15 / item1456')
}
findings=[]
for num,(enprs,reason,basis) in findings_authored.items():
 iid='NOM-%06d'%num;n=next(n for n,i in enumerate(items) if i['item_id']==iid);x=items[n]['exact_current_projection']
 targets=[]
 for eid in enprs:
  j=next(j for j,e in enumerate(x['english_precedents']) if e['precedent_id']==eid);e=x['english_precedents'][j]
  check('finding current attested/verified '+eid,e['evidence_type']=='attested' and e['status']=='verified')
  src=next(z for z in x['linked_sources'] if z['source_id']==e['source_id'])
  targets.append({'json_pointer':'/item_records/%d/exact_current_projection/english_precedents/%d'%(n,j),'exact_current_ENPR':e,'exact_linked_source':src})
 findings.append({'finding_id':'C-ENPR-%06d'%num,'item_id':iid,'recommendation':'rework-required','basis_in_complete_effective_N2':basis,'reason':reason,'targets':targets,'minimal_repair':'只处理这些当前证据资格/精确定位及所指书目；沿已锁N2作准确见证、分析对应或不采用的区分，由原P确认具体后继。旧记录保史，当前主译和全部已裁用法不因此重选，不要求等量新源或网络负证明。'})
check('findings equal authored rework scope',set(findings_authored)=={int(r['item_number']) for r in auth if r['recommendation']=='rework-required'})
write('current-field-findings.json',{'reviewer_task_id':TASK,'producer_output_sha256':P_SHA,'findings':findings,'scope':'14 items, 17 named ENPR records; source metadata within those same links. No assertion of absence throughout the cited books or the internet.'})
reviews=[]
for n,i in enumerate(items):
 a=authmap[i['item_id']]
 reviews.append({'item_id':i['item_id'],'item_subject_sha256':i['item_subject_sha256'],'recommendation':a['recommendation'],'reason':a['reason'],'reviewed_current_item_pointer':'/item_records/'+str(n),'selected_english_main_reviewed':i['exact_current_projection']['selection']['english_main'],'actual_use_attachment_lines_1_based':[j+1 for j,u in enumerate(uses) if u['current_projection']['item_id']==i['item_id']],'effective_chain_disposition':'继承有效旧A在其真实范围的取舍；本轮精确P全部当前字段、完整用法与明确后继已反审。具体理由与限制见本项及review.md。','current_field_findings':['C-ENPR-%06d'%int(a['item_number'])] if a['recommendation']=='rework-required' else []})
counter={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':s.P['batch_id'],'producer_receipt_id':'RCP-20261013-6013','producer_output_sha256':P_SHA,'subject_sha256':s.P['subject_sha256'],'reviewer_task_id':TASK,'producer_task_id':s.P['producer_task_id'],'review_date':'2026-10-13','context_policy':'isolated-context','input_manifest_sha256':s.P['input_manifest_sha256'],'item_reviews':reviews,'recommendation_summary':{'accepted':160,'rework-required':14,'unresolved':0},'readable_review':'review.md','item_opinions':'item-opinions.md','field_findings':'current-field-findings.json','reading_scope':'reading-scope.md','limits':'C recommendations only; no A, formal receipt, installation, M3 acceptance, whole-project transmission verdict or new M2 guard.'}
write('counter-review.json',counter)
md=['# ALLUSIONS 174项逐项独立C意见','',f'C：`{TASK}`；准确P：`{P_SHA}`。accepted只是本C建议采用，最终由不同真实A处分。每项绑定完整当前item subject，意见按意义、所在位置/声源、声音、构形、语域、误联想综合判断；不重开有效旧A已裁取舍。','']
for r in reviews:
 md+=['## '+r['item_id']+' — '+r['selected_english_main_reviewed'],'', '**'+r['recommendation']+'**。'+r['reason'],'','受审item subject：`'+r['item_subject_sha256']+'`；当前聚合用法行：'+','.join(map(str,r['actual_use_attachment_lines_1_based']))+'。','']
(s.JOB/'item-opinions.md').write_text('\n'.join(md),encoding='utf-8')
write('identity.json',{'task_id':TASK,'role':'counter-reviewer','stage':'M3','scope_id':s.P['batch_id'],'identity_source':'own stdout.jsonl first thread.started; no owner/environment inheritance','thread_started_record':first,'producer_task_id':s.P['producer_task_id'],'reserved_C_receipt':'RCP-20261013-6014','reserved_A_receipt':'RCP-20261013-6015','receipt_created':False,'adjudicator_task_id':None})
write('actual-use-review-bindings.json',{'reviewer_task_id':TASK,'attachment_sha256':inputs[s.attachment('actual-use-current.jsonl')]['sha256'],'records':usebindings,'literary_reading':'完整载体中的独有文本实读；逐字段相同P/C/A/当前P说明无损去重，映射见reading-views，不把348作独立原文次数。'})
write('input-locks.json',{'task_id':TASK,'role':'counter-reviewer','files':list(inputs.values()),'reading_not_inferred_from_hash':True})
tree=ast.parse(s.read('scripts/novel_pipeline.py'));const={}
for node in tree.body:
 if isinstance(node,ast.Assign):
  for target in node.targets:
   if isinstance(target,ast.Name) and target.id in ['M3_N2N4_REVIEW_REQUIRED_KEYS','M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS']:
    const[target.id]=ast.literal_eval(node.value)
check('existing pipeline root required keys',set(const['M3_N2N4_REVIEW_REQUIRED_KEYS'])<=set(counter))
check('existing pipeline per-item required keys',all(set(const['M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS'])<=set(r) for r in reviews))
check('canonical recommendations',all(r['recommendation'] in {'accepted','rework-required','unresolved'} for r in reviews))
check('item subjects exact',all(r['item_subject_sha256']==itemmap[r['item_id']]['item_subject_sha256'] for r in reviews))
check('160/14/0 exact',dict(collections.Counter(r['recommendation'] for r in reviews))=={'accepted':160,'rework-required':14})
write('format-qa.json',{'task_id':TASK,'checks':checks,'passed':True,'scope':'existing pipeline required-key format, exact hashes, identity, item/M2-manifest linkage, current carrier operations, complete BP+CN composition. No fake receipts or whole-stage validator pass.','not_run':['formal receipt registry validation','new M2 guard','M3 complete acceptance or whole-project transmission verification']})
print(s.dump({'opinions':len(reviews),'summary':counter['recommendation_summary'],'findings':len(findings),'ENPRs':sum(len(f['targets']) for f in findings),'input_files':len(inputs),'checks':len(checks),'passed':True}))
