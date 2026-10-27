"""Serialize this C's authored opinions; no upstream writes or automated literary verdicts."""
import sys
sys.dont_write_bytecode=True
from read_review import *
from collections import defaultdict
assert not (JOB/'output-locks.json').exists(), 'frozen'
identity=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8').splitlines()[0])
assert identity['type']=='thread.started'
TASK=identity['thread_id']
assert TASK=='01a13484-7f79-7e12-9437-8092703aba0b'
def write(name,value):
    (JOB/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def md(name,value):(JOB/name).write_text(value.rstrip()+'\n',encoding='utf-8')
ITEM_OPINIONS={
'NOM-000101':'司徒／南是已定复姓—名结构，Situ Nan既不将司徒解释为官职，也不将南译成方向。无调号主形能稳定承接大量复现；短称Situ及人物口中的Senior/Fellow Daoist/Little/brother不能一律补Nan。幻影的自称不是叙述者认证，属格及并列名单必须按实际施受和较大消费范围处理。现行长句后继消除了按的字生属格的误读；末段Who is Situ?保留未识。ENT-0003保既有归属，不据兄弟称呼新增血缘。',
'NOM-000356':'司马／云南的双字名应连写Yunnan；司马云是另一个完整姓名，前缀相同不能截并。Sect Master Sima将掌门留在称谓层，Fellow Daoist Sima是当地称呼的分析组合，old Sima保评价而不升为正式称号。210P17指向须依209来访连续场景，不能把该段单独声称为全名证据。ENT-0128不受同姓短称的机械归并影响。',
'NOM-000508':'Murong Yun准确保留慕容／云而不把云意象解释成人物品质。Fellow Daoist Murong与Junior Murong在此人物场景中成立，不与慕容卓共享owner。431P55的慕容云后接落下，词界不产生云落。六组属格保各自中心语及支配关系，不能将对人物的作用倒成其主动行为。ENT-0195、题名430和当地正文相接。',
'NOM-000561':'Ouyang Hua承接老夫欧阳华的自报和单名结构；无调拼写并未证明华在该姓名中的声调。故有调备选的Huá不能变成发音事实。an old man called Ouyang Hua在受词关系中保叫作及老人描述，不译成姓名所有的老人；其余属格必须和实际名词搭配消费。既有ENT-0214不与欧阳隆／天／群／慧合并。',
'NOM-000706':'申公兄和完整自报共同支持申公／虎，Shengong Hu不能拆为Shen Gonghu或改用动物字义。ENT-0284的人名不同于申公先祖／申公家族。八个Brother Shengong条件组不能统一成亲昵当面呼告；766P52是战空烈向前辈谈及第三人，须保迟疑和恭敬。王林目光所向、唐言枫放弃私怨、战空烈顾及而未提三种关系现行英语各自正确。',
'NOM-000970':'Sima Mo保司马／墨，与同姓他人异主；司墨子接口受现行中文同指结果约束，但人物的否认仍应如实呈现，不能改成旁白事实或统一换名仪式。Senior Brother Sima反映当地师门称呼；I, Sima Mo, will never lead such an ordinary life保自誓及将来否定。1080的Sima亲密请求是另接口，不由本18项吸收或提前展开。ENT-0443与该界一致。',
'NOM-000981':'欧阳／隆的自报支持Ouyang Long；Long只是拼音，不取英语long的描述义或另造龙义。Fellow Daoist Ouyang与其他欧阳人的同形称谓按场景分别绑定。1159P35定金付给欧阳隆，the deposit paid to Ouyang Long保收款者，旧属格不能夺回方向。ENT-0450不与所提杨玉或魔丛道合并。',
'NOM-001343':'唯一当地列举把欧阳慧列为归一宗参与者，Ouyang Hui保欧阳／慧；既不从慧释性格，也不从同姓关联其他欧阳人物。该一行不因低频需要添造别名。选定无调形、拒用带调备选和ENT-0633的既有关系相容。',
'NOM-001646':'Donglin Tai按1476P18三次家族／姓名自述保东临／泰。称作向家老祖不改变其姓，也不把个人、东临家族与地理东临合并。ENT-0744的BE/BJ/A链仅给该人物归属，37个已绑定祖称继续使用标题形，不抢先展开个人名。四个未决称号仍不挂owner。1757P49的of Donglin按完整短语消费，王林是记忆者、杀人者与感受者；后问后否认及1477认知限度不被倒灌。',
'NOM-001836':'Shangguan Mo承接上官／墨与一人的散修魔君身份。unaffiliated准确保不隶属，不等于wandering；the unaffiliated cultivator and Demon Lord Shangguan Mo是一人同位身份。Black-Clad Demon Lord在136P32先于P34名字，P37才合用。Old Demon Shangguan是当地评价，无新增稳定FORM。ENT-0745的十owner原链支持人物归属，墨字不由称号反推衣着或阵营。',
'NOM-001840':'Duanmu Ji保端木／极；极与八极同字不能证明称号由本名派生。Demon Lord of the Eight Extremes以两种受限构件组成，气势可保而不添领土、主权、武术或道教史身份。145P47先称号，151P6同位后见；Duanmu短式仍为姓。ENT-0746与土行舟同场指认相接，不将物件并为人。',
'NOM-001893':'Sima Yun来自葵水派青年的完整自报；Yun不能把司马云南截短成同人，也不吸收炼魂宗单称司马的老者。ENT-0747独立归属由BE/BJ/A及中文姓名结构支持。唯一当下主形没有需要新增的语义译名或昵称。',
'NOM-002171':'Ouyang Tian保欧阳／天；面对少宗行礼的身份不由天字扩大。Fellow Daoist Ouyang是回应当前自报者，礼貌称呼不能证明客观平级，也不与别场景欧阳道友串owner。ENT-0748和既有中文归属一致，欧志不是复姓欧阳的变体。',
'NOM-002307':'Ouyang Qun是玄尘星来者的个人全名，群及我等不把它变成群体名称。Brother Ouyang按本场通报／称呼关系保熟称，不赋亲属身份；后完整自报仍独立消费。ENT-0749保人、来源星与同行者的边界。',
'NOM-002367':'Nangong Han在849P34完整自报才出现Han。848P22的Nangong是他本人以姓自称，不是向王林喊话；当前input_basis、六试和有效A明确覆盖历史vocative标签。保姓先名后不要求每次补全，寒字也不翻成性格标签。ENT-0750与南宫家族／家族列举不同。',
'NOM-002606':'Shangguan Yun按上官／云承接98P31介绍；Brother Shangguan是在辛海冷斥中的熟称，不能把译名读成温情或客观年龄。98P35表面安慰和内心冷笑同时有效。ENT-0751不与上官墨相并，云意象不升级成已证性格说明。',
'NOM-002686':'Sima Rufeng保司马／如风，双字名Rufeng连写；不能拆成三段，也不能译作身法或速度。自报中的蓝宗排行第三与姓名分层，王林稍后判断的修为不提前。ENT-0752和其他司马姓人物独立。',
'NOM-002966':'Murong Zhuo保慕容／卓，与墨门身份及杜建介绍相接，不把同场浮云派道友变同人。Brother Murong和Fellow Daoist Murong是局部称呼；称呼同形不能并入慕容云，1916未识老者也不能倒归。ENT-0753的独立owner与此相容，卓义不强译成褒奖。',
}
# First group of every distinct (item, English surface). These are authored judgments,
# not predicates that infer acceptance from spelling or counts.
F={
1:'Brother保熟称，辛海冷讽由同组声源约束；不补younger、亲暖或血缘。',
2:'同形Brother Shengong分八种场景读取。766P52是向前辈报告与申公约定，不是呼叫申公；其余语气按各组保留。',
3:'称号表意明确，Black-Clad修饰人物称号而不提前供给姓名；P37的title then name同位序列是一人。',
5:'of the Eight Extremes保标题构式；八极的空间辞藻不能变成其统治的八块领土。冠词及同位随各组句法，不生另owner。',
7:'完整姓名的无调拼音可承正文复现；不由常见全名规则抢先替换局部短姓。',
8:'Name’s只在当前各组的局部中心语及关系许可时成立。这些条件属格已逐组读过；较大关系改写优先，的不是逐字生成规则。',
12:'短姓是有意保留的披露量；2061P40的Who is Situ?仍是不识之问，不补Nan或身份说明。',
26:'全名承98P31介绍，保上官复姓；与Brother声源对照不新增兄弟关系。',
29:'两个身份共指同一个Shangguan Mo；unaffiliated表达无宗派隶属，and不引入第二人。',
30:'全名在披露后使用；与此前称号及随后同位相接，不在P32补名。',
32:'各局部领属中心语与动作关系保留；不让姓名属格覆盖叫作、称号或一人双身份的长式。',
33:'Old Demon是原场人物评价的英语，不作为新稳定称号，Old不自动断言年龄。',
41:'个人姓名与标题分层，保Duanmu复姓；同位后不重复消费另一姓名span。',
43:'局部领属可用此形，中心语和施受仍随完整窗口，不从Ji推出终极力量。',
45:'Duanmu为已定复姓短式；不得因为名已知就一律补Ji。',
48:'called使上官墨成为被命名者；保一名男子的介绍，而非把姓名译成人的所有者。',
51:'Sect Master保掌门身份，Sima保姓；职衔不是姓名成分，不改成古官职。',
52:'Yunnan作为双字名连写；既不译云南地名，也不截作Sima Yun。',
53:'Fellow Daoist加Sima是项目分析组合；当地指向依连续情境，文献只支持构件与有限功能。',
54:'小写old是地方语气描述，不登记正式Old Sima别号；不得把熟称固定成年龄事实。',
58:'完整自报足以区分独立司马云；不吸收更长名的前缀命中。',
60:'claiming to be保幻影自称这一知识来源，phantom不被换成已获旁白认证的本人。',
62:'Senior是当地敬称；短姓保原披露，不据称呼建立永久修为排序。',
64:'severed-arm和claiming to be同时保局部形态及自称限度；不把断臂修饰真实本人的恒定身体。',
69:'Tian为单名拼音，不将其面对少宗的礼貌变为天界官号。',
70:'Fellow Daoist Ouyang指本场欧阳天；同形于欧阳隆的称呼并不合并人物。',
85:'慕容连写、云为单名；431P55后接落下不产生另一地名或姓名。',
86:'礼貌称呼只用已定复姓；不由文献的Friends添友情，不归慕容卓。',
87:'保本组各中心语及所有／关系结构，不从名字相邻动词误取词界。',
90:'Junior保当地辈分／受话关系，不能解释成儿童、低修为总排名或稳定别号。',
102:'with明确一个月与司徒南对练；不是属于司徒南的某个月或其独自练习。',
109:'Rufeng是连写双字名；不承诺人物如风迅捷或另增译义昵称。',
111:'Hua作无调拼音可保姓名；不认证被拒备选中的Huá声调。',
112:'各组实际中心语允许的属格受局部语法限制；an old man called关系不回退到此形。',
117:'an old man called保老人及叫作的关系，不把老人变成欧阳华所拥有的人。',
132:'Brother Murong是当地人物相称，未据此建立血亲或与另一慕容人物并主。',
133:'全名保慕容／卓，与当场墨门人物相接，不从卓字添价值判断。',
134:'两个局部领属组均只承相应中心语；不借短姓与慕容云共享所有者。',
135:'道友构件加复姓是分析称呼；由本场实际指向归慕容卓。',
139:'Shengong为一个复姓，Hu为单名；姓名不译成虎类或神职称号。',
140:'逐组保身体、所作、感知等实际中心语；763P4目光所向等关系另用长式，不能被此表面属格覆盖。',
160:'look的发出者是Wang Lin，Shengong Hu为所向；外侧昔日初见第三步与如今的时间比较仍保。',
167:'放弃私怨的主语Tang Yanfeng明确，with表示双方关系；also/at that moment保连接与时间，不判哪方理亏。',
170:'he由前文战空烈承接，顾及申公虎导致未提；but和did not保转折否定，不把申公虎写成不说话者。',
171:'保原称呼的Brother和复姓，不增加客观亲属；与其随后自报的Qun衔接但不抢先补名。',
172:'欧阳／群为一人全名；群与同行者无语法合并。',
177:'848P22姓式自称必须保持Nangong，不补Han，也不能按旧vocative标签朝王林呼喊。',
178:'849P34披露完整名后可用Han；不把单名寒译作外加性格称号。',
179:'三组局部中心语分别控制领属；都不能倒推848已出现全名。',
184:'named使Situ Nan为被命名者，mighty保当地修士描述；不解作司徒南拥有的另一强者。',
188:'道友称呼与名根分层；保地方语气，不凭词本身断言现实宗教身份或同等级。',
202:'and the others保同组其他人，短姓不补名；整个名单一次消费。',
207:'my定位说话人，elder brother保原亲称语气；不得凭译称裁出血亲、年龄或族谱。',
208:'Little承地方称呼姿态，不缩小人物实体、不证明年龄或建立固定昵称根。',
211:'属格只承各组允许的局部名词关系；玉简现持有人不同于名字所指者，自誓及答话对象另用长式。',
212:'Senior Brother保师门称呼层次，与Brother泛熟称不同；外部文献不决定此人的真实师门或永久高低。',
213:'完整司马／墨保持；司墨子相关否认不被姓名统一改写。',
215:'Long为隆的无调拼音；不作英文形容词或龙类名称解释。',
216:'属格保五个当前局部关系；定金的收款方向必须用paid to长式，不能泛归所有。',
218:'Fellow Daoist Ouyang在欧阳隆场景指其本人；同形不串到欧阳天。',
219:'paid to明确收款者而非付款者，the deposit承源特指定金；整个关系短语一次消费。',
244:'one of保多追杀者中的一个，had pursued/back then保过去追杀；Situ Nan为被追者。',
247:'I, Sima Mo保自称插入，will never保当时将来意向和否定；不是叙述者证明他从未平凡。',
251:'to Sima Mo保答话对象，he不被改成司马墨；as/had replied维持比较及先前动作。',
252:'something of保感受相似限度，Qinglin/Qingshui/Sima Mo原序、even及that均有话语作用；不写成三人同一。',
253:'the Xiang Family Ancestor按既有称号指人；不换成Donglin Tai，也不把向家整体变作主语。',
255:'无冠词题称／构式服从当前组，不据此生成第二名称规则或新owner。',
257:'that只消费贴着称号的那；1472P58修饰棺材的那不从别处挪来。',
260:'words是所说话语，in the Far West保相应定位；不把它扩成东临姓氏的地理释义。',
261:'where和had gone into seclusion保闭关地点与既往动作；地并非人物实体的另名。',
262:'just now保回指时间，引语Fight to the Death!仍来自祖称人物的话，不改成旁白命令。',
263:'who had once forcibly taken all his life force保施事、强取、全部与既往；his依窗口的王林，不误挂祖称自身。',
264:'ravine是通道，where引地下室及棺材位置；不将沟壑、密室、棺木合成一个名称。',
265:'his dreadful body为祖称所指者，struggling upright保动作与姿态；不变成棺材在站起。',
267:'this及body保具体身体部位指称，不能因为出现属格就把称号前置成揭名。',
268:'cultivation承具体修为说明；称号译名本身不额外确定境界。',
269:'emanating from明确涡旋来源于该人；不是人物进入涡旋或其拥有另一同名器物。',
270:'eyes归该人，this保近指；不将目光方向与眼睛实体混并。',
271:'whole-body death aura保遍身死气，不添永久不死性质或把死气变成族名。',
272:'this是原局部指示，称号仍保，不因本名后来已知而提前替换。',
273:'arms为复数身体部位，this与领属边界清楚，不把手臂独立登记人物。',
275:'rotting legs保腐败状态与复数；不是对整个人永久本质的概括。',
276:'hairless crown保头顶外观，不把crown理解为冠冕或王权。',
277:'唯一完整自报用Donglin Tai；家族重复证明复姓而非向姓或地名修饰。',
279:'below the head限定body范围，不能吞去这一部位限制。',
280:'head是实际身体部分的领属；不译成家主职位或另一位祖宗。',
281:'that与head同时保原指示和部位，两个条件组各自有效。',
284:'within…memory保记忆内部的知识渠道；不把记忆内容一律转成当前旁白已知。',
285:'had already sensed保先已感知的主语与时序，不把感受改成王林动作。',
286:'when…considered保该人的心念声源与时间；resentment不是译名本身新增的性格。',
287:'would still have taken保条件／反事实及仍然，Wang Lin为生命力受损者，不改成已发生事实。',
288:'enough to tempt表示足以诱动的可能作用；不能删去to而宣告已作决定。',
289:'did not dare disobey保不敢违抗的否定、主体和情态，不能译成勇敢反抗或能力完全消失。',
295:'unlike消费外层不一样一次；Qingshui、Situ及others顺序和消失事件名词化同时保。',
296:'同段第二名单关乎命运，不能与第一名单消失事件合并或因重复而删去；名字顺序不换。',
297:'differs from those of保比较对象省代及差别，Situ在Qingshui前，外侧否定／差异不重复输出。',
300:'his保当地所属说话角度，brother仍为亲称，不扩写成已经证实的血亲。',
302:'of Donglin消费东临向家老祖完整六字关系，不补Star或Clan；王林的回忆与后续问答不被该名词组吞掉。',
306:'whereabouts是将去寻找的对象，名单依Situ、Qingshui、Li Qianmei顺序；perhaps和休息后的意向仍在外层，不译成已经找到。',
307:'一处参与者姓名保持Ouyang Hui，与并列孟梓海不合并，不因低频添释义。',
}
groups=[json.loads(s) for s in (PF/'current-use-reading-groups.jsonl').read_text().splitlines()]
byform=defaultdict(list)
for g in groups:
    p=g['exact_current_semantic_fields'];byform[(p['item_id'],p['english_surface_proposal'])].append(g)
assert len(byform)==100 and set(F)=={v[0]['group'] for v in byform.values()}
SPECIAL={
149:'与group2分开：本场急切劝告的语气保留，Brother不强制解释为亲近。',
155:'与group2分开：本场酸涩祝贺仍是人物反应，不洗成客观欣悦。',
156:'与group2分开：告别礼貌保留，称呼本身不证明温情或亲属关系。',
159:'与group2分开：带怜悯／讥刺的说话姿态不被Brother中和。',
163:'与group2分开：笑着招呼属当场表情，不自动变为永久友谊。',
164:'与group2分开：并列称呼中的对象和次序按完整组消费，不重复补全名。',
166:'与group2分开：当地交谈关系维持，不能由Brother推出血亲。',
308:'SU-002061-P0040原句：“司徒……是谁……”那老将神色有了复杂，这个姓氏，他在对方的口中，听到了很多次。已反复听见姓氏仍不能识人，故不补Nan；短姓的未识效果是当前选择成立的条件。',
}
form_reviews=[];group_reviews=[]
for (it,surface),gs in byform.items():
    first=gs[0]['group'];reason=F[first]
    form_reviews.append({'item_id':it,'english_surface':surface,'groups':[g['group'] for g in gs],'recommendation':'accepted','reason':reason})
    for g in gs:
        group_reviews.append({'group':g['group'],'item_id':it,'aggregate_lines_1_based':g['aggregate_lines_1_based'],'exact_current_semantic_fields':g['exact_current_semantic_fields'],'recommendation':'accepted','reviewer_reason':reason,'additional_scene_reason':SPECIAL.get(g['group']),'boundary':'本组全部局部条件为建议采用的组成部分；该建议不独立批准片段脱离句法、声源或披露范围。'})
group_reviews.sort(key=lambda x:x['group'])
(JOB/'reviewed-use-groups.jsonl').write_text(''.join(json.dumps(g,ensure_ascii=False,separators=(',',':'))+'\n' for g in group_reviews),encoding='utf-8')
write('form-reviews.json',{'reviewer_task_id':TASK,'basis':'100 distinct top-level English surfaces; all 308 complete conditional semantic groups remain separate in reviewed-use-groups.jsonl. Nested sequences and local windows are part of those groups, not omitted forms.','form_reviews':form_reviews})
tone_reason='不采用为本项目正文主形：有调拼音虽可作语言学转写，本项目已定无调汉语拼音；不能混用两套表面规则。'
item_reviews=[]
for x in D['item_records']:
    it=x['item_id'];p=x['exact_current_projection'];names=p['name_analysis'];active=[n for n in names if n['status']=='approved'];assert len(active)==1
    candidates=[]
    for c in p['rendering_candidates']:
        chosen=c['rendering_id']==x['selected_rendering_id']
        candidates.append({'rendering_id':c['rendering_id'],'english_form':c['english_form'],'producer_status':c['status'],'reviewer_disposition':'recommend-selected' if chosen else 'retain-rejected','reason':ITEM_OPINIONS[it] if chosen else tone_reason+('本姓名华的声调未获本书证据证明，尤其不得用Huá反向补证。' if it=='NOM-000561' else '')})
    item_reviews.append({'item_id':it,'item_subject_sha256':x['item_subject_sha256'],'selected_rendering_id':x['selected_rendering_id'],'canonical_owner_id':p['promotion']['owner_rows'][0]['entity_id'],'recommendation':'accepted','reason':ITEM_OPINIONS[it],'all_candidate_reviews':candidates,'NAME_review':{'current_name_analysis_id':active[0]['name_analysis_id'],'surname_zh':active[0]['surname_zh'],'given_name_zh':active[0]['given_name_zh'],'pinyin_form':active[0]['pinyin_form'],'recommended_strategy':'pinyin','historical_name_ids':[n['name_analysis_id'] for n in names if n['status']!='approved'],'reason':'当前pinyin是本P明确补充的M3英语载体；复姓／名结构、中文最低义及披露约束承现行M2。旧NAME/status/review引用只作历史，不凭空清除，也不把其未启动文字恢复为当下阶段状态。'},'N2_review':'完整旧P六试、有限来源及当前precedents已读。专名选拼音，称谓构件限于分析对应；不把来源未取得部分或整名未获文献印证包装成精确先例。','N3_N4_review':'选定主形、所有备选、名根/称谓/句法衍生与owner边界共同审阅；本项禁用事项见实质理由及form-reviews.json，不生成新名形或ID。','current_form_review_groups':[g['group'] for g in groups if g['exact_current_semantic_fields']['item_id']==it]})
review={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':D['batch_id'],'producer_receipt_id':'RCP-20261013-6001','producer_task_id':D['producer_task_id'],'producer_output_sha256':hashlib.sha256(P.read_bytes()).hexdigest().upper(),'subject_sha256':D['subject_sha256'],'input_manifest_sha256':D['input_manifest_sha256'],'reviewer_task_id':TASK,'context_policy':'isolated-context','date':'2026-10-13','recommendation':'accepted','recommendation_scope':'Only independent C recommendation on the exact signed 3E80 producer and its locked effective chain; not adjudication, receipt registration, formal package acceptance or M3 acceptance.','reserved_review_receipt_reference':'RCP-20261013-6002','receipt_registration_performed':False,'item_reviews':item_reviews,'blocking_findings':[],'review_artifacts':['review.md','item-review.md','form-review.md','form-reviews.json','reviewed-use-groups.jsonl','additional-scope-reviews.json','reading-scope.json','source-reading.json','qa.json','input-locks.json'],'limits':['18 items only; NOM-001080 remains a separate interface, not a nineteenth item','2046 aggregate rows comprise 2040 primary use rows and six already-present after records; 308 groups are semantic deduplication, not independent source occurrences','Eight headings, fourteen scene records and four unresolved title references retain full local limits','Complete BE 171 payload retained and checked; C signs only this package ten promoted owners, not other 161','No new external visit; source access layers/dates/attribution inherited accurately','No whole-book reread or exhaustive re-review of 115 dispositions','No adjudicator or future revision pre-signed; no M2 guard or complete receipt-chain validator fabricated']}
write('counter-review.json',review)
item_lines=['本文件为18项逐项独立C意见，全部accepted仅为建议。准确item subject、主REND和所有候选处置同时保存在counter-review.json。各项全部当下语法形见form-review.md及308组原文条件，不把主名正确等同全部用法无条件可用。','']
for r in item_reviews:
    n=r['NAME_review'];selected=next(c['english_form'] for c in r['all_candidate_reviews'] if c['rendering_id']==r['selected_rendering_id'])
    item_lines.extend([f"**{r['item_id']} · {selected} · {r['selected_rendering_id']} · {r['canonical_owner_id']}**",'',r['reason'],'',f"{n['current_name_analysis_id']}：{n['surname_zh']}／{n['given_name_zh']}；{n['pinyin_form']}；当前strategy=pinyin。{n['reason']}",'',r['N2_review'],r['N3_N4_review'],'','| 候选 | 英语 | C处置 |','|---|---|---|'])
    for c in r['all_candidate_reviews']:item_lines.append(f"| {c['rendering_id']} | {c['english_form']} | "+('建议选定；理由见本项上文。' if c['reviewer_disposition']=='recommend-selected' else c['reason'])+' |')
    item_lines.extend(['','当前条件组：'+','.join(map(str,r['current_form_review_groups']))+'。',''])
md('item-review.md','\n'.join(item_lines))
lines=['本文件是独立C逐形意见。100个顶层英语表面形式不是100个独立原文用例；其308组完整条件及2046行映射保存在 reviewed-use-groups.jsonl。嵌套同位序列、消费窗口和语气在该文件完整保留。每个accepted均是C建议，且包含该形全部条件。','', '| item | 当前表面形 | 语义组 | 独立意见 |','|---|---|---|---|']
for r in form_reviews:lines.append('| '+r['item_id']+' | '+r['english_surface'].replace('|','\\|')+' | '+','.join(map(str,r['groups']))+' | '+r['reason']+' |')
lines+=['','Brother Shengong各场景及末段Situ未识问题的附加意见（G2的第三人迟疑报告已见表内）：','']
for g in sorted(SPECIAL):lines.append(f'- G{g}: {SPECIAL[g]}')
md('form-review.md','\n'.join(lines))
print(json.dumps({'items':len(item_reviews),'candidates':sum(len(x['all_candidate_reviews']) for x in item_reviews),'forms':len(form_reviews),'groups':len(group_reviews),'reviewer':TASK},ensure_ascii=False))
