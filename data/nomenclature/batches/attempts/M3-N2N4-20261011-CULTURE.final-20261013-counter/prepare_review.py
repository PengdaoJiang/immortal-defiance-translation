import sys
sys.dont_write_bytecode=True
import csv,importlib,json,pathlib,hashlib,collections
from audit_view import ROOT,JOB,P,d,sha,asset,leaves
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as pipeline

TASK='01a13436-53bc-7642-baaf-c64f139652cc'
EXPECTED_P='123F900C4AFB6DCA6D6B8DCD6C7C907D00C590BD8C64A37463A3452A6B2EB84C'
INDEX=d['complete_literary_evidence_archive']['candidate_local_path']
def dump(name,v):
 (JOB/name).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def jsonlines(name,v):
 (JOB/name).write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in v)+'\n',encoding='utf-8')
def iid(n):return 'NOM-'+str(n).zfill(6)
items={x['item_id']:x for x in d['item_records']}
positions={x['item_id']:n for n,x in enumerate(d['item_records'])}
ban=[15,20,93,333,410,428,511,590,595]
hau=[94,112,141,221,296]
flags=collections.defaultdict(list)
for n in ban:flags[iid(n)].append('C01')
for n,f in [(420,'C02'),(221,'C03'),(369,'C04'),(1073,'C05')]:flags[iid(n)].append(f)
for n in hau:flags[iid(n)].append('C06')
flags[iid(112)].append('C05')
flags[iid(333)].append('C07')
assert len(flags)==17
opinions={iid(int(r['number'])):r['independent_reason'] for r in csv.DictReader((JOB/'item-opinions-source.tsv').open(encoding='utf-8'),delimiter='\t')}
assert set(opinions)==set(items) and len(opinions)==206
first=(JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline().rstrip('\r\n')
event=json.loads(first);assert event['type']=='thread.started' and event['thread_id']==TASK
identity={'task_id':TASK,'role':'counter-reviewer','context_policy':'isolated-context','model_requirement':'GPT-6 Astra/xhigh (host dispatch; no independent process/model attestation by this dossier)','identity_source':'stdout.jsonl first thread.started; not owner/environment','thread_started_event':event,'event_text_sha256':hashlib.sha256(first.encode()).hexdigest().upper(),'producer_task_id':d['producer_task_id'],'producer_output_sha256':EXPECTED_P,'reserved_counter_receipt_id':'RCP-20261013-6020','receipt_state':'reserved; main writer alone may register completed C','no_adjudication':True}
dump('identity.json',identity)
reviews=[]
for n,i in enumerate(d['item_records']):
 x=i['exact_current_projection'];key=i['item_id']
 reviews.append({'item_id':key,'item_subject_sha256':i['item_subject_sha256'],'recommendation':'rework-required' if key in flags else 'accepted','zh_form':x['item']['zh_form'],'reviewed_english_main':x['selection']['english_main'],'independent_reason':opinions[key],'finding_ids':flags.get(key,[]),'producer_item_pointer':f'/item_records/{n}','actual_use_record_numbers_1_based':[k for k,v in enumerate(asset('actual-use-current.jsonl'),1) if key in v.get('current_projection',v).get('associated_item_ids',[]) or key==v.get('current_projection',v).get('item_id')],'evidence_interpretation':'Exact current fields + attached CU > BZ > BL effective P/C/A, bounded local successors and full actual-use conditions; see reading-scope.md and use-review.md.'})
out={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':d['batch_id'],'producer_receipt_id':'RCP-20261013-6019','producer_output_sha256':EXPECTED_P,'subject_sha256':d['subject_sha256'],'counter_reviewer_task_id':TASK,'context_policy':'isolated-context','input_manifest_sha256':d['input_manifest_sha256'],'recommendation':'rework-required','recommendation_counts':dict(collections.Counter(x['recommendation'] for x in reviews)),'item_reviews':reviews,'readable_review':'review.md','findings':'findings.json','actual_use_review':'use-review.md','actual_use_dispositions':'actual-use-dispositions.jsonl','n4_relationship_reviews':'n4-relationship-reviews.json','reading_scope':'reading-scope.md','limits':['accepted is a C recommendation only, not an A disposition or batch acceptance','No approval of repaired/future bytes','No formal registration, installation, source/NAME/M2 change, new ID allocation or translation']}
dump('counter-review.json',out)
lines=['# CULTURE 全206项独立C意见','',f'C：`{TASK}`；受审P：`{EXPECTED_P}`。accepted仅为建议采用，17项返修不预签修后版本。','', '| 项目 | 中文／受审主选 | C建议 | 独立理由 |','|---|---|---|---|']
for r in reviews:lines.append('| '+r['item_id']+' | '+r['zh_form']+' / '+r['reviewed_english_main'].replace('|','\\|')+' | '+r['recommendation']+(' '+','.join(r['finding_ids']) if r['finding_ids'] else '')+' | '+r['independent_reason']+' |')
(JOB/'item-review.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

findings=[]
def add(fid,ids,title,reason,repair,pointers):
 findings.append({'finding_id':fid,'item_ids':[iid(n) for n in ids],'severity':'rework-required-current-carrier','title':title,'independent_reason':reason,'minimal_repair':repair,'locations':pointers,'preserve':'Immutable P/C/A and raw/before history; unchanged main choices, source Chinese/NAME/M2 and use conditions; new bytes require same actual P and applicable distinct C/A.'})
loc=[]
for n in ban:
 key=iid(n);ix=positions[key];o=items[key]['exact_current_projection']['promotion']['owner_rows'][0]
 loc.append({'path':P,'json_pointer':f'/item_records/{ix}/exact_current_projection/promotion/owner_rows/0/en_forbidden','item_id':key,'owner_id':o['term_id'],'current':o['en_forbidden'],'valid_current_main':items[key]['exact_current_projection']['selection']['english_main']})
add('C01',ban,'九项当前禁用栏误禁主选／有效构式','15/20/93/428/511/590/595为同字主选；410的Reincarnation只是合法词形大小写。333的the Buddha明在BL336已裁完整谚语，当前198P106支持第三方情面，不能以禁用阻断。','在新当前表示移除确切冲突禁项或给出不误伤主选／合法构式的明确限定；其余禁项按原理由保留，不全局casefold、不改历史rejected候选。',loc)
key=iid(420);ix=positions[key];i=items[key];x=i['exact_current_projection']
loc=[{'path':P,'json_pointer':f'/item_records/{ix}/exact_current_projection/selection/english_main','current':x['selection']['english_main']},{'path':P,'json_pointer':f'/item_records/{ix}/n4_system_review/canonical_rendering','current':i['n4_system_review']['canonical_rendering']},{'path':P,'json_pointer':f'/item_records/{ix}/exact_current_projection/promotion/owner_rows/0/en_preferred','current':x['promotion']['owner_rows'][0]['en_preferred']}]
for j,r in enumerate(x['rendering_candidates']):
 if r['rendering_id']==i['selected_rendering_id']:loc.append({'path':P,'json_pointer':f'/item_records/{ix}/exact_current_projection/rendering_candidates/{j}/english_form','rendering_id':r['rendering_id'],'current':r['english_form']})
for n,v in enumerate(asset('actual-use-current.jsonl'),1):
 cur=v.get('current_projection',v)
 if cur.get('item_id')==key:
  pointers=['/current_projection'+ptr for ptr,value in leaves(cur) if value=="the opening of Heaven's Way"]
  loc.append({'attachment':'actual-use-current.jsonl','record_1_based':n,'current_selected_head':cur['selected_english_main'],'current_head_pointers':pointers,'payload_rule':'Exact equal current head scalars above follow CU; quoted old choice_text/before/ historical source remains historical'})
add('C02',[420],'天道开启当前头未接CU已裁Heavenly Dao','CU明确撤Heaven\'s Way，DD逐项支持该覆盖，完整A令CU优先。当前P没有420反向新提案，selection与实际用法54/260仍旧头，构成真实合成漏接。','恢复既裁the opening of the Heavenly Dao；标题The Heavenly Dao Opens；当地when the Heavenly Dao opens and the immortal gates become accessible。仅修当前有效头及明确当前派生，保253鼎数未知、254问期、273/277估期、278实开和历史原行。',loc)
for fid,num,pr,title,reason,repair in [
 ('C03',221,'ENPR-000287','元神SEP正证资格未承限定','BZ-n2第11行明确在所查SEP未检出primordial或Original Spirit，不准该ENPR当已核逐词出处；当前仍evidence_type=attested、status=verified。','准确承接该记录的非逐词正证限制，可保历史比较但不能继续作已核直接译例；原日期及未检出范围保留。original spirit及Golden Elixir有效支持不重选。'),
 ('C04',369,'ENPR-000454','浩然之气比较式仍标逐词正证','当前english_form是vast righteous qi，BL-n2第49行明确该旧attested不能当已核原字串；主选vast upright qi属文学改造。','将当前记录证据资格与已有有限比较一致；不把english_form改成主选后继续称attested。flood-like qi的实际专业比较及原访问限度保留。'),
 ('C05',1073,'ENPR-001218','彼岸仍连已废toh263题名／定位','当前linked_sources的SRC-M3-84000-OTHER-SHORE仍为错题名The Perfection of Wisdom Mother in One Syllable与toh263.pdf；CU-n2第9–11及DD外审43明确废该旧定位，用Toh19有限页段。','在当前可消费证据中落实已经锁定的Toh19标题、URL和P实际ap1.22/p17、note54/p26接触范围；DD2026-10-11仅壳页照留。旧toh263只作失败历史，不伪造新访问日或新全文阅读。编号归唯一出口。')]:
 key=iid(num);ix=positions[key];xp=items[key]['exact_current_projection'];j=next(j for j,e in enumerate(xp['english_precedents']) if e['precedent_id']==pr)
 pp=[{'path':P,'json_pointer':f'/item_records/{ix}/exact_current_projection/english_precedents/{j}','precedent_id':pr,'current':xp['english_precedents'][j]}]
 if num==1073:
  j=next(j for j,s in enumerate(xp['linked_sources']) if s['source_id']=='SRC-M3-84000-OTHER-SHORE')
  pp.append({'path':P,'json_pointer':f'/item_records/{ix}/exact_current_projection/linked_sources/{j}','current':xp['linked_sources'][j]})
 if num==1073:
  y=items[iid(112)]['exact_current_projection'];jj=next(jj for jj,s in enumerate(y['linked_sources']) if s['source_id']=='SRC-M3-84000-OTHER-SHORE')
  pp.append({'path':P,'json_pointer':f'/item_records/{positions[iid(112)]}/exact_current_projection/linked_sources/{jj}','item_id':iid(112),'current':y['linked_sources'][jj]})
  reason+=' 同一失配来源还在112黄泉的ENPR158比较关联中，不能以共享源之名继续携带错误题名。'
  repair+=' 112只清楚撤去或限定该失效比较；不把彼岸Toh19自动改成Yellow Springs逐词出处，黄泉既裁Nickerson预览限度沿原链。'
 add(fid,[num,112] if num==1073 else [num],title,reason,repair,pp)
loc=[]
for n in hau:
 key=iid(n);ix=positions[key];rows=items[key]['exact_current_projection']['linked_sources'];j=next(j for j,s in enumerate(rows) if s['source_id']=='SRC-M3-HAU-SOUL')
 loc.append({'path':P,'json_pointer':f'/item_records/{ix}/exact_current_projection/linked_sources/{j}/title','item_id':key,'source_id':'SRC-M3-HAU-SOUL','current':rows[j]['title'],'locator':rows[j]['locator']})
add('C06',hau,'同一HAU来源五项当前投影题名失配','同一10.14318/hau7.2.023 URL的已锁BZ/DD实际文献为Andrew B. Kipnis, Governing the souls of Chinese modernity, HAU7(2),2017,217–238；五项当前却写Soul and the ancestral in Chinese thought。不能用正确的外围案卷掩盖错误书目头。','只把当前共享来源题名／对应书目修为已锁文献并准确传入这五项；不改历史访问日期，不补读全篇，不将题名修正升级为origin spirit等各字串的新增逐词正证。',loc)
add('C07',[333],'佛的当前TERM拼音误用fu','当前198P106的佛面及267佛像是Buddha义，读fo；fu只会误引仿佛的读音。此项NAME分析为空，错误落在实际M3 owner TERM-0217。','仅将当前TERM-0217.pinyin的fu纠正为fo（现有不标调表示）；Buddha主名、中文M2、NAME及历史原稿不改。',[{'path':P,'json_pointer':'/item_records/30/exact_current_projection/promotion/owner_rows/0/pinyin','item_id':iid(333),'owner_id':'TERM-0217','current':items[iid(333)]['exact_current_projection']['promotion']['owner_rows'][0]['pinyin']}])
dump('findings.json',{'counter_reviewer_task_id':TASK,'producer_output_sha256':EXPECTED_P,'findings':findings,'unique_rework_items':sorted(flags)})

n4=[]
for n,row in enumerate(asset('exact-P-promotion-representations.jsonl'),1):
 key=row['item_id'];a=row['after']
 n4.append({'record_1_based':n,'item_id':key,'exact_relation_reviewed':a,'recommendation':'accepted','independent_reason':opinions[key]+' 本关系仅解释已列owner头和实际构式，不许可全局规范化；若本项另有C问题，关系本身支持不等整项通过。'})
dump('n4-relationship-reviews.json',{'task_id':TASK,'producer_output_sha256':EXPECTED_P,'relationship_reviews':n4})
uses=[]
for n,v in enumerate(asset('actual-use-current.jsonl'),1):
 cur=v.get('current_projection',v);key=cur.get('item_id');bad=key==iid(420)
 uses.append({'record_1_based':n,'aggregate_container_canonical_sha256':pipeline.canonical_payload_sha256(v),'item_id':key,'associated_item_ids':cur.get('associated_item_ids',[]),'disposition':'rework-current-head-only-C02' if bad else 'retain-exact-effective-use-and-limits','reason_reference':'use-review.md#shared-successors' if n<=7 else 'item-review.md '+str(key),'limit':'Current head field only for C02; historical before/raw/quotes remain historical. Other C findings concern owner/N2 carriers and do not reject valid local uses.'})
jsonlines('actual-use-dispositions.jsonl',uses)
print(json.dumps({'item_counts':out['recommendation_counts'],'findings':len(findings),'uses':len(uses),'N4':len(n4)},ensure_ascii=False))
