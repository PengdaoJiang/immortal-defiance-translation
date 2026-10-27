"""Reproduce this job's bounded review payload; never modifies project inputs."""
import json,re,hashlib,csv,sys
from pathlib import Path
from inspect_inputs import ROOT,JOB,path,walk
assert not (JOB/'handoff-locks.json').exists(), 'Frozen: no regeneration permitted'
TASK=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())['thread_id']
assert TASK=='01a115ea-4430-7811-9d81-0e1e74a8775f'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def jread(s):return json.loads(path(s).read_text(encoding='utf-8-sig'))
def lines(s):return path(s).read_text(encoding='utf-8-sig').splitlines()
def rel(p):return p.relative_to(ROOT).as_posix()
def save(name,x):
 (JOB/name).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
inputs={}
def bind(s):
 p=path(s);inputs[rel(p)]=dict(path=rel(p),sha256=sha(p),bytes=p.stat().st_size);return rel(p)
ops=[]
def textop(s,n,new,reason,group,action='replace-effective-line'):
 old=lines(s)[n-1]
 assert new!=old
 ops.append(dict(group=group,action=action,path=bind(s),selector={'line_1_based':n,'line_sha256':hashlib.sha256(old.encode()).hexdigest().upper()},old=old,new=new,reason=reason))
def valop(s,ptr,old,new,reason,group,line=None):
 ops.append(dict(group=group,action='replace-effective-value',path=bind(s),selector={'json_pointer':ptr,**({'jsonl_line_1_based':line} if line else {})},old=old,new=new,reason=reason))
def title(s):return s.replace('Leaping Celestial Venerable','Ascendant Heavenly Venerable').replace('Grand Celestial Venerable','Great Heavenly Venerable').replace('Celestial Venerable','Heavenly Venerable').replace('GrandCV+Daoyi','Great Heavenly Venerable Daoyi')

# Explicit producer rows, rather than a repository-wide lexical substitution.
title_rows=[305,314,315,316,318,319,320,322,323,324,325,326,327,328,329,330,332,333,334,335,336,338,339,340,344,347]
for n in title_rows:
 new=title(lines('tp/producer.md')[n-1])
 if n==315:
  new=new.replace('Great尊重读虽可听，但Grand与后列Grand Celestial构式一致、等级间名头清楚','Grand保大尊自己的敬号语感；大天尊另为Great Heavenly Venerable，不以大字强制同译')
 if n==323:new=new.replace('已成Grand级','已成Great Heavenly Venerable级')
 if n==330:new=new.replace('四声节根与Heavenly Venerable','Bamboo Grove名根与Heavenly Venerable')
 textop('tp/producer.md',n,new,'C01：仅此行天尊构式及其实际派生改头；专根、不同尊衔、条件与源界继承。','C01')
textop('tp/producer.md',301,'N2比较保留Celestial Venerable、Heavenly Venerable、Celestial Worthy三种实见专业组件。本局部P选择Heavenly Venerable；大天尊为Great Heavenly Venerable，跃天尊为Ascendant Heavenly Venerable。Worthy并非语言上必定判德，Celestial也非错误；取舍见本job producer。完整虚构复合仍为文学设计，宗教身份、任职、战力和当地尊称不相互代证。','替代已被协调改变的旧选词结论，不改其来源记录。','C01')
textop('tp/producer.md',349,'本组有效天尊词族为Heavenly Venerable，完整大天尊为Great Heavenly Venerable，虚天尊为Lesser Heavenly Venerable，跃天尊为Ascendant Heavenly Venerable。语义域仍区分早姜氏敬号、后期力量称类、临时外力、基础修为与授衔仪式。Venerable的郑重节奏和Heavenly的天义可用于宣号，熟称仅在源确实省称时用已选名根。Grand Venerable、Golden Venerable、Lord、Sovereign、Imperial及Ancestor保自身不同关系。不输出HV/GHV等编辑缩写；长号不能靠删白发、虚神、雪雨等有义成分变短。','重写实际六试中已失效的词头与节奏说明。','C01')

for s,ns in [('wa/producer.md',[22,25,74]),('wa/representation.md',[49,50,52,115]),('wa/local-exceptions.md',[20,21])]:
 for n in ns:textop(s,n,title(lines(s)[n-1]),'C01：王林实际长短称、力量谓语、久帝并呼及题名片段同步；原未决与声源继承。','C01')
for n in [18,21]:
 old=lines('wa/choices.md')[n-1];new=title(old)
 if n==18:
  new=new.replace('Heavenly Venerable有DAOIST/GETTY专业用例并接0079，跃只作小说内Leaping限定','Heavenly Venerable取Bokenkamp已见专业组件，跃为本局部P的Ascendant文学限定')
  new=new.replace('Ascendant暗加已飞升或更高阶段，舍','原Leaping突出跳跃动作；今取Ascendant表上趋的独立称类，不是Ascended，也不宣告已飞升或已至大天尊')
  new=new.replace('LEAPing / ceLEStial','asCENDant / HEAVenly').replace('Leaping保运动感','Ascendant保上趋势')
 if n==21:new=new.replace('ceLEStial','HEAVenly').replace('LEAPing','asCENDant')
 textop('wa/choices.md',n,new,'C01：真正比较Leaping与Ascendant后改选，撤旧反对Ascendant的绝对断语，保早晚白发号之别。','C01')
old=lines('pp/producer.md')[48]
textop('pp/producer.md',49,old.replace('2012P21道古大天尊在当地与玄罗同指竞争，保原表层供title协调，不将古道/玄罗并名。','2012P19/P21道古大天尊在当地与玄罗同指，完整表层用the Great Heavenly Venerable of Daogu，不将道古族脉限定改作Gudao，也不合并古道与玄罗。'),'C01：补明人物P已点出的实际族脉全衔，不添姓名披露。','C01')

# 0079 has a complete effective representation, not merely the old n records.
s='79n/item-choices.jsonl';r=json.loads(lines(s)[63]);assert r['item_id']=='NOM-001389'
valop(s,'/producer_choice',r['producer_choice'],title(r['producer_choice']),'NOM-001389全称词头改接C01；Nie和参与者泛指属格不变。','C01',64)
valop(s,'/use_policy',r['use_policy'],title(r['use_policy']),'基底同字段同步；真正有效语义限制仍优先用ba覆盖。','C01',64)
s='79p/literary-delta.json';x=jread(s);ptr='/item_field_overrides/11/set/use_policy';old=x['item_field_overrides'][11]['set']['use_policy'];assert x['item_field_overrides'][11]['item_id']=='NOM-001389'
valop(s,ptr,old,title(old),'ba实际有效use_policy同步，保十九层/空间转喻/非固定地名/泛指参与者。','C01')
textop('79p/rendering-decisions.tsv',65,title(lines('79p/rendering-decisions.tsv')[64]),'NOM-001389实际当前主选；hybrid与NIE组不变。','C01')
s='79n/derived-use-routing.jsonl';r=json.loads(lines(s)[1561]);assert r['overlay_id']=='U05-HEAVEN-07'
valop(s,'/english_unit',r['english_unit'],title(r['english_unit']),'1916P34实际初踏天尊之列的整构式同步；仍不路由到踏天。','C01',1562)
s='build/cli-construction/m3-0079-existing-fields-projection-20261007-ap/job-01/packages/0079/producer-candidate.json';x=jread(s)
for ptr in ['/item_records/63/selected_english','/item_records/63/locked_literary_record/producer_choice','/item_records/63/locked_literary_record/use_policy']:
 v=x
 for k in ptr.strip('/').split('/'):v=v[int(k)] if isinstance(v,list) else v[k]
 valop(s,ptr,v,title(v),'ap主选及其实际文学投影镜像同步；不更新历史候选/旧subject/旧审评。','C01')

# The selected office belongs to the attested Changzun Council role.
textop('tp/producer.md',201,'|NOM-003034 大司|Grand Diviner|`Grand Diviner Yunluo`，`the Grand Diviner of the Changzun Council`。推衍定位与临战指挥并存；本次选择职能可辨的Diviner，Grand保高位职衔。1387代代传承、不论修为保为王林所说；1506/1513/1524的发令、排兵和战事中枢不删。Diviner不等priest、不保证预见必准，不把大司硬对应现实神官。1517分身被斩、本尊受袭，1518所称死亡、1524生死未明、1643本尊仍在按各声源保留。Intendant有掌事收益而弱化该职持续特有的推衍作用，作为未选比较保史。|','C03：比较两P职能、两C限度后采用Grand Diviner；不凭字面司定普通行政官。','C03')
old=lines('tp/producer.md')[214]
new=old.replace('Grand Intendant/Grand Comprehender承受少见词代价以保职掌与领悟资格','Grand Diviner/Grand Comprehender分别保推衍职能与领悟资格；Diviner的三音节和Yunluo两拍在宣号中可辨，源短名仍只Yunluo')
textop('tp/producer.md',215,new,'C03：共享声音/语域说明随实际选头更新。','C03')
old=lines('pp/decisions.md')[93]
textop('pp/decisions.md',94,old.replace('本包依推衍职能的局部文学组合，待与title包具体衔词协调。','本局部P确认完整组合；同时保临战指挥，未判宗教祭司或预见必准。'),'C03：FORM505从悬置接口变为当前唯一组合，原英语保留。','C03')
old=lines('pp/decisions.md')[124]
new=old.replace('云落大司本包拟**Grand Diviner Yunluo**，神谕职责不能变成统帅官阶；称号包若对大司已有不同英语，应就该具体组合审裁，不让机械猜值。','云落大司统一为**Grand Diviner Yunluo**。推衍与临战指挥均是其书内作用；不以Diviner添神谕来源或祭司资格，也不将这次任战事中枢改成所有大司的固定统帅军阶。')
textop('pp/decisions.md',125,new,'C03：去除无源神谕定性，并实质闭合与称号包的接口。','C03')

# Huanglong name structures remain separate; exact use priority is English only.
old=lines('th/producer.md')[156]
new=old.replace('不写Huang Long','默认不拆Huang Long；以下精确554优先锚除外').replace('章题509 `Huanglong`，892 `Huanglong Arrives!`。','章题509命名片段 `Huang Long`，892命名片段 `Huanglong`。509P54/P61用`Exalted Immortal Huang Long`，509P63及1563P58用`Huang Long the Perfected`；887P24用`Sect Leader Huang Long`；1564P21/P22/P27用`Huang Long`。509P52/P55两次/P56/P58/P60裸名均保`Huang Long`；口述与疑惑不认证画像和恒岳掌门同一。以上完整span优先且只发词一次，保86/554/1498独立ID和中文结构。其余86全称仍`Perfected Huanglong`。')
textop('th/producer.md',157,new,'C02：保86一般式并给出八个完整锚、场内裸名和题名的确切英语优先，不改中文姓名分析。','C02')
old=lines('ph/decisions.md')[153]
new=old.replace('黄龙真人Huanglong the Perfected','黄龙真人Perfected Huanglong').replace('恒岳掌门与同貌画像分开','恒岳掌门与同貌画像按当地认识分开；五个已裁554重叠锚及509明确优先锚见本job差分')
textop('ph/decisions.md',154,new,'C02：未被ay改掉的1498真人派生跟86默认式同一；554优先锚仍保后置the Perfected。','C02')

paras={r['paragraph_id']:r for r in map(json.loads,path('build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines())}
units={r['source_unit_id']:r for r in map(json.loads,path('build/manifests/source-units.jsonl').read_text(encoding='utf-8-sig').splitlines())}
def loc(anchor,surface,occ=0):
 if anchor.endswith('#heading'):text=units[anchor.split('#')[0]]['heading_critical']
 else:text=paras[anchor]['zh_critical']
 starts=[m.start() for m in re.finditer(re.escape(surface),text)];a=starts[occ]
 return dict(anchor=anchor,surface=surface,span_0_based=[a,a+len(surface)],source_sha256=hashlib.sha256(text.encode()).hexdigest().upper())
uses=[]
def use(group,anchor,surface,old,new,why,occ=0,**kw):
 uses.append(dict(group=group,**loc(anchor,surface,occ),old=old,new=new,reason=why,**kw))
for anchor,surface,new,did in [
 ('SU-000509-P0054','黄龙上仙','Exalted Immortal Huang Long','D0018'),
 ('SU-000509-P0061','黄龙上仙','Exalted Immortal Huang Long',None),
 ('SU-000509-P0063','黄龙真人','Huang Long the Perfected','D0019'),
 ('SU-000887-P0024','黄龙掌门','Sect Leader Huang Long','D0020'),
 ('SU-001563-P0058','黄龙真人','Huang Long the Perfected','D0021'),
 ('SU-001564-P0021','黄龙','Huang Long','D0022'),
 ('SU-001564-P0022','黄龙','Huang Long','D0023'),
 ('SU-001564-P0027','黄龙','Huang Long','D0024')]:
 old86={'黄龙上仙':'High Immortal Huanglong','黄龙真人':'Perfected Huanglong','黄龙掌门':'Sect Leader Huanglong','黄龙':'Huanglong'}[surface]
 use('C02',anchor,surface,{'title_or_person_default':old86,'0080_specific':new if did else None},new,'本地已裁554输出优先；P61补成与同一说者P54相同敬呼。完整名吞内部短名且不改中文ID。',inherited_delta_id=did,output_priority_item='NOM-000554',retained_distinct_items=['NOM-000086','NOM-000554','NOM-001498'])
for p,occ in [(52,0),(55,0),(55,1),(56,0),(58,0),(60,0)]:
 use('C02',f'SU-000509-P{p:04d}','黄龙',{'0080':'Huang Long','86_or1498_if_misapplied':'Huanglong'},'Huang Long','当前所谈画像/传说中的姓名；王林重复与疑惑不写成已知分身。',occ)
use('C02','SU-000509#heading','黄龙',{'title_P':'Huanglong','0080':'Huang Long'},'Huang Long','题名落本章被辨认而未确证同一的名字，整章号和其它文本不翻译。')
use('C02','SU-000892#heading','黄龙',{'title_P':'Huanglong','0080_inherited_candidate':'Huang Long'},'Huanglong','沿人物A非五锚Huanglong与称号P此标题；仅名片段，不将酷似写成已确证分身。')

# Three forms lacked an independent complete English value. null does not mean deletion.
forms=[
 ('FORM-000038','NOM-001272','仙罡九阳','the Nine Suns of the Immortal Astral Continent','保仙罡地理限定与集合，不补Venerables；大陆补全同段前文已用全地名的指称。'),
 ('FORM-000084','NOM-000940','青龙圣尊','Azure Dragon Sacred Venerable','保青龙和圣尊；原圣皇到统合圣尊是不同原形，不倒回Emperor。'),
 ('FORM-000275','NOM-000259','护派大长老','Sect-Guarding Grand Elder','护派修饰持职者的守护职责；大长老多人可持，不造唯一Chief。'),
]
formops=[]
for fid,item,zh,en,reason in forms:
 formops.append(dict(group='C04',form_id=fid,item_id=item,old={'complete_selected_english':None,'prior_C_locator':bind('tc/form-review.tsv')},new={'english_form':en,'plural': 'Sect-Guarding Grand Elders' if fid.endswith('275') else None},reason=reason))
 for a,r in paras.items():
  if zh not in r['zh_critical']:continue
  for i,m in enumerate(re.finditer(re.escape(zh),r['zh_critical'])):
   actual='the Sect-Guarding Grand Elders' if fid.endswith('275') else en
   use('C04',a,zh,None,actual,reason,i,form_id=fid,item_id=item)

# Named retained interfaces are bound as exact existing values, not silently regenerated.
ret=[]
def keep(s,selector,value,why):ret.append(dict(path=bind(s),selector=selector,old=value,new=value,disposition='retain',reason=why))
for s,n in [('pp/decisions.md',51),('pp/decisions.md',52),('pp/decisions.md',63),('pp/decisions.md',89),('pp/decisions.md',107),('ph/decisions.md',70)]:
 keep(s,{'line_1_based':n},lines(s)[n-1],'该实际英语相容；本job精确用法/短称/机构职衔限制优先，未改人格与姓名边界。')
x=jread('80p/precise-delta.json')
keep('80p/precise-delta.json',{'json_pointer':'/row_appends/0/row'},x['row_appends'][0]['row'],'宋天完整REND-004264全字段原样保留；旧3252/3253只作历史。')
for i,l in enumerate(lines('80n/use-delta.jsonl'),1):
 r=json.loads(l)
 if 'NOM-001452' in r.get('item_ids',[]):keep('80n/use-delta.jsonl',{'jsonl_line_1_based':i,'delta_id':r['delta_id']},r,'保14短称/后人实际记录，不补大天尊或Tian。')

payload=dict(producer_task_id=TASK,stage='M3',status='producer proposal; not accepted',
 scope='C01 title heads and exact cross-package uses; C02 Huanglong outputs; C03 Changzun office; C04 three complete forms',
 execution=[
  'Review overlay only. Never edit any named input, frozen P/C/A, Chinese source, registry, or formal table.',
  'Within this finite scope apply exact local-use priorities first, then this payload field/line replacements, then the inherited effective chains. Full naming span emits once; nested name/title observations are retained as evidence, not repeated words.',
  'Line and value selectors assert exact original bytes. New records replace only their active literary meaning in a later assembled candidate. No replacement task signature is assigned to an ancestor.',
  '0079: start with ba effective representation, preserve all three-route-final changes and source bindings, then apply only NOM-001389 and U05-HEAVEN-07 operations here. No other U04/R06 route is reopened.',
  'Wang Lin: bg two overrides > ax job-05 > aa exceptions > aa choices/representation, then this job only for Heavenly/Great/Ascendant title expressions. Other bg/ax literary changes are untouched.',
  '0080: preserve ao actual row, n exact D0018-D0024 and all fourteen Song short uses. C02 local additions govern duplicated title/person carriers only; no NAME/item/owner structure changes.',
  'NOM-001389 old projection_gap, remaining_projection_gaps, old subjects and historical REND candidate rows stay history, never active alternate wording. New subjects and formal IDs are not provided.',
 ],operations=ops,form_completions=formops,exact_use_priorities=uses,retained_interfaces=ret,
 explicit_existing_form_changes=[{'form_id':'FORM-000040','item_id':'NOM-001272','producer_path':bind('tp/producer.md'),'producer_line':318,'old':'the Grand Celestial Venerables of the Nine Suns','new':'the Great Heavenly Venerables of the Nine Suns','one_member':'one of the Great Heavenly Venerables of the Nine Suns','limit':'Keep current collective referent and source-bound number. Nine is not an eternal population count.'}],
 protected_unrelated_heads=['Grand Venerable','Golden Venerable','Dao Venerable','High Venerable','Celestial Immortal','Twin Immortal Venerable','Sacred Emperor','State Preceptor'],
 source_binding={'zh_critical_sha256':sha(path('build/zh-critical.txt')),'m2_snapshot_sha256':sha(path('data/editorial/m2-chinese-nomenclature-snapshot.json')),'chinese_projection_sha256':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'})
save('precise-delta.json',payload)

# Inventory 175 inherited Tianzun Nie spans; this is linkage QA, not new literary reading.
n4='build/cli-construction/m3-first-production-20261006-a/job-05/n4-usage-map.jsonl';bind(n4)
nie=[]
for i,l in enumerate(lines(n4),1):
 r=json.loads(l)
 if 'NOM-001389' not in r.get('candidate_item_ids',[]):continue
 nie.append({'source_file':rel(path(n4)),'line_1_based':i,'source_anchor':r['source_anchor'],'span':[r['span_start'],r['span_end']],'surface':r['surface'],'old_head':'Celestial Venerable’s Nie Trials','new_head':'Heavenly Venerable’s Nie Trials','consumption':'Inherit ba/n source-bound trial-system interpretation, local spatial metonymy and heading scope; replace only its title head. Do not emit a second 天尊 person inside 天尊涅.','reading':'inherited P/C reading, current deterministic location check only'})
save('nie-use-bindings.json',nie)

# Existing title forms and title-name fragments; this enumerates already documented surfaces only.
title_inventory=[]
for n in title_rows:
 old=lines('tp/producer.md')[n-1];cells=old.split('|')
 if len(cells)>3:title_inventory.append({'source_path':rel(path('tp/producer.md')),'line':n,'item':cells[1],'old_main':cells[2],'new_main':title(cells[2]),'derivatives':'Exact complete old/new line in precise-delta; unchanged roots/source-short forms retained.'})
save('title-inventory.json',title_inventory)

# Explicitly finish known title-heading interfaces without translating the chapter.
heading_heads={1574:('天尊','Celestial Venerable','Heavenly Venerable'),1613:('虚神天尊','Phantom Spirit Celestial Venerable','Phantom Spirit Heavenly Venerable'),1732:('玄罗大天尊','Great Heavenly Venerable Xuanluo','Great Heavenly Venerable Xuanluo'),1907:('天尊','Celestial Venerable','Heavenly Venerable'),1908:('大天尊','Grand Celestial Venerable','Great Heavenly Venerable'),1912:('天尊涅','Celestial Venerable’s Nie Trials','Heavenly Venerable’s Nie Trials'),1918:('天尊涅','Celestial Venerable’s Nie Trials','Heavenly Venerable’s Nie Trials'),1928:('大天尊','Grand Celestial Venerable','Great Heavenly Venerable'),1955:('大天尊下第一人','the foremost below the Grand Celestial Venerables','the foremost below the Great Heavenly Venerables'),1957:('大天尊','Grand Celestial Venerable','Great Heavenly Venerable'),1964:('白发跃天尊','White-Haired Leaping Celestial Venerable','White-Haired Ascendant Heavenly Venerable'),1983:('五大天尊','five Grand Celestial Venerables','five Great Heavenly Venerables'),1988:('大天尊之阳',"a Grand Celestial Venerable's sun","a Great Heavenly Venerable's sun")}
headings=[]
for n,(zh,old,new) in heading_heads.items():
 a=f'SU-{n:06d}#heading'
 headings.append({**loc(a,zh),'old_naming_construction':old,'new_naming_construction':new,'scope':'Naming fragment only. Heading verbs, chapter numbering and complete title translation are outside M3. Generic head singular here is the dictionary stem, not a compulsory singular count in the outer phrase.','source_title':units[a.split('#')[0]]['title_zh']})
save('heading-heads.json',headings)

# All actual 大司 heads in the 98 already read paragraphs, with complete local spans.
dasi_bindings=[]
pattern=re.compile('长尊会大司云落|长尊会云落大司|云落大司|长尊会大司|大司云落|大司')
for a,r in paras.items():
 if '大司' not in r['zh_critical']:continue
 for m in pattern.finditer(r['zh_critical']):
  zh=m.group();en={'长尊会大司云落':'Grand Diviner Yunluo of the Changzun Council','长尊会云落大司':'Grand Diviner Yunluo of the Changzun Council','云落大司':'Grand Diviner Yunluo','长尊会大司':'the Grand Diviner of the Changzun Council','大司云落':'Grand Diviner Yunluo','大司':'Grand Diviner'}[zh]
  dasi_bindings.append({'anchor':a,'span_0_based':[m.start(),m.end()],'surface':zh,'source_sha256':r['critical_sha256'],'old_title_P_construction':en.replace('Grand Diviner','Grand Intendant'),'new':en,'items':['NOM-003034','NOM-003035'] if '云落' in zh else ['NOM-003034'],'form_id':'FORM-000505' if '云落大司' in zh else None,'limit':'Preserve the complete source sentence, speaker, inference, order, combat command and body/death qualification; no divine oracle or infallibility added. Name and office form one emitted phrase.'})
save('dasi-use-bindings.json',dasi_bindings)

# Source records contain only the current critical text and actual new-read windows.
windows=[]
if (JOB/'read-events.jsonl').exists():
 for l in (JOB/'read-events.jsonl').read_text(encoding='utf-8').splitlines():
  e=json.loads(l)
  if e['mode']=='source':windows.append(e['detail'][0])
readids=set()
for w in windows:
 u,a,b=map(int,w.split(':'))
 for n in range(a,b+1):
  anchor=f'SU-{u:06d}-P{n:04d}'
  if anchor in paras:readids.add(anchor)
dasi=[r for r in paras.values() if '大司' in r['zh_critical']]
readids.update(r['paragraph_id'] for r in dasi)
save('source-read-log.json',{'reader_task_id':TASK,'continuous_windows':sorted(set(windows)),'additional_exact_search':'大司, current paragraph corpus: 98 complete matching paragraphs displayed and read; not 98 distinct office holders','source_records':[paras[a] for a in sorted(readids)],'headings_read':[units['SU-000509']],'incidental_source_seen':['SU-000001-P0001 (schema inspection)'],'not_new_read':'original two title Ps whole-use reading, persons whole-use reading, Wang Lin complete map, 175 Nie assignments, 0080 other uses'})

manual=['AGENTS.md','data/governance/schema.md','build/zh-critical.txt','build/manifests/paragraphs.jsonl','build/manifests/source-units.jsonl','data/editorial/m2-chinese-nomenclature-snapshot.json','tc/handoff-locks.json','tc/counter-review.md','tc/sources-review.md','tc/form-review.tsv','tc/input-locks.json','tp/producer.md','tp/sources.md','tp/verification.json','th/producer.md','th/sources.md','th/scope-inputs.json','th/input-locks.json','pp/handoff-locks.json','pc/handoff-locks.json','80p/handoff-locks.json','80c/handoff-locks.json','79p/handoff-locks.json','79p/effective-representation.json','79c/handoff-locks.json','wp/handoff-locks.json','wc/handoff-locks.json','wd/handoff-locks.json','wa/handoff-locks.json','build/cli-construction/m3-resume-review-rework-20261007-ax/job-05/handoff-locks.json','build/cli-construction/m3-han-uses-continue-20261006-g/job-01/use-map.jsonl']
for a in ['M3-titles-20261007-local-issues','M3-N2N4-0080-20261007-representation','M3-persons-20261007-complete','M3-N2N4-0079-20261007-representation-local','M3-N2N4-0079-20261007-three-route-final','M3-wanglin-20261007-final-benefactor']:manual.append('data/nomenclature/batches/attempts/'+a+'/adjudication.md')
for s in manual:bind(s)
for l in (JOB/'read-events.jsonl').read_text(encoding='utf-8').splitlines():bind(json.loads(l)['path'])
save('input-locks.json',{'producer_task_id':TASK,'identity_source':'own stdout.jsonl first thread.started.thread_id; host file not altered or frozen','inputs':list(inputs.values()),'authority':'host-provided current execution entry; no historical continuation page read','not_claimed':'input hashing is not full literary reading'})
print(json.dumps({'operations':len(ops),'form_completions':len(formops),'exact_local_uses':len(uses),'retains':len(ret),'nie_linkage_rows':len(nie),'new_source_paragraphs':len(readids),'input_files':len(inputs)},ensure_ascii=False))
