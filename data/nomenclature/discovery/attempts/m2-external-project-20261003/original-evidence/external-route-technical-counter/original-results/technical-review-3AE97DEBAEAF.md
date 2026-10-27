本份技术反审未完成；生产任务失败，未满足正式反审启动条件。不得据此采用残留候选、签发 M0/M2 接受收据或开放 M3。

本稿唯一责任对象为 `resume-m2-external-route-and-tp-screening-20261003-a/job-01` 的新 M2 版本化验收候选。P 的真实身份为 `01a1025c-a70c-7f31-aa60-c53501b5691a`，已以其 stdout.jsonl 第一条 `thread.started.thread_id` 与终态 request.json 交叉核对。本份 C 身份由宿主读取本次 `thread.started` 绑定，本稿不以 owner、继承环境或另造身份代签。已读现行 AGENTS.md 和必要治理／名物／闸门合同；未重读接续页历史。以下是失败保全报告，尚不是对候选的技术通过或文学裁处。

启动前一直只读等待，每次等待不超过 55 秒。P 的 request.json 始终未出现 completed，最终于 `2026-10-03T16:27:18.941350+00:00`（北京时间 10 月 4 日 00:27:18）记录 failed、exit_code=1，elapsed_seconds=3850.129。保全观察时间为 `2026-10-03T16:29:32.762798+00:00`。producer.md 不存在，文件枚举中亦无冻结清单，result.md 不存在。没有 P 原冻结锁可保留，不得补造；既有 base-locks.json 只是其基底记录，不能充当完整交付的冻结清单。

终态证据：stdout.jsonl 最后两条分别为 error 和 turn.failed，消息均为 `Selected model is at capacity. Please try a different model.`。stderr.log 另记录 60 分钟 websocket 连接限制后的重试告警；该告警与终态错误分别保留，不推断为同一原因。宿主 request.json 的 error 为 `CLI exit 1; inspect stderr.log`。未重启 P，也未替其续写、收尾或改写任何文件。

`preserved-producer-failure/` 保存原 job 的全部 25 个文件，包括候选的 8 个文件、临时构建／测试脚本、只读探测输出、基底锁和宿主运行记录。复制前后逐文件核对原件与副本 SHA-256，全部一致。`preservation-manifest.json` 记录每一原路径、副本路径、字节数及哈希，SHA-256 为 `BF2CB6E3D9544F0D59A05F8591A10B04B565CF0FCA7011BD84F20AE66252FD3E`。这只是失败现场保全，明确标记 `failed-producer-evidence-only-not-frozen-delivery`。原件只读且未改；副本亦不作为可修订、可接受的 P 稿。

stdout 末尾确有 P 自行执行 `python -B run_candidate_tests.py` 的 command_execution 完成记录：33 tests、OK、exit_code=0，随后出现上述终态失败。此事实可用于恢复已有工作，不能证明冻结候选与测试版本一致，也不能证明独立端到端检查通过。本份没有运行候选代码，没有新增夹具，没有把 P 自设测试改记为 C 测试。

本次正式技术差分审查、正反测试及 P＋C 修正组合均未启动。以下责任对象全部仍待完成，列项只是保留派工范围，并非已核实候选缺陷或裁处：

1. 以真实 TP 源 `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46` 测试向现行 critical `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00` 的合法迁移与非法漂移拒绝；检查最终常量是否仍误用 852BFE…，不能以自设错误常量循环证明。
2. 检查筛选、PROJECT 验证和 TP 迁移是否强制 rationale／in_book_interpretation／limits／reasoning 等文学槽；保留锁稿责任、身份、哈希、覆盖和链接检查，同时允许可读稿按自身结构论证。候选当前是否已修正，未判定。
3. 对 required_external_complete、reuse/new-research 和 supported_upstream_origins 的真实适用范围补正反测试：有检索与独立审裁的 no-upstream-after-search／有限结案应有可达路径；未经研究的豁免仍须拒绝。不逼造上游、不改称无需研究。
4. 从当前真实旧 M2（未接受，registry 2283）的 stale captured 状态验证 v1→v2 受控替换：旧快照按哈希归档、旧链和历史保全、正式 assembler 与回退可达；不能只证明空白夹具能创建 v2，不能伪重签旧链或另设批准旁路。
5. 核全部 formal／候选输入／真实新增、427 TP 材料承接和源链接；核禁止来源、三任务互异、假 captured、源／TP／锁变化、旧 v1 历史及路径。snapshot、中文投影、receipt preflight、repair assembler、进度与 M3 消费者均须沿新入口实际验证，真实缺项仍阻断完成；不伪补正式文学数据。
6. 核 M0 精确基础承接和技术三任务绑定，保 baseline、English、local-workspace-only、DAG、三任务责任、M1 独立接受及原文学历史；不宽泛豁免 AGENTS／里程碑锁，不以旧 N0 未完历史制造新前置，不把历史改记完成。

因完整 P 载荷未交付，本稿不提供伪完成的差分、未测试的“可直接采用修正”、M0 subject_sha256 或 receipt 候选。只有未来确切载荷和原合同投影齐备后，才能给确切 subject 计算与未绑定候选；此处不得用残留文件集合哈希代替 M0 governed subject。宿主可保留这些已有证据，但本次失败记录和本稿未完成状态必须原样保留，不能自动改记为 completed、accepted 或独立审查已过。

可复现保全命令（在本 job 中）：`python -B -X utf8 preserve_failed_producer.py`。该脚本只读失败 P，首次复制并校验，已有输出时拒绝覆盖。交稿完整性核验：`python -B -X utf8 freeze_review.py --verify`；核对本稿、副本及清单的全部冻结哈希，不执行候选，也不改正式状态。

本次仅写本 job；未改正式 pipeline、data、docs、gate、receipt、TP、补丁、底本或任何受审输入，未执行 root-m1-merge merge.py，未派生任务、建服务／邮箱／自动化，未查英译／平台目录或英文候选。报告和失败证据冻结后停止。M2 仍未接受、M3 仍未开启；本稿不承担第三任务裁定。
