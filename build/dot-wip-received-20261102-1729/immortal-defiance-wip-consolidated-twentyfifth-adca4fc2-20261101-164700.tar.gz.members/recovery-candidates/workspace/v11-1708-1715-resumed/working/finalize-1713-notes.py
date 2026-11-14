from pathlib import Path
import json,hashlib,shutil
b=Path('[historical staging path omitted]')
r=Path('.')
domain='data/editorial/m5/local-20261101/v11-1708-1715'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def lock(p):return f'{p.stat().st_size} B/{sha(p)}'
f=b/'final/SU-001713.json';old=b/'working/selfchecked-SU-001713.json';diff=b/'final-1713-diff.json'
a=json.loads(old.read_text());z=json.loads(f.read_text()); s=json.loads((b/'source-reading.json').read_text())
assert len(z['segments'])==51 and z['status']=='draft'
assert sha(f)=='D7BA7F3A32F4772977046F94A6C01495D344A7046FF69923B95B8F3FD6220D5F'
assert sha(old)=='04F79871996491B2A2FBC1F1E08D160C92CDB2005F86C8E008B639842C061A60'
assert {k:v for k,v in a.items() if k!='segments'}=={k:v for k,v in z.items() if k!='segments'}
for i,(x,y) in enumerate(zip(a['segments'],z['segments'])):
 if i==41:
  assert {k:v for k,v in x.items() if k!='en'}=={k:v for k,v in y.items() if k!='en'}
 else:assert x==y
assert f.read_bytes().replace(z['segments'][41]['en'].encode(),a['segments'][41]['en'].encode(),1)==old.read_bytes()
p1=[json.loads(x) for x in (r/domain/'local-surfaces-04/producer/carriers.jsonl').read_text().splitlines()]
p2=json.loads((r/domain/'local-surfaces-04/producer-successor/P42-P2-carrier.jsonl').read_text())
for n,c in [(41,p1[0]),(42,p2)]:
 for k in ['en','notes']:assert z['segments'][n-1][k]==c[k]
 assert z['segments'][n-1]['source_paragraph_ids']==[c['source_paragraph_id']]
q=json.loads((b/'qa-all.json').read_text())
assert q['valid'] and not q['errors'] and not q['warnings'] and sum(x['segments'] for x in q['files'])==432
assert (b/'working/qa-units/SU-001713.json').read_bytes()==f.read_bytes()
shutil.copyfile(b/'qa-all.json',b/'qa-1713-reception.json')
rels=['producer/1713-P41-P42-P.md','producer/carriers.jsonl','counter-review/1713-P41-P42-C.md','adjudication/1713-P41-P42-A.md','producer-successor/P42-P2.md','producer-successor/P42-P2-carrier.jsonl','counter-review/1713-P42-C2.md','adjudication/1713-P42-A2.md']
chain='\n'.join(f'- local-surfaces-04/{x}: {lock(r/domain/"local-surfaces-04"/x)}' for x in rels)
text='''# SU-001713《天道！》完整 M5 draft 生产说明

真实原 P `/root/resume_1315_1322_drafts`，2026-11-01 UTC。显示第1723章，The Heavenly Dao!，完整51段。拟正式 `data/editorial/m5/local-20261101/v11-1708-1715/production-SU-001713.md`。本章P41由第一轮独立A接受，P42经过真实退回、原P另名后继、原C2/A2才接受；只两个完整联合对象得到局部文学准，不把其余49段或整章标accepted。root唯一正式放域/安装/receipt/Git，当前作者只保存候选。

## 当前源、完整原读与最终准确组合

本批 native 14:14:53 实际生成的 current critical 为唯一中文：global B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0；unit B41FE70BF711BA9CD916012B27FE378F25FD2CDEB40004B1202C6C900E6D839B。原生SU-001713不是显示章1723。历史源实际保在 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`（BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD）及 `source-units-8E0A7047DCB2.jsonl`（8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141）。本51逐段patch_ids实际皆空，不以heading normal/空patch推全正文。被来到、几乎大半、劣势原字皆保，既存global补丁未任意增删。

14:58:22/15:03:31本章完整源实际读取，15:12:47全英文成；15:16:25全部51段逐段源英自核，15:16:51独立另轮连续英文全读。独立指本人另种读法而非捏造不同审者。原全文已有效，今只消费新链及窄变处，未重做整章制造新进度。P41/P42原整载体及mandatory注均先完整提出而非把困难藏进注免审。

15:47:07实际完整读正式C1/A1，15:49:45本人cmp冻结P2；16:00:41实际完整读正式C2/A2全部处分及各真竞争。16:01:08组最终精确文本。P41原294B正文+198B必注原样保；P42只采用新240B正文+原209B必注。16:06的保存核再次机械对formal carrier准确相等，不替代已经完成的文学阅读。无必注漏键/混旧量限，也没有增读者脚注。其余文学无注段以native可选notes缺省，不塞null；章级notes是本说明域路径，非读者注。

最终 `final/SU-001713.json`：17829 B/D7BA7F3A32F4772977046F94A6C01495D344A7046FF69923B95B8F3FD6220D5F。
旧有效selected完整稿 `working/selfchecked-SU-001713.json`：17807 B/04F79871996491B2A2FBC1F1E08D160C92CDB2005F86C8E008B639842C061A60，保留不覆写。
窄差分 `final-1713-diff.json`：1658 B/7B4EA5BA8D9D160C92CDB2005F86C8E008B639842C061A60_PLACEHOLDER。

旧初始 `candidates/SU-001713.json` 17797B/A2C6EC8AC234D5E4AF32AADB55DF7608FF66640495513D3C90B937261EC732FE 也保留。其后原有效双核阶段两处未冻本职句法修理：P23 At that sound→Amid that thunderous crash，使轰轰不泛成普通声音；P30 Some ancient runic marks remained on it.→There were ancient runic marks on it.，不额外暗示旧字已被侵蚀只残余。这两处不是本A签核，仍由原作者负责，未碰两个局部联合对象。当前最终相对于17807B selected仅 `segments[41].en` 一字段改变；其他50段全部字段、所有段注、题名、源ID/源锁、draft状态、章级notes及unit元字段完全不变。将新P42完整英文一次替回旧完整英文，可以raw逐字节还原旧selected SHA；不是只有JSON语义相等。旧退字节/注和各轮判据都留存。

## 真正独立链的准确域锁与责任

P始终 `/root/resume_1315_1322_drafts`；C与C2真实 `/root/review_1713_two_surfaces`；A与A2真实 `/root/adjudicate_1713_two_surfaces`。三身份互异，后继仍原不同角色实际重审，不由作者自签。root已明报各C/A本人formal cmp冻结；原P消费这些formal准确字节，路径以下相对本批：

__CHAIN__

P1/C1/A1不能由后继成功改成从未退。A1接受C41完整联合，但C42英文漏几乎量限，故原218B正文+原209B注作为联合对象不准。P2只一个量限短语后继、不改弱点路线或注；C2/A2审的是完整240B正文+209B注，并保留旧争论。A2并非新签P41，也未签本章其他段。

## P41：贪念/性格作到场因由，外来施事竞争仍真实

源SU-001713-P0041：210B/1AE19322F0D790E3F5B217CF4231A4CF39EC085FA0F64EE084921A1FB5211F9B。
EN294B/90F79BC4B776720DDB8E74D47B2CCE585EADC1EF50A70CC5B9B43003A26242E8；整必注198B/4AC6041611889D679A1DCFAA95A3A75AD53EBC752E39BC19204411831F552F68。

源“也正是这贪念与其性格，他才会被来到”既有明确因由/结果框架，也保留不顺的被来到。当前 It was this greed and this temperament that brought him…把贪念和性格落实为使他到场的因由；不是以句子不顺为由删被，也不是证明无人把他带来。brought him保到达者受影响的结构，却不显式保另一人作施事；实际代价须承认。独立A接受此有成本选择，完整必注准确说明因由路线，同时保被他者带来的可能。

“was brought there”本身不错误，可与贪念推动兼容，不能因独立施事未明就排除；“came because…”主动到来更直接但损被动；“was drawn…”增加被吸引意味；“was made to come…”增加强制；“found himself…”弱化明确因由。当前不择这些不等将它们全禁。原P若曾把源顺理性说得过强，现服从独立A的竞争保留，不再以正文选择宣中文唯一含义。

整段前半条件 If he could not seize it 和 very possibly even wiping out…保若/甚至很有可能，未变成他实际灭门事实。household不额外指定一个宗门；尽方法不是只一次密谋。Seven-Colored Immortal Venerable's abode为本地所来洞府及既准称谓，不因所有格升整个Abode World恒定地名；where he tried to seize what he wanted仍试图，未说已夺成或目标确定是哪件宝。与P40/P42连续开引语，都是王林对疯子旧人格的分析，不移成无声全知叙述。

注“The source reads 被来到…”原整198B必须保，既公开英语因由落实，也公开外来施事竞争；末Chinese unchanged是中文事实，不谎称英文无解释。不是脚注替无证正文辩护，而是正文已获本场因由支持后的限定呈现。不删除/缩写/重排成确定校字注。

## P42：第一轮真实退量限，P2恢复靠近“大半”的幅度

源SU-001713-P0042：141B/837BD2C6E5C9A68CD99B32C03D1CE1096BBDD2FD9045FDDB40AE82A57A3F77DA，原“几乎大半”“劣势”皆在，不校成几乎全部或劣性。
旧EN218B/FAE591740321FCEE1D586712532371BEAD87AAF93B77ABF4B65F802DE3617C71；新EN240B/510CEED56BB294245F1BA917A764163C396885A99DCB74700C7AA052842A89FE；原整必注209B/771B8B472F2F9F64F2235EB62713D88E9638FE915A85B0B895C5D191EEC62300完全不改。

唯一实际正文差分：`The greater part of the greed and weakness in his character` → `Something approaching the greater part of the greed and weakness in his character`。新串增加22 UTF-8 bytes；其余首句、吸收受事/施事、severed portion、标点及整注都原字节保。原完整P2 carrier是准据，不只拿这个短span当独立接受对象。

第一轮C/A指出即使greater part不是精确百分数，仍把大半落实成已达到的大部分，几乎的未完全/近似量被吃掉。旧注专门讲劣势，不能补回正文缺失的数量。P37 some consciousness与P43变一个人不足证明已吸走明确大半，也不能据疯子后来无害强推全部恶性被移走。这个退回不是量词洁癖，而是可影响吸收程度的实际判断。

新Something是一个未定份量的名词性主语，不新增第三物/第三魂/另一个特质；approaching修份量而非空间行走或还在持续吸收。句子仍was absorbed，肯定发生吸收，只收紧吸收了多少，非大概是否发生。greater part保较大部分方向，approaching保接近而尚不直接说达到；不擅量成50%或半数，更非almost all。没有把贪念和弱点拆成各自独立相同比例，也没有说全部性格均被移走。

C2/A2认可这次量限落实，同时明确真正成本：新增名词架构较原短句更分析、更审慎、读速稍慢，读者要处理“接近较大部分”的嵌套量。王林正在逆推人格/记忆，不是即时战斗怒喝，故当前完整语境可承这点解释节奏；并非绝无文体代价或天然唯一最佳。没有加译者方括号，也不把身体/魂的后续推理写成精确百分比实验。

真竞争保留：原The greater part更短但漏几乎，不能因流畅复活；almost all尺度更强，nearly half偏半而非大半；a substantial amount弱去趋近方向；almost the greater part可理解而组合不够自然。原P2对nearly the bulk若说成必然“几乎全体”过强，独立A已收窄：bulk并非所有语境都等于almost all，不形成全书禁词；这里只在当前量级与声调权衡不选它。A未把一例裁成所有近似量固定句式。

原首句 after this Heavenly Dao devoured him, he detonated his spiritual consciousness 保源先吞后自爆的表达顺序；不为与P35“阻止吞噬”张力配平而改成未吞/正在吞/先爆后吞，也不加completely/all把吞噬完结强度再升高。he/his本地回指连道非，this severed portion是既在解释中的分离天道，不增加此次刚分离的时点/原因。整段属王林连续判断，非全知鉴定连道非从此所有人格缺陷永久尽除。

## P42 劣势路线与原209B注仍受限接受

“他性格中”给 weakness of character 提供直接语境；P38–41贪婪、见物不问情由、抢夺/可能灭门与P43“变了一个人”的讨论支撑人格弱点方向。weakness在此不是仅胆怯/懦弱，也不等直接把源改成恶性、evil、vices。劣势字面“disadvantage”在性格方面仍可成立，不能因英语不够平滑宣布原作者必写错或只有劣性才合理。处境不利/性格处于劣势都是需要保留的真竞争，而非稻草替案。

原209B必注精确说 source uses 劣势, “disadvantage”，英语here取weakness of character rather than circumstances；最后不alter劣性仅声明中文未改。正文是经独立链支持的语境解释，注公开其中取舍和无法逐字等值，不是注在便能随意校源。A1已支持此路线但未放漏量限的整joint；A2在新量限下接受完整联合。当前原注原字节留，不额外硬塞几乎的二次解释注，也不把旧退史删成一直已准。

## 其余49段：原完整源英/连续英文读的本职责任

章头此刻才明说Tianyunzi真正身份为the Heavenly Dao，不把1712题头提前改成揭秘名，也不因已知后情使W一开始便从容。P2–3青年消失、W震愣后凝望，P4–8分别现在avatar被侵与本尊在梦中时空游走；探梦与现实双方身体不混。先返第二次苏醒再逆回第一次，P9不是直接跳过次序。

P10巨大石门与蚁般W保视角比例；P11明确不同于Heaven-Defiance内所见gate，故不能将所有门强并同一件物。P12深处之力要同化、如要吞他而非无证设定某未知攻击者。P13裂缝从中央延展，P14分数块，P15因宏大而非所有门立刻粉末；P16飞向后来Kunxu位置的一块才崩成碎片，保两层分裂阶段。P16的later called不把当时无名域预先制度化；P17裂缝和碎片留下，P18后来Outer Realm宗派移动星体遮裂并通星空，P19人们再称outer-region battlefield，均保时间层而不是先贴现代大地名。

P20石门雾爆与人影朦胧先不明名，P22 This king 保人物皇家自称戏剧声口，不预断王位事实或用别人的姓名替代。P23轰响由未冻自核改为Amid that thunderous crash，未只泛成任意声音。P24大团带影渐弱、去向不明和P25小团反向不合成一样路线。P26小团凝半圆碎物，P27中心似有一物的seemed保不定，P28无色光落星，P29山体/地深位置与半埋状态保。

P30 there were runic marks不额外说只剩残痕；P31 Or rather 是观物的修正性澄清half a compass，非1712另一猜测身份的重复。P32荒星无生命经过时间才有雾，P33少年出现，P34离地一尺静浮。P35被吞之后神识爆开阻止吞噬，本来有过程与完成语张力，未替作者顺成新事件逻辑。P37反事实“本不应该有灵智”依缺神识的条件读，不变不准聪明的伦理禁令。

P38到此W才明确认Liandaofei，幻境Seven-Colored Daoist的自大描述、强夺道侣保强夺/荒唐而不替道侣附宗教配偶唯一制度。P40perhaps其兄地位高是王林推测，不变已证家谱/帝位；P41/42取舍如上。P43现在疯子比从前好是W主观比较，与P42吸收量没有相互证明全部贪恶消尽的权限。

P44回到眼前半物，P45少年发现它，P46才称Ni Compass、感不到气息和想找安全处是他的台词，不移到最初叙述即全知命名。P47W记住星球气息然后岁月无声崩溃，P48九十多次轮回结束，源约数不代某个精确99。P49回Zhaohe时三位守avatar且只差毫厘就被侵占；P50W请守avatar而自己本尊将去，不能把两身同时去打T。P51“游戏快结束”仍预告而非已获胜。全章动作叙事由远古倒放至现实冲突，长解释段与末紧迫转换在独立连续英语读中校过，未把串联对白误作叙述者结论。

## 本章实际受控根及原完整准边继承

准确原输入与全包必要读责延续本批正式 `production-shared-inputs.md` 17247B/D18532AE6C0A4DE81905A2FC4B603222364638F8A6989C101865BF6BF8FA86D1；该说明保15:43当时6正式/2held快照，不回填新A。共享记录是导航/责任汇总，不代原P/C/A实读。以下只本章必要对象，不全史查缺项、不重开无变准根，也不把plain普通词都命名化。

CULTURE现197/18 `the Heavenly Dao`，physical可分部分与泛道含义区分仍守；原CU明确撤回Heaven's Dao而不是自由alias。本章Title用当前形，计部分的this Heavenly Dao不引入人格创世神。原 `M3-cultural-20261011-complete/P-CU-producer.md` C4D09FD0F5D411F001B0F19E45D7F4A5B149F3E74870E6E00C1805C38A25E623 L38、index L20、C-DD相应实用行与全A0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3已有本人完整有效消费；不是只看主头。

PERSONS current cultural20261022 /item_records/80 NOM1227 Liandaofei，whole-name不是确认姓Lian名Daofei；current完整P/C/A15:10:39/56及旧 `M3-persons-20261007-complete/inherited-decisions.md` L150（C2DE3DDC8296CB157CA9E59E9B847524E38FC3D3D1A548D377E371E06578F966）、C item-review L87/全A3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1实际边保。1939姓连属于Lian Yunjue，不能倒灌本角色；Daofei既有场内短称也不是新独立人物。Tianyunzi/PERSONS9、Lingtianhou/12、Qinglin/21各真owner继承；Seven-Colored Daoist/PERSONS79与Seven-Colored Immortal Venerable/TITLES87魂/整人边分别保，不仅见七彩两字就合。

ARTIFACTS current m5-eight-source20261023 /10 NOM91 Heaven-Defiance Bead与bare Heaven-Defiance无article区别；/76 NOM864 the great gate within Heaven-Defiance是关系构式，不授权同名并所有石门；/238 NOM2746 Ni Compass准确含1713P46旧用法，不能拿另一逆之罗盘head改成Heaven-Defiance Compass或Reverse Compass。完整current P6F8B859A26F2A3ED8CE789524CB3F9ECE471187A8F3B55925F393FC22B42F7DD/C6D2F9B63E9CE82B2419EC48CAA936D4FB58C7B55739A87961CC6C6CF2D06FE50/A32064F5F3B5EAAD29B1B097C17D9A3A75E537604916615353E016410CE6C2CC6在15:10:19必要完整record消费。原W正确域 `m3-artifact-naming-20261007/three-natural-packages/artifact-naming.md`225104B/E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7 L187–193实际读，非AY resumed-natural-producers另一全文。旧BR formal original-evidence实际forms-review全文/批review与literary-tradeoffs第3组15:10:56读；旧全A B97E6888523DBF6D60B1280D069FF2EB9371D8CF78C63A47F2FB42FD632A560B有效且§3精确复读，保part/whole而不把half当一完整新法器。

ORG current37 NOM665 School of the Sacred Four，完整current15:10:19；旧 `M3-organizations-20261007-complete/producer-inherited.md`L271、C item-opinions L39及G07整组15:10:56真实读，全A FF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16旧有效。总组织/四支区别，不偷变four beasts或Four Sacred Sect。P18的Outer Realm是人物/宗门来处，不能依相近字把后段outer-region battlefield抬为同层命名。

PLACES current1810/228 the outer-region battlefield，是本场从前裂缝连接星空后得的区域名称，不是Primordial Starfield等广域政治/地理并表。现reader reference-only不等条目无准；retained全P C7CB673C39D4D91A5441E290A7F29361AD65BDAA70F1224D27D31A45FA4EAC6A/current C6CA67EBC9D670DCCDD7CB3A8A11109795530CE91A52836616FAEEAA2465BDBF1/A CB9D7C561C3D25F3550C6206BF458AF11DC57616C7CC90F1593B1FEB43F58E10 的完整本record，旧W producer B2512546D88AE5277E11EB1612C416BE17F8DEF43E0B1C15362B9D296455C6EE L28，于15:10:39实际读。Kunxu Star Domain/835与Zhaohe Star Domain/1206原主形及条件短称适用；later called Kunxu保后世命名，不能因为当前term存在将早时空直接命名。

TITLES82 NOM1218 Hongshanzi原红杉/红衫既准按精确异形/同人条件，AY145/137当前边保，不强把每次音形译为Blood-Robed Boy。Seven-Colored Immortal Venerable在P41为整个原主的称号，PERSONS79先前幻境道人另按实际owner；此处不拿魂title硬并角色。旧AY正式original-evidence producer117131B/A41EF6D7F488A4DDC883A6AE8C4C5193604C4DA62756666D61FA647CFD7AB405与完整titles A7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6及current真实条件有效，不是字头自动继承。

神识按ABILITIES4 spiritual consciousness，非spiritual sense，也不与魂/元神替换。神通为supernatural powers实际句内可单数；不能从译者玄幻习惯引technique/magic自由别形。Reincarnation as One Art/Three-Life Art等只相应TECH原名称与有限短称使用，不把普通90余轮回统一术名；这里dream时空/首次第二次awakening亦是明确场内陈述而非再设修炼境。所有当前准根来自已有完整读边，不拿本次局部A为整包重新批准。

## 最终 native QA、接收条件与停点

原全批8/432报告session50457于15:43:19返回exit0，当时1713仍P42旧量限held，机械valid不能代文学release。此次真正最终P42后继入final/qa-units之后，native `validate-all.py` session64942于16:01实际返回exit0，valid=true，8文件432段完整coverage、全英语非空、全题译、errors[]/warnings[]。本次不是把同格式旧报告假作新运行；当前报告字节相同因只含统计，不含正文锁，须连本说明的final输入SHA和窄diff读取。

最终QA拟正式 `technical/qa-1713-reception.json` 2772B/1695D20D6141CAD7A614337C2898D051E0A3592DAAE56A535C05F1786EDB824E，来自已返回exit0的新qa-all原字节；validation_only=true/entry_authorized=false/production_authorized=false如实保native非正式写入语义，不伪造授权状态。51段源ID一一对应当前generated，sourcecritical锁合；P41/P42正文/注机械与formal有效两carrier逐字段相等。末保存再次核final与该次qa-units输入全bytes同，只有真实接受P42量限后继进入待装。

本章已无局部待返修，可交完整51 draft。需root原字节放本生产说明、窄diff及QA后本人cmp冻结，再由root标准原子安装；实际exit0后本人末cmp，不将候选ready或文学局部准冒正式已装。此前七完整稿已实际cmp闭，末本章落地后才机械全批8/432收口；旧shared时间界限、各冻结P/C/A及两代退史不动。不自开新范围、不M6/M7。
'''
text=text.replace('__CHAIN__',chain).replace('7B4EA5BA8D9D160C92CDB2005F86C8E008B639842C061A60_PLACEHOLDER',sha(diff))
out=b/'production-SU-001713.md'
assert not out.exists()
out.write_text(text)
for p in [f,out,diff,b/'qa-1713-reception.json']:
 print(p,lock(p))
