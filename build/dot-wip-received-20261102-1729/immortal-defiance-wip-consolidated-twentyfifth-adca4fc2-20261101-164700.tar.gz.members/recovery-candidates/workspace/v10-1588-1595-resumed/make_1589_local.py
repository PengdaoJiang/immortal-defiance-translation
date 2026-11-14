from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent;h=lambda x:hashlib.sha256(x).hexdigest().upper();a=json.loads((p/'SU-001589-source.json').read_text());e=(p/'SU-001589-en.txt').read_text().strip().split('\n\n')
r='''# SU1589 杜诗与钱单位：最小研究
作者 `/root/resume_1331_1338_drafts`；2026-10-31 18:40–18:46 UTC 实际访问。拟 `data/research/m5/local-20261031/1589-poem-money-P-sources.md`。

## R1 杜诗，原中文与专业英语一起实读
Chen Zhang, *Learning to Write Naturally: the Problem of Southern Song Poetry in the Late Twelfth Century*, Harvard博士论文，2017年5月，封面实际核作者／年月，导师Stephen Owen不是本译作者。官方仓全文 <https://dash.harvard.edu/server/api/core/bitstreams/26a8e282-0da7-4e6c-9c1b-a82928d3bb22/content>，稳定仓标识<http://nrs.harvard.edu/urn-3:HUL.InstRepos:40046571>。实际阅读印刷p160–162（PDF零基167–169）相关整四句、脚注213及拟人分析，不冒整335页通读。p160列顛狂栁絮隨風舞／輕薄桃花逐水流，两英行22词为“Wild willow catkins whirl in the whirling wind; Flighty peach flowers flow with the flowing water.” 脚注所据洪迈编、霍松林校注评集《萬首唐人絕句校注集評》2:209；这是论文给的底本，未另冒本人读原校本。随后指出此为杜甫《绝句漫兴九首》第五首，以人物性状写春景、来往动作与诗人相对，不将其简化成字面植物轻重。这里专业对应为真文学竞争，不拿导师名字挪署其翻译。
小说P12用癫而非顛、舞而非别版去，全部按生成源不改；P2六月、P3–5命运风絮、P10疯癫、P11落桃花、P12饮酒长笑供小说自己的声音和语境。论文说的原诗暮春／老诗人不能强搬为小说六月错或王林本人杜甫。英句由本P自己译，不冒精确引现成专业整译，更不补原诗前两句。

## R2 钱：区分单位、钱财与制式
MOE《國語辭典簡編本》錢，实际开完整条：<https://dict.concised.moe.edu.tw/dictView.jsp?ID=25262&la=0&powerMode=0>。第4义是重量量词，另列货币、财物、费用、姓氏，能支援七钱银子为量银而非七枚币；所列公制／台制不同尺度不可一律折入小说。
Michael Greenberg, *British Trade and the Opening of China 1800–42*, Cambridge University Press，1951、后再版，官方frontmatter PDF：<https://assets.cambridge.org/97805210/79167/frontmatter/9780521079167_frontmatter.pdf>。本人实际读封面作者、Money, Weights and Abbreviations（印刷vii）相关全文，英语mace与tael同在历史计银用语；其1 tael=10 mace是该历史记录口径，附西方货币汇值和别项重量都不用于小说换算。这里只取专业英语计量词，不认赵国为19世纪广州、不定购买力和纯度。
Collins在线mace页已开，查tael未见，不以此证明无该义，也不冒它为本方案正证。有限旧MEASURES包当前18项无独立钱头；旧producer L127只交[nine 钱]接口，故tael本身的已准不批准mace，须本案不同C/A。
'''
(p/'1589-poem-money-P-sources.md').write_text(r)
t='''# SU1589 局部诗句、计银与租船源面：P
真实P `/root/resume_1331_1338_drafts`，2026-10-31；拟 `data/editorial/m5/local-20261031/v10-1588-1595/local-issues/producer/1589-poem-money-rental-P.md`。四完整对象P9/P12/P16/P22分别明确注态；未accepted、未签全56段。root先原字节落域由本人cmp冻，再交不同C/A；四对象可分别处分，不要求整批一起准。

源 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` / BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD。SU1589实显第1599章《苏道》，critical17DF840EE36F2B84E7B770058515CCF7E2752E1E38B173886F7700F60632C204，56段，本章所有实际patch_ids均空。全部源／逐段源英及独立连续英文已读；当前四段局部复读。无中文静校。

## A. 钱，P9/P22新称形，并非普通钱财
有限MEASURES当前P18项实际查、旧完整producer.md L123–127两节及AA use-map.json tael route实读：tael保两重量，九两九钱只交[nine 钱]且禁止小数化，不构成钱的已准形。旧P `data/nomenclature/batches/attempts/M3-measures-20261007-complete/producer.md`38587B/9764B39B54F78874A0BA6BE83C811536E71B84947718A9DD48C88093B27B2EF4；AA原`original-evidence/01a1147c-70bc-73a2-8f5c-a96def4f3ae1/use-map.json`58260B/49A73733F7906C8CFD1289302E5BFC03CA5A6FF3422A438DA64FC27664CF3567。这是正面旧接口留白而非全史不存在；不重开tael。
主选**mace**（复数同形），**half a mace**；研究R2证英语历史计银单位，七与半保原数，不折成0.7两/克/现代价。P9差不多译nearly带略低于半的方向，中文约半未必只低，故改为**about half a mace**更准，不能把一个flask硬算恰14口。P22则直接半钱，保half不补approximately。P9完整必注只说明钱的重量单位，不写固定换算比，P22同对白回指无注。
真竞争**qian**保字音不移英国历史词，且不默认衡制，是最有力替代；主选mace有真正英语惯用证且与已准tael语域相容，比初稿未冻qian少一个纯音词。mace作为武器/香料同形的误联想，由of silver/数量及注限，不声称不存在。**silver coins**会给币枚形且half coin像劈币；**tenths of a tael**解释易懂却改源数字形式、擅定小说尺度，不选。不是因为保音违法才舍qian，也不是量名词典认了便整句准。

## B. P12杜甫两句新英文表示
旧ALLUSIONS有限current item及原N4 usage-decisions精确检索柳絮／桃花／轻薄未持本两句既准，NOM1154的1589P1整句许可已实读继承，不扩到P12。R1专业版本保存人格化与风水运动，本P自译主句 **Mad willow fluff dances with the wind; flighty peach blossoms chase the flowing stream.**
**Mad**接前P10疯癫，是景物人格化而非医诊；**flighty**既轻浮又有飘移联想，保轻薄不只物理薄；**chase**保逐的主动拟人而flowing stream保水流。主体桃花可以是落花／花瓣，前P11落入河面使其成立；不增女伶不贞谴责。fluff与上下文同一柳絮形象，比学术**catkins**对英语植物知识负担少，也避免完整串状花序的狭图，但牺牲专业对应的紧凑性。**frenzied / frivolous**更保疯狂／轻薄的强评价，真竞争且可作有力诗句；主选mad/flighty有短拍而较轻巧，必须承认flighty弱于frivolous的道德讥评。研究双行**whirl…whirling / flow…flowing**有丰沛头韵，主选不复制其完整英语，保舞dance和逐chase使两动作不归一被动漂。**wild / light**更顺自然景却削人格评价；源笑声不证明全无伤春，不能以快乐自动消掉诗的薄愁。完整叙述保王林一口喝尽和笑声，不把两句当新法术名。
主张本完整段null注：引号、两行平行与临景引用已呈诗句；不在王林嘴里加杜甫姓名或前两句。代价是未识出处者不知具体诗人，本章开头也有受继承条件的古诗文而非需每句注史。若C/A认为须出处注则由本P真实后继，不能以本段无注预准全书典故无注。

## C. P16 祖画舫：明确源读选择而非暗改字
当前是“咱们又是祖画舫，又是买酒”，无patch。祖按祖先/祖述字义不能自然承担此处又是X又是买的费用列举；并非因此全史证明必为讹字。真正阳性是同一游船、1588P59明“去租下一艘小画舫”、本P16上岸便省钱、P18每日花费可再支七天。故英语 **Hiring the pleasure boat** 选择租用成本义，不认证原作者手稿必租。保祖的字音zu加注可显异常而正文意义断裂；**using the boat**可避决定租，却损1588明确租及本句并列支付的有力连接；**ancestral boat**保祖形但另造祖产船并与租住明显紧张，仍须承认纯字面可供读者看见异常，不能说源词不存在。主选配整必注披露祖→租的阅读，不静校中文、不重复前章已租语义当源字已修。

## 跨案限度
osmanthus wine及painted pleasure boat完整新组合根在同批已冻1588-water-city-culture-P.md（7320B/15EDDE735A75A916B258B814731A5C9736045871DF7D3776D2BA8A22B55E1AC0），尚待独立C/A；本案明确保依赖，不能把P9/16文字相同部分当已准。Guixu另段P10和1591短句非本案对象，不拿诗句支持它的文化抹除。Big Fortune自语金额不为叙述者准确实测购买力。原自核不被这些局部扩大成全批失效。

必要研究 `data/research/m5/local-20261031/1589-poem-money-P-sources.md`。
'''
e[8]=e[8].replace('nearly half a mace','about half a mace');(p/'SU-001589-en.txt').write_text('\n\n'.join(e)+'\n')
notes={9:'Mace renders qian, a traditional unit of weight used here to reckon silver.',12:None,16:'The source writes zu (祖, “ancestor”) before “pleasure boat.” The translation reads this as zu (租, “hire”), following the explicit rental in the preceding chapter and the expenses listed here; the Chinese text has not been changed.',22:None}
t+=f'研究 {len(r.encode())} B / `{h(r.encode())}`。\n'
for n in [9,12,16,22]:
 z=a[n-1];s=e[n-1];v=notes[n];t+=f"\n## {z['paragraph_id']}\nsource_line {z['source_line']} / critical `{z['critical_sha256']}` / patch_ids []\n\nZH：{z['zh_critical'].strip()}\n\nEN：{s}\n\nNOTES：{v if v is not None else 'null（明确无注）'}\n\nEN {len(s.encode())} B / `{h(s.encode())}`\n"
 if v is not None:t+=f'整必注 {len(v.encode())} B / `{h(v.encode())}`\n'
(p/'1589-poem-money-rental-P.md').write_text(t)
ns=json.loads((p/'segment-notes.json').read_text()) if (p/'segment-notes.json').exists() else {};ns.setdefault('1589',{}).update({str(k):v for k,v in notes.items() if v is not None});(p/'segment-notes.json').write_text(json.dumps(ns,ensure_ascii=False,indent=2)+'\n')
for f in [p/'1589-poem-money-rental-P.md',p/'1589-poem-money-P-sources.md']:print(f.name,len(f.read_bytes()),h(f.read_bytes()))
