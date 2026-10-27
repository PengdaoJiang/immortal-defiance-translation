# 旧资产去冗余B组独立反审C

反审结论：18项P拟删改已全部审核，建议4项原样采用、14项修改后采用，无整项reject；其中3项modify仅修复锚点。另有5处与这些修改直接相邻的C补充差分，用于真正撤除残留执行义务。accept／modify是本次反审建议，不是accepted或正式实施。

本稿及附件在所述自查完成后冻结交审，供主任务作第三任务裁定。P真实task_id由短任务声明为`01a10411-f0da-7b30-9672-3b4cfc5e5a3d`。本C真实身份仅由宿主本次`thread.started`绑定；本稿不填写owner、继承环境ID或虚构签名，也不代签P。此为看到锁定P的独立反审，不声称blind-review。

已先读取仓库AGENTS.md及本批instructions、scope全文；现行入口只采用宿主给定节文，未重读历史。两份P先计算并记录哈希，随后完整阅读proposal.md和edits.json；没有以提案摘要代替18项old/new的审读。

**受审锁与实际输入范围**

| P工件（均在`build/cli-construction/legacy-assets-AB-screen-20261004-a/job-02/`） | SHA-256 |
| --- | --- |
| `proposal.md` | `9F4DD0EF0F8D49A5E4D2763FAA2292924A0667A2AF19A0B8BF1AE7ED06942DAB` |
| `edits.json` | `A6AFB27F100EA50F7B1E1E7EA53CFED3E697ADEAF28BD619183959F7373E1D6A` |

`data/cli-construction/legacy-assets-20261004.instructions.md`：`D0560FFA23ED2B5532AEA0A94A528431B9996464983C0F9D70982019DAB8EBDB`；同目录scope.json：`32D3E138B7D3A62F6B4E610C6F57B26C7EF7D34341C5724794252F14866B26B0`。

以下路径全部相对于`./build/cli-construction/legacy-assets-20261004-inputs/`。10份共961行、126,448字节，均读取全文并核对scope字节锁；未用主线同名文件替代。行号只供定位，应用身份以SHA-256和精确old为准。输出截断处已补读production第55–75行及候选schema第53–81行。

| 冻结输入相对路径 | 实际阅读范围 | SHA-256（与scope匹配） |
| --- | --- | --- |
| `docs/workflow/full-text-alignment.md` | 1–156，全文 | `19DB1238C729C25DF6CB1F86AFEB0744B94C3E969AF78D5CA94B239435EA3D6E` |
| `docs/workflow/translation-production.md` | 1–124，全文 | `5FD7B2CA8B58E31A2B4C4412D8EE148492EF2652EE6897B6C693588890F68C19` |
| `docs/editorial/codex-governance.md` | 1–86，全文 | `6C95D5EFD5368E1D7A50548F227FA3E40F84B26B9975CACFACD7565CB44D9242` |
| `docs/editorial/source-policy.md` | 1–33，全文 | `11A1799E3E221634A3E3CA0CA4AED3AF09F6C7F4963E85393492FEF035CB226A` |
| `docs/editorial/taste-profile.md` | 1–98，全文 | `1E7636B3CAD425566C89FF0E6EF7FCB5CDEC320C1EE6FA263155B4D7C667FC9E` |
| `docs/editorial/termbase-policy.md` | 1–52，全文 | `6DDC63A268B739553FC44475765DED9BE0E2A217817FCC5B0EEFA1EA766FEAF5` |
| `docs/editorial/translation-style-guide.md` | 1–94，全文 | `DE9AEEB160201F2C1A7C5883C2D46BBC6FA3162C40C16413FFCE74EED5C0BF31` |
| `data/governance/schema.md` | 1–70，全文 | `1AE3ADCC9CAAC64E421AF75DF83698413B7D5CE36786CE90D886FBBEE52868C3` |
| `data/nomenclature/schema.md` | 1–133，全文 | `46C402F0B2E15BAFE3C82E7E5D2AD600E956D3B47297CB46BD1041458D8C5273` |
| `build/staging/m2-repair-20260828-candidate/nomenclature/schema.md` | 1–115，全文 | `3986359D71B47A58E52297E5F009717E61EA768500C394F596AB7B24280C0AC6` |

下表简写：alignment=`docs/workflow/full-text-alignment.md`；production=`docs/workflow/translation-production.md`；governance=`docs/editorial/codex-governance.md`；taste=`docs/editorial/taste-profile.md`；termbase=`docs/editorial/termbase-policy.md`；style=`docs/editorial/translation-style-guide.md`；nomenclature schema=`data/nomenclature/schema.md`。

**全部P拟删改的独立处置**

B01–B18与P.edits数组的1基序号一一对应，未把不同内容合并为模板抽查。

| 编号 | 冻结位置 | 建议 | 独立理由与保留边界 |
| --- | --- | --- | --- |
| B01 | alignment:14 | modify | P撤除重复N0前置正确，但原句的M1风险边界也随之消失。C保留M1通本核读、完整覆盖和独立审裁，明确M2外部正向结论及实质身份／词形／类别变化全审；有限查漏只适用于排除池。 |
| B02 | alignment:29 | modify | 可删与实际变化无关的全局迁移、重签前置；P却删掉局部依赖的实际对象，仍称“本段的局部依赖方向”，指代落空。C保留补丁、问题、相邻承接、跨章参照及受影响范围，保留仍生效的锁，不要求无变化材料迁移。 |
| B03 | production:15 | modify | 旧整本N0–N1前置应撤销；P的“M3完成检查”不足以替代原来的“全部通过”。C明确M1/M2先分别accepted，M3全active对象和实际称名完成N2–N4、独立双语审裁及QA并accepted，才满足M4阶段前提。M4类别、段落对齐、风格检验、独立链与用途闸门均保留；本次仍不授权M4。 |
| B04 | production:118 | modify | 赞同按实际文字和依赖定位补审。P只说历史身份保留及“只按实际受影响”，可能把仍有效的全局锁当作已经局部化；C明确受控变更前现有适用锁按原合同执行，同时取消无实际变化的通用迁移／重签任务。 |
| B05 | production:124 | accept | 62份仅是旧工作包数量的算术预测，不是文学充分性。P仍区分M5包级producer、M6包级三任务链、各PROJECT独立链及返工保旧链；全文的13卷、metadata、段落分母等真实覆盖条件未删。原P old/new可用。 |
| B06 | governance:46 | modify | P正确区分M2正向全审与排除项有限查漏；C加明词形变化及“其他阶段各自要求”，防止有限M2政策被推广为M1、M3或M4–M7的抽样许可。scope/item仍承担覆盖追踪，不只是松散对应。 |
| B07 | governance:48 | accept | 撤除M1/M2共读再次全覆盖的暗示，承接完成的TP与已核中文证据合理。段落完整保留研究者／当地人物读者知识之别、后期事实不提前写入、记忆回到源段落及揭示上界；不把TP承接冒充新外部主张已接受。 |
| B08 | governance:60 | accept | P仍明确旧全局锁的合同、历史身份与不可自动解除；只有具体依赖变更才记录映射并验证，且禁止忽略仍适用锁。治理章程其余完整验收与QA条件保留，可以撤除普遍迁移叙述。 |
| B09 | taste:98 | modify | pilot链说明可集中到已读style指南；但“不能区分译文选择就删除／改成可证伪规则”是有效审美判准，不是重复行政说明。C保留它、真实接受例与有竞争力反例、下游译文失效范围。八项核心偏好、句尾和声音、留白与残酷、R3、注释、七类历史证据全部保留。 |
| B10 | termbase:13 | accept | 中文结构证据与M3拼音／英文命名的边界应按现行阶段改写。P明确M1/M2分别accepted后才使用英语两表、M3全部active及实际用法；未批准英语不进入试译的状态段仍在。本条与C19一起处理相邻旧N0入口。 |
| B11 | termbase:28 | modify | 不按预列词族逐格补研正确；但列出的修真／修仙／修道、神／元神／神识等提醒概念差异与派生一致性，有实际命名价值，不应仅因是列表就全删。C将它们保留为非强制检查线索，按有据使用影响定范围，明确有证据的词义区别不得被所谓一致性抹平；不另开词族研究任务。 |
| B12 | style:94 | modify | 删除“每编号必须占一个样本或造边界例”的机械配额可以，但原条亦要求真实验证，不只是槽位。C允许一个真实样本检验多条规则，保留实际关键选择与争点、接受／竞争反例、真实R0–R2证据、R3不用的理由、独立pilot与style-freeze链以及精确哈希。未触及规则如实限定验证范围，具体质量疑点针对性补核；S01–S14规范仍适用。 |
| B13 | nomenclature schema:5 | modify | P锚点为中文而冻结输入为英文，零命中；已按英文原文修正。另恢复每个active命名对象须有approved rendering、实际用法检查和独立双语审裁／QA，不把M3的完成降为“检查过”。v1历史解释、v2当前路线及表头不能完成仍保留。 |
| B14 | nomenclature schema:53末句 | modify | 只修复英文old；new逐字沿用P。A/B不能使所有筛查输入自动承担外源／N1义务；实际入选外部研究仍须合格来源或真实有界结论。第123、125、127行继续要求入选研究（含无正向来源的有界结论）完整独立审裁。必须同时处理C20，避免上一段恢复全A/B义务。 |
| B15 | nomenclature schema:57–68 | modify | P撤销N0全文复审命令正确，起止标题各唯一。C保留仍被承接账本的精确列头，并将历史解释指向实际冻结snapshot路径及其锁；不以可变staging路径承诺冻结内容。历史说明仅具体解释旧记录时局部查，不是默认执行入口。旧182批容量、逐scope模板等不再成为当前义务；旧状态不改报完成。整段改为精确old/new，并保留CRLF。 |
| B16 | nomenclature schema:77 | modify | 只修复英文old；new逐字沿用P。每个输入有去向不等于每个输入都要新N1档案；真正复用／新增研究仍入适用package并保留成员subject。第79行的实际package精确成员／独立链合同和当前v2入选结论全审继续适用。 |
| B17 | nomenclature schema:119 | modify | 只修复英文old；new逐字沿用P。v2作为当前M2路线，v1不改标，TP承接、旧N0历史及非恢复配额明确。其后121–133的全输入、正向全审、有限负向、正式接收与不自动接受规则不删。 |
| B18 | nomenclature schema:107 | modify | 修复英文old，并恢复明确的“前置通过前不得新建英语先例／候选行”约束及每项适用已审中文证据。P总体撤除旧N0门槛的方向正确；C不让阶段检查措辞代替N2–N4正式审裁与QA，也不使单项中文通过充当M1/M2分别通过。 |

**五处英文锚点修正的性质**

准确old/new均在附件[corrected-edits.json](corrected-edits.json)的同号条目，old来自冻结输入的字面英文，不是把P中文重新译回英文。原P五个old均为零命中；C替换后在原始解码字节上各唯一命中，按附件顺序也各唯一命中。

| 编号 | 准确old范围 | 与P的语义关系 |
| --- | --- | --- |
| B13 | 第5行，以“`manifest.json` is the explicit stage declaration.”开头的整段 | 非纯机械：维持v1历史／v2当前与撤旧N0意图，修复P遗漏的M3获批rendering及真实用法、独立审裁QA要求。 |
| B14 | 第53行从“A/B items additionally require”至“by itself.”的末句 | 仅锚点修复；new与P逐字一致，语义保持。 |
| B16 | 第77行以“`dossiers.tsv.research_batch_id` explicitly declares”开头的整段 | 仅锚点修复；new与P逐字一致，语义保持。 |
| B17 | 第119行以“For `manifest.schema_version = 2`”开头的整段 | 仅锚点修复；new与P逐字一致，语义保持。 |
| B18 | 第107行完整第1条 | 非纯机械：保持撤旧N0前置，恢复前置正式通过前不得创建新英语候选行、每项适用中文证据与M3独立验收边界。 |

B15另将P的heading_interval转换成冻结第57–68行精确片段，不是第六处中文错锚。输入正式schema使用CRLF，候选schema及另外八文件使用LF。首次字节自查揭示该格式差异后，C附件已将B15的old和new均保存为CRLF转义；最终验证没有换行归一化或模糊匹配。

**同范围内必须一起处理的C补充差分**

这5项是C对P保留部分的异议，不冒充P已经提出或核过；准确old/new亦在附件。它们不新增外部研究、原文判断、长期台账或接受层。

| 编号 | 冻结位置 | 建议与理由 |
| --- | --- | --- |
| C19 | termbase:12 | modify。相邻条仍把items／origins定义为全量N0–N1默认盘点与内部溯源入口，与B10的新M3前提冲突。改为承接条目、已核中文证据及实际M2研究，不强迫每个输入新增对象、档案或外源断言。 |
| C20 | nomenclature schema:51的一句 | modify。B14只改第53行，上一段无条件“A/B Chinese provenance requires…”仍会要求全部A/B补外源。将合格来源约束明确用于拟采用的外部源流主张；来源质量不降，深度标签不生成研究配额。 |
| C21 | nomenclature schema:32的一句 | modify。旧seed owner-required槽位不能自动决定当前身份；保留已有owner证据，实质身份／所有权改变仍要独立审查及受控修复。本改动不授权新owner或指针改写，第91行对正式修复的限制保留。 |
| C22 | nomenclature schema:112完整第6条 | modify。原条要求每个旧召回形式都有自己的active item，即使有据别名也独立建项，是残留填槽入口。改为每个继承输入都有明确去向及有效item／form／历史目的地链接，保留语义、具体语境、披露限制与实质合并／词形／类别全审；不是准许无证据合并，也不删除135行冻结census。 |
| C23 | nomenclature schema:91的连续合同片段 | modify。解除每个历史闭scope都须补新accepted链、统一新N0/N1拓扑和当前N0覆盖配额。当前替换结论仍须适用accepted链、无staging指向、真实时间、完整输入去向、实际研究package与新PROJECT；v2旧N0账本原样带入，历史退出记去向。其余原子事务、锁、来源注册、身份和M3后失效约束不动。 |

C21–C23撤的是当前执行义务，不把旧记录改为已完成，不改写锁稿，也不称旧合同从来没有生效。schema第85行的冻结census作为实际历史输入及其哈希仍保留；第20行的词界／首见证据、字面命中与语义前身之别也保留。表与代码的受控兼容由已另派技术任务及主任务处理，本C只交文档差分。

**三份不改文件及taste/style的实际用途**

| 文件 | 建议 | 理由 |
| --- | --- | --- |
| docs/editorial/source-policy.md | accept retain-unchanged | 33行均有实用约束：底本权威、来源禁项、三视图、唯一可证补丁、物理章段身份与原貌歧义。不存在应因当前M2政策而删除的通本N0义务。第8行“相应闸门”按实际问题及已读M1终态合同消费，不解释成否认已裁定unresolvable终态。 |
| data/governance/schema.md | accept retain-unchanged | 70行是真实身份、锁稿、subject、三任务互异及生命周期的单一收据合同。保留责任不等于按表行重复创建链；本C不写receipt，也不把本job路径当正式登记路径。 |
| build/staging/m2-repair-20260828-candidate/nomenclature/schema.md | accept retain-unchanged-historical-candidate | 完整读取115行。它保存旧合同，不能作为当前默认执行规范；B15仅在具体解释旧记录时引用已锁快照。保持历史字节，不转v2、不产生迁移／重签债务。 |

taste/style并非因为“有规则”而被视为冗余。本C保留准确与自然的次序、关系和揭示顺序、句长与动作空间、人物声源与权力距离、术语概念边界、残酷／尴尬／蓄意重复、诗性余白、R2/R3及非教义化边界、最少注释；它们都会改变实际译文选择。两表七类历史例可说明这些区别，却仍是stale历史输入，不能恢复旧英文canonical或放行试译。本C没有对其中任何英语命名作新批准，也未以原著复查这些历史例。

**可应用附件、核验结果与限制**

`corrected-edits.json`是独立C产物，SHA-256：`2696919C2244BE4FDF963DE696D6018E5FCDA142694EE23BCF28252C05BE7B3C`。它含18项P建议的C消费版本和5项C补充，共23处精确replace_exact；每项带冻结输入锁、原始P序号或C来源标识。主任务须据P/C作明确裁定后才可消费，不可把附件覆盖回P稿或当作自动执行授权。4项accept的old/new与P逐字一致；B14/B16/B17仅old改变。

已完成的机械自查：

- 10个冻结输入SHA-256与scope全部相符，P两稿哈希复核不变。
- P的12处可匹配replace_exact各命中1次，5处错锚各为0，章节起止标题各唯一；18项无漏审。
- C的23个old在原始UTF-8字节解码文本及内存顺序应用时均恰好命中1次，没有用主线、模糊匹配或翻译出的原文锚点。
- 仅在内存试应用；正式schema的CRLF与N1标题边界保留。其M3 N2–N4 package contract整节保持原文。
- source-policy、governance schema、历史candidate schema三文件字节内容在内存投影中未改；taste与style只改最后的冻结段，全部前文规则和实例保持原文。
- 本job以apply_patch写入两份C产物；未改输入、P、主线、宿主保留文件、正式表、patch、receipt或gate，未生成派生任务、未外查。

上述命中验证只证明差分身份和可应用性；文学取舍依据在逐项理由中。没有运行生产管线、阶段QA或验证P声称的novel_pipeline.py行号及代码兼容行为，故不据此报告代码兼容通过。C23等合同文字与受控实现的具体适配应与已有专门兼容P一并由主任务消费；不为它新建接受层或阻断无关文学批次。

没有遗留需要回到原著、TP或外源重研究的文学疑点。交付状态仅为本份独立反审完成并冻结；M2未因本稿正式接受，M1/M3质量义务不变，M4／TP5与翻译不获授权。
