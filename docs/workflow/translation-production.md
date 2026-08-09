# 正式翻译生产与卷级交付

正式翻译以 `data/editorial/translation-volume-plan.tsv` 为卷级交付清单。十三卷各有一个固定的 `TR-V01`—`TR-V13` checkpoint；其边界由当前 critical corpus 中连续、稳定的 `SU-*` 单元集合决定。显示章号不是主键，英文词数和中文字符数也不是完成依据。

## Codex 独立任务链

本项目没有人类译者、编辑或签核者的生态位。文学生产、双语反审和争议裁定均由不同的 Codex 任务完成，并以四个统一字段留下可验证记录：`producer_receipt_id` 指向生产任务收据，`review_receipt_id` 指向隔离或独立上下文中的反审任务收据，`adjudication_receipt_id` 指向读取生产档案与反审意见后作出裁定的任务收据，`dossier_path` 指向生产收据所锁定、位于仓库内的实质文学论证档案；反审与裁定成果由各自收据锁定。收据 ID 遵循 `RCP-YYYYMMDD-NNNN`，并须能在 `data/governance/task-receipts.tsv` 中解析为真实 Codex 任务；论证档案应保存证据、文学判断、不确定性、反方意见和处置结论，而不是只有完成布尔值。

任务链尚未走到相应阶段时，后续收据可以为 `null`；任何 `approved`、`frozen` 或同等最终接受状态都必须同时具有三份非空且彼此不同的 Codex 任务收据以及非空论证档案。代码只验证收据、档案、依赖与工件之间的完整性和新鲜度，不以机械计数替代文学理解。

## 启动边界：M4

M4 是“代表性试译、风格冻结与全面翻译放行”里程碑，不是全书正式译稿的生产阶段。只有前置的中文全文对齐、N0–N1 中文名词考据及 N2–N4 英译命名设计全部通过，才可在 M4 制作代表性试译；试译须完成规定的类别覆盖、稳定源段落对齐和独立 Codex 双语反审，并实际验证风格规则。试译的生产、反审和裁定收据及论证档案齐备，风格指南冻结、用途范围和总闸门全部有效后，M4 才可标记为 accepted。

只有 M4 accepted 后，才允许创建或提交状态为 `draft`、`review` 或 `approved` 的正式译文单元。M4 accepted 前的试译只能使用 `pilot-draft`，不能借试译状态绕过正式生产闸门，也不能把试译样本计入任何卷的 DRAFT 完成数。M4 只放行 M5 的本地正式翻译生产，不扩大上传、发布、分发、印刷或商业使用权限。

## 卷级三态

每卷依次经过 DRAFT、REVIEW、APPROVED。状态升级以该卷计划列出的完整 `SU-*` 集合及其稳定源段落 ID 为分母；任何一个单元缺失、哈希失效或出现 `stale`，该卷都不能通过当前状态。

### DRAFT complete

一卷只有同时满足下列条件，才可称为 DRAFT complete：

- 计划范围内全部 source unit 都有对应正式译文文件和状态台账行，且没有范围外单元被冒充为本卷内容。
- 每个单元至少达到 `draft`；`pilot-draft` 和 `stale` 不计入完成。
- 该卷全部源段落 ID 均至少被一个非空英文 segment 覆盖；不存在未知段落 ID、逆序对齐或遗漏段落。
- 每个译文文件绑定当前单元的 `source_critical_sha256`，生产任务收据、中文章题所需的英文题名及必要说明均已记录。
- 新发现的名称、术语或源文疑点已经回流相应台账；不得以临时英文写法掩盖尚未处理的阻断项。

单个 `draft` 文件可以是生产中的局部草稿，但 `DRAFT complete` 是全卷布尔验收，不允许用若干已完成单元、英文词数或完成百分比代替。

### REVIEW complete

一卷只有在 DRAFT complete 的全部条件仍成立，并同时满足下列条件时，才可称为 REVIEW complete：

- 全部计划单元至少达到 `review`，且所有译文段仍与当前源哈希和冻结的命名、风格依据相容。
- 每个单元都完成独立 Codex 双语反审；`review_receipt_id` 已记录且不同于 `producer_receipt_id`。
- 语义、人物声音、叙事视角、R0–R3 语域、姓名与术语、空间动作、诗性／近文言段落以及段落衔接均已检查。
- 高严重度翻译问题为零；其他问题已有明确处置、负责的 Codex 任务收据和可追溯记录。
- 自动化 QA 对文件结构、段落覆盖、状态台账、标题、非空英文、对齐顺序及受控命名的检查全部通过。

REVIEW complete 表示全卷已经过独立 Codex 双语反审，不等于最终裁定；仅运行自动化检查不能替代文学和语义复核。

### APPROVED

一卷只有在 REVIEW complete 的全部条件仍成立，并同时满足下列条件时，才可称为 APPROVED：

- 计划中的全部单元状态均为 `approved`，不存在 `pilot-draft`、`draft`、`review` 或 `stale` 残留。
- 所有单元均保留彼此不同的生产、反审和裁定任务收据以及论证档案，自动化 QA 无错误，阻断性问题为零；任何非阻断豁免均有明确理由和裁定记录。
- 该卷卷题的英文 metadata 已批准，卷内命名、词族、人物称谓、语域和受控变体一致。
- 卷首与前卷卷尾的连续性已经复核；源文、命名系统或冻结风格发生依赖变更时，受影响的卷自动退出 APPROVED，回到待复核状态。

APPROVED 是该卷的主要交付边界。长卷可以按连续 `SU-*` 范围拆成内部工作包以安排生产，但工作包不是交付里程碑，也不能独立宣称该卷完成。

## 负载参考而非验收门槛

`expected_units` 与 `expected_paragraphs` 是机器核验的离散覆盖分母。卷级 rollup 必须逐卷输出 `expected_paragraphs` 和 `covered_paragraphs`：前者来自已经校验的卷计划，后者是当前有效英文 segment 所覆盖的该卷唯一源段落 ID 数；只有二者相等，且不存在未知、逆序或失效的源段落映射，段落覆盖条件才通过。`zh_characters_reference` 只用于估计卷间负载、配置 Codex 任务批次和安排节奏；英文词数同样只能用于产能与异常诊断。两者都不得成为 DRAFT、REVIEW 或 APPROVED 的替代门槛。

卷级完成应由强制条件的布尔合取产生。进度百分比可以展示尚余工作，但不能用平均分、总字数或显示章号的连续性抵消一个缺失单元、一处失效哈希或一个未覆盖源段落。

## M5：全书完整英文初稿

M5 的 Entry 是 M4 accepted。卷级 DRAFT complete 是 M5 的生产进度与验收组成部分；十三卷全部 DRAFT complete 后，还必须同时满足全书层面的条件，才可接受 M5：

- 2,079 个 source unit 均有完整、非空、绑定当前 source-unit hash 的正式译文，状态为 `draft`、`review` 或 `approved`。
- 120,697 个源段落均有稳定目标映射，任何有意合并或拆分都保留显式对齐；不存在 `pilot-draft` 或 `stale` 单元。
- 前置文本及十三个卷题构成的 23 个 metadata source items 全部完整，状态为 `draft`、`review` 或 `approved`。
- 每个译文文件都有匹配的状态台账行，译名与术语只采用已经批准的 canonical 记录。
- 全书完整初稿验收及其证据已记录，并且依赖输入无漂移。

达到 M5 只表示全书形成可交独立反审任务的完整英文初稿，不表示任何卷或全书已经完成 Codex 双语反审与裁定。

## M6：全书 Codex 双语反审与裁定

M6 的 Entry 是 M5 accepted。卷级 REVIEW complete 和 APPROVED 是 Codex 双语反审与裁定过程中的卷级控制点；只有同时满足下列全书条件，才可接受 M6：

- 十三卷全部 APPROVED，2,079 个正文单元和完整 metadata translation 全部为 `approved`。
- 每个单元记录彼此不同的生产、双语反审和裁定任务收据及论证档案，完整覆盖源段落，并在需要时提供获批英文章题。
- 不存在 `pilot-draft`、`draft`、`review` 或 `stale` 单元。
- 全书术语、姓名、语域、人物声音及跨章、跨卷叙事连续性完成有记录的独立 Codex 双语反审与裁定。
- 高严重度翻译问题为零，自动化 QA 通过；该条件由 `data/editorial/translation-issues.tsv` 机器账本验证，不得只以自由文本声明代替。生产、反审、裁定收据及论证档案已记录，并且依赖输入无漂移。

M6 表示全书译文已经完成独立 Codex 双语反审与裁定，但尚未替代 M7 的全书总校、最终复建与母版冻结。

## M7：全书总校与本地主母版

M7 的 Entry 是 M6 accepted。只有同时满足下列条件，才可接受本地主母版：

- 完成全书尺度的人物声音、意象回环、早中晚期语义发展、术语、标点排版和叙事连续性总校。
- 中文来源、名词研究与译文 QA 全部通过，不存在 stale、未批准目标单元或未关闭的高严重度目标文本 blocker；高严重度问题清零继续由 `data/editorial/translation-issues.tsv` 机器账本验证。
- 源文本、卷结构、命名系统、风格指南、卷级批准记录和全书 QA 的依赖哈希均为当前值。
- `build/master/immortal-defiance.en.txt`、`build/master/immortal-defiance.bilingual.jsonl` 与 `build/master/manifest.json` 是三项强制母版文件，缺少任何一项都不能接受 M7。
- checksum manifest 必须精确覆盖 `build/master/` 下完整的递归文件集：清单不得漏掉实际文件，不得登记目录外文件，也不得包含已经不存在的路径；每个文件哈希及整树哈希均须从锁定输入复建并通过验证。
- 最终 QA 报告通过，最终文学总校的生产、反审、裁定收据及论证档案已经记录。

M7 的产物只是在当前 `local-workspace-only` 范围内获准的本地主母版，不构成版权裁定，也不授权上传、公开连载、发布、分发、印刷流通或商业利用。任何此类请求都必须重新确认用途范围和所需授权。

## 历史交付收据

M5 与 M6 不是对“当前可变译文目录”的永久哈希比较，而是两次独立冻结：M5 工件收据证明当时 2,079 个单元与 metadata 已形成完整初稿；M6 工件收据证明当时同一全集已完成独立 Codex 双语反审与裁定。每次冻结都列出 `status.tsv`、metadata 和全部单元文件的路径与 SHA-256，并绑定当前源文本及上游里程碑证据。冻结必须先在 Codex 验收决议仍为 false 时与当前树严格比对，再由独立的生产—反审—裁定任务链及工件锁接受。

M6 对正式译稿的合法编辑不得使已接受的 M5 历史事实消失；M7 总校也不得反向抹掉 M6。相反，源文本、中文对齐、中文考据、命名系统、试译或风格冻结发生上游漂移时，下游里程碑仍按依赖链进入 `stale`／`blocked`。M7 完成后，任何 `build/master/` 文件变化都会破坏母版清单的新鲜度并要求重新验收。

M5 和 M6 的冻结分别使用 `python -X utf8 scripts/novel_pipeline.py freeze-stage M5` 与 `freeze-stage M6`。命令把状态账本、目标问题账本、metadata 和全部 2,079 个单元写入确定性 ZIP 归档；接受后流水线会从归档重新执行该阶段 QA，不能靠手填 `machine_facts` 自举完成。M6 接受后，`python -X utf8 scripts/novel_pipeline.py master` 从当前全量获批目标树生成三项规范母版与 checksum 草案；最终 QA、Codex 生产—反审—裁定收据、论证档案、验收决议及锁定仍须分别完成。
