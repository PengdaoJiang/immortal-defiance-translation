"""Project the C's explicit written judgments into job-local review indexes only."""
from pathlib import Path
import csv
import json
from collections import Counter

JOB=Path(__file__).resolve().parent
P=Path('./build/cli-construction/m3-organizations-additions-english-20261011-dn/job-01')
C_ID='01a129a2-1bd1-7552-8c99-f378d1f3aec5'
if (JOB/'handoff-locks.json').exists():
    raise SystemExit('Frozen job: do not overwrite submitted review indexes.')

def read(name):
    with (P/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t'))

def write(name, rows):
    with (JOB/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)

# These are this C's literary judgments, not inferred from matching/counts.
opinions={
'R001':'支持。诛天的攻击性由 Heaven-Slaying 保留，Order 承共同执掌城池的组织义，不把天增成一神；三派/三教的 three organizations 可兼容不同全名。',
'R002':'支持。Soul-Extinguishing 保灭魂名象与阴厉声调，Order 在并列中可读；魂词件不证明成员灭魂本质，Gate实体门扉风险比较合理。',
'R003':'支持。Tianyidaojiao 连写保全四字而不预切现实道教；一次完整组织名由执掌句承接，不能擅加 Tianyi 短称或把消极检索当源流证明。',
'R004':'支持有界接口。Yuankui School 保奎，不静换既有 Yuantian；221P86 our clansmen 是藤家报告里的二十七人，不能算门派全员血裔或另立对象。',
'R005':'支持。Alliance of Four Schools 保数词及组织联合；134个目标段的地域、门籍、战场、旧地与回忆分开。四派两旁保实字；聚居者非全体门人，邀请/复国愿望不作既成。',
'R006':'支持。Greenwood Cliff 保青木崖名象，250P34明确是四成员之一；258/259的 from/where 可承驻地转指，黑泥不是全派化种，也不另生地点。',
'R007':'支持。Azure Sky Order 与云天等全名可辨；313P28宋青、P41柳斐各保声源。覆灭须带外围弟子探亲幸免，不将 peripheral 立成新等级。',
'R008':'支持。Horizon\'s Edge Order 保远际意象而不造天涯地名；314三处是丹方来源、玉简和购买对象，from句式解决重复属格，炼器阁不被并门。',
'R009':'主名支持；F01局部用法需后继。Zhimodao不锁豸魔词义，门派分散生态清楚；401P25对王林谈他们与P29向门人叫阵不同，402P11的疑问及前生比喻须保。',
'R010':'支持。Order of Dao Arts与1149重点道字有回声，六阶排名/核心弟子局部可用；魔道法门、修道法门排词界。拍卖上限不作全宗永恒财力。',
'R011':'支持。Mountain Soul School保岳魂山魂意象，未推祭山教义；1136与其他宗名共处老妪所知/几乎动员范围，不改成人人出动。',
'R012':'支持。School of Hidden Passage取隐遁而行，完整宗名中Passage可用，仍不能把名象变地下隧道或已证专术。它的略抽象节奏是可接受的选择代价。',
'R013':'支持。Way of Heaven\'s Gate以Way承组织，和Heaven\'s Gate School可辨；1427的嘲讽与1760/1762的叙述不全降传闻。小宗在九宗十三门外不改名成该集合一员。',
'R014':'支持。Azure Cloud School保青云意象，1241两形一致；第三仅为上次大比、七千余保余数，不借名扩官场典故或解释现代分校。',
'R015':'支持。World School的宏大单数不扩成诸世界。杜青呼认、疑问及后续两种解释按句保；识得宗门神通不等王林确有门籍或已获赠。',
'R016':'主名支持；F02局部限定需后继。Way of Pine and Cloud保清远并列名象，三道宗定位与王林来历假说分开；untransmitted不能无界抹成零次传授。',
'R017':'支持。Xiusheng Order避免把休生强定死亡宗旨或八门词源；唐佳自报名与三倍扩张许可可用，获准不等完成，亦不并天门道唐姗。',
'R018':'支持。Poison Demon School保毒魔名象和宗门身份；1833宝物领属属女子话语，1904三方礼拜不并宗、不认证全员恶魔或Ancient Demon族属。',
'R019':'支持。Jinmo School不擅定禁魔动宾和镇魔宗旨；1850先识阵的应该、随后旁白所属、赵长老调查报告分别保层，失踪罗盘不改毁灭。',
'R020':'支持。Huoshi Clan在1506仅为诏令征召的残部，保音不定噬的施受；不并Flamebird/Flame，也不把列阵命令当已全员到场。',
'R021':'支持有界接口。Flame Clan保焰，紧接Flamebird仍为同一拟潜入目标的强连续疑点；计划不现实/未及实施保留，不立两个新族。',
'R022':'支持。Water Clan of the Five Elements完整可读，保水族/川河分支的上下位与族长介绍声源；five elements沿已裁根，不添五族制度或化学解释。',
'R023':'支持。Tower Clan是中性的塔形而不强定Pagoda；972梦幻祈战及973醒后记忆分时，木灵归礼不能回写成已证敌族通史。',
'R024':'支持。Immortal Clan用作散灵自命群体，四个span/三段保凡人幸存者、死亡代价和誓诺；同英文不并太古或仙罡旧仙族，也不把誓诺当未来已兑现。',
'R025':'支持。Lü保ü，地望限定仅明示东临处；655杂役经历是孙泰自述非血亲。1472共享三家头词的分支方向至向家；770/1132同姓保局部未挂接。',
'R026':'支持。Liu和Lü字面可辨；研法宝/九生血葵传闻、东部队伍及族长/长老各保，1472吕刘许都通向向家，不合三家或倒转。',
'R027':'支持。Li clan of Xunling是1480正文蒙太奇家族场景，非章节标题；次段剑气只追当年欺辱者，不写灭李全族，不并李元/后期李氏。',
'R028':'支持。Zhao clan of Yundong保地方同姓分界；第二家族仅当处排名，11个span的家主、厅堂、族众和宅处要按句展开，家主形神俱灭不作全族灭绝。',
'R029':'主名及组织边界支持；F04呼告人数需局部后继。Thousand Illusions Planet沿地名A；646门籍是猜想，667实际组织和东临联系的迹象并存，迁走不注销存在。',
'R030':'支持。Sun clan of Ranyun容父家、城市支部和外姓成员。孙家牌匾SUN CLAN独立于谋玉章题；私宅/本家祖宅/城池/族人不可全替同一空间；1490孙家另保family。',
'R031':'支持。Zhao clan of Ranyun不并云动或西/南域赵；663是柳眉转述师命，685实力比较保当时，675村口赵女仅普通家户。',
'R032':'支持。Qian不为区别乾氏强改拼音，Thousand Illusions沿地名A；668私援不代表族策，695修为达标才正式依附，给一半果实是已做的另一件事。',
'R033':'支持。Yun clan of Cloud Sea Planet保姓与星名两层；peripheral表外围而非外国或已证支血，云无锋心语的无人敢惹不升级旁白，商队同行不全血亲。',
'R034':'支持。Gongsun不拆复姓；866三方尽所能的条件承诺与196世袭宝物的同名接口分开，不以共同英文认证身份。孙家子串不得再发R030。',
'R035':'支持。Song lineage of the Great Heavenly Venerable取父层一脉，宋致是较远支，始古不是连续名内一词；第二处宋家可用clan/family但仍父层，2045裸称不新命黑石分支。',
'R036':'支持有界接口。Zhao family贴许立国夸耀口吻，保从赵家抢衣而不定帝城；不凭谈话所在或旧工作地望增新的组织身份。',
'R037':'支持有界接口。Luotian Council of Elders保字面敌我冲突；抵抗一甲子且守总部为加入承诺条件，未实入不抹名称，也不改Alliance或证明两完整制度。',
'R038':'支持。F03仅可选建议：if可为修辞前提，不判实质错误；完整句仍保既在太古星辰。Sacred仅圣族全形；早期族属、指控/相信不是、私传及实鸟/本命鸟分层，不能表格消除争议。',
'R039':'支持。Black Tortoise Clan与圣宗、圣皇、肉身不同层；秘术使用可陈述，1545尸身/叛变解释仍王林的很有可能，不用同根替其完成谱系证明。',
'R040':'支持。White Tiger Clan在1391共享族head及1392反事实秘术中可用；没有传出的术不登记已教，1633两锚仍独立有界用法。',
'R041':'支持。Azure Dragon Clan沿已裁兽根，1391夺术话语与1404想必尚存各限说者；415云雀子血脉/曾助的主张保当地，不倒推1391族谱。',
'R042':'支持有界接口。Fengming Clan保命，下一处Fengmie保灭；三封印强连续不变等权猜测，但还不是可自由换名或另一个已证族。',
'R043':'支持有界接口。Pomie School保灭，前面Heaven-Breaking保天；1498—1502同宗主链支持强疑点，放弃坏道心的念头必须是未实施。',
'R044':'支持有界接口。Zhangzun Council和Changzun Council同head可承机关动作，保掌/长音形、1195长老与1509命令/阵法连续；这不是旧CE的英语接受或个人掌尊新名。',
'R040-U01':'支持受限用法。White Tiger clan与great art/my连用保战将自述，不由变印、旋涡或虎形造新组织；不签与1391或圣宗同一，大小写本身不裁身份。',
'R040-U02':'支持受限用法。White Tiger spirit lineage保灵与先祖归属，限定在虎灵仿见且不知何以生念的心绪中，不能升公开族史、固定新组织号或全族效忠。',
}

findings=[
 {'id':'F01','local_key':'R009','anchors':['SU-000401-P0025','SU-000402-P0011'],'old':'25/29/402P11 `you Zhimodao rats`','locations':['use-review.md R001—R020 / R009'],
  'reason':'401P25向王林谈他们；402P11为带莫非真的/上辈子的问话；不能全成对门人的呼格。401P29原override可保。',
  'suggestion':'401P25: Zhimodao\'s disciples ... they were all rats in their previous lives; 402P11: Were you people of Zhimodao really all rats in your previous lives?',
  'scope':'只调整三种话语构式的分配；Zhimodao主名、组织边界不改。'},
 {'id':'F02','local_key':'R016','anchors':['SU-001802-P0057'],'old':"the Way of Pine and Cloud's untransmitted Dao art",'locations':['use-review.md R015/016','use-overrides.tsv SU-001802-P0057'],
  'reason':'不传在此是传授限制，不是未经任何传授的零次事实；杜青惊惧及下一段可能获传并存。',
  'suggestion':'the closely guarded Dao art of the Way of Pine and Cloud',
  'scope':'仅不传限定；组织主名及1803条件推理不改，不认证王林获准受教。'},
 {'id':'F03','local_key':'R038','anchors':['SU-001404-P0028','SU-001405-P0049'],'old':'If the Vermilion Bird Clan exists ... why ... the Flamebird Clan?','locations':['use-review.md R038—041'],
  'reason':'if可以修辞地承接已知前提，支持原构式；消费时保既在太古星辰，未知的是为何尚有火雀。Given/since只是更显明的可选措辞。',
  'suggestion':'Given that the Vermilion Bird Clan is here ... why ... the Flamebird Clan?（完整地望沿已有接口）',
  'scope':'不要求返修；仅两处可选措辞。1404P29对三兽的想必仍推测，族史答案仍未知。'},
 {'id':'F04','local_key':'R029','anchors':['SU-000666-P0046'],'old':'my brothers of the Xu clan','locations':['use-review.md R029'],
  'reason':'兄弟可为男性友人称呼，后承一位苍发老者；现稿未提供复数对象根据，不应硬定多人。',
  'suggestion':'my brother of the Xu clan（称呼而非血兄弟断言）',
  'scope':'去掉无证人数或提出当地依据；不由单数承接断整个许家仅一人可应。'},
]
for f in findings:
    f['counter_reviewer_task_id']=C_ID
    f['disposition']='supported-with-optional-advice' if f['id']=='F03' else 'local-successor-requested'
    f['suggestion_status']='suggestion-only-not-accepted-not-installed'

choices=read('choices.tsv');uses=read('use-map.tsv');overrides=read('use-overrides.tsv')
assert set(opinions)=={x['local_key'] for x in choices}
issue_by_anchor={a:f for f in findings for a in f['anchors']}
issue_by_key={f['local_key']:f for f in findings if f['id']!='F03'}

write('item-opinions.tsv',[{'local_key':x['local_key'],'chinese_scope':x['chinese_scope'],
 'P_selected_rendering':x['selected_rendering'],'P_scoped_variants':x['scoped_variants'],'scope_type':x['scope_type'],
 'C_disposition':'main-name-supported-local-use-successor' if x['local_key'] in issue_by_key else 'support-with-P-limits',
 'C_reason':opinions[x['local_key']],'finding_id':'F03' if x['local_key']=='R038' else issue_by_key.get(x['local_key'],{}).get('id',''),
 'counter_reviewer_task_id':C_ID,'accepted':'false'} for x in choices])

disposition_notes={
'proposed-object-use':'支持该锚的对象称指与P的主名/局部构式；须连同声源、时间、条件及scope消费。',
'bounded-use-no-new-object':'支持本地保字/声源接口；不得据英语新造FORM/ENT或消除已裁疑点。',
'bounded-homograph-not-attached':'支持当地用词但不挂到本包同名主对象；保P逐锚未决。',
'bounded-earlier-clan-reference':'支持早期当地族称；不倒签后见同谱或圣宗身份。',
'bounded-local-family-reference':'支持当地回忆中的姓族表达；不把匿名远支新命名或把后见人名提前。',
'inherited-other-referent':'按所列AY原锚/原作者/有效旧审裁继承，不转挂散灵仙族或本包新族，不冒本C全段新读。',
'excluded-other-family-or-household':'本次完整段核过：他地姓族或普通家户；保旧路由，不装本新增姓族。',
'excluded-other-four-schools':'130南斗分掌、217火焚旧四派、294斥责屠派的各自上下文；不挂R005。',
'excluded-word-boundary':'魔道法门/修道法门内部子串，普通修法；不挂道法门组织。',
'excluded-place-word-boundary':'刘家村是村名，不由子串为东临刘家增锚。',
'nested-other-surname':'公孙复姓内部的孙家不另输出；完整公孙家保有效同名限度。',
'nested-span-consumed-once':'四派联盟内部短span被全称消费一次；不重复生成four schools。',
}
out=[]
for lineno,x in enumerate(uses,2):
    f=issue_by_anchor.get(x['anchor'])
    relevant=f and f['local_key'] in x['local_key'].split(';')
    note=disposition_notes[x['disposition']]
    if x['anchor']=='SU-001078-P0017':note='本C直接读：明确三圣宗的共享列举，不是三兽族；保旧圣宗路由。'
    if relevant:note=f['reason']+' 主名及中文归属仍支持；建议不自签采用。'
    out.append({'P_use_map_line':lineno,'anchor':x['anchor'],'start':x['start'],'end':x['end'],'surface':x['surface'],
     'paragraph_sha256':x['paragraph_sha256'],'local_key':x['local_key'],'P_disposition':x['disposition'],
     'P_english_name_fragment':x['english_name_fragment'],'P_anchor_priority':x['anchor_specific_priority'],
     'C_disposition':('support-with-optional-advice' if f['id']=='F03' else 'local-use-successor-requested') if relevant else ('inherit-effective-route' if x['disposition']=='inherited-other-referent' else 'support-P-disposition-with-limits'),
     'C_reason':note,'C_item_reference':'item-opinions.tsv / '+x['local_key'],'finding_id':f['id'] if relevant else '',
     'inherited_reading_task_id':x['inherited_reading_task_id'],'inherited_judgment_ref':x['inherited_judgment_ref'],
     'inherited_reference_base':x['inherited_reference_base'],'counter_reviewer_task_id':C_ID,'accepted':'false'})
write('use-dispositions.tsv',out)

write('override-dispositions.tsv',[{'P_override_line':i,'anchor':x['anchor'],'local_key':x['local_key'],
 'P_chinese_context':x['chinese_unit_or_context'],'P_english_construction':x['english_construction'],'P_limits':x['limits'],
 'C_disposition':'local-use-successor-requested' if x['anchor']=='SU-001802-P0057' else 'support-with-P-limits',
 'C_reason':findings[1]['reason'] if x['anchor']=='SU-001802-P0057' else '已对直接完整源段核读；按item-opinions对应行及review关键消费意见支持此具体构式和本行限制。',
 'finding_id':'F02' if x['anchor']=='SU-001802-P0057' else '',
 'counter_reviewer_task_id':C_ID,'accepted':'false'} for i,x in enumerate(overrides,2)])

supplement_notes={
'SU-001195-P0028':'族自名朱雀的完整谓语保Vermilion Bird；早期族称不自动并后见祖族。',
'SU-001404-P0029':'三兽共用三族head，must surely仍在王林推想中；不抹存续疑问。此处不同于F03两处既在。',
'SU-001391-P0055':'同句他们三族支撑补共享clans；仍是老人抢术叙述，不证明共同祖先。',
'SU-001997-P0008':'完整大天尊宋家一脉优先消费，父层lineage与匿名远支分开；包含宋家不再重复输出。',
'SU-000667-P0058':'千、幻两家是两姓共享家字，Qian and Huan clans不合实体。',
}
supp_out=[]
for i,x in enumerate(read('supplemental-uses.tsv'),2):
    supp_out.append({'P_table':'supplemental-uses.tsv','P_line':i,'anchor':x['anchor'],'Chinese':x['surface'],
     'P_English_or_route':x['english_fragment'],'C_disposition':'support-with-P-limits','C_reason':supplement_notes[x['anchor']],
     'counter_reviewer_task_id':C_ID,'accepted':'false'})
for i,x in enumerate(read('heading-dispositions.tsv'),2):
    reason='标题明确东临许家，承旧许氏，不挂千幻许家。' if '东临' in x['chinese'] else '标题为旧仙族身体/称谓/地点复合，非散灵自命群体；仅继承命名去向，不翻整个章题。'
    supp_out.append({'P_table':'heading-dispositions.tsv','P_line':i,'anchor':x['anchor'],'Chinese':x['chinese'],
     'P_English_or_route':x['disposition'],'C_disposition':'support-inherited-heading-route','C_reason':reason,
     'counter_reviewer_task_id':C_ID,'accepted':'false'})
write('supplement-heading-dispositions.tsv',supp_out)
(JOB/'delta-review.json').write_text(json.dumps({'counter_reviewer_task_id':C_ID,'status':'completed-C-not-A',
 'review_of_handoff_sha256':'A847902E2FF6E40E3630542FF108BBE2312C4B319A979C0AEBA73A260A4B698B',
 'overall_disposition':'requires-local-successor','findings':findings,
 'limits':'Suggestions are not replacement payloads, not accepted English and not source corrections.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert len(out)==1239 and sum(x['finding_id']!='' for x in out)==7 and sum(x['C_disposition']=='local-use-successor-requested' for x in out)==5
print(json.dumps({'items':len(choices),'uses':len(out),'use_dispositions':dict(Counter(x['C_disposition'] for x in out)),
 'overrides':len(overrides),'supplements_and_headings':len(supp_out)},ensure_ascii=False))
