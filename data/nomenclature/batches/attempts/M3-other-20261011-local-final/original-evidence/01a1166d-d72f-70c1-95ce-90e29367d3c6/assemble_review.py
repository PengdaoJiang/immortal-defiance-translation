"""Serialize this C's authored judgments. This script does not decide meaning."""
import sys
sys.dont_write_bytecode=True
from review_support import ROOT, JOB, P, load, save, sha_bytes

TASK='01a1166d-d72f-70c1-95ce-90e29367d3c6'
# Each numbered reason below is the counter-reviewer's own literary disposition.
REASONS={
1:'地域限定替代错误的古之三族所有格；universal的作用域仍由1351所有族落/整个太古约束，不指杀光生灵。',
2:'issue/enforce和当地order短式均可承接已立搜捕封命，短式不另立术名。',
3:'删掉错误族属解释，明确传述者与发令方，也没有把动员宣号当逐个生灵参与的事实。',
4:'clan allegiance准确表达集体效忠关系；地域介词不创造Ancient Clan Alliance机构。',
5:'swear/break配oath自然；本场主属、族印媒介和反噬条件仍需随原叙述。',
6:'王林受效忠、族印承誓与地域适用三层分开，直接吻合1361P17—23。',
7:'1312P46只自称分身；1313记忆、宿体死亡与金线投影的披露次序已修，分离魂/身体/寄养者。',
8:'文学主项同步撤提前projected，女子自述不再被升作旁白性质事实。',
9:'保早期判断声源，同时允许P27后旁白明示下的projection短称，不将后期确证永久降为猜测。',
10:'1917拟吸收的受事是躯干木本源，修正死魂作为利用对象的歧义。',
11:'魂只承封印/死亡叙述，撤extract/obtain及拟取许可，原物与资源不互换。',
12:'1921取六团而非取魂；共同树根与Soul/Essence区别有连续内证。',
13:'FORM057同步母项受事边界；属格结构准确且可以自然缩为its soul。',
14:'组合预览实际得到Mountain-and-Sea Tree Essence及对应弃选，and使同一本树限定根一致；未认可弃选Soul。',
15:'22锚导航的主选列接同根，索引没有额外证明22段本C全读。',
16:'只协调继承过程段的树根；关于其它材料及旧阅读进度的同段文字不是本次新结论。',
17:'材料接口接同一树根，未替换该行其余材料/人物/器物接口。',
18:'树魂死亡之后所生资源用Tree Essence，orbs承绿色拳大光团，不增人形或新树。',
19:'six orbs保六个可收取资源，不将七个资源写成七个树魂或六株树。',
20:'后期余两颗沿同一资源根，不把剩余量与原树数量混淆。',
21:'局部soul/Tree Essence区别成立；不批准全书灵一律Essence的本体论。',
22:'Ancient Demon与实际族类后继同根，star marks准确指瞳标而非天体。',
23:'Ancient Yao已独立，Demon无须为了区分yao而回退Devil；不加现实宗教身份。',
24:'Ancient Demon star(s)/demon stars只随已立瞳星链，数目、持有者与阶段保留。',
25:'新局部明确协调范围，删掉旧伪协调语；不签相邻整族或功法包。',
26:'短形传播有完整显隐、尸体/王林转属及八/九星限制，巨魔星明确排除。',
27:'1626三族死亡雕像所出气息支持复数族根；auras保气息与虚影，不写活族复生。',
28:'937 Dao Patterns仍指耗魂所成波纹，Demon只更正所属古魔根。',
29:'1601 Ancient Demon Art: Boundary保招名与边界实体的区分；强破结果仍有效。',
30:'1602 Heaven-Devouring Art同塔珈链；不因新根收纳古妖或普通吞天地动词。',
31:'1603魔古的当地古魔关系和四欲子式保留，Demon不使四欲变九欲全发。',
32:'2558复数属格Demons\'保一族总系，Nine-Desire Finger不是九根手指。',
33:'2559 Violet-Qi Demon Tribulation保紫气及魔魂施术，不把八星碎星强发写成已九星。',
34:'2560保始为动词、Begin命令式；被排弃Primordial Devil留作历史说明，不是竞争主选。',
35:'2743在三族分别显形的同场成立，Earth仍是噬的受事。',
36:'2548 Ancient Yao主选未动，只修与古魔对照的说明，不扩大魔字替换。',
37:'FORM081 Demon-Soul修饰耗用之魂，Patterns为头，不生成额外魂类。',
38:'FORM086 Demons\' Four-Desire Finger与本次四欲施展相符，复数属格指族类。',
39:'FORM087 Ancient Demon Art of Four Desires保当地描述长式，不抹神通头。',
40:'FORM397 Demon Dao Patterns可作同链短形；古魔道纹内子串不得另发一次。',
41:'FORM398 Demon Tribulation在1105同链可省紫气，其它魔灾不纳本术。',
42:'总规则缩为古魔及确证派生；Heavenly Devil、inner devil、asura等各保原界。',
43:'关系修饰也接Ancient Demon/of an Ancient Demon，无神学或道德新断言。',
44:'BZ总说明与实际Demon新根一致；元神/本源等同一行未动部分仍属其它链。',
45:'POWER旧来源记录留史，新Demon作为文学后继而非伪造原外源给词；其余接口不签。',
46:'BL指定古魔派生均接新根；整行旧Primordial Devil Dao仍失效，分号早案也服从BZ有效主选。',
47:'1459/1466和后期同句支持Demon Dao局部传承称式；不是对全书普通魔道通改。',
48:'古魔噬地接Demon；相邻古妖旧Demon Devours Heaven仍被BZ Ancient Yao覆盖，不能恢复。',
49:'BL后定Begin式同步，继续排除始魔实体和无证创世学说。',
50:'只改三术中古魔，古妖的Yao后继与Devil Sovereign独立根不受影响。',
51:'继承总规则清楚限定点名古魔链，不把所有魔字都统成Demon。',
52:'保af/ay原访问与身份限度，只说明Demon文学覆盖，不转署来源研究。',
53:'spirit of the Mystic Yin Cauldron承器物755实际同根；of保器属之灵，首见女影不能提前定名。',
54:'Great Heavenly Venerable接0080与BX/CB实际根；of和属格均自然，轮廓/凝实/惊呼不由名称升级。',
55:'Tusi整体名及fragments of consciousness结构准确；192P177王林自有分识仍排Tusi主属。',
56:'交接提要接新Demon和Great Heavenly根，列举未变接口不等本C批准其余候选。',
57:'三苍龙疑字状态与2146阵分开，未冒认中文新链或源安装。',
58:'2145条目也保三处未裁边界；Azure Dragon真龙用法不被这次状态说明重审。',
59:'usage明确三处交独立中文链，不提供英文实体化句子。',
60:'交接状态准确区分三处未裁和2146已裁未装。',
61:'后续只消费真实中文新字节，不预签未来修订。',
62:'只是对旧retained_limits的后继消费说明，旧handoff JSON及其哈希必须保持原状。',
}
EVIDENCE={
'R1':['SU-001191-P0018','SU-001351-P0023','SU-001351-P0024','SU-001351-P0030','SU-001361-P0017','SU-001361-P0020','SU-001361-P0023','BS producer.md:67'],
'R2':['SU-001310-P0062','SU-001311-P0040','SU-001312-P0046','SU-001313-P0006','SU-001313-P0022..P0029'],
'R3':['SU-001917-P0034..P0036','SU-001921-P0037..P0042','SU-001926-P0024..P0031','SU-001929-P0007..P0010','AC choices.md:74; AC naming-decisions.md:58'],
'R4':['SU-001103-P0038..P0057','SU-001104-P0001..P0049','SU-001105-P0001..P0036','SU-001459-P0027..P0033','SU-001466-P0045..P0053','SU-001626-P0023..P0027','SU-001663-P0044..P0061','AC species-production.md:221; AY species-production.md:81/83/87'],
'I1':['SU-000793-P0053..P0059','SU-000798-P0008..P0013','W artifact-naming.md:250/280; BR review.md:27; artifacts-complete A:21'],
'I2':['SU-001988-P0064..P0068','SU-002042-P0005..P0011','0080-representation A:15; BX producer.md:17..42; BX heading-heads SU1988; CB counter-review.md:19/29/31'],
'I3':['SU-000178-P0077..P0084','SU-000192-P0174..P0181','AY decisions.md:17/75/106; BH item-review.md:14; persons-complete A:11/13'],
'I2/R4':['same bounded roots as R4 and I2; not a full handoff replacement'],
'B1':['direct M3-other-complete adjudication R1-R4/B1; frozen B571 binding; no new Chinese proposal'],
}
ops=load(P/'precise-delta.json')['operations']
records=[]
for o in ops:
    i=int(o['operation_id'][1:])
    records.append({'operation_id':o['operation_id'],'group':o['group'],'path':o['path'],'line_number':o['selector']['line_number'],
        'input_file_sha256':o['file_sha256'],'old':o['old'],'new':o['new'],'old_span_sha256':o['old_span_sha256'],'new_span_sha256':o['new_span_sha256'],
        'c_disposition':'support_exact_span_with_retained_limits','c_reason':REASONS[i],'evidence':EVIDENCE[o['group']],
        'limit':'Exact proposed successor span only. No alteration or full-row installation of frozen upstream. Not accepted.'})
save('delta-review.json',{'counter_task_id':TASK,'review_of_producer_task_id':'01a1164e-53a9-7fe1-99a7-9195b72b8018','status':'completed_counter_review_not_accepted','operations':records})

md=['# 62处实际差分的逐处C意见','',f'C：`{TASK}`。本表是本C逐项文学判断的可读索引；准确old/new、输入哈希及源证见delta-review.json。62处均支持其指定span；路由第138条的单独退回不被本表覆盖。','', '| 差分 | 组 | C处分及理由 |','|---|---|---|']
for r in records:md.append(f"| {r['operation_id']} | {r['group']} | 支持指定span；{r['c_reason']} |")
assert not (JOB/'handoff-locks.json').exists()
(JOB/'delta-review.md').write_text('\n'.join(md)+'\n',encoding='utf-8')

previews=[]
for i,r in enumerate(load(P/'combined-preview.json'),1):
    limit='支持所列精确差分组合；预览未改部分沿原有效P/C/A，不是整行安装许可。'
    if i in (35,37,39):limit+='本行可见失效早案仍被BZ后继覆盖；不得因预览重新出现而恢复Primordial Devil Dao或古妖Demon。'
    if i in (33,34,40,41):limit+='元神/本源、其它力量接口未在此审定。'
    if i==50:limit+='旧handoff锁不可改写，只交接消费说明。'
    previews.append({'preview_ordinal_1_based':i,'path':r['path'],'line':r['line'],'operations':r['operations'],'new_line_sha256':sha_bytes(r['new_line_preview'].encode()),'c_disposition':'support_scoped_composition','c_limit':limit})
save('preview-review.json',{'counter_task_id':TASK,'producer_preview_sha256':sha_bytes((P/'combined-preview.json').read_bytes()),'rows':previews})

read={r['anchor'] for r in load(JOB/'c-source-read.json')}
routes=[]
nested={190,198,204,208,213,246,247,248,249,250}
for i,r in enumerate(load(P/'affected-use-routing.json')['uses_and_explicit_exclusions'],1):
    if i==138:
        disposition='return_exact_route'
        reason='C01：原本/阳光明媚的跨词子串，非本阳。P本稿usage-routing及BP usage:54均明排，JSON却标真并给称名，不能直接消费。仅此记录须回到既有排除，保原锚，不新增英文命名。'
    elif i==236:
        disposition='support_context_link_only_no_name_emission'
        reason='它可吞天地是此术能力的动宾叙述；该记录只可随P既有词界/嵌套限制作语境导航，不能把吞天子串再发为Heaven-Devouring Art，也不计新增独立称名。'
    elif i in nested:
        disposition='support_nested_navigation_no_duplicate_emission'
        reason='同锚整名内部或受控长式中的子串；支持P保原词界和不重复发名的总规则，不由true生成额外独立命名。'
    elif i==196:
        disposition='support_with_local_rhetorical_boundary'
        reason='1103P52转入没有界限的反诘/泛论，承同场边界意象；普通boundary词头可保，不补完整Ancient Demon术号或改成无敌设定。'
    elif r['group']=='B1':
        disposition='support_unadjudicated_status_only'
        reason='只定位未裁中文疑字；不批准新译句，2146阵旧A不适用。'
    elif not r['naming_use_in_this_scope']:
        disposition='support_retained_exclusion'
        reason='维持P指定的他项/普通词/词界排除；本C的有限复读与继承界分别记录，不冒全面排除穷查。'
    else:
        disposition='support_with_group_usage_limits'
        reason={'R1':'地域、发令声源、效忠对象、族印后果按counter-review R1。','R2':'分身判断、自述、记忆、宿体死伤和金线投影的不同层按counter-review R2。','R3':'同树限定根；魂、木本源、可多团Tree Essence及吸收阶段分开。','R4':'仅古魔族链的星点/功法及实短形；保数、持有者、假设、显隐、施受与继承时态。','I1':'同一Mystic Yin Cauldron所属之灵；先女影后明名，器/灵/阵不同。','I2':'同一Great Heavenly Venerable头，sun属主与轮廓/真阳阶段保原有效用法。','I3':'Tusi整体名及consciousness fragments；不将王林普通分识归涂司。'}[r['group']]
    routes.append({'route_ordinal_1_based':i,'producer_route':r,'c_disposition':disposition,'c_reason':reason,
        'c_source_read_basis':'independently read continuous window in c-source-read.json' if r['anchor'] in read else 'routing record read; unchanged scene detail inherited from its declared locked chain, not claimed as C source rereading'})
save('route-review.json',{'counter_task_id':TASK,'producer_routing_sha256':sha_bytes((P/'affected-use-routing.json').read_bytes()),'reviewed_rows':260,'explicit_returned_rows':[138],
    'policy':'No automatic naming count from navigation booleans; nested/context rows retain limits. See C01 in counter-review.md.','rows':routes})
print('Serialized 62 authored operation judgments, 50 preview opinions, 260 route opinions. Not accepted.')
