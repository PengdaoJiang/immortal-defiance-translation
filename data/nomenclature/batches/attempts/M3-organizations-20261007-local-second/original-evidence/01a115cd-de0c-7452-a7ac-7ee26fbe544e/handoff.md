# R1—R4 文学 P 冻结交接

2026-10-07。真实 P：`01a115cd-de0c-7452-a7ac-7ee26fbe544e`。身份来自本 job 宿主维护 stdout.jsonl 首条 thread.started；未用 owner 或环境 ID。此稿为完成生产、待独立双语 C/A 的提案，**不是 accepted**，不是正式英文表或收据。

请先读 [producer.md](producer.md)，再审 [exact-delta.json](exact-delta.json) 和 [use-coverage.tsv](use-coverage.tsv)。exact-delta 是唯一 old/new 清单：17 个唯一定位 span，覆盖原有效组合的5份文件；use-coverage 是40个实际源位的英语构式、声源与限制。不要把反审缩成四个主名，也不要把旧 P 身份当成这些新字节的签名。

- R1：1011／3029 选 Devouring Moon Clan。Moon-Devouring／Moon-Eater 淘汰；873 Moon Clan 与三正式 ID 分立保留。36个月噬命中段、48个根词次均落入覆盖；1310的改称与噬神解释保留，早期名字不添God。S1678定位1194P26，区别P31的奴属叙述。
- R2：930P26 选 `I am of the Devouring Moon Clan, a branch of the Primordial Immortal Clan.`。保老者自报、931王林转述及清水疑问；833后期仙罡全体范围仍未决。
- R3：FORM-000112的1313P5河族明确消费1147 River Clan。撤旧表外接口；保川形本族印记—族长／五行水族分支的限定链、记忆声源、族印被抹及其他河边泛词排除，不增ID或FORM。
- R4：FORM-000219的391P56同指已定，选择Rendaoxian School；874P15的继承1918再现亦沿此形。Renxiandao条件变体淘汰，中文倒置字面保留。

直接输入为已裁四处的A全文、完整C主稿及相关旧新P字段。P handoff锁 `9DF851EB73F5F78C2283EFF3BB77B82D920C97F01918EA2AB0A47140073327E8`，C handoff锁 `05C195232C1BAC0F301ADFDA49FD6DA206E4EBEA42C77D56D6E0FE44AB0E2BDC`。全部实际路径与哈希在 [input-locks.json](input-locks.json)；旧稿保持原字节，本次只提供后出明确覆盖。

本次直接回源16个source unit中的172个完整段落，实际证据见 [source-evidence.md](source-evidence.md) 及同名jsonl；没有重读211项全部内证，也不继承他人“已读”计数为自己新读。B571正文、D82B M2快照的根文件与P副本均核相符；F0CA沿锁定快照绑定，本次未重算全项目projection。未消费任何未安装的源补丁，未开M2新研究或查既有英译。

[mechanical-qa.json](mechanical-qa.json) 记录有限检查：27个输入重新核哈希（其中23个与先前交接条目绑定，其余为本次根指令／直接A／根版本等直接输入）、17个精确span唯一、27个字段命中各有覆盖或保留去向、40个用法锚与完整源段一致、旧错误英语只在淘汰说明中残留。冻结后可在本目录只读运行 `python verify_local.py --check-only`，不会重写产物；它不能替代独立双语审裁。

最终有效字节以 [handoff-locks.json](handoff-locks.json) 为准。仅本 job 内有本任务产物；宿主维护文件、源、上游稿、正式表、FORM、身份和收据均未改。交另一真实 C 审本锁定新稿，再由适格真实 A 明确裁定；本 P 冻结即停，不派生任务，不继续M4／TP5或翻译。
