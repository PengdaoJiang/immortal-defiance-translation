# M0 基础政策与路线修订独立反审（v6）

## 任务、锁定对象与结论

dossier_id: DOS-M0-FOUNDATION-COUNTER-V6-20260919
artifact_class: foundation-counter-review
attempt: v6
task_id: /root/m0_route_v6_counter
role: counter-reviewer
stage: M0
scope: PROJECT
scope_id: PROJECT
context_policy: isolated-context
disposition: completed
recommendation: accept
observed_at: 2026-09-19T08:52:39Z

subject_sha256: 45EE706D0484A8BEC13B29C8079AB3FA3EB16DF80781FFADA1D24FAB604764C7

所审 producer 为 `/root/route_audit_architecture` 的 `data/governance/dossiers/M0-foundation-producer-v6-20260919.md`。我首次直接读得其字节 SHA-256 为 `AD5DEB18ABAA9E4C4EF8BCA5BEAD9F3B97CB01CBCA7FFCF4950B9D424989F4B6`；收到根任务确认这就是最终锁定版本后继续比较，内存重建时再次验证未变。本任务获得受控范围、文件和待审工件，没有继承 producer 的会话推理；不是盲审，也不声称完全不知道 producer 身份。

建议第三个真实任务接受本次 M0 基础与政策载荷，未发现需要 producer 返工的阻断缺陷。这是反审 recommendation，不是 M0 acceptance。正式接受仍须独立 adjudicator 读取两份锁定工件作出明确裁定、登记真实三任务链，并完成相应机器核验。M1 汇总锁、M2 恢复、M3/M4 放行及 M5/M6 迁移均不在本次接受范围内。

## 本次实际检查范围

完整读取 AGENTS、治理章程、receipt schema、producer v6、source policy、路线方案和五份所列流程文档，另读取旧 v5 producer、续作交接与有关控制／代码。未执行 build、assemble、freeze、晋升或旧恢复生成器；未修改 gate、registry、历史工件、中文或文学数据。测试仅在其临时 fixture 中写入；本任务唯一永久输出是本反审。

机器复算从 `仙逆.txt` 字节读取、验证 baseline manifest，在内存应用现有补丁并分段，调用当前管线的 audit、M0 subject、卷计划和 receipt／gate 验证函数。没有用已存在的 build 报告代替这次复算，也没有读桌面原件或把清理日志作为正文。

| 复算事实 | 本次独立结果 |
| --- | --- |
| baseline SHA-256 | `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3` |
| baseline 字节／CRLF 物理行 | 20,375,366／126,983；严格 UTF-8、无 BOM |
| critical SHA-256／字节 | `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46`／20,375,175 |
| 卷／SU／正文段落／前置段落 | 13／2,079／120,697／10 |
| ordered topology | `4C71A6AAC8DC7B8C0121FF9F46E76B6CFFB3DE8B38234DEDC645CE81A0E872EA` |
| 卷计划稳定投影 | `6D01CA20A2742A407857972F539582F9440EC2804926C258D06963C401940838` |
| 卷计划验证 | valid；errors 为空；V06 参考汉字数为 573548 |
| 当前 M0 subject | 与本文件声明及 producer 声明完全相同 |
| registry | 1,734 receipts／441 结构有效 accepted chains；valid，errors 为空 |
| 当前 subject 下旧 M0 | 无效；旧 producer 的 subject 不匹配，不能沿用 1702 接受 |

我逐一复算 producer 两张文件表中全部 12 项 SHA-256，均与其所载值相同：source policy、governance、receipt schema、milestones JSON、project、use scope，以及路线方案、milestones、全文对齐、名词研究、pretranslation gate、translation production 文档。此处接受的是这些实际字节与论证的一致性，不是仅检验文件存在。

## 实质挑战与处置

### 1. 共读、关系分包会不会消解独立中文闸门？

不会。milestones JSON 的依赖仍为 M0 → M1/M2，M1 与 M2 同时完整成立后才进入 M3，随后 M4 → M5 → M6 → M7。流程解释明确要求两套完整覆盖、各自文学判断和真实三任务链；“同一次阅读”只共享材料，不能互相代签。风险仅改变研究／反证深度，不免除任何范围或 active item 的审读。AGENTS、来源政策及目标配置继续限定英语全书、本地中文 critical、稳定源段落 ID、本地主母版和禁止外传，也继续全面排除既有英译、平台目录和衍生词表。

M3 的簇内 N2→N3→N4 排程有明确中文前置条件，不是允许边做 N1 边以英文候选替代中文结论。M4 仍要求代表性集合与独立风格链，并把记忆、局部修改和剧情揭示上界纳入对源检验；它不是已通过的能力声明。本次没有访问路线列出的社区示例、小说或词表，也没有替其方法效果作外部研究认证。

### 2. “继承”是否只是把旧反审重新署名？

新章程不允许这样做，且路线有需要这一纠正的具体证据。我实际读取旧 refresh 脚本：其 N0/N1 分支可保留旧 `counter_reading`，却更新 `producer_record_sha256` 与统一 task 字段；新增 generic 分支把 producer 内容嵌进“我重新核读”的第一人称模板。这样的输出不能自行证明一次新的独立审读。

我还逐字比较当前 N1 双账的三个记录：

- NOM-000752：producer 已用西家／嫡系／西子墨关系确定“西＋子凤”，counter 仍保留姓—名未定。
- NOM-001502：producer 已记录抽成两半、抛还一半、天逆吸收及余骨毁损，counter 仍称抽取成功与用途未全述。
- NOM-003004：producer 明确人工祭炼、十颗仿天逆失败品类别，counter 的排异仍使用天然珠子说。

这些是所审结论的真实语义差异，不是排列、责任字段或哈希差异；旧 counter 不能凭新 hash 覆盖新结论。这次比较只证明这些现行文本不匹配，并未替它们重新完成中文文学裁定，更没有据三项抽查宣布 4,943 条全部有效或全部无效。

相反，机械投影 producer adoption 明确把 1082 条重锁归为 metadata-only-or-unchanged，并限定为 producer-reviewed；这支持“保留原判断归属、另记机械承接”的路线，但不是本次再次审过 1082 项。新政策同时保留有实质内容的旧反审作待核继承证据，避免用一个模板问题抹掉全部旧工作。R1 的 36 范围及 7 项只是已知优先队列，不是全量恢复上限；我认可此区分。

### 3. 投影会不会把真正范围或政策变化也排除？

当前 `translation_volume_plan_contract_sha256` 严格要求完整八列表头与逐行列数，仅排除 `zh_characters_reference`，保留七个稳定字段以及行顺序。gate 只允许精确卷计划路径、精确 M0 来源组、精确投影名称的组合；普通文件和没有显式 projection 的旧锁继续比较字节。独立 corpus 验证仍检查参考字数，不允许任意统计混入。

我独立执行 10 项定向测试全部通过：7 项 `tests.test_gate_projections`，以及 `test_m0_subject_ignores_m1_writing_level_changes`、`test_m0_subject_drifts_for_baseline_topology_and_contract_changes`、`test_m0_ordered_topology_signature_ignores_wording_only`。范围／七字段变化、schema 变化、错误投影路径或组、真实政策字节变化、旧 byte lock 行为、实际字数不符均受检查。这不是全测试套件通过证明，也不批准其他下游代码。

### 4. 新 M0 是否只是重新包装旧批准？

不是。新 subject 的治理章程和 milestones 合同确有政策变化。我捕获内存中的完整 M0 canonical payload，只替回 v5 所记录的这两个摘要，其余内容不变，结果精确回到 `688CB3E2DA8E43E96D4DA27B145549554A1968712DA27C5729AF758616066306`。因此卷计划投影修正没有被当作重签文学结论的借口；新 v6 的必要性来自真正政策变化。

旧 1700／1701／1702 三份输出当前字节仍与 registry 记录一致，分别为 `BAD2E13F527642708D5ECB8AB793F8783A27C2CBFB8981D74BD4ED7FAB697AFA`、`E4669B65186E8059233F299AE215EBC3B3830339291712965EFB16AB7937F1D5`、`A604AEB093AFCDE13EF61F37B6530D793FEC8D91C651D29341D1A93F149249F1`。它们没有被改写成新 task 成果；新 subject 下它们不能授权当前 M0，这也与实际解析错误一致。

### 5. M5/M6 重叠是否提前放行改译？

producer 没有把未来计划冒充现实现。当前包 subject 包括 target documents；M5 非历史模式继续锁当前目标内容，已有的历史模式取决于全书 M5 的接受锁。路线 R4 和续作交接因此要求先补卷级不可变初稿、同卷开工条件和差异重放边界测试；在此前仅审读冻结卷稿、登记问题与建议，不晋升受影响目标树。全书 M6 硬依赖 M5 没变。这一明确限制是我建议接受的组成部分，不能在后续执行中缩成一般性提醒。

## 发现：过期 gate 叙述须在裁定后有限更正

核读时 gate 的实际锁状态是：M0 来源组 drifted、M1 drifted；目标语言／用途 verified；M2、M3、pilot、style 均 inactive。然而自由文本 notes 仍说 M0/M1 accepted、M2 仅土遁簇重开。这是可误导续作的旧说明，不能作为当前状态依据。

根任务已确认在本次独立裁定后，与必要的 M0 milestones 重锁一并更正此说明：只能说明当前新 M0 的实际裁定结果、M1 自身 QA 与聚合锁恢复相区分、M2 是可信反审修复而非仅土遁簇。不得修改 M1 旧锁或把它宣称已恢复，不得打开 M2/M3/M4。本发现不要求改动已锁 producer：它已明确报告上述 drifted／inactive 事实，且接受前不应伪造已经完成的新 M0。

## 未完成边界与执行约束

旧 continuation 文件 SHA 仍为 `15F01C1F259A60FE2E7A1312680F3153C6291163ED00712AFFC805662595705F`，与代码常量相同；其锁定的 gate prestate `851085C5C881CB28EA3C3F8ECEC512BEF83F4E3F8F3459339A787A4864487C94` 已不匹配当前 `FE278780176FEB51F40FB5901AE37827CA6DFE2F29A8CEE40C28D3C8DE27652A`。当次 registry 与 M2 snapshot 尚匹配旧 prestate，新增真实 M0 收据后 registry 也会改变。必须保留旧事故和 continuation，创建明确列举治理差异的继任恢复输入；不能重哈希旧错误字符串或扩大白名单来取得通过。

M2 的全量可信反审、逐包裁定、PROJECT 汇总、原子晋升和中文快照仍待执行。局部依赖锁尚未迁移，当前全局锁继续生效。恢复工具仍有仅在被忽略 build/staging 中的部分；正式装配前须把实际使用的代码及不可替代输入移到受控位置并验证重放。本次 M0 不祖父式批准任何此类尚未执行的工作，也不将文件数、hash 一致或这 10 项测试折算为文学接受进度。

## 额外检查证据锁

访问与核读日期：2026-09-19；以下均为本地证据，不引入外部小说来源。

| 文件 | 本次 SHA-256 |
| --- | --- |
| `scripts/novel_pipeline.py` | `2449C791D19794639A98715B1FFAE223D483835B8D9D427780EACD865CEF3FA6` |
| `tests/test_gate_projections.py` | `61E4786CF9297B971EB55291B66C65354A23DF4829D21827D6D4328505DA0042` |
| `tests/test_milestones.py` | `808576CDFC40264D36E6F5BA44009ABD3CDF22CE8BF0D50051C24598227835BB` |
| `data/nomenclature/discovery/m2-n1-final-producer-literary-ledger.jsonl` | `E64BF1F2423844B1D038F3DC4167D4D2675EEDB7DC5A0E44C4478BA118DF1E98` |
| `data/nomenclature/discovery/m2-n1-final-counter-review-literary-ledger.jsonl` | `64CB90DF3B759089C49474F00F9CFEDAE25AEDB6C89C97F26CD3D786877A3E47` |
| `data/nomenclature/discovery/m2-recall-mechanical-projection-producer-adoption.md` | `A683ED75467991B536E00F9A6513986BBC202344DB7285799EAB2486FD13FB2B` |
| `build/staging/m2-repair-20260828-candidate/refresh_final_counter_ledgers_20260831.py`（只读未执行） | `9018A6F4E06ADE78AA9E5F99AF2C876E9B2A42BD4741B48E9975FED0091A19D4` |

最终建议：`accept`，严格限于已声明 subject 的 M0 基础政策。由第三任务裁定；后继 M0 登记／新鲜 QA 和 gate 说明更正不能替代 M1 聚合恢复，更不能替代 M2 文学修复或授权正式目标改译。
