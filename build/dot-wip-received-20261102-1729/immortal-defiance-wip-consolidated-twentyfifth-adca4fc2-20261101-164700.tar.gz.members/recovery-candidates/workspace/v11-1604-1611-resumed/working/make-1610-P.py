from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1]; x=json.loads((b/'source-reading.json').read_text()); ens=(b/'working/1610-en.txt').read_text().splitlines(); out=b/'local-surfaces-06/producer';out.mkdir(parents=True,exist_ok=True)
notes={1:'The source has the irregular phrases 若在做往昔 and 从给云海的缺口. The translation reads them as a contrast with former days and passage through the Cloud Sea breach; it does not retain the extra force of 做 (“do”) or 给 (“give/to”). The Chinese remains unchanged.',21:'The source has 修饰 (“adornment” or “modification”), not 修士 (“cultivator”). “Cultivator” is a contextual reading of the aura and its realm; it does not mean that Wang Lin has yet attained that cultivation.',32:'The source has 这威压一处, including 处 (“place”), rather than 出 (“emerge”). “As that pressure emerged” reads it as the onset of the pressure spreading from the vortex; the Chinese has not been corrected.',44:'The source has 有资格，却做 (“qualified, yet does”). The translation carries the parallel claim of qualification into the act of repeatedly shattering the gate, without reproducing 却 (“yet”). This is an interpretive choice, not a correction of the Chinese.'}
rows=[]
for n,note in notes.items():
 p=next(p for p in x['paragraphs'] if p['paragraph_id']==f'SU-001610-P{n:04d}');rows.append({'source_paragraph_id':p['paragraph_id'],'source_critical_sha256':p['critical_sha256'],'source_line':p['source_line'],'en':ens[n-1],'notes':note})
(out/'carriers.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
def lock(s):return f'{len(s.encode())} B / `{hashlib.sha256(s.encode()).hexdigest().upper()}`'
text='''# SU1610 P1/P21/P32/P44：四个不整源面——完整联合对象薄P

真实P `/root/resume_1315_1322_drafts`，2026-11-01。拟正式 `data/editorial/m5/local-20261031/v11-1604-1611/local-surfaces-06/producer/1610-four-surfaces-P.md`及同域`carriers.jsonl`。本P只四整载体+各不可拆整注；不是四章、不是整章A，不是中文补丁。root原字节放域后本人cmp冻结才交不同C/A。原所有有效根/其他地方旧源面不重开。

## 准源与实际读责

显示第1620章《雷门一开惊人鸣》，SU-001610，60段；unit critical `99451894A9EC183B19374F94963E516763D6EF46B603B368F2FC0948A83F64FB`。逐段patch_ids=[]系实际检查；当前generated critical全语料 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。正式源原件 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`80836528B/BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD，units `data/source/history/source-units-8E0A7047DCB2.jsonl`1370066B/8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141。

1609完整49源英/连续阅读已实际完成作前接；1610全60源05:39:42、全英05:46:29、完整逐段对读05:46:37、另轮独立连续全英05:47:05；准根大写/Great局部恢复随后窄读变处。P1/21/32/44是本章真实解释，不从同字旧A借接受。中文常用字面解释供对照，不声称专业宗教史或作者笔误鉴定；无需外部校本。下四项异字均保原critical。

## 四个完整正文/注对象
'''
for r in rows:
 p=next(p for p in x['paragraphs'] if p['paragraph_id']==r['source_paragraph_id'])
 text+=f"\n### {r['source_paragraph_id']}\n\nsource_line {r['source_line']}；critical `{r['source_critical_sha256']}`。\n> {p['zh_critical'].strip()}\n\n完整英文 {lock(r['en'])}：\n> {r['en']}\n\n完整必注 {lock(r['notes'])}：\n> {r['notes']}\n"
text+='''
## P1：条件性的昔日、做字及给字，不让空间指向变新增目的地

现句“若在做往昔”并非整齐的普通往昔叙述；若可牵出“若在往昔”的条件假设，做又可能是做/重演昔事的动词。当前前半说完整大阵阻隔、后半“但在此时…已然…如此一来”，构成旧时难通、如今裂口可通的强对照。主选In former days把前半落实成昔日状态叙述，保时间对照，却牺牲若的条件/设想框架及做的动作可能。不能声称只因往昔在场就前半完全无解释；本P接受这个确定化成本，供C/A真实判断。

有力竞争“If this had been in former days…”保若的假设，带反事实语气；“were they to repeat the past”则给做明确主语与重演动作，可能让现在有人重新做旧事。前者是有价值的备选，不能以英语拗口排除；其续句会把“有完整大阵”的过去也置反事实范围，而正文原图景和紧邻先前大阵裂口已发生给实际昔今叙述较强支持。没有权据此补若在“如/又”或判作者必定想写哪字。

“从给云海的缺口中”仍显给。给可给/向/为，若保目的关系可through a breach leading to the Cloud Sea，把云海作通往目的地；当前P2直奔云海缺口、P4冲入缺口进界内，P1却是王林无声召唤从界内向界外传去，两方向都用同一接口。主选through the breach in the Cloud Sea选云海裂口当地定位，而非翻“送给云海的裂口”赋赠与动作，也不编跨域路线。给的独立义损失及in的空间细化真实存在；不是“无中间词所以零解释”。

两处合在完整P1审：intact保完整；Outer Realm作施事是原界外集体借称，不新立会行动的空间神；torn a breach非彻底毁阵。soundless与singular summons并存，后文众雷声不能反校本处成有声传播。long cry保长啸、singular保特殊，不说只有一次唯一召唤。Primordial Starfield的范围是界外，不把四个界内星域并进去。注将两个不整短语同时亮出，do/give-to字面与实际舍取，不说“错字”。较长注打断开篇铺陈，不因透明就免掉正文昔日确定化和in定位成本。

## P21：修饰/修士、气势/实修是两条不同边

P20先言修为暴增至空涅初期，P21明转“并非…实质修为，而是…气势”，P22吸收空门力后才可化自身修为。三段是叙述先扬后辨，主选保该顺序，不把P20预先改成纯气势消除原张力。P21现字修饰可指装点、修饰性的表现，也可被读成由early Emptiness-Nirvana修饰的气势；不能因为前后讨论境阶就宣修饰绝无美学/表象路线。主选cultivator选本句“真正的第三步，空涅初期…的气势”常见人物承属框架，代价是修饰的装饰/表征意象被换成人物类别，虽原字没士。本P不是用同音来证明错字。

备选“an aura adorned with early-stage Emptiness-Nirvana”保现字，却使境阶主动成为可附着的装饰物，可能让读者把真实第三步气势当虚假包装；该风险不使它无效，只是与真正/吸收可成真的连续不同。备选“a genuinely Third-Step aura, bearing the marks of early-stage Emptiness-Nirvana”避免补人物，仍补marks并改修饰为表现征象。主选aura of a true Third-Step cultivator是类比归属的英语表达，不能读成王林已经是实际达到该阶者；首句not actual cultivation和P22条件直接限制。若C认为整句仍过强，须对完整对象判断，不能以注承担全部限制。

本句Yet保但、actual保实质、aura保气势而非能量实体。Emptiness-Nirvana Realm与第三步依现行0079真实条件；原修饰不可因已有境名主形而免源面新审。整注明写修饰/修士的对照与cultivator的局部解释，末句明说不认证实际晋阶，未添加未来一定成功。注不补“原文应该是修士”。

## P32：一处的空间路线与一出式动势路线

首半已有大袖甩、漩涡速转、数倍威压从漩涡毫无保留扩散；后一“这威压一处，星空便有咔咔…”与前半动作连贯，主选As that pressure emerged取其显出的时间起点。现字处可locate a place，一处也可一地点；真实竞争“Where that pressure was, the starry sky cracked”保空间落处，会使压到哪里那里开裂。其也有空间扩散正证，不应因为语序不整就说不可能。主选把结果系于压力显现，而未译局部覆盖范围；两者一是时间触发、一是空间分布，差别不能藏。

主选支持是前半明确扩散出来，后半便的接续与裂声像随之发生；但这不证明处为误写出，更不能把所有处都读出。保字“at that one point of pressure”又可能具体化为唯一空间点，原四周场域未给唯一点。普通“under that pressure”少处/出取舍但会改成持续承压关系，不是无解释的避险。整注明确place与emerge，公开采用时间/出现的路线；不在注里暗示作者本意或自动中文补丁。

完整段压力数倍而非固定倍数，无without restraint把全部实体意识释放；vortex left by shattered gate只保先前产生过程，不称门物质本体等于漩涡。sky itself breaking保源星空碎裂，不改唯声音或仅视觉错觉。重复pressure于两个句子保持动势和所指，不能只裁emerged一词却忽略本段空间和时间结构。

## P44：资格重复与却的逆接成本

原“有资格去自信，有资格，却做那…连续轰碎”明显重复资格，后分句却给逆接；它可保成“qualified, yet doing something no one dared”，资格不妨碍行为仍出乎意料。主选every right...every right to attempt把后半并列为资格所及行为，承前身份/六源/无人如此，读成不是盲目狂妄而真有底气去做。代价是却的“却仍去做/竟去做”逆接弱化至无明示，并加to连接；不能称纯标点整理。去与却字形差异不是本P校字权限。

有力竞争“He had every right to be confident—yet he was attempting what no one had dared”保逆接，却将第二资格删掉；“he was qualified, yet he attempted...”可以保第二资格又保转折，英语有一种自信够格仍鲁莽越界的评价，可能是原潜在声色，不能抹成无意义。主选保重复并把尝试作为资格范围，而P45“不…故意…数次…隐隐”进一步解释并非为了狂妄表演，给其必要性；这是当地支持，不是逻辑强制排除yet。需要A对这项损失作明确裁定。

寒光不是实际从眼放激光，icy light为源形象；He was Wang Lin/Sealed-Realm Venerable重复保宣告节奏，不新封衔；six full attainment按本段事实，不提前六源已经融合。no one in all the ages保旁白强断，不弱化为as far as he knew；every right为文学资格/底气，非法律权利。attempt不签后来必成；again and again保连续多次，不在此数成六座或宣布第六完毕。注保完整有资格，却做并标未复现yet，不能单删这句注后称“直译”。

## 适用根与完整责任的边界

本四段实际完整准根沿本人此前有效读责：本批已正式`production-SU-001604.md`13647B/E54A6385FE94DFB53F543D9A8FD2DD2E280CE99B45711B17B36FC4C1F5F267F0所列THIRDSTEP/空门/本源、CULTURE元力等完整边；`production-SU-001606.md`14930B/0C735360CE6C372FCF82FF095DDA85E3D3EAACD2F0B7C3531E69C35AB3F9A825承已实际最新境名与人物根。它们是原P完整根读责导航，不是签本四段源解释的A。

本次05:44:51额外实际完整读FORMATIONS current NOM897 /item_records/27、C/A同项，P `M3-N2N4-20261011-FORMATIONS.cultural-20261022.producer.json`1382977B/4B966005B42AFFB5C3AA978A81526D11F53FECA07288B95F30979192F8F0602B，C同stem-counter/counter-review.json23676B/C7F72F51E03A47C775DB053CB7908921D29B1E80BA7F8B69839E1917C92AB019，A同stem-adjudication/adjudication.json59131B/2AA405828C394150451AD3754369D95A66C30424BA7D554526FAF7D812BFD409（路径共同前缀`data/nomenclature/batches/attempts/`）。旧有效P/C/A沿本人原1508/09/10生产说明已完整实际读的formation链，不把条目主头替代真实用法。有大保Great，同阵有裂口不等整个阵已不存在，1502错表大战例不推广此章新中文。

PLACES129 Primordial Starfield及120 Cloud Sea current全文读及旧W569/AY125/真实C/A现行边，Cloud Sea在星域上下文可短名。空境/空涅保持current0079 Emptiness-Nirvana Realm及限定stage；现行旧同源明列1610–11先气势、1612才实际吸收，正文时序不提前改。封尊本时WANGLIN1204 Sealed-Realm Venerable，虚神天尊当前1234 Phantom Spirit Heavenly Venerable，不借旧Celestial占位或无衔吞并。这些实际接口是已准根本职继承，不把所有普通重复、数字、引语变新门槛。

四段均只有真实P提案，无C/A接受，本章60段全制作/双核完成不等ready。后章及其他独立局部不连坐；root唯一正式写/安装/提交。所有源字与中文语料不改，未用英文小说、未派helpers、未启动M6/M7。
'''
(out/'1610-four-surfaces-P.md').write_text(text)
for p in out.iterdir():print(p.relative_to(b),len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest().upper())
