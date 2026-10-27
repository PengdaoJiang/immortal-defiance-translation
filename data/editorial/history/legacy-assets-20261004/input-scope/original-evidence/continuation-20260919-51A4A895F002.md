# 施工主任务：当前续作入口

更新：2026-10-03。用户已要求完善“全范围核读＋全量交接＋逐项研究和命名”后交施工主任务，并采用 CLI 多任务并行。**恢复施工至 M3 完成**：由 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85` 接收 TP 成果、完成必要 M1 收口与完整 M2；M1/M2 分别通过后推进 M3。允许这些范围内的生产、返工、反审、裁定、受控合并及必要兼容修正，不自动改变任何正式验收状态。M3 完成后停止，M4/TP5 和试译仍未获准。

**M1 已收口，现恢复连续推进至 M3。** 2026-10-03正式落稿及主线复验完成，M0／M1为accepted；M1为2,093／2,093范围、182／182批，2,036 approved、57 unresolvable，错误／警告均为0。30段校正已生效，底本未改。此前“先完成M1，M2保留已裁待晋升”的临时停点已经完成；现依最新恢复指令，承接已裁M2材料、十项待反审文化稿及真实缺口，完成M2整体正式接受后进入M3，不重做M1或TP。当前M2仍in_progress，M3仍blocked，不将恢复授权误写为阶段通过。M3通过后停止，M4／TP5及翻译不在本次授权内。

**现行分层以用户本次纠正为准：TP承担已完成的书内准备，M2负责书外联系。** 不再将2,093范围的旧N0全量重核／恢复作为M2前置；旧盘点及其真实错误原样留存，只承接有用判断并局部处理具体冲突。以下“当前执行入口”已按此更新，后面的恢复实况与9月记录是历史，不因写有全量N0义务、R1/R2欠账或未决而重新派工。路线修订不是阶段验收：M2仍须完成全输入的需求处置、必要书外研究及正式接受，不能直接改为通过。

2026-09-20 暂停历史：当时主任务未运行，暂停消息未投递成功，故暂停曾登记于本入口及根 AGENTS；本次明确接续取代该暂停。原断点、锁稿、真实身份和未决记录保持，不因换执行方式追改历史。

此前交接见[历史快照](history/continuation-20260919-before-consolidation.md)，旧队列不作当前状态。现行路线依 [AGENTS](../../AGENTS.md)、[里程碑](milestones.md)及[治理章程](../editorial/codex-governance.md)；旧[路线修订](route-revision-20260919.md)仅作历史，与本入口冲突的全 N0 恢复安排不再执行。本次不回写旧锁稿、不重审未变的 M0 文学决定、不增加验收层；当前验收版本与依赖迁移仍须明确留据并验证。

## 当前执行入口

更新至2026-10-04 06:40。当前仍是M0／M1 accepted、M2 in_progress、M3 blocked。M1已接受2093范围、182批及30段修正，当前定本D758；不要重做M1、TP或旧2093范围N0。授权连续完成必要M2及其正式接受，再按原独立审裁路线完成M3；M3后停止，不进入M4／TP5或翻译。

本节只保留现行执行边界；下面“2026-10-04已完成批次与接续记录”原样保存详细历史，不整体塞入每个helper上下文。各任务按所附短提示读取自己真正需要的锁稿。缩短入口不更改任何文学结论、旧锁或验收状态。

### 当前收口工作

- 固定3317条目与427条TP的首轮需求分流已经齐备，实际新增也须计入最终去向。TP是已完成书内准备，不重筛。全部拟采用书外联系已有大量独立研究链；完结数量以具体锁稿为准，不以文件数或旧N0配额计进度。
- 文学余57与最后两批TP已完成P/C/A。两TP裁稿为 `data/nomenclature/discovery/r1-20261004-tp-soul-religion-attachment.adjudication.md`（F0B7B1DF4F733D925CD1A4F8E72F7DABA1AF5DE06B47EAC64268CBE6FFC57A75）和 `r1-20261004-tp-social-cosmos-attachment.adjudication.md`（CF469A8010EB08D42DDB630BCD49D22A078E5AE79D9361B8EAA2535DC936A36F）。源资格、声源、撤挂和限制按A与所锁C消费，不再重访全部来源。
- 813夜／叶无忧已完成窄P/C及[第三裁](../../data/nomenclature/discovery/r1-20261004-yewuyou-identity.adjudication.md)，锁FCEA2B995BC50A5BA0854E30DDE3D8EE8589C1FD42DB718D516BC6A729FD1E41：813退休归514、当前叶形、resolved及真实M1 issue、精确清空旧ENT-0348指针，正式DOS-004056等闭历史按A/C，尚未正式实施。33材料与50其他词形／类别P均交稿，已原字节归档；各自独立C在 `resume-m2-kind-form-counter-20261004-b/`，实质差异不借文化链自动批准。
- 机械投影不等于文学验收或正式接收。中段329已交；四文化198与十八新增任务均真实超时，但落有未接受草稿，分别以 `four-cultural.mechanical-draft.json`、`eighteen-known.mechanical-draft.json` 后缀归档，不得改报任务完成。后段280未交，已缩为四份只取已裁行与来源键的小映射；宗教62已交（01a103cb-94c3-7933-b021-a1f3cb795e83），后称谓74／社会83各自小映射另行运行。详见相应 `resume-m2-late-compact-maps-20261004-b/` 和 `resume-m2-titles-social-compact-20261004-b/` 的真实request，不重启大包或重研文学。
- 负向1485投影实际查27、未逐项查1458分列；TP无需另查224的8组机械投影已经独立技术核对，原共享接口与迁移限制保留，非TP重筛。固定TP后45条的旧包装用途锚兼容已按独立技术C修正显式null边界，57项针对性测试通过，见 `data/governance/incidents/m2-tp-anchor-compatibility-20261004.disposition.md`；M0/M1证据不重签、不添审批层。代码改后派生报告须标准重建，正式接受状态不自动变动。
- 三社会語式预投影独占保留NOM-003338—003340、ZHOR-007199—007207，别的任务不得重用。其余辅助不要自行分配正式ID或签收据。正式表、2283条receipt、底本及patch尚未因这些新投影改变；当前input-dispositions仍待装配，不以0／3744抹去已完成文学工作。

### 文学职责和有限审查

主任务是唯一派工与正式写入者，读取锁定P／C后作明确裁定，不成为第四研究者。M2初筛与有限研究用GPT-6 Luna/max，拟采用外部结论反审用GPT-6 Astra/xhigh；复用可信未变工作。最多8个临时helper，CLI跨调用合计，原生辅助也占席；不设持久侧栏任务、邮箱、服务、自动化或新排队系统，不自动重试。各job独立交稿即流转，不等全组。

初筛覆盖每个既有输入，入选结论逐一独立核来源支持、小说适用、翻译价值和限制；否定／无需追加池只按具体风险及少量查漏，记真实checked范围和剩余盲区。不要证明每项绝无出处或重做负向全池反审。实质身份归并、词形／类别变化仍须真实独立审核；不因表格叫“投影”而豁免。

TP书内解释和既有有据背景可直接承接，只有影响当前词义、文化结论或命名的具体冲突才短窗补核。勿展开完整人物史、器物史或关系网络。研究者可以知道全书；披露限制约束当地拟用措辞，不是知识禁区。保原作歧义、人物声源和条件，不把真但无益的外典强挂。M1/M2不引入英语候选；既有仙逆英译和平台目录全程禁用，M3合格专业英文学术及术语材料不在此禁项内。

### 装配与正式接受

采用顺序为A明定差分、所锁C的完整判断、P未冲突部分；旧锁不回写，C新补证不倒署P已核。辅助只写本job，不改底本、正式表、patch、receipt、gate、他人稿或冻结稿；真实UUID以thread.started为准，owner不得代签。P／C／A必须是三个不同真实任务，主任务若参与某结论生产或反审则另交第三任务裁定。

现行路径为 `zh-nomenclature-external-screening-final-v2`／`nomenclature-input-dispositions-v2`，正式装配只走现有 `m2-repair-assemble`。PROJECT如实绑定全输入及真正审核的正向／身份／部分负向范围，不伪造逐项pass，不令旧任务签未读未来包装。中文证据承接TP的AF047至当前D758迁移；既有M0/M1与N0历史保持。纯机械映射不得新增释义或削掉限制，遇具体冲突只报对应差异。

M2须完成全池去向、必要有限研究、独立审裁、准确挂接及正式接收后才算通过。M3此后完成全active对象和实际称名用法的N2—N4，不只抽样代表例；同义重复可共享论证。没有新用户范围／品味决策时，不让用户承担审稿或填表。未装配不报accepted，测试通过不等文学接受。最终按实际受控结果验证依赖与阶段，禁止绕过标准管线或削弱门禁。

执行器仍为 `scripts/research/translation-preparation/cli_parallel.py --workflow construction`：独占新run目录、显式模型、先预览后execute，无自动覆盖。每份短提示只交本批职责、输入、锁及完成条件。full access只是技术能力，不扩大授权，不接API key、不购买额度、不改全机配置、不发布或推送。

## 2026-10-04已完成批次与接续记录

下列为当时逐批实况，部分在途／待裁措辞已被上述当前状态和后续确切锁稿取代。保留历史，不据旧时态重新派工。

2026-10-04用户已批准立即清退旧方案并恢复三段CLI并行：现有总池由Luna/max初筛，入选的书外问题由Luna/max研究，拟采用关联由Astra/xhigh独立审核。允许少量书外关联盲区；全池初筛不能抽样替代，但未入选池仅作明显高风险及少量其他对象查漏，不再逐项全量反审或证明绝无出处。主任务负责最终批次裁定和单写入合并，不成为第四研究者。已有合格成果直接继承，旧负向全审欠账与失败任务不再整份重启，不重新跑TP/N0。此前“不追加派工、在途收尾即停”的技术临时停点已被本次授权取代；后文相同历史措辞不再约束当前派工。完成M2正式接受后继续M3，M3完停止。

v2入口已于本次调整前正式启用：当时M0/M1 accepted、M2 in_progress、M3 blocked，36项针对性测试通过，非整库全绿。新政策只需最小适配PROJECT实际审查范围及现有技术兼容证据；不重做M0/M1文学验收，不另建系统，不等待机械收口才启动独立文学批次。正式接受前须验证实际新口径，不能把旧测试结果冒称本次政策已经通过。

2026-10-04三段CLI持续滚动。固定池3317既有条目＋427TP的首轮分流生产现已齐备，不代表正向研究或正式接收完成。前1099项有限继任P为 `01a102c7-cca7-7d82-a8e1-8585b3d48f5b`，沿388复用／195补查／500无需额外／16退出，原超时状态保留。427条TP需求分流及AF047→D758消费由独立A `01a102ca-35cb-7e82-af80-d7f31fb58ae7` 限改采用，[裁稿](../../data/nomenclature/discovery/r1-20261004-tp-external-screening.adjudication.md)锁 `6EB57910D4573507DF1331C8DD8BA7911BFA034919BE424C00FCA8993C0E57DF`；R12书证缩限、TP222道论复用、TP327缘接口及当前战星野／炼魂字形必须保留。W01—03已另经C `01a102e1-3571-7d43-94ad-7829482f9f4a` 与主任务[第三裁](../../data/nomenclature/discovery/r1-20261004-tp-new-three.adjudication.md)闭合，锁 `85029D0E86F3030BAFB77F0B64B1F478122CBB49E1DC0E4C30B872E9742DB947`。新增P是原筛选C而非原筛选P；王湾固定版为1982016，造化鱼网832已有执网者，不能记836首次。

中段R02／R04的97项已[第三裁](../../data/nomenclature/discovery/r1-20261004-middle-r02-r04.adjudication.md)：五行26限用，本源／因果71仅保12，59撤泛挂，1164／1614／1734／1962保专门接口。R03／R06／R09的232项也已[第三裁](../../data/nomenclature/discovery/r1-20261004-middle-positive-three.adjudication.md)，锁 `6A81C7D032415C16EBE1637239EDE0CB51DD62B4B943A34E2AC96C7230C55353`，127限挂、105撤挂；保魂／元神／神识、姓／号、仙／魔／妖分层，2024改878与940准确证据。四兽七TP及中段R05二十二项已[第三裁](../../data/nomenclature/discovery/r1-20261004-four-beasts.adjudication.md)，锁 `0FE9E8E5D3BF835D973544E63E89B004FBA487CB2436C98437A76E3C08EE7FC5`：七TP限用、22项保16撤6；白虎不挂苍龙源，1173战果为人物转述。业火／缘空有无五TP已[第三裁](../../data/nomenclature/discovery/r1-20261004-buddhist-bounded.adjudication.md)，锁 `2F3A9FF8643365D9F0251F1784F5CA66BC5562F83D61991EC8B177341936C739`，个人整理页不冒CBETA官方本、源单元不写公元年份。李清照／李白[两组裁定](../../data/nomenclature/discovery/r1-20261004-literary-two.adjudication.md)沿已闭合限制。撤挂均非证明绝无外源、退休条目或全池负向完成。

前段388复用提案的两批已完成主任务第三裁：[208项](../../data/nomenclature/discovery/r1-20261004-first-positive-four.adjudication.md)锁 `EE11727CC6C2C541299EA33DE00083B6879AF5355CD26FE7B203632695836957`，170限挂、38撤挂；[180项](../../data/nomenclature/discovery/r1-20261004-first-remaining-positive.adjudication.md)锁 `A16DFDB6583B2A620ABAD9F00B3334E86CF1767CEF69506570B12DE6D7E5D16E`，164保留、14撤挂、2转挂。候选身份字段不随文化关联自动批准，药王鼎真仿、言出法随借鼓与自身能力及传统单位非固定公制等限制均须消费。

中段[余102项第三裁](../../data/nomenclature/discovery/r1-20261004-middle-remaining-positive.adjudication.md)锁 `3F6B511F8EAB9112916BF14A058843C4C1C91EEEE5E1D1A46DE17DE6C11E86B3`，51可采、37限采、11撤挂、3暂缓；1991记名弟子、2010魔火、2025本命符文已交窄补查，不重开其余99。文学母题[七TP](../../data/nomenclature/discovery/r1-20261004-literary-motifs.adjudication.md)锁 `9F5DCA11ED7C318102745064CC61DC705A0EADF5F4A795A52FC7D9C9E4D533F8`、[劫涅43](../../data/nomenclature/discovery/r1-20261004-buddhist-stages.adjudication.md)锁 `FCE6BD44CA8302689AD7F14BA879EAEA324FEDAFAC90FC444BF026D7132FF3E8`均已裁；不将摘要冒全文、见山转录异字暗校、我意雷劫主客倒置或三命并项带入后继。

[负向有限查漏第三裁](../../data/nomenclature/discovery/r1-20261004-bounded-exclusions.adjudication.md)锁 `80DF839E555D2A01B01CF68F47EF5AA9D3BAEB53135379A99B20A87A4D5AA519`：1487原负向池实际查29，未查1458；698月华、1109七剑斩天山只作为新补查候选，与上面三项合成五项窄任务。16退出中15项继承原适用链，813夜→叶的M1已实施但M2归并仍需具体身份载荷，不冒16项均已退出。TP已裁负向不重复，不作全池第二次筛查。

称谓师徒57已[第三裁](../../data/nomenclature/discovery/r1-20261004-titles-relations.adjudication.md)，锁 `AC6A98E5A2DB5E4AF6E3B39652555840CA959B5F72DBA599BF9C36C6639AF9AA`，43限用、2撤挂、12保书内义；宇宙构件36已[第三裁](../../data/nomenclature/discovery/r1-20261004-cosmology-components.adjudication.md)，锁 `EEF5CEEDEE83F1CA661ED91D4E5994032ACDDFAE007E6376CBA563F2C6E800A1`，24限用、2撤挂、10不追加。道侣情爱义、赏赐对象、仙品声源、九转外丹和原术／仿法、六欲不同列法必须按裁定消费。

符幡57已[第三裁](../../data/nomenclature/discovery/r1-20261004-talisman-banner.adjudication.md)，锁 `4CBCC3B63BB02EF46C3B45F1D214B158C49C531FA3F2AC4FDDD462C092A41C3B`，46限保、1历史接口、10不追加；香火盟誓27已[第三裁](../../data/nomenclature/discovery/r1-20261004-incense-oath.adjudication.md)，锁 `71C9CF2DF309400E89BD67AEB38B93F86CA218314E669C9A131C183450C84879`，20限保、2撤挂、5不追加；阴阳五行40已[第三裁](../../data/nomenclature/discovery/r1-20261004-yinyang-elements.adjudication.md)，锁 `D66FCE36893276E1879D33F9055D5FD9539AF61765E6B1FB05D457E3663F5B9D`，38限保、2不追加。天罚殿敌我、血祭血源与幡魂、1621明确入族叙述、极阴极阳生成方向及手势未证须完整修正，不借外典替小说机制。

五小缺口已[第三裁](../../data/nomenclature/discovery/r1-20261004-five-local-gaps.adjudication.md)，锁 `13FA8C51A8E5C956C5C9610DFF4B9888E58EF8AB7CABE5C59640B0A909FFC6E4`：698／1109限用、1991修声源限用、2010撤类型史保魔构件、2025撤正向实践类比保排误。中段三项暂缓现已有限闭合，旧记录不倒改；原负向池两项转正向后1485成员、实际仍属负向的检查27，原未查1458，旧查29历史保留。后段[魂74](../../data/nomenclature/discovery/r1-20261004-late-soul.adjudication.md)锁 `1B3AC0B327E361945CCF0E8C96FC89FAB57DE3E610B01A9139F59B21033C7F73`，42限保／18撤挂／14不增；[修道气90](../../data/nomenclature/discovery/r1-20261004-late-cultivation.adjudication.md)锁 `1339F6FECD1CF56014988D58558014ACBFCA3BF01B2421110B709ECF0B81985F`，34限用／9撤挂／47不增。2707撤无证元神根、2253帆保字、三步撤统一内丹阶梯、道仙双修保道古构件等按裁稿消费。

兽形81已[第三裁](../../data/nomenclature/discovery/r1-20261004-beast-components.adjudication.md)，锁 `76E316A755C5A387933D2A6F47F693041E5D9D762E7563F00A7C4DFDF64F9BAC`：57有限保留、14限改保留、5撤挂、5不增。凤栾的栾不作鸾字，凤灵改按882五彩凤凰挡击／连指崩溃，真龙撤叶公好龙，天牛使者撤出使义泛化，2551感受及2571传说保强度。星数35也已[第三裁](../../data/nomenclature/discovery/r1-20261004-stars-spatial.adjudication.md)，锁 `73734739FA3B3BA0C28A3A1B0A12CB3048C655810A0B91B239F10EE978561C53`：25限用、7限改、3不增；2506为叙述转述古传非人物直言，2625沈括按语非统一星表，3143撤八卦泛挂换卦辞条，3224源为科技日报及小说摇光／源瑶光分存。两批C为 `01a10350-98b3-7423-afd4-01c092bf5210`／`01a10355-73d0-7d42-a430-219e7be982e9`，均与各P、主任务A不同；旧锁不回写。

宗教余62、后称谓74、社会制度83现已各完成P/C/A并原字节归档：[宗教裁稿](../../data/nomenclature/discovery/r1-20261004-religious-remaining.adjudication.md)锁 `D2F273263DDE244DCC92295BA28863798669F20A2447403B05F94E5B5D7A199A`，43限用／7辨义／3撤挂／9不增；[称谓裁稿](../../data/nomenclature/discovery/r1-20261004-late-titles.adjudication.md)锁 `30149AEEDD685F54AEBDA70DE74D6D4C8E72167D2F774A9C64CCF6E774FEE5A8`，52限保／3撤挂／19不增；[社会制度裁稿](../../data/nomenclature/discovery/r1-20261004-social-institutions.adjudication.md)锁 `E8F621C5CB08C17FA45814060BF8750EC7DAD865EEBC740A4DFA31B6986795FF`，48限保／7撤挂／28不增。三C真实ID依次为 `01a10368-6e69-78d2-98b0-f21753923b90`、`01a10368-6e77-7ce3-82e6-5733ce019edc`、`01a10368-6e6a-7bd0-84b1-2eaad2b85d21`，各与P及主任务A不同。宗教四大非四兽，无相源改卷17、战仙子整词、老祖非全开山；徐涛非世子、跨派师妹、令牌销毁条件方向和两诏区别须随投影，不能只搬计数。

神异64和丹体44亦已[第三裁](../../data/nomenclature/discovery/r1-20261004-mythic-remaining.adjudication.md)／[第三裁](../../data/nomenclature/discovery/r1-20261004-alchemy-body.adjudication.md)，锁分别 `D3FE1BF55E4318E75AA1402FC3E906F3DF4B96B6F9180B32117A2B710762B438`／`69568CFDC4467064542675466EA370E85676B85056DB4DA555BFCA969E1652E2`；C分别为 `01a10370-8bc0-7182-a5bd-f7b5f053b16d`／`01a10372-d293-7b92-95bc-fb5aa8a8d355`。神异29限保13限改6撤16不增，妖气两表现不并妖力、三种莫／魔海名分开、星虎兽只附近灭绝。丹体24有限外证9撤新增11不增／继承，祖窍二手定位不填三窍、金灵根实物不套资质、七夕只够两日指前段供给而非整次施术。P/C原锁均不改。

器法63与地理27均已完成P/C/A并归档：[器法裁稿](../../data/nomenclature/discovery/r1-20261004-artifacts-spells.adjudication.md)锁 `BA157E0E564127581F08CA886210C61592E02C16E9D6AE66C8652BAA67078D16`，28限保16限改4排误5撤挂10不增；[地理裁稿](../../data/nomenclature/discovery/r1-20261004-geographic-remaining.adjudication.md)锁 `8C8CDD3749B28F062F0180D11BB8C6515F2192BFDA7A39D1A51EE2B02C360504`，14限用1历史接口4同名排误6撤挂2不增。两C为 `01a10380-878e-7613-9395-c136b24a9139`／`01a10380-8795-7c41-9439-b3a8a43681e9`，均与P和主任务A不同。壶公原文壶非葫芦，翻天／番天只排误，六叶花第七次彩属预言；昆虚山受赠人为凌天候，练气士沿最新QS/Q，不能复活旧泛挂。器法／丹体承接相关10／8条TP，文学／地理承接10／3条TP，不重筛TP。

文学57已[第三裁](../../data/nomenclature/discovery/r1-20261004-literary-remaining.adjudication.md)，锁 `83337E672E7F20DDCD840DA170CF88E51C720F5CD9F1BF7AE2EC6C573D236BBC`；C为 `01a1038f-51f2-7da3-8106-96aea3707d00`，锁 `0A11A5442BCD84184FE6A83F54B7E75CFA5E193B8BE22AE591357CF5795F1BE4`。35限保、4辨义、5撤挂、13不增；江湖画轴3060恢复已有TP223庄子联系，阴月有晴／李族弓／不修道／水墨石／音本源撤弱挂，鱼体只用中文褐牙鲆实例、撤英文论文和迁眼论证。原负向14中实际查7，3060转正后13不增中查6、未查7，不倒改历史。

TP宗教魂魄28的P `01a10380-affe-75d1-bd25-e6f64fe95487` 已交[冻结稿](../../data/nomenclature/discovery/r1-20261004-tp-soul-religion-attachment.producer.md)，锁 `1C1F03DD18B1DDE867B58B1BE1D9C84BE319AD94DA2D9921A3CDE19662286FC4`；社会天地29及宋五德的P `01a10380-aff4-7761-b1e1-8b72c796a1d6` 已交[冻结稿](../../data/nomenclature/discovery/r1-20261004-tp-social-cosmos-attachment.producer.md)，锁 `CF822276211CED080671B6D216451417974DD18EF36BE519F49946CAB092C34C`。两批正交Astra C，社会稿中TP筛选A的短锁误写须依真实6EB579完整锁消费。必要字段／813→514投影的P仍在途。三已裁大批、十八已知新增及另外两组四批分别纯机械整理载荷，只拆源与行映射，不新增文学研究、分配正式ID或代签收据。任务状态和真实UUID以各job request／stdout为准，最多八临时helper，无新持久任务。每个新成员的外部适用仍须独立审查，M2未接受。

原排除池已用最小机械脚本按确切旧P/C/A投影到 `build/cli-construction/root-m2-bounded-exclusions-projection-20261004-b/projection.json`，锁 `4045553FAE0AB625E82BCC1CFB3749513577D5F548CA4168D8BA552665839239`，原字节重算一致。29原语义组、1485当前成员、27实际查漏及1458未逐项复查明确分开；698／1109转正向，3322沿后继不另查，3337按已裁1740P24接口。首次机械运行因未载旁文本锚而无输出退出，加入既有paratext索引后成功，未变文学结论。此为未接受载荷，不是正式PROJECT控制或任何旧任务签收；最终身份、当前条目和共享母词依赖仍按标准装配，正式表及底本未变。

最小技术适配已正式采用：P `01a102c7-f463-72f3-88fc-018d058ffd45`，独立C为主任务，[技术反审](../../data/governance/incidents/m2-bounded-review-20261004.counter-review.md)。48项定向测试独立复跑通过；旧C8CDA兼容证明原字节归档，新证明显式保留旧新两对技术P/C，仅更新现行政策承接，不重签M0/M1。实际当前输入探针valid，registry2283且内容不变；标准重建M0/M1 accepted、M1零错误警告，M2 in_progress（正式挂接0/3744）、M3 blocked。M2报告仍1936真实待办／失效项，不报整库全绿。[采用结果](../../build/cli-construction/root-m2-bounded-adoption-20261004-b/result.json)保留实际结果；本轮正式名物表、底本、patch及文学收据未改。

初筛边界遗漏已由有限继任补齐：候选items的3317是行数，最大ID为3337。原三段3297输入加尾20项才是3317。尾20后继P `01a102eb-9cfd-7e52-a92b-2c9d62d1ed19` 已交[冻结稿](../../data/nomenclature/discovery/r1-20261004-items-3318-3337-external-screening.successor.md)，锁 `CD3028BBFEA9B929579B3DA9BE27C3778C60F7B809BE809EC3B25020100805B0`；原稿4551D8及JSON2EF432保持，前任务超时不改成功。唯一状态差分3322瞒天丹转当前无需另查，尾段为12补查／1复用／7无需额外，旧词族仅有限复用而非研究完成。无需重跑前3297或N0。真正新增对象仍须进入最终输入，不被固定3744分母遗漏。

三社会语式已裁载荷做了纯机械预投影：[装配输入](../../data/nomenclature/discovery/r1-20261004-three-social-idioms.assembly-input.json)锁 `4E2898D6192017047C45E8113C167084AA3E06F273A1DE4D52354369B5AB5C55`，独占保留NOM-003338—003340、ZHOR-007199—007207，其他装配不能重用。输出只在 `build/cli-construction/root-m2-three-social-projection-20261004-b/`，3条目9主张2来源仍为待受控接收状态，未伪造收据。19关键锚中18未变，979P38为已接受M1“风乱星→凤栾星”邻段变更，明确承接而不冒全未变；三词首锚不变。正式装配仍须标准路径和确切主体／收据映射，旧文学链不重签。

五组音义／字形已闭合文学审链并原字节归档：[第三裁](../../data/nomenclature/discovery/r1-20261004-five-character-relations.adjudication.md) `FE84CA09CAEE11B9CF07C20BAA1606B6A630BDE1128A267CA4FC0408DBBC1B23`，A为 `01a102c4-dfea-7350-a665-db509f9a38ef`；P为主任务，C为 `01a10288-7100-7940-8edc-13db6b9f5aa1`，三者互异。TP-305／363／381／409／423均限域可采，381仅增“变数 biàn shù”S16直接补证及裁稿所列确切句，其余四组零改义；无十五字逐字另建N1。尚待正式挂接，不扩大为NOM-001218／001385整案或M2通过。

正式采用依据：原技术P `01a1025c-a70c-7f31-aa60-c53501b5691a` 因模型容量失败，未交冻结稿，失败原件保留；主任务在独占候选接管已产代码，补已知硬错误并承担新生产责任。独立技术C `01a1029d-848b-7b31-a4a1-69e414e894aa` 全读确切组合、复跑36测试，并在5189个实际输入的隔离副本验证标准入口；[反审](../../data/governance/incidents/m2-external-route-20261004.counter-review.md)锁 `3EB661B0437B7A8668E6BB8E5A1F9D844622E0AD711D4560EEC07206CE33AE91`。主线14文件按该组合受控采用，采用后复验一致；[实施记录](../../build/cli-construction/root-m2-route-adoption-20261004-a/adoption-result.json)保留全部文件锁及原件回退副本。底本、补丁、gate、2283条收据、M1结果、旧M2快照与名物表均原字节不变。M0仅核确切操作承接，沿原文学P/C/A，不新建M0文学批准层或重签M1。

现行版本为 `zh-nomenclature-external-screening-final-v2`／`nomenclature-input-dispositions-v2`；活跃manifest为 `zh-external-screening-v2`，两个中文完成标志均false。既有3317条目＋427TP合为3744个已锁输入；真实新增仍随最终PROJECT纳入，不能被这一机械分母遗漏。当前 `input-dispositions.json` 保留真实待装配状态，不以生产稿代正式接受；计数0不是既有文学成果归零。继续文学工作时消费下列冻结材料及真实审裁状态，完成必要外证与挂接后走同一标准v2路径，不再恢复旧N0配额。每次依赖材料变更后先运行标准QA重建，不以缓存展示代替接受。M4/TP5及翻译仍未授权。

2026-10-03接续记录（技术状态由上方10-04正式采用更新）：当时分层文档已修订，新验收路径尚在隔离候选中；既有正式／修复候选合并输入为3,317个稳定条目ID，另有427条TP材料及尚未编号的已知新增，正在逐项筛选书外需要；这不是3,317项新研究配额。旧N0章节复审不再接续，未完成的旧义务不改记完成。M2仍未接受、M3仍未开启。

已就绪的新文学成果：鬼域等五项与火毒等五项均已完成真实P/C/A并原字节归档；风之规则、海之巨人、清水所传吞噬三项亦已裁处。昆虚受限短形返工已终裁，采用960P34首锚与C的完整限义notes，835旧星域短形和909全称首锚分别保留。七项语式由第三任务 `01a1026b-4562-7352-ada4-fdc7ab67ba9c` 完成裁定：五项采用、两项限改，只收束未证年代判断及更正“遇宝山而空手回”为七字，全部实质义界保留，无改义返工；A锁 `66277DF463C0977EBEABD804F495D97D8D35E079BC1C56220FB66062E7542032`。这些是有界可采用结论，尚不是正式M2整阶段通过。九组较早已裁材料仍待挂接；一次临时装配支持超时、没有完整交付，不计完成，也不影响原裁稿效力。上述原件在 `data/nomenclature/discovery/` 对应 `r1-20261003-` 前缀下，实际身份及锁以原稿和本次CLI记录为准。

2026-10-04接续：旧稿十一项实际新发现已完成[独立反审](../../data/nomenclature/discovery/r1-20261003-eleven-found-cultural-inputs.counter-review.md)及[第三裁](../../data/nomenclature/discovery/r1-20261003-eleven-found-cultural-inputs.adjudication.md)，九项采用、两项限改，无实质返工。C为 `01a10273-4dfc-7061-bbf3-6666f4e45d76`，A为 `01a10280-d839-70d2-bf1e-8dddb3b4b5b0`，A锁 `886CB3ED29B7E24988717D835F1D9D39E76E4C1E62FB6EA670E0C88E5145B4EF`；后继须采用雕虫小技的人名消歧句及《庄子》实际固定版11117688的资格说明，旧锁不回写，不接续原十二章N0义务。另有 [TP当前定本消费说明](../../data/nomenclature/discovery/r1-20261003-tp-current-source-consumption.producer.md)：承接AF047→D758的已接受30段M1变化，TP-228在当前引用中使用已校“战星野”，保原TP字形史及人物推断限制；作为整体PROJECT组合证据随两份筛选反审，不新增TP批准层。技术反审已在现有临时容量内接续，须等待生产稿冻结后检查新旧正式交接可达性、AF047源版本、有限研究结案及文学论证不受固定文本槽支配。

427条TP的书外需求筛选生产已全部冻结并原字节归档：[001—213](../../data/nomenclature/discovery/r1-20261004-tp-001-213-external-screening.producer.md)为42继承／78補查／93无需追加，[214—427](../../data/nomenclature/discovery/r1-20261003-tp-214-427-external-screening.producer.md)为34继承／49补查／131保留；两份均已转独立反审。这是全输入需求分流，不是127条必建N1，也不是M2研究完成率；已足词族可共享，真缺口再补。既有条目1101—2200间实际1091个ID的[筛选生产](../../data/nomenclature/discovery/r1-20261004-items-1101-2200-external-screening.producer.md)亦已冻结并交反审，缺号不凑配额，1169按旧裁保留独立owner。另补[五组音义／字形中文生产](../../data/nomenclature/discovery/r1-20261004-five-character-relations.producer.md)并交反审，限TP305／363／381／409／423的具体双关、音差及文字意象，不重做TP书内准备。正式表、M2快照与整阶段状态尚未据这些生产／裁稿改变。

本节为日常派工入口；下文保留的 9 月文学断点按实际对象查阅，不把整页历史、研究聊天或旧调度说明塞进每份 CLI 上下文。

在途收稿补记：后段实际1107项的[筛选生产](../../data/nomenclature/discovery/r1-20261004-items-2201-3317-external-screening.producer.md)已由 `01a10261-31d0-7240-9837-eafa4bb99881` 冻结归档，尚待独立反审／裁定；不为本轮技术停点续派。五组音义／字形的[反审](../../data/nomenclature/discovery/r1-20261004-five-character-relations.counter-review.md)已由 `01a10288-7100-7940-8edc-13db6b9f5aa1` 冻结，锁 `3B8C615388C35D658E42C30CEE3AFBAB4F7DF1B535853B5776C11006D38ED493`，五组建议可用、TP381增“变数”词级读音补证；待第三裁，不自动接受。

TP两份筛选反审也已原字节归档：[001—213](../../data/nomenclature/discovery/r1-20261004-tp-001-213-external-screening.counter-review.md)，C `01a10286-aac7-7943-9a97-f51c2b2b4fe4`，锁 `33B891D29011096E474E802A78E3211CAC81A799DA98EB983CDE48DD59621E1F`；[214—427](../../data/nomenclature/discovery/r1-20261004-tp-214-427-external-screening.counter-review.md)，C `01a10280-d88d-7f41-ba04-b62e9a50873d`，锁 `45EE6381A32B9BBB6855D8FE7E8C95587F3D65D82E1F0FCC71B42167BB044A1D`。保各自限改／补证意见，均待裁，不因归档自动通过。中段1091项的C `01a10288-7111-7542-9514-747ba076a922` 于00:42因模型容量失败、未有完成反审，原P仍完整保留，未自动重启。首段条目筛选P仍在原临时job收尾；不得仅因存在screening.md就冒作冻结完成。

### 覆盖与桥接

- **TP 是已完成的书内准备层。** 专用任务交付为 [427 条材料 v2](../research/translation-preparation/tp4-materials-v2.md)、[最终报告](../research/translation-preparation/tp4-outcome-v2-20261003.md)及 `build/translation-preparation/tp4-v2/materials-v2.json`。TP3已覆盖全部2,079正文源并核实保留材料；其实际独立核查和八案演练的限制照存，不外推零遗漏或英译收益，也不拿这些限制要求另做全书N0或TP验收。直接继承书内判断、证据及使用边界，具体新冲突才局部补核。
- **M2 筛选并挂接书外联系。** 输入是既有条目与TP材料，不是从第一章重新建库。逐项或按有据词族判明所需宗教、历史、文学、民俗、现代和网络类型背景，已有充分研究直接复用，真实不足才补查。意象和语式即使不是专名也可能需要文化依据；无需额外书外研究的保留明确理由，既不强造典源，也不一律以虚构／透明免查。交付为中文依据、本书采用义及限制、所挂接条目／TP判断和出处。无需英语候选，不重做书内准备。
- **全输入处置，不重复文学验收。** 427材料和568来源处置的内部映射已核完整；535保留、33普通不重新升格。现阶段要完成的是既有条目＋TP的书外需求分流，不能把表层命中当已接受，也不能把未命中一律当新漏项。同一材料可同时服务M2文化判断及M4/M5声音／意象；对定名有影响的中文限制随M2交M3。不含书外需求的翻译提示保持TP入口即可，不要求提前完成后阶段。承接可在现有词族档案／包控制中成组说明，不新建427张卡、独立收据或一轮TP复审。
- **M2 完成口径。** 全池初筛结束并有去向；入选问题完成有限研究，拟采用外源结论全部独立审核、裁定并挂接。未入选池完成风险及少量查漏即可，记录真实审查范围和剩余盲区，不伪称逐项独立通过，也不为仍可能找到次要出处拖延。具体错误和实际影响释义／命名的问题局部处理，不重开全池。既有3317条目＋427TP为当前锁定输入，已知实际新增保义纳入，但不继续章节式发现无限扩池。旧N0、历史修复账及完整人物器物史不作配额；清退不改记完成。
- **M1 与版本。** 先确认当前中文定本与 TP 研究快照的对应；已裁 M1 修复及必要锁迁移可与 M2 并行。TP 的 `source_read.py` 读取固定研究快照，不自动跟随正式修订；正式工作使用当前定本与其锚点，受影响材料作局部迁移，不能拿旧快照冒充新文本。锁更新不是文学重读，真实内容变化也不能仅换 hash 略过。
- **M3 全对象、全用法。** M1/M2 各自通过后，按词族连续完成 N2→N3→N4，全部 active 对象和实际称名用法均须适配检查及独立审理，不只回代代表例。同义同用的重复可共享论证，不逐次复制案卷；漏形、错并、源疑回 M1/M2 局部处理。全集划分负责无漏、无重领，程序定位不代替词义判断，不把“已检中的集合”当作排除未知漏形的证明。

### CLI 分工与简洁输入

- **单一统筹，滚动接续。** 主任务 Astra/xhigh，最多8个临时辅助（CLI跨调用合计，原生辅助也占用）。M2初筛和外源研究明确使用 `gpt-6-luna`／`max`；拟采用关联审核使用 `gpt-6-astra`／`xhigh`。有足够就绪工作时优先4研究＋4审核，初筛缺口可占研究席；随真实积压调整，不要求重做已完成初筛，也不为满员制造任务。主任务承担最终批次裁定；若自己参与该结论生产或反审，另用一个不同真实任务裁定，不自审自裁。纯机械检查用现有工具，无常设旧N0、负向全审或新治理席；M3沿既有独立阶段方案。
- **交稿即流转，不互相打断。** 每份完整稿独立交核，不等整组；反审积压就把下一空位转给反审，已审稿积压就加强裁定／合并准备。旧N0在途稿到安全点保全，有用新发现纳入输入，原提示／锁稿不追改；下一份不得继续铺开章节复审。书外研究、具体冲突补核及有效审裁照常接续，释放席转入这些职责，不为满员制造任务。辅助不得互投 prompt、再派生、另建常驻侧栏任务、邮箱、服务、定时器或项目配置。主任务承担最终取舍和正式单写入，辅助交可直接采用的短结论与必要差异，不把所有逐句修补转回主任务。
- **短输入、单一主交付。** 只交代本份职责、适量可及时完成的输入／语义词族、源版本、必要旧结论、文学问题和完成条件，不再将千项去向及全部旧研究捆成一份全审长任务。研究交可读结论、证据和必要改动；审核交拟采用关联的判断及可落实修正，负向查漏写实际范围。默认不要求每位任务手写多表、镜像JSON及重复说明，不捆绑全局迁移。稿件冻结即可流转；机械装配另由既有工具承接。只读相关材料，不灌入整页历史或全池；必要原文／来源仍核实，可自主取证。
- **独立审核与裁定。** Astra核确切锁稿中全部拟采用关联：来源是否支持、是否适配本书、是否值得作为翻译上下文、限制是否保留；已有可信核验可明确继承。未入选池仅风险及少量查漏，发现系统性问题只扩对应类别，不以抽查冒称全池实审。第三真实任务读锁定生产／审核链，明确批次接受边界；主任务不重复逐条搜来源。实质改义局部补审，未变部分继承。M3的全对象独立审核不因M2负向查漏政策而收缩。
- **合并是装配，不是第四审。** 主任务受控单写入；可让现有辅助用工具把已审裁结论投影为所需正式行、锁和收据，核身份、版本、锚点、全集及差异保义，不再派一轮同范围文学研究。若投影需新增释义或改动条件，先局部回原职责审理，不能由整理者静默裁断。只处理当前新路线确实需要的版本与依赖迁移，不塞进每份词族研究；旧 N0 全量恢复的兼容工程不再要求继续收尾。正式接受前所需结构、有效链与检查必须齐全，未装配不冒充已接受，也不阻塞其他独立文学稿交审。
- **版本变动按影响接续。** 启动时的具体派工保存在该 job 的 prompt.txt。规则说明或包装变化不自动使文学结论失效；说明实际差异，沿用未受影响的证据，不改旧锁。原文、证据或结论实变则局部补审；现有依赖锁的合法迁移仍须完成，不能只换 hash 或豁免失败。新用户暂停／权限边界立即生效，不受旧提示保护。超时或退出失败时保留真实状态；已有完整草稿可另行冻结并独立审理，不自动重跑、不伪报该次成功。
- **约束只保文学用途。** 研究者可知全书并记录后文，披露边界只约束当地拟用措辞；允许有据的局部意图、反讽和文学解释。不得消灭原作歧义或把人物话升成旁白事实，不为“零未决”、最早出处、完整生平／器物史而无限扩查。材料不得因凑字数削掉条件；同族充分证据共享，深度服从实际译名风险。禁止的是《仙逆》既有英译及小说平台目录，不是 M3 合格的专业英文文献和术语参考；M1/M2 仍先完成不依赖英文候选的中文判断。
- **执行入口。** 复用 `scripts/research/translation-preparation/cli_parallel.py --workflow construction`；每次独占 `build/cli-construction/<run>/`，短提示置于 `data/cli-construction/` 或 `build/cli-construction/`。显式选模型；默认 Luna/max、Sol/Astra/xhigh，可按职责调 effort。单次及跨调用上限均为 8，后者由主任务负责，不是已建全局队列。入口默认预览，明确执行才调用；无自动重试或覆盖。
- **权限与正式接受。** 沿用本次授权的调用级 full access、无需交互审批、实时网页查证和现有 ChatGPT 登录，不改全机配置、不接独立 API 或购买额度。full access 是技术能力，不是保护文件的硬隔离；辅助仅在自己 job 写稿，不改基线、正式表、补丁、收据、gate 或锁稿，不发布。真实 `thread.started` UUID 直接保留，owner 不代签。主任务按既有流程将完成稿受控归档到正式 docs/data 并建立所需三任务链；build 中成功退出不等于 accepted。各步骤保留实际版本、原文锚点、来源和必要完整性，不为附属统计差异反复堵交稿。

只在现有阶段说明报告输入需求处置、需书外研究对象的审裁完成度、已裁待挂接及真实争点；分母来自当前输入及筛选结果，不用章节位置、旧修复记录数、文件数或八案通过率冒充M2进度。规则和验收实现的迁移不自动接受M2；历史门槛不能反过来制造新N0重读。M3完成后安全停止，不启动M4/TP5。

## 2026-10-03 恢复施工实况

下列进展接替旧暂停断点的同对象状态，未列对象沿旧有效链与现行边界办理。M1最终30段组合已完成正式合并、现行责任链与独立检查；以下M2局部成果仍不能作为M2整体通过声明。本轮未新增M2局部晋升入口，也未把整个M2完工作为前置。合并只保义装配，不是第四审；历史29段包不回写，新组合同时纳入1024留疑和1029校字。M2/M3整体仍未完成，翻译未启动。

- 三社会惯语已由新 CLI 任务 `01a1012c-710c-72e2-8fe3-efebbfe8ef65` 完成[第三裁](../../data/nomenclature/discovery/r1-20261003-three-social-idioms.adjudication.md)，SHA256 `2FEFABB459F03949807F653480AE70B449BA00F08DD2790551277D66B11777BF`。限定接受三 N1、七字段、九 claim、两 source 候选及不增 forms 决定；保留十 forms 整体锁与本组三项空子集的区别。已按原字节归档，正式 subject／收据装配尚未完成。
- 神奴、太古之民、塔族、孙善、焦不离孟的[五项新 N1 生产稿](../../data/nomenclature/discovery/r1-20261003-five-n1.producer.md)、[独立反审](../../data/nomenclature/discovery/r1-20261003-five-n1.counter-review.md)及[第三裁](../../data/nomenclature/discovery/r1-20261003-five-n1.adjudication.md)已按原字节归档；P／C／A 实际 UUID 为 `01a1012c-7159-7d90-98b3-7f92a52511bc`／`01a10140-66df-7d60-b671-76e40c4581a6`／`01a10159-ef16-7e51-a7da-2bd3c5d11c2f`。五完整 N1 限定接受，采用裁定的两段精确补充；17主张中16可用，武崙学校页及其成套形式主张仅辅助，不列合格上游。孙善最低姓名结论不关闭998赵／孙源问。正式 subject／收据装配未实施。
- 仙酒的[中文文化补充](../../data/nomenclature/discovery/r1-20261003-wine-cultural-addendum.producer.md)已由不同任务完成[反审](../../data/nomenclature/discovery/r1-20261003-wine-cultural-addendum.counter-review.md)与[第三裁](../../data/nomenclature/discovery/r1-20261003-wine-cultural-addendum.adjudication.md)。P 为主任务，C 为 `01a1013d-b072-7c43-80a9-cdc6064f7550`，A 为 `01a10148-0429-79f2-8a33-563fa408fd42`；只接受三文化 claim、一字段及两 notes 镜像补充，旧本地判断继承。相邻词族不当直接典源，980 不升修为保留司徒南声源，未批准长生药性或完整酒史；正式装配未实施。
- TP 全量交接的[机械检查](../../build/cli-construction/resume-luna-20261003-a/job-01/handoff-check.md)确认 427 材料与 568 来源处置无悬空映射，535 保留、33 普通；当前定本与 TP 固定快照均为 AF04770D…FA9A46。精确词串命中只是定位，未命中的 TP 表达须在现有 N0/N1 全量工作中判定是否已承接，非名物材料留后阶段，不另建卡库。正式改文后仍须局部迁移。
- 伉俪、心旷神恬、有所为有所不为、君子不立危墙之下的[生产稿](../../data/nomenclature/discovery/r1-20261003-return-culture-four.producer.md)、[反审](../../data/nomenclature/discovery/r1-20261003-return-culture-four.counter-review.md)及[第三裁](../../data/nomenclature/discovery/r1-20261003-return-culture-four.adjudication.md)已闭合，P／C／A 为 `01a10130-4e55-7763-bb13-edebb8fc83ea`／`01a10148-2c04-7372-b60d-64d81518d3dd`／`01a10159-ef17-7a13-af63-a0ddad853f2d`。四完整 N1、18主张、12来源及8字段采用裁定限定版本：兼容984P67曾“说出”的声源，与孟子近句仅作形式比较，不称已证作者改写路径。新增984P67锚属C提出、A核实，不能倒填P实读；正式装配未实施。
- 1007–1018的[完整后继生产](../../data/nomenclature/discovery/r1-20261003-n0-1007-1018-rework.producer.md)、[独立反审](../../data/nomenclature/discovery/r1-20261003-n0-1007-1018-rework.counter-review.md)及[第三裁](../../data/nomenclature/discovery/r1-20261003-n0-1007-1018-rework.adjudication.md)已完成。P／C／A为 `01a1015b-96e0-79d0-8d85-81d78d5cbe49`／`01a1017e-6844-7e43-94d6-f46997291cd7`／`01a10198-d08a-7d90-988a-f483d0c13600`。A锁 `D77E6B80BFF33D01BAB643C55DD2C3C82CCB4B84BBCA35756035DE04D903C719`，采用十二完整范围、38旧项最低继承界、39称形／用法及全部有限附件，无新文学返工；停止祖先圣符确定form投影，未决关系不冒称解决。A差分仅更新1008保不祥结案、1009气馁→其内已裁待实施两处消费，旧P/C不回写；不代表38完整N1通过，正式装配仍待完成。
- 995–1006十范围返工P原job超时状态保持，完整JSON已由新[反审](../../data/nomenclature/discovery/r1-20261003-n0-995-1006-ten.counter-review.md)及[第三裁](../../data/nomenclature/discovery/r1-20261003-n0-995-1006-ten.adjudication.md)审理。P／C／A为 `01a1012c-716b-76d0-a1b3-a950631a3e81`／`01a1014c-9e2a-75f3-940b-b5d0bc2639ac`／`01a10163-04c5-7012-bd63-d63243a44650`。七原行直接可用，995／997补道则及灵兽、1004地狱首锚前迁60P5，并按裁定差分同步后，十完整范围的有效组合限定接受；不是原P十行原样通过。有效27候选仍仅N0，含描述先现，非27个必建NOM；1001／1003旧接受继承，正式装配未实施。
- 七组25段修复与六问新增4段，已由主任务受控合入 `build/staging/m1-source-merge-20261003-a/`，原370补丁记录完整保留，候选399记录、19新增问题。六问[机械准备](../../build/cli-construction/resume-m0-six-technical-20261003-a/job-02/merge-preparation.md)核29实变段及120668未变段、全部ID／底本锚／结构保全。M0有限兼容由P `01a1017f-e36b-7c82-a6ee-9a9871f963f4`、[独立技术C](../../build/cli-construction/resume-m0-six-technical-20261003-a/job-01/technical-review.md) `01a1019f-c750-7ed1-97ae-75a6e64606c6` 核实，47测试通过；主任务仅在共享候选采用四文件，标准build成功，critical为 `35F024FBF4BE06768A0AB8982E62BD2B9B78265DDE7B99D95F74680E78EB4B99`。182批[机械承接P](../../build/cli-construction/resume-m1-dependency-two-counter-20261003-a/job-02/producer.md) `01a101be-2d5a-7551-8a6d-35d71ad08425` 已完整冻结：182实际P载荷、2093范围、旧链／前态／29版映射及current-manifest guard，27针对性测试通过；无C/A签名、无新正式收据。主任务逐件核769个冻结文件无漂移，P稿锁 `0EA9871A61089167F1DB8314C29188F0C804EF2570B54554911640DB6B6B3102`。这些均为生产及技术证据，不是新阶段接受。
- **最终M1组合已正式接受。** P `01a101dc-83b5-7a00-baff-6673b965334a`、C `01a101f2-84d8-7272-a48e-114c166c78eb`、A `01a10207-2a53-7760-bf4d-271cf4a71d61` 三个真实任务分别完整交稿；[反审](../../data/alignment/carryover/r1-source-merge-30-20261003/counter-review.md)及[裁定](../../data/alignment/carryover/r1-source-merge-30-20261003/adjudication.md)原字节归档，C锁 `BC9EB867B841296969720C14CA736B1852095B93EF687DD9A60D8EF54887DB05`，A锁 `74D24C0B76A1A9E48244DF395068221B5C228AD797C92C4374A4D63194E745CA`。主任务核P／C／A冻结项2934／197／192无漂移，采用A全部限定及两项机械条件：V12派生字数635601、确切E595程序与已核配套。546条旧活跃M1收据仅变status／notes，42条原历史stale不复活；新增546条真实P／C／A收据，registry共2283条。标准m1-assemble在独立副本组装后通过build，原字节受控写入主线后正式build与M1 QA复验通过，五项M1锁已刷新。正式critical为 `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`，2093范围／182批完整通过，2036 approved／57 unresolvable；原29结果不变，新增1029校字及1024保字留疑生效。六问尾注改历史时态，899旧“当前不实施”按A明确仅描述原提案阶段，旧锁不回写。实施清单、原文件回退副本及结果在 `build/cli-construction/root-m1-merge-20261003-a/`；该文件集替换支持进程内失败回退，不冒称断电级原子性。旧25／29段候选继续只作各自历史。
- 主任务另在 `root-m0-m1-integration-20261003-a` 隔离副本复测组合pipeline `E595B2597F182D6238DCBD3DA540C9103BD518CED93F0D488A37FCCCA046BAD3`：M0兼容18新＋29旧测试通过，M1原21＋guard新6测试通过，共74项。M1测试首启因隔离副本未含原测试模块而导入失败，补齐该未改模块后27项通过；没有改测试断言。此为针对性技术检查，非最终组合稿C/A或整项目QA。
- 六处新增M1问题的[生产稿](../../data/nomenclature/discovery/r1-20261003-six-source-questions.producer.md)、[反审](../../data/nomenclature/discovery/r1-20261003-six-source-questions.counter-review.md)及[第三裁](../../data/nomenclature/discovery/r1-20261003-six-source-questions.adjudication.md)原字节保持。其四项修复与两项保字留疑已通过上述最终M1组合正式落地，无新文学返工。998本锚已赵→孙，后继孙善研究可以消费这一确切源修订，但其他同形用例及M2整项接受不随之自动裁定；旧五N1锁稿不回写。1006题头、1008不祥及其声源／拟校强弱限制保持；147既有栗字补丁不冒作底本另一见证。
- [道观、九霄、云霄、仙鹤四完整N1](../../data/nomenclature/discovery/r1-20261003-sky-temple-crane-four.producer.md)由主任务生产；C `01a10174-8a61-72d0-a0be-2c162902602b` 与A `01a10182-d4a5-7790-a53a-49ed8fb464d0` 已完成。[第三裁](../../data/nomenclature/discovery/r1-20261003-sky-temple-crane-four.adjudication.md)锁 `2A2A9EE844AE7F1CBDDFE4742D8EDA519C83F81ECF80224AD6B564D9645377B7`，限定接受四N1、九主张、六来源及两处精确修订：268另一大汉嘲笑复述；841九鹤妖气与species路由限度。继承TP-163的声源与用词限制，不回写P/C历史，不当鹤唳与仙鹤异名；正式装配尚未实施。
- [羊脂、黄袍两完整N1](../../data/nomenclature/discovery/r1-20261003-jade-robe-two.producer.md)由主任务生产，C `01a10187-4491-7291-95ef-e5bfb37f9263` 与A `01a10198-d08a-7ce2-be65-5d7258ba2345` 已完成。[第三裁](../../data/nomenclature/discovery/r1-20261003-jade-robe-two.adjudication.md)锁 `BD12421D4AEFCFF434A86FEC6AC2AAF99D1075E13E0DC59B478E3950E297DAE4`，采用两对象／四主张／四来源及C两处修订，无返工。保TP-195白玉瓶不并、TP-162梦道观照、TP-103两声源；不补羊脂玉正式名、不将黄袍一律皇袍化。两差分虚拟组合锁 `2518BF42D85666077EEB881B46DC2E8D0E39D7CBBB3484CAB6CF2F0423EA66E2`，仍须带A限义消费；正式装配未完成。
- 九项文化N1的P/C/A均已完成归档。四语式[第三裁](../../data/nomenclature/discovery/r1-20261003-cultural-maxims-four.adjudication.md) A `01a101ad-f44d-7001-8634-63adf423b5b9`，锁 `BF6A862F9FFCCB866747E1F91CB7F0E44B343A839211C64A38B0494AF721861E`，采用四项及C三组四处改文；[炼气士／吐纳／道则第三裁](../../data/nomenclature/discovery/r1-20261003-cultivation-three.adjudication.md) A `01a101ad-f432-7143-a785-bab24211f74e`，锁 `E9AEE448029E758B2A14D4626D372022970B1A208E56E62337D41C8B5B709938`，采用三项六主张并撤旧凝气／天道同版链担保；[地狱／灵兽第三裁](../../data/nomenclature/discovery/r1-20261003-hell-beast-two.adjudication.md) A `01a101ad-f439-7111-a70f-7648cac2619c`，锁 `E7BC2E34A276241AF9DEA23F3C57303F9AFD41EE61E4B27A9A14659D8702D838`，采用两项及地狱角色推理、修罗／九幽来源拆分、灵兽转录资格三类修订。各P/C真实UUID见对应A锁稿，未倒署补核；全部无必要文学返工，非正式整阶段通过。
- 主任务1019–1030的[独立N0反审](../../data/nomenclature/discovery/r1-20261003-n0-1019-1030.counter-review.md)与A `01a101b8-401b-71b2-9e2d-209847e50ac5` 的[第三裁](../../data/nomenclature/discovery/r1-20261003-n0-1019-1030.adjudication.md)已完成。C锁 `F1715A9E306416D0A1341E24B4262B87097DA558DC46BA2569FD4A402E739822`，A锁 `6EDADDAF5E9CA8A866771498E6B1436010E6CE8118545CC4182D428D395F544E`。十二范围逐项裁处、十新N0候选与四旧N1有限纠偏有界采用；909“昆虚”当地短指成立，但新FORM首锚须局部返工，重点960／1024／1026已有短窗，不能将1026P20直接填首次，也不扩完整国史。A纠正TP-196误引及TP-201不独立支持海巨人称名；其余未变判断按唯一组合继承。未宣称完整批或四完整N1正式通过。
- 1024朱雀圣祖／1029铁建的[两问原链](../../data/nomenclature/discovery/r1-20261003-two-source-questions.adjudication.md)保持原锁 `FAA830CEF25EA1E1FD28B3FD5BE5FDDFC1346C52F8F91EC2D33C93D6078C87BD`。两疑现已通过最终30段组合正式登记／实施：圣祖保字留疑，不认证始祖／非始祖或稳定别名；铁建仅本行一次校剑，不合朱雀墓剑、不改相邻“那了”。“愧对先祖”不能独证非开宗者。没有新增人物／器物史欠账，冻结29段批及两问P/C/A不回写。
- 上一组十二N0已裁候选中，[鬼域／森罗地狱／混沌天地义／仙境／魔域](../../data/nomenclature/discovery/r1-20261003-realm-culture-five.producer.md)的中文N1生产 `01a101b8-681a-7922-87a4-d658a9d2774e`，[火毒／大鹏／千斤坠／善男信女／仙风道骨](../../data/nomenclature/discovery/r1-20261003-idiom-culture-five.producer.md)生产 `01a101b8-681a-7e00-98d2-fedc172c5142`均已完整交稿并原字节归档。两稿锁分别 `6FA43A844B108C8F191A465EA14F62D5090B190348F3A3696774DE34A8006FA2`、`38E3909D1CE8A6AA1F90C880B4A73934E6301ADE53FC6FF67103566252CB35BC`；十完整生产结论待独立C/A，不是正式接受。本轮先收口M1，不续扩研究。
- 正式落稿能力边界：现有 captured M2 repair 路径要求全量有效N0/N1、新PROJECT链及完整新快照，没有可据当前合同调用的局部正式晋升。本轮已按“先完成M1，M2保留已裁待晋升”收口，未绕过合同写M2正式表、未强做整个M2、未新增局部入口。已裁成熟M2档案完整保留，十项新文化生产仍待C/A。旧M2快照、事故与名物表字节不变；最终定本下M2真实诊断为2227项失效／未完条件，投影 `CAEA96D9E89FF59AA8711E92784E9020B5B04267344D29AF5A34B04824C6CC18`。严格termbase另报“夜无忧”旧首锚过时，未默改英语词条。旧事故恢复入口仍拒绝本次新源／新链，不将有限M0操作性兼容冒作M2恢复或阶段接受；未来装配须明确承接这些实际变更，但本轮不预建新兼容层。M2范围缺口与装配缺口分别保留，不冒称M2/M3完成。
- 正式落稿后整库回归运行241项，结果为12处failure、2处error，**不是全套通过**。全部未通过记录在旧M2恢复测试及termbase三项：前者仍用固定1737行边界，拒绝新2283行registry／新M1锁；后者均命中“夜无忧”旧首锚。不能放松这些检查或私改名物表来造绿。M1原21项与current-manifest guard六项在该次正式回归中全部通过，M1五锁绑定检查亦通过。落稿前的235项为7处failure、1处error，旧schema兼容／旧M1锁及一条过时身份报错文字已分别处理；完整前后日志位于上述主任务实施目录。M1正式QA独立为有效、完整、零错误，M2仍未接受。
- 用户明确授权限定修复旧档案的当前用户读取权限。三批累计修复1209个明确受阻文件及一个目录的读取／遍历权限，未改所有者、写权限或文件内容；前后 SHA256 逐件相同。范围仅为已发现的旧档案、现有收据引用、候选修复档案及既有机械投影文件，不向整库递归授权。2444个去重入口复测无读取拒绝。操作记录保留在 `build/cli-construction/repair-scoped-read-20261003*.result.json`；旧审稿如实记载的当时权限失败保持原样，权限恢复不是文学接受。

## 2026-10-03 接入验证（非文学验收）

- `tests.test_cli_parallel` 与 `tests.test_codex_governance` 共 28 项定向测试通过；覆盖短入口截取、1/5/8 路预览、独立失败、不覆盖旧稿、权限参数及真实 UUID 三任务链。这不是完整项目 QA 或文学接受。
- 实机已验证原文工具、真实身份、独占目录写稿、实时搜索及网页正文读取，见[原文／写稿检查](../../build/cli-construction/access-probe-20261003-a/job-01/capability-check.txt)与[Sol/xhigh 网页检查](../../build/cli-construction/web-probe-20261003-a/job-01/web-check.txt)。ctext 打开曾返回 403，未冒充正文可读；换用公开维基文库页面成功，不绕过站点限制。这两次能力检查不计任何文学覆盖。
- 本机 Python 为 `[historical staging]/nlp-py313/Scripts/python.exe`；本次验证的 CLI 为 `[local-profile]/AppData/Local/OpenAI/Codex/bin/8aaf1547b825b104/codex.exe`，版本 `0.160.0`。启动仍显式传 `--exe`、真实 `--owner`、`--workflow construction`、模型、短提示及独占输出；预览核对后加 `--execute`。应用更新后重新确认可执行文件位置，不复用失效旧路径。
- 交接前原文基线、正式补丁／gate、收据、名词 items/forms 及两份 TP 最终锁稿与本次修改前一致；没有创建 `.codex/config.toml`。此后正式修改由已恢复的施工主任务沿既有受控流程办理。

## 2026-09-20 文学断点（按对象继承）

## 旧执行边界记录

本节及后文记录此前的职责清退与未决历史。现行分层只以上方“当前执行入口”为准；旧N0全量修复、R1/R2配额及旧恢复工具限制不再决定当前M2待办，也不因退出当前职责而被标记为已完成。

2026-09-20 用户要求剪除、清退过重书内消歧。按[收敛后的名词考据工作流](nomenclature-research.md)执行：保留 N0 全文盘点、精确词形锚、必要本书义／同指／姓名结构与使用限制；N1 以道教、历史、文学、民俗、现代及网络／类型用法等有据中文背景为定名前向参考，不再做人物、器物或剧情百科。

**当前待办已按类别清退**：完整生平、器物全持有／材料／效力史、战力／数量细账、全程动机和完整身份网络，不再因下方旧稿或旧裁写着“未明／未决”而继续派工，也不作为 M2 阻塞。例如塔材连续、另载体后续或完整动机解释，不仅因已提出就要求查到底；若其中某点确实改变当前名物义，只处理那一处必要结论。已纳管错误须有限纠正或限缩，M1 真源疑保留，不能把清退记成研究完成或偷偷批准旧错误。原档案不删除、不回写，不另建清退目录或后续必做清单。

下一动作：已有中文文化语稿沿真实审裁收口；其余名词补足与定名有关的中文上游／文化背景，已有可靠同族研究直接引用。尚未处理的 N0 范围继续全量盘点，但不追加与词义无关的情节研究。神奴、太古之民、塔族、孙善、焦不离孟等候选保留名物义务，不预设要完整追查族史、人物生平或相邻剧情；995–1006旧返工范围只修必要的漏项、误释、错锚及不当合并，不把叙事细节审计扩成新的研究目标。C／D 不因虚构或构词透明就免去必要文化判断；也不逐词强找最古出处或作者直接取材路径。

交付沿已有条目／词族档案整理为可直接使用的中文文化依据、简明本书义、必要限制与证据入口；生产—反审—第三裁照旧，不新增研究阶段或协调体系。此次临时 CLI 与必要兼容修改按上方当前入口，不受旧“不得新增任务／代码”措辞误阻。以下均为当时既有成果与在途稿的版本记录，不是重新扩张 M2 职责的授权。

## 暂停时结论（不是本次恢复后的完成声明）

- **M0 已接受；R1（M2 可信反审修复）仍在进行，R2 正式装配尚未完成。** M1 历史独立 QA 为 2093/2093 范围、182/182 批，2043 approved、50 unresolvable；五项汇总锁仍待显式恢复，新发现也须受控处置。M1/M2 各自全量通过后才能进 M3，之后重做 M4；M3–M7 目前不放行。
- 已闭合的七项重点 N1、优先 36 范围 N0、退出项、苏道合成、返乡四章及救婉／玄空朱雀／阵尸／罗浮魂魄／仙界称名等关系组，保留各裁定限定的有效版本和未决项，**不为机械重包装重审可信且未变的内容**。逐件证据与组合关系从上述历史快照回查原裁定；不能把局部组件接受扩大为整包或全附件接受。
- [回乡称名／仙府令牌](../../data/nomenclature/discovery/r1-20260919-homeward-name-token-rework.adjudication.md)已闭合；[返乡655／932完整N0组合](../../data/nomenclature/discovery/r1-20260919-homeward-two-n0-rework.adjudication.md)已接受，须采用五字段补正。722／2371归属、范围外完整N0和未研典源仍未决。
- [鬼眼与尘道关系组](../../data/nomenclature/discovery/r1-20260919-ghost-market-rework.adjudication.md)已闭合；“尘道子”关联仍附条件，不可直接并名。三处原文问题另按下述 M1 裁定处置。
- [天逆／昆虚新链](../../data/nomenclature/discovery/r1-20260919-tian-ni-kunxu-four-rework.adjudication.md)接受859／860／863／864新主行及有限附件；其余四旧主行沿旧裁。2243仍未决，正式三notes预览不得覆盖四新版notes。
- [大罗归属新链](../../data/nomenclature/discovery/r1-20260919-daluo-owner-rework.adjudication.md)已有限接受：459为唯一活动中文星体，858保留历史退出重复活动；短形、FORM371及955有限路由同步，858旧N1／TK搜索继承。中文同一性不再是未研队列，尚待受控实施；天运／天盾地点宗史张力保留，955／342完整N0及423全项未获批准。
- 青龙／梦境按[旧四项](../../data/nomenclature/discovery/r1-20260919-azure-dragon-dream.adjudication.md)与[新六项及有限附件](../../data/nomenclature/discovery/r1-20260919-azure-dragon-dream-rework.adjudication.md)组合；874仅更新search_scope，851继承鬼眼既裁六组件。月族归属及965／968完整N0仍未决；读集误记以新反审说明为准，不回写旧件。
- [残夜／返乡五新N1](../../data/nomenclature/discovery/r1-20260919-dawn-return-five-rework.adjudication.md)及有限附件已接受；879沿[旧六项裁定](../../data/nomenclature/discovery/r1-20260919-dawn-return-six.adjudication.md)、876沿legacy-five继承。878唯一活动中文组织、1729历史退出及986受限改称闭合，不并旧宗189或术法188。火妖灵军统领按983P36／P41，root反审的979P41笔误以第三裁纠正为准。不是0044整包接受。
- 971–982十二完整N0已按[旧裁保留973](../../data/nomenclature/discovery/r1-20260919-n0-971-982.adjudication.md)与[十一范围新组合终裁](../../data/nomenclature/discovery/r1-20260919-n0-971-982-rework.adjudication.md)闭合。新组合必须采用两组件五字段补正：孙长老称形首锚为479题头；天逆器物召回指91，不是110凝气十四层。root旧counter对这两处的通过建议已撤回，旧文件原样保留。17候选仅接受N0发现及局部义界，非完整N1；范围外仅限既裁首锚／关系。五N1的524／981差分不得反盖981新全文，M1未实施条件保留。
- M1 已接受而**未实施**的修复为：[1887／1891两处](../../data/nomenclature/discovery/r1-20260919-terminal-two-m1.adjudication.md)、[899夜→叶四行七字](../../data/nomenclature/discovery/r1-20260919-yewuyou-m1-repair.adjudication.md)、[1190／1198战空→战星两行三字](../../data/nomenclature/discovery/r1-20260919-zhan-kong-xing-m1.adjudication.md)、[949欧阳→一尘一行两字](../../data/nomenclature/discovery/r1-20260919-ghost-three-m1.adjudication.md)、[971宾语及七处浮沉子八行九字](../../data/nomenclature/discovery/r1-20260919-azure-dragon-dream-two-m1.adjudication.md)、[天云宗／风乱星／黑夜男子三问七行九字](../../data/nomenclature/discovery/r1-20260919-naming-three-m1.adjudication.md)。鬼眼同组的境界及兄弟死伤路径接受保留原貌／具体留疑；949仅起句主语为神识，不能据此宣告三人修为张力已解。共享949行的留疑锚须随将来校名迁移；1056两处校名与兄弟死伤留疑虽不同行，却须组合更新同scope／batch依赖。新三问保留962题号及四个现行正文补丁，与青龙两问共享M1-V08-09批须联合重算。这些是有界提案，不是全局替换、两人自动并项或整章重签；补丁账、critical及正式名物表均未据此改写。

## 既有成果与在途稿（不据旧余疑自动派工）

本轮大罗归属、残夜／返乡五N1、十一N0及三问M1均已完成各自三任务裁定，暂无这四组的待答反审；有效组合直接依上方终裁，不另建汇总批准。

**单一主任务统筹**：用户于2026-09-20撤销本轮独立并行架构。新建N0、N1两任务及其子任务已停止，两任务已归档；定时接续 `m2` 已删除。[原派工与信箱](archived-parallel-mailbox-20260920/dispatch.md)仅作历史留存，其中持续接续、信箱查收与自动唤醒要求全部失效，不再更新。施工主任务 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85` 统一安排生产、必要反审、第三裁和受控合并，沿用原有内部任务；不再等待专项或协调者派工，不新增调度层。三项文学职责仍须不同真实任务承担，已完成且未变的审查不重做；新17候选、限定归属问题及全量覆盖义务不变。

两专项的五份冻结反审已按原文件名、原字节保全到本项目 `data/nomenclature/discovery/`，逐件SHA256与原工作区相同。历史署名、输入锁与结论均未改写；移动保全不是重新接受。未交稿的1007–1018完整N0及巨魔星／仙玉塔／仙酒反审均停于核读阶段，没有落盘反审稿、不计完成，后续由主任务安排。

旧锁稿中指向3900／ea1c工作区的这五份反审路径现可能不可访问，应从本项目discovery同名保全件读取并断言原bytes／SHA；不能以原路径消失误判文学输入变更，也不能静默改写旧锁稿。主任务已对983–994、风妖五项、瓶中界三项既知原锁与保全件核对；新交風妖返工反审14258 B、SHA前12 `F9DC4F506C46`，995–1006反审30276 B、SHA前12 `C9BEE3CD1EA9`。

主线新17候选中，护星大阵／困仙指／山动一指已由root生产、N0任务反审及seven[第三裁](../../data/nomenclature/discovery/r1-20260920-reunion-three-arts.adjudication.md)闭合，三N1、三claim及七字段提案有限接受（含山动复现chapter→volume）。事不过三／大水冲了龙王庙／士别三日刮目相看也按V06→root→seven[第三裁](../../data/nomenclature/discovery/r1-20260920-reunion-three-idioms.adjudication.md)闭合，接受三N1、九claim、两source候选、六制作期字段；不回写锁稿状态，正式后继须另作zh-reviewed／supported，独立“刮目相看”仍留N0队列。巨魔星／仙玉塔／仙酒现按N0→V06→root[第三裁](../../data/nomenclature/discovery/r1-20260920-three-objects.adjudication.md)闭合，接受三完整N1、七字段、三claim、四受限称形及四比较关系。建星愿景不当故星历史；旧塔／303造塔材料连续仍未明；前壶至701／719余酒是有据语境判断，980另瓶不升修为。九项均未实施，不能据9/17外推全M2；其余八项见下文。

风妖五N1按[旧第三裁](../../data/nomenclature/discovery/r1-20260920-parallel-n1-wind-five.adjudication.md)保留883／886；882／884／885由root新生产、原外部任务冻结反审及N0任务[新第三裁](../../data/nomenclature/discovery/r1-20260920-wind-three-rework.adjudication.md)闭合，三完整N1及有限notes／claim接受。机制claim“非普通夺舍”必须受原文“并非夺舍”约束，不授权特殊夺舍解释；不重开两旧条，不扩大0045整包，尚未实施。983–994十二完整N0按V06[旧第三裁](../../data/nomenclature/discovery/r1-20260920-parallel-n0-983-994.adjudication.md)保留989／994，其余十范围后继处置见下文。仙兵须区别较早完整比较措辞／十像先现与独立类别首锚，不自动迁移991P46。988P10连→炼已由seven[第三裁](../../data/nomenclature/discovery/r1-20260920-lianhun-one-m1.adjudication.md)接受，仍未实施，不扩大整章接受。

995–1006完整N0已由root[第三裁](../../data/nomenclature/discovery/r1-20260920-parallel-n0-995-1006.adjudication.md)：1001／1003完整旧行继承，其余十范围有限返工。998不采纳反审通过建议：P27赵姓紫袍男子与981–983孙善、997三人同行及1009星痕貂孙姓长老形成新的具体源问，留原文，不自动赵→孙。原九范围的含烟无证合人、头颅计数／错章等问题仍须修；1004第一层须限说话者。裁定21494 B、SHA前12 `EEB651C078AD`，未写后继或实施。五份保全稿中的[风妖五项旧反审](../../data/nomenclature/discovery/r1-20260920-parallel-n1-wind-five.counter-review.md)也原样保留，沿既有第三裁处理。

983–985三个完整N0的root原稿、seven原反审、root[单字段补正](../../data/nomenclature/discovery/r1-20260920-return-three-n0-rework.amendment.producer.md)及V06差分反审，已由N0任务[组合第三裁](../../data/nomenclature/discovery/r1-20260920-return-three-n0-rework.adjudication.md)接受，R-R3985-01闭合。有效payload C为70B80264…E7E343；必须将983 exclusions及差分镜像中的“青甲女子感应”改为P55实际轻叹“降”，不能消费原payload原样。孙善称形必须用479题头有效补正，四文化候选只是N0。瓶中界—冥海—方竹按root新P→N0新C→V06[新第三裁](../../data/nomenclature/discovery/r1-20260920-bottle-three-rework.adjudication.md)闭合。接受891／895新完整N1及有限附件；893完整旧文学行保留，只修检索／复现。撤回全程清醒考验和第一层无条件等同的过强概括；“瓶口出入”仅支持通口仍在及已发生出瓶，不能新增毁界后再次入瓶事实。冥海旧置信字段不曾明确给传承动机高置信，“未尽述”也不等于“全无记述”。三项尚未实施，不是0045整包晋升。

现有后续分工：986–988已按V06→seven→root[第三裁](../../data/nomenclature/discovery/r1-20260920-sect-three-n0-rework.adjudication.md)接受三完整N0及十四有限附件。炼魂组织不同但有传承，十三不是仙卫，云妖先入像后形成误认，九灵短式首锚前移987P38；藏宝阁仅功能义、返祖成古仅未证目标，两候选非完整N1，988单字M1仍未实施。990–993四完整N0沿V06[第三裁](../../data/nomenclature/discovery/r1-20260920-palace-four-n0-rework.adjudication.md)接受新全文及限定附件，死禁复现、文化上游和毒尸合法绑定等余疑保留。连同989／994旧接受，983–994十二完整N0现已各有有效组合处置，不等于其新文化候选全N1或整批正式晋升。N0任务的[假龙假凤／近水楼台先得月／生米煮成熟饭三中文N1](../../data/nomenclature/discovery/r1-20260920-three-social-idioms.producer.md)已冻结，seven正在独立反审；没有另一已成外部反审可继承。新17余五项为神奴、太古之民、塔族、孙善、焦不离孟，尚未开始本轮完整N1。冻结生产／反审建议均不代表已裁，不自行扩组或装配。

登记只读准备已完成，未增加汇总批准或平行索引。M2-N1-0043的842–861及0044的862–881现均已有具体主行／组合处置，459／858、878／1729中文归属亦已裁；保留各链限定范围，subject／receipt和装配尚未完成，不说整批可晋升。已裁七组M1有11项修复、2项留疑，25个互不重复的改行目标（32替字、1删字），18个改文scope／9批；连仅留疑为20scope／10批。终末1887修法为删“二十个九洲”中的“个”，不是替换“九洲”。949同行、1056同scope及共享M1-V08-09须组合迁移，988另属M1-V08-10；既有补丁保留。182个基础M1批的全局台账锁会受后续写入影响，另14个历史后继文件不能误算活跃批；锁迁移不等于全书文学重读。

上述角色均为当前真实任务：root 为 `/root`，seven 为 `/root/r1_n1_seven_counter`，N0任务为 `/root/r1_n0_530_541_counter`，V06为 `/root/r1_v06_rework_producer`。每条接受仍须三个不同任务；在途发现不冒充锁定反审或第三裁定。

既有裁定的登记材料与受控装配准备沿只读检查结论保留，按本页上方收敛边界继续必要名物的全量审查。长输入清单和哈希引用现有 manifest／receipt；不另建平行索引、合同、门槛或“汇总批准”。同包必要问题一并处理，锁稿不回写；只为内部故事完整留下的余疑不再续派，第三裁定仍明确最终有效版本／组合及保留限制。

只读装配检查已指出两个眼前兼容问题：现继任输入只允许已登记M0差异，新增真实收据须显式、可逆地说明registry变化；旧装配入口仍硬编码旧三任务及全局ledger，不可伪挂旧身份消费新链。当前有效载荷C也不是完整历史批次subject。待所需完整批材料齐备后才做有界迁移；尚未改代码、追加收据或运行装配dry-run，不能把局部已裁组件当成306批已齐。

## 恢复与汇报边界

- 已锁阅读记录、原稿哈希及输入清单直接回查上方残夜、十二N0和大罗档案，不在交接重复抄录。重启前handoff与草稿仅作历史，不覆盖正式稿；复用本人已读且未变的范围，不借其他任务读数。
- 三问M1与十一N0的root实际阅读均已归入上方各反审，不另存续读证明。
- 尚未正式装配，补丁、critical、正式／候选名物表及收据未据本轮提案改写；没有新的批级或PROJECT接受。未运行装配dry-run、完整QA或刷新旧counter脚本。

- R1 全量分母仍为 N0 2093范围（修复账1626＋账外467）、N1 3298条及19项退出处置。5410条机械目录不是文学完成数；旧“4943条独立反审、零分歧”和约78%撤回，可信覆盖比例仍待全量核定。
- [继任恢复输入](../../data/governance/incidents/M2-RECOVERY-M0-ROUTE-SUCCESSOR-20260919.json)只解释获准的治理差异；它仍锁整个 registry。不得绕过它直接追加收据或把历史锁换成当前值。M1 全局问题／补丁锁的182批依赖须显式迁移，不因只改几字而省略。
- 保留原303批、后增3个 N0 批、旧问题和事故原证据；不改中文基线、不用英译或平台目录。不得运行 `refresh_final_counter_ledgers_20260831.py` 或 `prepare_candidate --execute` 覆盖新提案。
- 最近完整测试记录为218项中217通过，唯一失败为 M1 汇总 gate 的 `full_text_alignment_completed` 绑定子例；这是既有运行记录，本页更新未重跑测试。没有宣称全项目 QA 通过。
- 向用户报告解决的文学问题、剩余争点和实际阶段；不以文件／哈希数量外推完成度，不把提案闭合说成正式晋升。
