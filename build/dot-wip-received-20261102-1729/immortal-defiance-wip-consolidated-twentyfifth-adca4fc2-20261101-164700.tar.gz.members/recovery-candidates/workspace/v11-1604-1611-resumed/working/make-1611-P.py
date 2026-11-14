from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1];x=json.loads((b/'source-reading.json').read_text());p=next(p for p in x['paragraphs'] if p['paragraph_id']=='SU-001611-P0036');e=(b/'working/1611-en.txt').read_text().splitlines()[35];o=b/'local-names-02/producer';o.mkdir(parents=True,exist_ok=True);r={'source_paragraph_id':p['paragraph_id'],'source_critical_sha256':p['critical_sha256'],'source_line':p['source_line'],'en':e,'notes':''};(o/'carriers.jsonl').write_text(json.dumps(r,ensure_ascii=False)+'\n');body=f'''# SU1611 P36：真假道——单一新术头接口薄P

真实P `/root/resume_1315_1322_drafts`，2026-11-01 UTC。拟正式 `data/editorial/m5/local-20261031/v11-1604-1611/local-names-02/producer/1611-P36-dao-P.md`及同域`carriers.jsonl`。仅源已明说为神通的真假道命名接口和本P完整载体；已有真假本源不重开。本章外的1612呼令由其真实P负责，若后续沿本主形亦须核其自己的完整句，不拿本案代签未交载体。当前只有P候选，root放域本人cmp后交不同C/A。

## 准源与唯一完整对象

本章显示第1621章《万空骨门》，SU-001611，全55段，unitcritical86919355CCA1AA7370E7EB1D1BE5EB9D4CBFCB3A069D6B289D828552DB4D0CDC。当前generated corpus B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0，55段patch_ids实际逐项为空，不从headingnormal推断。正式源`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`80836528B/BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD；units`data/source/history/source-units-8E0A7047DCB2.jsonl`1370066B/8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141。

SU-001611-P0036 source_line{p['source_line']}，critical`{p['critical_sha256']}`：
> {p['zh_critical'].strip()}

完整英文 {len(e.encode())}B/`{hashlib.sha256(e.encode()).hexdigest().upper()}`：
> {e}

文学注态：**无注**。carrier实际`notes`为空字符串`""`，解码0B/SHA256`E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855`。Native全文装配将缺省可选notes，不写JSON null；空串作为此次联审无注事实可核，不把未填表误当可后补注。

05:55:22本人完整读1611当前55源及必要1610完整前接；05:58:43全55英文落盘并实际逐段源英核；05:59:11独立连续55英文读。P31修顺英语资源语法后已带入连续读；P36并未由已有Root自动签名，独立held。没有把前章其他A当本章许可。

## 中文最低义：根、术、施用不能并成一个条目

P34第五门更凝实，王林不用双手撕而看后闭眼；P35在他心中天地万物虚假，本心/念头在则一切在；本P36开眼虚假也成真，旁白明确“从真假本源内，悟出的神通，真假道”；P37再次闭眼挥手，P38众人看门扭曲如尘消散。根是可感悟力量，术是以其为来源的施用；虽共享真假组件，不把道字吞成单纯Origin，也不将已有Origin的独立接受自动授权新整术名。

这里[真假]＋[道]是成对虚实/真假控制的路径名，用于已被叙述定为神通的对象；不是某人宗派/道号、不是新境界，也不把全世界每一次真假论理词都收作此术。道可有哲理/修行途径/技法等厚度，源在此连“悟出”和“神通”给实际施用功能。主选the Dao of Truth and Illusion保持Dao的路径中心及真假成对，不补School/Way Sect或ability等级词。最低义不声称作者借某部道经、佛教空性或唯心主义哲学体系；这些外部理论不属本P新采用背景。

## 主选、真正反例与六方面取舍

**Dao of Truth and Illusion**：Truth保真不只物质实在，Illusion承假与本处闭开眼/心中真假/门如尘的变幻语感；词根同既准Origin of truth and illusion，有利读者听出由同一源悟术，却保持Dao与Origin两头不同。代价是illusion容易被读成视觉幻象/障眼法；本段与P38必须让真假转化及见证的门实际消散有其源强度，不能为了词义而写“appeared to vanish”或全部只是心中想象。它不宣一切假都只视觉假，也不承诺每次用此术都能无敌抹去实体。三个主要重音DAO/TRUTH/ILLUSION，长于两字真假但可作后文呼号；of连接道所涉范畴而非领属人物。大小写是实际命名选择，不赋某个既有外教宗派身份。

有力反例 **Dao of Truth and Falsity**：两个抽象逻辑项并列，贴源论理真/假对立，也避illusion容易纯幻术联想，绝非坏译。此前ABILITIES某些具体属性枚举确有Truth and Falsity作为准确有界旧表面；不能拿它当自由全局主名，但可在本新术设计中作真实对手。此处实际动作跨“心中虚假”与“也成真”，又让众人眼中门消散，Falsity偏命题错误/撒谎属性，未必比Illusion更能承这个可施行的现实转变；主选与本已有效的Origin连读也更顺。选择不证明源假必不涉及真假命题，本P保该损失。

**Dao of Reality and Illusion**把实体/表象对照更鲜明，合门似真且可消散；但把真优先定成物理存在，弱化本心/念头的真实与真假的宽义，也与当前Origin of truth and illusion的Truth发生无证根替换。并不是oldroot永远不能改，而是此处无新增根冲突须推翻它，本案只新道头及其整载体。

**Way of Truth and Illusion**最直接表达路径且英语短，但普通way会淡化本书以Dao命名的悟法和角色所持修行概念；**Art of Truth and Illusion**更清楚战斗技而吞道的道路/哲理头。两者有优势，不宣专业英语唯Dao强制；主选有限文化术语沿已接受Dao构件用途，不假整名有现成外部文献对应。**Zhenjia Dao**减少英语真假选择，却遮本段从sourceOrigin悟术的直接词义回响；拼音不是不作解释或自动免审。

形态以 **the Dao of Truth and Illusion** 引出术，单称可在明确同一术时保全名，不本案新授权任意the Dao/Truth作为自由短名，更不先拟从未出场的practitioner词或剑名。动词comprehend/deploy/use要由实际句法；本P只comprehended，本章其他cause/life/death/truth普通道理句不机械改专名。

## 整英文、无注及叙事承诺

After an instant保闭目瞬息而非一长段禅定；opened them sharply保猛睁不加瞪敌对象。At the moment保同步，all that was false—became true as well保也成真，不写全部被识破骗局，不把真定成只有视觉清晰。首句P35的withinWangLin'smind已在上下文，但本P36源旁白本身强说成真，英文不自行加onlyinhisimagination替作者收弱；其解释仍与本人本心/念头和实际施术相接，不被研究者升级成普世哲学定律。

This was the supernatural power保旁白识别；had comprehended from Origin明示来源而非Origin被毁变成术、已融合全部六源或新取得另一源。his所指仍王林，不认清水为本术赠主；清水赠第六杀戮源是后面另轴。冒号把名置定义句末，保源最后“真假道！”着力。长名比原三字有声长成本，但与前五句术头铺垫同可听，完整段没有另造术效说明。

本处不设读者注：源自身已用开闭眼/假真转换和“从本源悟出的神通”解释本地功能，正文保Dao头及同组件，不需要借注把源缺的文化制度硬补上。无注不表示名称无成本或自动许可；正因illusion、Truth与Dao联想会引导阅读，此整个命名句仍交独立C/A。若需增注，必须作为另名完整新对象而非现场无锁追加。

## 实际根原件与范围

current OTHER `data/nomenclature/batches/attempts/M3-N2N4-20261011-OTHER.cultural-20261022.producer.json`1405264B/32202908C1388C2217375D6D8CD060FD5E4B370FEA8269171DD8C570E5984F20，current C同stem-counter/counter-review.json35842B/B69715BED474B636955A618B77035DD43C811DA85FDB5CE36053E8A8D6DA4672，A同stem-adjudication/adjudication.json94017B/99B699A52B122948C61166EA12C6F57FC3655EA999BC7835A28184BF44881F9A。2598 /item_records/93及C/A相同项的全部选择/适用判断本人此前04:55实际读，当前保Origin of truth and illusion，不从旧essence片段复活。

旧有效原P `data/nomenclature/batches/attempts/M3-other-20261007-complete/original-evidence/01a115a4-fd20-7ed3-adef-4851dc6fbba5/literary.md` SHA F0BB3B134C3F598D8DC21E23EBED419F4FFE69C6608DD9A41113F61168012F9D L110，C同包`original-evidence/01a115fc-be34-7e60-bb59-a63f1206944a/item-review.md` SHA A43350B8779A699FBA9945410658D61091DBDA7335B8EA9FDE3E5D8F7534676B L100，A`adjudication.md` SHA88BE5C33E5D969608D411F2DAE71A19CBFC3ECAA7BCBF1190AE13BF646FA4375。该完整链已有本人的实际有效阅读，旧P说明illusion是文学取舍不把所有假缩视觉，论理句仍可true/false；这些条件本P继承，不能只拿英文主头冒新全术接受。

ABILITIES current P/C/A完整同项目边保intangible Origin(s)，具体1152 /34本次05:57完整读；旧 `data/nomenclature/batches/attempts/M3-abilities-20261007-complete/producer-continuation.md` SHA FF1676B5E246CAF82DBC198D16F3F83872D0CBC91B3CF613ED7DE26B7D984186 L79–89实际整读，1608属性省称有限、1611大道虚源为intangible Origins embodying the great Dao、虚幻本源不是虚假源。当前P 2B8F45C8A6AFCBCB0C89209A99EC96185AD746B36D2B661FF44D7B6345480955，C992CBC66509FC57CB5A35391323FBAFC09C9D8CA0808234E0AF279D6F51865DE，A11E33E1183839C29697B297ED07A91F00F7464AA6BB316D93889CA052232BB75（完整stem与同后缀在本人本批已正式1606生产说明）；原C item41与全用法/旧A先前完整读有效。它们许可分类/根，不预签这个新道名。

其他人物术根在本载体无新增；Dao构件已接受修行词汇背景只供文学命名，不重新把本术认道教现实工法。没有因有限头项未找到而声称全史缺准，只确认本P持有的完整有效边尚不足以直接签这个道/源头区别。root已确认邻P1612P13同形呼令，拟共享唯一主形判断，但无邻句在本P的假代读或伪准。此件真实限定于1611P36完整英文/无注。

本章其余54段原作者双核有效；P55府界的既根接口另在生产说明负本职责任，不因同批新术将它重开。root唯一正式writer，未改中文/正式仓/提交/派助手/启动M6/M7。待实际C/A才解除P36的hold，不把55段工作稿计已交付。
''';(o/'1611-P36-dao-P.md').write_text(body)
for p in o.iterdir():print(p.relative_to(b),len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest().upper())
q=b/'ordinary-notes.json';ns=json.loads(q.read_text());ns['SU-001611-P0014']='The source here calls the Cause-and-Effect Seal the fifth supernatural power. Earlier, in the chapter “The Gate of Emptiness Appears Before the Cultivators,” it was called the fourth. The numbering is unchanged.';q.write_text(json.dumps(ns,ensure_ascii=False,indent=2)+'\n')
