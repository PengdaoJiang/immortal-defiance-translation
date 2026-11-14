from pathlib import Path
import json,hashlib
repo=Path('.');tmp=Path('[historical staging path omitted]')
base='data/editorial/m5/local-20261031/v10-1532-1539/local-names-01/producer/'
for name,size,sha in [('1533-P36-P.md',6668,'0A9A8D00980547ECD4C4F3C2F406EB835C4D068CAE556DD563F36A7F8D9A5CD1'),('carriers.jsonl',565,'48F4A455DF4F0B9ADB87E091A44B686D15BB04ECD811E0C72F6B30BA9EFD77A2')]:
 b=(repo/(base+name)).read_bytes();assert len(b)==size and hashlib.sha256(b).hexdigest().upper()==sha
c=json.loads((repo/(base+'carriers.jsonl')).read_text())
head='''# SU-001533 P36：朱雀之主完整称面——独立 C

- C task_id：`/root/review_1470_1475_surfaces`。
- 当前 P task_id：`/root/resume_1315_1322_drafts`；本 C 与原 P 是不同真实责任身份。
- 日期：2026-10-31 UTC。
- formal_target：`data/editorial/m5/local-20261031/v10-1532-1539/local-names-01/counter-review/1533-P36-C.md`。
- 状态：独立 C 完成，支持以下完整 P36 与无附加段注状态，交不同真实身份 A；非终裁或全章通过。候选只写临时目录，root 放域后须本人 cmp 确认冻结，不以本行预称已域冻。

## 结论先行

**支持所交完整英文中的 `the Vermilion Bird Lord of old`，与完整段落／无注联合消费。** 它在本次比较回顾中保“主”的尊称与掌领分量，保当年的时间距离而不加代数、姓名、星球辖境或圣皇正式衔。地方朱雀子所选 Vermilion Bird Master 及其当处排 Lord 的理由，不是全部朱雀相关“主”的永久禁用令。反过来，也不能仅为避免同串就断言 Master 在此必错或两个称形必定是不同人；这里选择 Lord 仍需自己的语义与文体理由。

本 C 不把焚界／焚天古伞的已准名根当作远古持称者这句长形已经批准。对于“偷学”的旧来源还保一项实际限度：1416 授术回顾把偷学远源说作“似当年仙尊／远古仙皇”，1533 这里却写朱雀之主。不能从这两处自行把朱雀之主校成仙尊，也不能据其回顾关系无证指定为第一代、第二代或朱雀星某任 Master。支持的是眼前源句的称形和断言，不是补成一条无缺的历史人物传承表。

## 1. 本人实际读物与固定对象

原 P：`data/editorial/m5/local-20261031/v10-1532-1539/local-names-01/producer/1533-P36-P.md`，**6668 B / SHA256 `0A9A8D00980547ECD4C4F3C2F406EB835C4D068CAE556DD563F36A7F8D9A5CD1`**。

原联合载体：同域 `carriers.jsonl`，**565 B / SHA256 `48F4A455DF4F0B9ADB87E091A44B686D15BB04ECD811E0C72F6B30BA9EFD77A2`**。完整两件均实际读核锁；P 叙述内的“待 root 放域／自核尚待”是冻结前保留字节，root 已明确确认 P 本人域冻，本 C 不据旧时间状态否定真实冻结，也不冒称其余 56 段经 C 审过。

当前源由安装的 `scripts.novel_pipeline._current_corpus_for_assembly()` 实际读取。SU1533 unit critical：`E3A1D14B7B06C4047115659387B81C90420B0BB211E5438271E17FF315EE3480`；全 critical：`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。P36 段 critical：`7E3846ECD56AB5C526B97EE07D6E52FA183917AB833C675FA924C5CDC6CBA21C`；`patch_ids=[]`，不校中文。

**完整当前源：**

> 越是印证，他便越是凝重，这口诀极为准确，正是那就算当年朱雀之主也只能偷学，而没有完整掌握的真正大神通道术！

**完整所审 P 英语（与载体逐字一致）：**

'''
block='> '+c['en']+'\n\n'
body='''**完整注状态：无附加段注。** P 明写“段注：无”；实际 JSONL 保存为 `"notes": ""`（空字符串），不把真实载体字节伪称 JSON `null`。本 C 审的是无注的阅读效果，不要求为格式旧名改写载体。

实读必要中文：SU1533 P32–39；为识别旧学与完整新口诀的差别，另读 SU1532 P29–34；为核 P 所说授伞及源流范围，定点读 SU1416 P22–46。后两组从保留 generated critical `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`（80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`）读取，并与 native 当前 critical 的指定 39 段核对文字及段 hash 一致。实际检索用于找到这个授术旧景，不构成全书词形穷尽或全历史许可搜索；没有重读本章 57 段或前批全部译文。

## 2. 旧称域实际核读与现行绑定

### 2.1 精确旧 P 原件

已实际读原 P `data/nomenclature/batches/attempts/M3-titles-20261007-local-issues/original-evidence/01a1154b-065c-7313-91c7-d8c2073b81ee/producer.md` 的 L50–53、L243–244 全行及其相邻表头，不靠名称列表代替理由。

- L50 朱雀序列是接位候选制度，成员用 candidate，不因列入就保证继位。
- L51 Sacred Emperor of the Vermilion Bird 是朱雀圣皇全称，有正式职系及候选／登位时点边，不能把这里裸“之主”任意补成 Sacred Emperor。
- L53 Sixth Vermilion Bird 的代数属传承序，旧老朱雀不同所指分别定位；该职系与地方朱雀子不并。
- L243 Vermilion Bird Ancestor 按柳眉师尊、地方尊称与圣族一代等当地归属分层，不能每次都当同一老祖；本句主也不能为便于识认自动改祖。
- L244 地方朱雀子最终选 **Vermilion Bird Master**：既是星上可继授职号，又有叶无忧原道号用法；四十余／十四／十五代等当地限定各保。其反选 Vermilion Bird Lord 是对这个特定子尊号及 Lord 敬权泛化风险的比较，不是“Lord 这个英语永远不能配朱雀”。

这几行的作用是保证新称形不侵吞旧制度，不是以旧 P 的一次反选替本次文学判断。不同人物可以共享一个英语尊头，同一人物也可能有不同称面；词串本身既不能证明同人，也不能证明异人。

### 2.2 旧 A 的精确处置而非孤立一句

实际读 `M3-titles-20261011-delegated-final/adjudication.md` 的 AY02、AY07、AY08（并核相应原行）及其 `item-adjudication.tsv` L186–189、L282–283。

AY02 保圣皇／改制后圣尊、候选／继位、Sixth Vermilion Bird／Zhuquezi 的分层；AY07 保多个 Ancestor 所指、继授和叶无忧早期道号，并禁止从拒绝、退位等片段编完整任期；AY08 明用 Lord、Venerable 的不同关系、威名、政治与修为功能，不造全书单一西式爵级。

旧 A 的 AY07 概述里出现 `Master Zhuque`，但其准确逐项裁定行、真实 P L244 及当前 selection 都是 **Vermilion Bird Master**；本 C 不把概述短写另当可安装异名，也不依此宣旧 Master 路已被换名。对本案有约束力的是完整有效边，不是抓一处拼写反推全史。

### 2.3 当前五项的准确接续

实际用 native `scripts.editorial_delta.read_evidence_selection` 读当前 TITLES cultural-20261022 judgment，核下面五项的 M2 构形／义界、完整相关候选／选择／n3-n4 及实际使用引用、对应 C/A 条目。这里只记录这些精确接口，不宣称重新读整个 TITLES 包、所有实际用途或所有旧链档案。

| current pointer | 条目 | 当前主选与本次限度 |
|---|---|---|
| /33 | NOM-000467 朱雀老祖 | Vermilion Bird Ancestor，TERM-0282／REND-001126；地方尊号与圣族所指须分层，不把主换祖。|
| /34 | NOM-000474 朱雀子 | Vermilion Bird Master，ENT-0188／REND-004654；星与传承的可继职号，不使这里所有“主”都自动同衔。旧 Scion 是被后选覆盖的候选，不可回流。|
| /60 | NOM-000809 朱雀序列 | Vermilion Bird Succession，TERM-0457／REND-001872；候选资格非人物当前必持位。|
| /62 | NOM-000862 朱雀圣皇 | Sacred Emperor of the Vermilion Bird，ENT-0380／REND-004891；本句没有圣皇二字，不以同传承反补完整官衔。|
| /79 | NOM-001143 六代朱雀 | Sixth Vermilion Bird，ENT-0538／REND-005068；保持代数及真假自认边，不把本句当年改成一代。|

当前原 P：`data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.cultural-20261022.producer.json`，4662757 B / `8D258916231180A046F56A01C8894987694F81857F4C2F45EF88212FDA34845D`。实际 reader 为同前缀 `.producer.reading.json`；wrapper original/source_git_commit 保此原签名与 `340d9c4e502b9ae3a60f0f9593f50b4d82941674`。wrapper 自身 hash 在末表，绝不冒作原 P 签名。

对应 C `/item_reviews/33,34,60,62,79` 与 A `/item_adjudications/33,34,60,62,79` 实读，均明确 unchanged-effective-chain-inherited：本 C 沿其真正旧文学责任，而不说现行角色已重新逐处审过本句。`source_key_sha256s` 空、索引不命中或 actual-use 引用的工作树路径缺失，均不能证明某个长称在全历史从未批准；本 C 没有作这种否定，也不为查空去恢复整包或全史遍历。当前准确头项与已读的旧原行没有给本句完整长形一张可直接消费的正面许可，故按本次明确派单承担新局部 C。

Vermilion Bird 作为已准朱雀根继承；不把它换为 phoenix，也不新断该角色是神鸟本体、历史神祇或某现实宗教神职。本案 Lord 是对源主的语义／文学设计，没有声称某套现实爵位、英译宗教体系或外部现成完整专名。因此不以多做不相干外源查找来替代本句的实际中文和旧职系核读。

## 3. 本句指称最低边界及授术旧景的真实限度

### 3.1 近文与当前认知

1533 P33 疯子惊恐中催王林学神通赶兽；P34 才把焚界古伞口诀与一切说出；P35 主体为王林，他记下并在心中不断印证。P36 的“他”继续指王林，凝重是验证后的反应，不是疯子突然恢复严肃。P37 随即说此类神通必须多年潜修明悟，P38 又明确当前显出的仍为偷学而来的古伞。故这里“口诀准确／真正”不能扩成王林此刻已经完整掌握或修成。

1532 P31–33 的正面差别是：王林自己的术须开伞，疯子示法则一出现已经打开，并说闭合时威力大。这一反向开合／完备程度的差异，为本句正统口诀与先前不完整学习的对照提供具体背景，不是从术的英文名字猜造来源。审这个关系不等于重裁1532其余源面或古伞名根。

### 3.2 1416 只支持哪些事，不能拿来补哪些身份

1416 P24–40 是老朱雀示术、告诫反噬、交出口诀玉简的授术现场；P26 说是朱雀一族最强之术，P28–31 追述远古仙尊、一代老祖的讲述和不完整来源。尤其 P31 是“一代老祖更曾言……似当年仙尊偷学而成”，P46 王林复述为“似远古仙尊，也就是远古仙皇当年偷学而成”。两处带似／曾言的声源层级都必须保留。

这足以把当前提及的不完整古伞联系到实际读过的朱雀传承授术链，而不是朱雀星地方职号的随意别称；却**不足以直接把1533朱雀之主＝1416仙尊／仙皇、第一代老祖或现场授术者作一一等号**。P36 自己现在明确写该持称者也只能偷学、不曾完整掌握；本 C 保它，而非借旧场景替中文统一谁才是偷学者。

所以称形可安全保留的最低结构为：朱雀限定＋主的尊／掌领称呼，指当年被这样称作的前人，在当前技艺高低比较中充当“连他也只能……”的高位参照。确切姓名、代数、血缘、与地方历任的同一性或全部历史统治范围不由这个结构产生。即使后续另有更多人物正证，也不能在本句没有代数处无条件添 First、Sacred Emperor 或某星的 ruler。

## 4. Lord／Master 等真竞争的独立判断

### 4.1 Lord 的正面理由与成本

源不是朱雀子、老朱雀或朱雀老祖，而明确有“之主”。Lord 能让英语读者读到被称为一方之主的高位／敬权压力；它与 `even` 配合，使“这样的人也只能偷学”的降阶反差成立。`Vermilion Bird Lord` 把朱雀作为称号限定放在前面，节奏比多层 of 结构紧，末尾的 Lord 让比较的重心落在持称者的分量，不把它译成一种鸟或一只祖兽。

大写是本次把这种称呼作可识别尊号的文学选择，不是证明书中另有正式官职册。Lord 可能带来领主、贵族、神性主宰的英语联想；这些不是不存在，只是本句没有封地、封爵、divine、god、统领所有神鸟等扩写，且已有书内主／尊称名的有界语域，足以承受此风险。无对应教义不自动排除 Lord，但可读性也不自动证明此人为宗教 Lord。

这里并未建立 Lord 比 Master 更高一级的全书序列，也未规定此号不可多人先后承用。认可的是“主”在当前句中的强度与区分，而非对人物身份的新增分类表。

### 4.2 Master 不能只因撞串就被淘汰

`the Vermilion Bird Master of old` 自然，也能表达掌此传承／为众所尊的前辈；它还与 mastery 的学习主题有呼应。地方职号恰已用 Master，并不逻辑上禁止另一传承称形同用该英语；同词不必同人、不同制度亦可共享尊头。若只说“已有 Master，所以必须 Lord”，就是让避免撞名替中文作判断，本 C 不采这种绝对理由。

但本句明确的主较直接突显掌领／尊主，而非子后缀、师承教师或对技能的掌握者；Lord 在这处更有这个压力。Master 与 `never mastering it in full` 同段还会产生“一个 master 并未 master”的英文词面回声，原主／掌握并非同一词根，虽不必因此判错，却是额外修辞。再加地方 Vermilion Bird Master 已有具体继授生态，复用同完整串会让读者较容易把新回顾挂到那个既定职号。这个识别成本是真实的，但只是支持 Lord 的一项权衡，不是身份分裂证明或主的固定词典规则。

### 4.3 其余可行候选与排除限度

- **Lord of the Vermilion Bird**：忠实显出之关系，能庄严地表达同一尊称；并不必然断言他控制一只真实神鸟，不能以最坏联想硬拒。与前置复合相比，它较重“谁的主”的关系面，并与末尾 of old 形成更多介词衔接。P 选紧凑复合在这一短促比较中可取，两者的优劣是文体／关系焦点而非真假英语。
- **the lord who led the Vermilion Bird lineage**：能更明确传承职能，却补 lineage 作主的确定统领宾语，并把简短尊号变成解释句。本段没有要求把这一制度关系完整讲明，不取该增加。
- **the former lord of the Vermilion Birds**：former 易暗示已卸任，复数 Birds 容易造出受统群体；源当年没有同时确认这两项，不取。只说 former 也不能从译词反证其已死。
- **the First Vermilion Bird／the Vermilion Bird Ancestor／the Sacred Emperor of the Vermilion Bird**：各有既定使用边，但分别补代数、换祖或补正式圣皇衔。即使某个身份关系另处可证，也不等于本句可以删主换成所想的全称。
- **the one who presided over the Vermilion Bird** 或小写 lord：可降低名称固定感，却仍需决定统领关系，去大写没有免除语义设计。全拼音 Zhuque-zhi-zhu 把明白的主及既准朱雀根都遮住，不能因是新称形便成为默认更中立选项。

### 4.4 of old 的边

`of old` 给当前回顾中的旧时持称者以距离和庄重，承当年的时间指向；它并未写 First／Ancient 为正式衔的一部分，也未确认已经死亡或卸任。`back then`、`in those days` 会把时间更明确放到学习行为而非称号名词上，较口语，是有效的较弱年代着色方案。P 把它附在 Lord 后面，略加强旧时人物的传奇语气；在此远近技艺对照与既读旧传承语境中，本 C 接受此成本，但不允许装配者把它当新的“远古境阶”或永久长号统一各处当年。

**称形处分：支持 the Vermilion Bird Lord of old；旧 Master 有效边保持，不全局替换 Lord／Master，不据本 C 注册全书新身份或制度。**

## 5. 整段英语与无注态

`The more he did so, the graver he became` 的 did so 回指 P35 在心中不断印证，保越印证越凝重的递进；he 是王林，graver 是神色／心情加重，不译成困惑加深或生命衰老。较显式的 `The more he checked it` 可独立阅读得更清楚，但本段是连续叙事，现有近文足以供回指，无须在 P36 另补整套核验动作。

`The formula was entirely accurate` 承极为准确的强肯定。在此它属于王林验证口诀后紧贴其认识的叙述，不是从疯子身份推断他永远可靠。entirely 比 very 更绝对，是强调幅度选择；紧随正是／真正和刚才一丝不漏记录／印证的语境，足以支撑此处强确信，而非给后续施展成功率或王林掌握程度百分之百的承诺。

`This was the true great supernatural power, the Dao art…` 以同位语保大神通道术的并称与真术辨识。小写的类别述语没有新立一个名为 True Great Supernatural Power 的术，也不把“神通”改为必须神授的神性能力。原句长修饰在英语拆成三句，最后一句仍以感叹收住连旧时之主也未能完整掌握的惊重；没有把三句拆成三个独立法术。

`even ... had learned only by stealth` 保就算／也的让步、当年的已发生学习和偷学方式；stealth 在这里不是偷走一件实物伞，也不是只瞥一眼便已经学会，英文不补偷师对象是谁。原只能包含取得途径／可及程度受限，英语 only 靠近 by stealth 保这种限制，而非断言那位前人除偷窃外毫无其他知识。

`never mastering it in full` 保不完整掌握这一关键反差。比起 `without mastering it in full`，never 的覆盖感更强；P 所说 of old／过去完成时只能提供回顾时间框架，不能当成语法定理证明任何 never 都自动不扩大时间。本 C 将这里整个分句读作那一次所回顾学习经历未达完整掌握，非“他在一切未来也永远不能掌握”的普遍禁令：正文没有 never could、at any time thereafter 等全时能力断言，主干又限于 had learned 的旧事。接受这一自然历史读法，同时不把它用作以后人物能力的排他证据；更弱的 without 仍是有效竞争，不能声称原文直接写了永远。

P37 多年参悟与 P38 仍用偷学版，清楚约束本段确认真口诀的收益。英语没有增“Wang Lin had now mastered it”或把教学当场变成已经完全修成，这项完整段落关系比术名是否大写更重要。

### 无附加注的明确处分

支持无注。这里源字没有本案已识别的间／箭、左右或双否定式损坏需要让读者知道正在修复；新长称也能在正文中保主、旧时与不完整学习而不补确切身份。加“此处不是星上某任 Master／可能是某代圣皇”的身份注，反而可能把未证同异关系硬写给读者。解释 Lord 不是现实贵族／神明的长注也会中断这次知识震动，而且正文并未声称那些外部身份。

无注的代价是读者没有专门术语说明来隔开多个朱雀称面，Lord 选择本身和真实上下文须承担识别；这不是无注免审，更不是旧名根自动许可。若 A 决定需新增注，应对新增整注真实审裁，不能说它已经由本 C 预批。当前支持对象严格为原 `en`＋空 `notes`，不支持任意新增代数或身份注。

## 6. 原件完整锁与交付边

下表 bytes／SHA 是文件身份；实读仅为 §2 指定原行、有效 A 段和当前相关条目。表格不冒充这些多项包已被本人重新全读。原 producer 4662757 B 的签名在 §2.3，和下表 reading wrapper hash 严格分开。临时 `1533-read-locks.json` 仅机械笔记，不是必要正式附件。

| 原件 | bytes | SHA256 |
|---|---:|---|
'''
locks=json.loads((tmp/'1533-read-locks.json').read_text());table=''.join(f"| `{r['path']}` | {r['bytes']} | `{r['sha256']}` |\n" for r in locks)
end='''
本 C 只处分 SU1533 P36 完整载体。小银道的既有链、1532 源面、1534 手势、先前古伞新称链及其余 56 段不被重新生产或连坐，也不被本 C 顺带批准。未新增外源文化归属结论，无须另装研究附件；不作全史“绝无旧准”的断言。

没有正式写项目、改中文、名表、收据或译文，没有派助手或联系其他工作者。root 是唯一落域和提交出口。root 原字节放域后由本 C 本人 cmp，再交不同真实 A；不得以本 C 支持伪装终裁或完成全章／自动 QA，不启动 M6/M7。
'''
out=tmp/'1533-P36-C.md';out.write_text(head+block+body+table+end);s=out.read_text();assert s.count('> '+c['en'])==1 and c['notes']=='';print(out,len(out.read_bytes()),hashlib.sha256(out.read_bytes()).hexdigest().upper())
