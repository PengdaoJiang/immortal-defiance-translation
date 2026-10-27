"""Render C-authored judgments; copying P cells is quotation, not a literary decision."""
import json,re,pathlib,hashlib
J=pathlib.Path(__file__).parent
assert not (J/'handoff-locks.json').exists(),'Frozen review; do not overwrite.'
R=pathlib.Path('.')
B=R/'build/cli-construction'
O=B/'m3-persons-titles-complete-producer-20261007-ah/job-01'
P=B/'m3-resume-natural-producers-20261007-ay/job-06'
D=json.loads((O/'input-selection.json').read_text(encoding='utf-8-sig'))
notes='''
0|署名Ergen能保笔名整体；Ear Root会误成释义，正文耳根部位不收。
1|Adai保亲昵称名，不用A-Dai；Dullard把呆义固化成旁白贬智，不宜。
2|Murong未添木姓；与慕容撞音靠项与锚区分，Brother Mu限实称。
3|Qingxuan保青/玄的开放义；丹炉同形不得回指人。
4|Nandou是人物名，星官背景不能强令本人成星神，整名拼音适当。
5|Mubei保兄弟名尾bei；不凭木北/木南并列新增木姓。
6|Munan与Mubei成对而不并人；译Southwood会把未证字义置于称名前。
7|Tusi两音节正确，旧Tuosi退场；自称、双身、冒名复数见E1。
8|Tuosen有托森竞争形的内部支持；拓多音不等作者定音，1468问句不得抹去。
9|Tianyunzi不把天运定成天命；短Tianyun及借体按当地，灰衣末述不回填。
10|Red Butterfly优于无义音写于命名回声，Butterfly保父亲亲称；梦因果仍有疑问。
11|Mozhi保名根，不把智字变可靠性判词；大牛兄实际对王林借名。
12|Lingtianhou不凭候/侯造封侯制；Lingtian短形可用，末章是/不是并保。
13|Qianfeng字音可用，姓名连写尚不能无条件通过；451乾家一族为R1具体冲突。
14|Duntian作常号，赐名说明保dun/escape；无师徒之名而有实须留，非逃兵评语。
15|Naduo覆盖旧Nadu，保多字韵母；称名不担保人物所述为真。
16|Zixin保芯而不改心，xīn有限主读；反夺不把乾风与紫芯合为一人。
17|Moyunhai整体无伪姓界；不能与墨智或莫力海混用。
18|Greedy Wolf保贪、狼及Little Wolf回声；my lucky star是评语，不替主名。
19|Molihai不擅拆莫姓；傀儡疑云和铭伟声源不能由音写消除。
20|Hupao/虎跑同拼合理；与Chihu不同，550冲突不是复生或别名证据。
21|Qinglin不强定青色；占体处保身体属主，青霜错指见E4。
22|Hai Pig保地支与动物代号；剑和兽魂另中心词，不指汉姓亥。
23|Qingshuang与Qinglin可辨；婷儿声源、1915Qing改名说明不能由统一称名吞掉。
24|Chen Dragon保辰而区别陈龙Chen Long；套内Hai Pig/Shen Monkey一致，不证龙种。
25|Qiankuizi为整号；千不自动数量身份，子不直译Son。
26|Qingyi不判青的唯一色义；青宜实际人称与普通修饰语分开。
27|Chongxuanzi依重玄构件取chóng有文学依据；非拿Unicode默认音或古典同名定作者音。
28|Blood Ancestor保威势而不造血之神；Yao Xinghai/Yao Kong只在本名形出现。
29|Xueshenzi与Blood Ancestor有可识差异；子不变血神之子，魂/体阶段仍在句子。
30|Qingshui不与国名混指；Senior Brother随关系变化，清风竞争形保Qingfeng。
31|Yanleizi与敬称分离；1481前辈转道友是实际关系变化，不全局固定Senior。
32|Tashan保个人名，受役与自主离去不并成无意识器物；山字不作地点。
33|Lieyunzi/Liekongzi按字形分别；预测死亡不作旁白死讯。
34|Five-Hued Daoist保五彩，不引五行教义；与Seven-Colored Daoist同族构式可辨。
35|Big-Headed Boy/Big Head保身体特征；Boy不定实际年龄，温情处不外加嘲弄。
36|Baixue避Snow White的外部童话角色联想；普通白雪仍非人物。
37|Heavenly Venerable Daoyuan借词干而非宗教人物身份；短Daoyuan按原短称。
38|Demonic Venerable Heisha可保衔与名根；Demonic在此称号，不能认古魔物种。
39|Jixiantian保整名，不改成天界层级；与极贤及地名同形按原判断分流。
40|Yao Venerable Yunlong保妖/魔界线；云龙不是龙类血统证据，称号接口有界。
41|Venerable Xuanbao保敬称与名根，不追加宝物专职或现实僧道职位。
42|Luochen不擅加罗姓空格；死魂与当时人物实体关系须保原判断。
43|Sun Pup保孙与贱名的幼化犬喻；成年夺舍者不因Pup变幼童或幼兽。
44|Sword Venerable保尊而不升Saint；凌天候同人不同称法，不重复建人。
45|Yichenzi是整号；尘字不决定宗教阶位，既定本名/道号切换依本地。
46|Ling'er、Shuiling、Muling逐实际字形；973记忆苏醒自报不倒灌951，见E2。
47|Yilongzi与本名Liu Yuelong两种自称资源均保；不凭龙字定物种。
48|Yixingzi与Zhenxinghan关系可执行；一字不是本人的排名。
49|Zhenxinghan未证阵姓故整体；称名不能吸收阵术/星象普通义。
50|Fufengzi与Chen Feng分别保号/本名；陈风啸子串不消费。
51|Xukongzi的战魂仍保死者阶段；1142P23不能生成钱贵钟的永久别名。
52|Wind Yao保风与妖类接口；不是把所有风象认作此人，Yao不等Demon。
53|Minghai整体不强定冥界地理；当地个体与海域普通词分开。
54|Wujizi未偷写无极哲学本体，1122星内自身发声仍是个人声源。
55|Master Lu保夫子完整敬称；同辈敬称不等授课，SEP只证Master功能，见S5。
56|Cangsongzi保道号自然意象；元神重聚不须改叫Reborn或新增本名。
57|Yunhunzi保整号，不把魂义自动写成无肉身身份。
58|Lost Ones与另外两类可辨；the/复数随句，迷失不是性格蔑称。
59|Willbound保执念约束的类称；不取法律义务或自由意志教义，1183与封术区别。
60|Shuidaozi/Shuidao合当地省称；1678错指不作死者复活证据。
61|Dao Venerable Lanmeng保衔根，Lanmang保蓝芒不同音；不强加蓝姓。
62|finest cauldron保被物化的说话人口吻；不是职业或已经被采补的事实，词干接口保留。
63|Miaoyin外接Dao/Immortal Venerable各随实词；不可统一消去竞争衔。
64|foremost beauty保转述夸赞，不冒客观排行认证或选美赛。
65|Yiyue保本名；月字不添神格，帝妃外衔仍分离。
66|Violetblood保赐名威势与普通violet blood差别；不用blueblood造贵族。
67|Simozi与Sima Mo在1410拒称对立中都必须可见，不能统一为旧名。
68|Yunshanzi保榜单道号；云杉词源背景不能把本人变树或改林姓。
69|Furong保芙蓉多义，Lotus会不必要定物；不据花名推性别。
70|Zhoutianzi整体不误译周天子君权，宗族位置依原文而非字面拆读。
71|Venerable Sanling保上人敬称；散灵不强释为散掉魂魄的机制。
72|Yuhuan保名，不把说书段落的香艳故事直接当客观传记。
73|Demonic Venerable Jiutian保衔和号根，非九天之主的新增主权。
74|Venerable Dahuang/Taihuang各随字；Dahuang Sanren保竞争衔，不凭散人认隐居。
75|Yemo无新增烨姓；1664父子冲突只在该锚处理，传承体验不等本人复生。
76|Linshangzi仍是条件赐号提案；不登记王林受领，不把殇独断为某一个死者。
77|Venerable Lingdong保早敬衔，后Ancient's slave按本地屈辱；不造Abbot职位。
78|Gunuzi在赐名说明必须留Slave of the Ancient；单复数古的对象随当地，不美化受役。
79|Seven-Colored Daoist/Seven Colors全短形可配；魂分裂与历史完整人不能凭同名合并。
80|Liandaofei可保当前整体；1939直接姓连者是连云决，祖源推测不是本项确证姓界。
81|Longpanzi作整号，不把龙/磐意象强定身体或术法。
82|Chihunzi保赤魂道号；灵体状态由原句说明，不因魂字一概作鬼。
83|Sudao保赵国师者层，Mr. Sudao随先生；和3337同拼不并M2身份，见E2。
84|Daofeishan保道非族背景但不变连道非别名，不造汉姓切分。
85|Fanshanmeng/Shanmeng保完整与亲称，姗/珊同音可共享拼法；幻境声源及胁迫不改自愿。
86|Fanshanlu/Lu'er保妹妹称名；姐姐同前字不证姓，1684借称保幻层。
87|Xuanluo/Venerable Xuan保完整与短衔；2022断名后2047师情仍在，不能恒称former master。
88|Daoyi不改马祖或道姓；1957本尊的自高声腔须与武封的I区别。
89|Kunpeng保昆原字音形；鲲鹏子另项，不以拼法逼改中文昆为鲲。
90|Yanluan不把栾变鸾；Elder/Ancestor按原衔，不造炎姓或凤凰物种。
91|Yunkong保个体称名，神空背景不扩成空间主宰。
92|Haizi/Yiting各依号/本名，1987Heavenly Venerable或State Preceptor的质问要保。
93|Shangdaoxuan不凭首字认姓；State Preceptor是衔，不属于given name。
94|Jidu保星曜汉名资源而非Ketu神格；Prince/Emperor及义父承诺随阶段。
95|Yehai保所赐之名，不从烨字建立烨寞家谱。
96|Dongmei末段与李倩梅联系仍是问句，常名不能提前断轮回身份。
97|Yewei整体无伪姓；与玄罗对话关系保原文，不把微译成低阶。
98|Sinan与Situ Nan今生/前世并列可辨，不把元帅的今生名消去。
99|Qinghong保持今生命名；谈前世红蝶改用有效Red Butterfly，不复活旧Hongdie。
100|Huanglong只在五锚外的本项常名；五锚Huang Long已逐个与0080核同，见E5。
101|Luohou不搬Rahu神格；掌尊弟子不能凭词源并入凶兽。
102|Fengluan保凤栾原字，Founding Ancestor不认证发话者生物谱系；星名排除。
103|Wudongchan当前整名与chán为有限主选；不凭武为常姓擅拆，保shàn余地。
104|Yimuzi作整号，木字非本体材质或人数断言。
105|Zixia保名；Immortal Emperor不因女性自改Empress，第七/第八妃竞争仍在原锚。
106|Zuoxuan不译转向；普通左旋转排除，未证左姓。
107|gray-robed Tianyunzi/Gray Robe保所见衣色，2079自述不改早时点或给守护者造本名。
108|Weasel保杂务管理者蔑号，Senior Brother Liu在本形保同门，不是真黄鼠狼。
109|Blackheart Wang保姓和弟子私下恶评，Blackhearted King会错误添君权。
110|Liusan不把三先断排行；Mountain-Splitting Palm可作外接艺号，能力项仍独立。
111|Yezizai保自报整名，不将夜字改成族类或人格自由保证。
112|Xuli可留待定整体；195/209徐某应如实保短自称限制，不冒确证姓界。
113|Ouyangzi保号，不因欧阳常为复姓一律拆成Master Ouyang。
114|Daniu/Zeng Daniu按原形，268借称属王林；非Zeng Niu自动别形，见E2。
115|Ting'er保儿尾，306不叫/喜欢/应声的变化不能压成一条确定身份。
116|Chihu与Hupao声形独立；526局部错指不新造二者别名联系。
117|Zhanbai不先立展姓；字面白色不决定性格或衣着。
118|Tieyan保整名，铁岩比喻不能回推物种或肉体材质。
119|Kamo不以异族身份套外语姓名，整名适合自报。
120|Momo保重复音而不虚构叠名亲称，符魂与原死者按原语法。
121|Chimu保战咒士名字，剩魂不改成活身，不生造牙木物种。
122|Diya保点名，牙字不变等级或技能称号。
123|Cagu已有UNI后得正证，早先无字书现时判断退出；Zhagu/Zagu仅异读余地。
124|Sima为当地完整称形；不能补Yun或Mo，与司马云南/司马墨分项。
125|Little Violet保取小名现场及亲昵；Violet不变花类诊断，小不保证体型年龄。
126|Yu'er儿尾有撇号，未出现时不加Wang全名；玉器普通义排除。
127|Punanzi是有界pu读，非韩国朴姓定音；Piao/Po余地保留，不宣称作者读法。
128|Fifth Liu保排行式俗称而不写年龄，非凭译法确认五个血亲。
129|Ergou保熟人名，犬义局部可解释；不能把同名妖兵并为死者。
130|Tianyunzi/Yuntianzi随天云/云天字序；与天运子同拼不合项。
131|Little Peachblossom有花名语域依据，blossom为文学显化；疯子借称不变女子身份。
132|Fifth Wang保当地排行呼称；Bachelor Wang错误加入未婚身份。
133|Second Sun保排行式名而非年龄，孙老二不并孙大柱。
134|Carpenter Zhou保职业与姓，Woodcarver收窄职业、Master Sculptor抬阶均不取。
135|Goldie适合命令中的亲熟戏谑，不把金甲巨人判成动物或特定性别。
136|Zhouyun保自报名，咒字不直接认证咒术专长。
137|Qingsong保道号，雕像依人物关系说，普通松树与案几排除。
138|Tianmu保自报，遁天目光/宋天目光均跨词，不当省名。
139|Xuanming保整号与称名，不借神名背景认证水神本体。
140|Old Man Tiantai保老人称呼，Tiantai短名按原自报；不写天台宗归属。
141|Qianqin保个人名，不把千琴物象写成实际数量或演奏职位。
142|Xuanyi整体不造玄姓；I, Xuanyi只在强调自名时，跨词殿名排除。
143|Thirteen是基数作人名，非the Thirteenth排行；my eldest disciple限实语境。
144|Xiaoyaozi三音节修正有效；逍遥意象不证庄子本人，画中人不同画者。
145|Longdaozi保道号，怨恨自述不变客观全史；头/灵/身阶段须分别。
146|Chenfeng作为人名，与Chen Feng并非拼写错误；风景晨风不收。
147|Roudie不把蝶喻断成翅膀实体；没有红蝶命名现场同样的强制意义回声。
148|Shengtianhou保候字号，不造封侯制度，侯竞争同拼不改源。
149|Yunmeng保个人名，不能把名译成一族；云梦普通组合按原边界排除。
150|Liuyun保被报杀的仙君和魂称阶段；流云城/服饰纹样不归人物。
151|Huohanzi保整号，火不自动元素血脉、韩不自动姓界。
152|six-fingered cultivator为描述，小写适当；不造正式Sixfinger本名。
153|Ziyan保整名，紫烟天象或烟雾不能回挂个体。
154|Lingyunzi保整道号与凌云意象开放，不添飞行能力。
155|Huanxuzi保号，虚幻机制由场景交代，非名字即无实体。
156|Shenmozi不把神魔分裂为两个实体或父母神魔，子不译Child。
157|Hanyan保女子名称而不强释姿态，普通含烟描写分开。
158|Counterwalkers覆盖Regressors；可数单复与arts of构式可执行，不添退化，见E3。
159|Qimengtan整体，不凭奇可为姓拆分，梦字不认证幻境主体。
160|Venerable Xuling保上人敬称；High Monk会加入未证僧职。
161|Broken Blade保残损意象及代号感，不将同形残刀器物全部归人。
162|Chi有褫的官方字音依据；Stripper会加入英语性职业歧义，弃取合理。
163|Mowen保妖将名，魔纹普通纹样不收、不把魔字判古魔。
164|Xielian保邪莲/邪炼实际竞争的音同；不据与风吟相似合人。
165|Muyun与木韵同拼是中文同音事实；不能人为造英文字母差异。
166|Aodi保熬原字，不静改敖姓；前后生死声源冲突不靠改姓名解决。
167|Jinmozi保整号，不把金判姓或魔判族；尊者外接。
168|Chilie保个体名，赤不定火系；师叔称呼局部接口不并入名字。
169|Kunpengzi与Kunpeng可辨；鲲鹏背景不证巨鸟血统或真身。
170|Lord of Myriad Flames保万的多众义，不机械精确一万；不是一切火焰之神认证。
171|Meng'er保同形亲称；母女不同声源，1668女儿自称不能改母亲发声。
172|Haoran不把浩然气教义变本名译义；最终道友构式是Fellow Cultivator。
173|Haokunzi保整体，不从昆字虚构兄长关系。
174|Yao Emperor Kunxu保妖类和帝衔，非Demon King；名根不认证真实鲲鹏种类。
175|Ghost the Perfected保鬼号/真人衔，英语组合属文学应用；非现实真人神格。
176|Ancient Demon Tajia/Taji保实际名形；1448Ancient Yao竞争不批准妖魔互换。
177|Shen Monkey与Hai Pig/Chen Dragon构式一致，地支和猴都留；不止Monkey。
178|Little Black保儿童小名，避免Blackie的族群侮称；兽/剑灵按各锚，不并人。
179|Elder Liu保姓职，不译Willow；同姓长老不能全部回挂。
180|Yunluo名根可用，Grand Diviner Yunluo限本地推衍职能并保title接口，不是全书大司定译。
181|Big Fortune有福名的俗趣，作为固定借名不把fortune当客观福报保证。
182|Niantian常号加当地thought-reaching-heaven解释可留评名，非常名改译。
183|Xixuan不强定萱为百合种，日常名保开放字义。
184|Muyun与暮云分项同拼，不因为审稿怕混淆就造未有的姓界。
185|Xiejin保赐称音形，蝎金字面不必变黄金蝎子物种。
186|Cloud Yao保云妖残识及妖类接口，不能倒推所有后分身仍由贝罗所属。
187|second double主构式/章题A Second Double可用，王林实际属主已核；混写英语例见R2。
188|Fengyin不改译声音法术，风吟身亡不证相似邪莲已死。
189|Dimo保妖卫个人名而不因魔字改古魔，地魔北界及跨词另分。
190|Yunna整名不造云姓；分魂、主人呼称不等王林分身。
191|Daoyezi保道号，冶意象不强改为实际匠职。
192|Fourth Sister Vixen保同辈排行和狐喻侮称；that/you vixen保发话者，不证狐妖。
193|Tai'aluo/Da'aluo保太/大字音与元音界；Great Arhat会虚添佛教位格。
194|Xuanbing保炳原字，不因读音改冰义或新增玄姓。
195|Little Lan/Lanlan保哥哥亲称，1413/1414已核，旧NAME虎子伙伴不可消费。
196|Scheming Fox保智计狐喻与贬赞可变语域，不认证狐族。
197|Great Scholar Who Awed Immortals保惊仙大儒称誉，非Immortal Sage既成神圣身份。
198|Sudao与1237同形保同拼；1774I, Sudao由王林借记忆发声，不改其正式姓名。
'''
N={int(l.split('|',1)[0]):l.split('|',1)[1] for l in notes.strip().splitlines()}
assert set(N)==set(range(199))
cells={}; loc={}
for label,f in [('ah',O/'decisions.md'),('ay',P/'decisions.md')]:
 for ln,l in enumerate(f.read_text(encoding='utf-8-sig').splitlines(),1):
  if l.startswith('| NOM-'):
   c=l.split('|'); key=re.search(r'NOM-\d+',c[1]).group()
   cells[key]=c[2].strip();loc[key]=f'{label}/decisions.md:{ln}'
# Explicit final overrides, authored from ay's non-table statements, not inferred by code.
cells['NOM-001913']='Cagu；Zhagu/Zagu保字典异读而非作者定音（ay显式覆盖）'
cells['NOM-002469']='the Counterwalkers；a Counterwalker / the arts of the Counterwalkers（ay显式覆盖）'
cells['NOM-001498']='Huanglong；五锚优先Huang Long及其衔，见E5（ay显式覆盖）'
for k in ('NOM-001913','NOM-002469','NOM-001498'):loc[k]='ay/decisions.md 显式覆盖段'
head='''# 199项主选独立C意见

C：01a1157b-60bf-79d1-879b-1b2c591e74ea。表中英语栏引用P有效方案，不是C另作生产；有用弃选仍标“弃/比较”。ah/ay分别是handoff锁定的原P/接续P。C意见结合全稿的六测试、实际用法判断、全部中文claim及定向新读，详见counter-review.md、use-review.md、sources-review.md。每行“可取”只指本包文学建议，不是M3 accepted或跨包批准；R1/R2及接口限制不能由表内状态抹去。

| 项目 | 中文 | 受审P英语及反例 | C意见 | 范围处置 | P位置 |
|---|---|---|---|---|---|
'''
lines=[]
for ix,i in enumerate(D['items']):
 k=i['item_id']; status='R1：姓界待局部闭合' if k=='NOM-000463' else ('主构式可取；R2例句待清理' if k=='NOM-003087' else '按所述限制可取')
 lines.append(f"| {k} | {i['zh_form']} | {cells[k]} | {N[ix]} | {status} | {loc[k]} |")
(J/'item-review.md').write_text(head+'\n'.join(lines)+'\n',encoding='utf-8')
windows=[
'450:12-24,451:1-12,451:32-39,1939:33-49,1597:14-33,1667:10-19,1735:44-56',
'2079:29-52,352:68-77,306:20-32,1102:49-67,1103:1-31,1127:6-12,1131:18-25',
'526:44-55,550:35-52,551:1-7,1142:17-30,1664:42-55,1677:40-59,1678:1-13',
'1183:1-16,1189:35-50,1215:35-46',
'1739:1-35,1740:17-28,1774:15-22,1774:45-55,2028:14-23,2029:3-12,2029:40-49',
'887:18-29,1563:52-62,1564:15-31,1448:46-59',
'167:30-38,170:83-93,1120:25-33,1348:1-12,1468:29-38,1183:17-22,842:23-33,988:15-32,1413:29-40,1414:22-37',
'268:1-18,311:55-69,1097:1-16,1122:1-13,1481:30-45,1410:20-37',
'1923:9-20,1987:42-55,1957:43-57,2022:27-39,2047:1-10,951:1-13,973:10-24',
'195:1-17,209:18-35','195:18-39,209:1-17','153:51-64,209:86-99']
(J/'source-windows.json').write_text(json.dumps({'counter_task_id':'01a1157b-60bf-79d1-879b-1b2c591e74ea','scope':'仅C实际展示的连续窗口；含邻文/重叠，不是净命名次数；1563的61/62不存在，未声称读到。','context_windows':windows,'search_full_paragraphs':[{'pattern':'逆行者','start':0,'stop':100,'returned':23},{'pattern':'徐某','start':0,'stop':25,'returned':4}]},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Rendered 199 C-authored rows and actual source window inventory.')
