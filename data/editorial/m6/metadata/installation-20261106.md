# TR-META M6 正式接收与安装

2026-11-06T01:41:05Z，施工主任务 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85` 已登记并安装完整23项metadata。`TR-META.m6.status`及正式metadata状态为`approved`。十三卷正文包仍未据分片提前升级；这不是M6全书接受、M7或发布。

实际文学链为P `01a1ae56-e00e-7bd3-a297-749ae5f67c54` → C `/root/m6_metadata_counter_astra` → A `/root/m6_metadata_adjudicator_astra`。正式收据为 `RCP-20261106-0001/0002/0003`，准确行见同域 `receipts-20261106.tsv` 与正式登记簿。根核版本、完整范围及安装接口，没有再作第四次文学裁定。

P原件在`read-20261106/job-01/`，C在`counter-20261106/`，A在`adjudication-20261106/`（均接本metadata目录）。A明确采用T0008/T0009、保留另21项及完整notes，保留既有风险、命名/声源/披露限制，不关闭三处末卷源疑。正式英文只采用这一准确候选；候选notes描述P当时交审状态，原样保留，不为现在已接受而重写旧稿。只把正式对象的生命周期status置approved，重算subject仍为 `5D62087B72967AB654345392E3308D360A468F5B1794E4E9ADB3F6D57395F8B2`。

## 有限接收与QA

主任务完整读取C与A可读论证/阅读范围，并核其准确输出及直接必要输入。安装前再次经现有`verify_handoff_files`核P的44输入/4输出、C的47输入/3输出、A的51输入/3输出。集合有重合，不当作独立文学阅读量。P清单`entries`为已观察到的明确输入集合，按此读取而不改锁。原M5 metadata输入对应明确基底`edb8cca217b424e02b647f79716cbddfaba9e7fc:translation/en/metadata.json`；安装后的当前文件不能拿来假称安装前输入仍未变。原件与必要旧字节可由该精确Git版本及M5不可变归档读取，不新增搬移表。

P已本人冻结的manifest使用`candidate_subject_sha256`。仅对既有subject读取器补受控字段兼容，原manifest及其所有锁件未改字节、身份或确认。针对性62项既有/新增测试由技术辅助及主任务分别运行通过；未扩成新验收层或全库历史重跑。stage仍重算实际subject，三身份、收据边和输出hash仍验证。

第一次安装预检发现尚未登记的A候选收据被根误分类为`isolated-context`，在写正式目标前退出；正式文件未变。根据章程及A真实实读记录，更正为该范围的`full-context`：A获得项目规则、全部源译、完整P/C及必要上游论证，实际逐项作终裁；独立原生任务未继承P会话不等于缺失这些证据。没有改A锁稿、虚称整书阅读或重新签署文学结果。P/C的受控独立启动仍记isolated-context。

随后使用现有pipeline的`_prepare_task_receipt_merge`、选中收据验证、`validate_codex_artifact_receipts`、`validate_metadata_translation`及subject函数预检。正式三文件由既有`_prepare_install_evidence_handoff`与`_install_with_evidence_handoff`原子写入并带安装后验证/失败回滚；没有另造安装工具。安装后结果：23/23源项完整有序、0空英文、0错误、0警告、status approved；三条选中输出及真实三任务链有效，subject吻合。旧收据字段与其他包状态不变。

M5 snapshot、`history/M5-full-draft.zip`及full-draft-approval在操作前后核hash相同。正文unit、alignment状态、中文源、M5证据及任何远端未改；未运行stage freeze或宣告M6 PROJECT接受。

## 三个正式文件的精确变更

| 文件 | 安装前SHA256 | 安装后SHA256 |
| --- | --- | --- |
| translation/en/metadata.json | C0F0E0B1392EB2495494113312504F29AE6C5BF6FD6F0F9DE986DC4D8BD2F517 | 2C1A10215BD1245D7D94BAF14DBD5E58503B0387DD6BA79114014F972D34226C |
| data/editorial/translation-work-packages.json | FE06D4BE10F20E0FF0B9EBBCC232628B1EB4AB5EEA53029FF185FE4C427D387F | 21A632DA6AE84C53A91A2E8DA39C8A571185B2FADF4B41C899E73A0A9176B221 |
| data/governance/task-receipts.tsv | 684FA31A96A698CAB5D1BD027C1A111319F136F348C98402F8C866ED33987304 | 83AB7FDF74F099C1B8D0C6ADFE384236321EED0F24CF618B574B93A57C36B7F2 |

后续继续其余十三卷M6真实链；本包未变结论直接继承，不因其他正文接续重复终裁。
