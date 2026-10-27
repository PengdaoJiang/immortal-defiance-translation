# 本C实际读取与继承范围

C：01a115e5-73f0-76d3-87d2-8068531631d8；2026-10-07。以下区分文学新读、前置判断的继承和纯机械读取，不以哈希覆盖率替代文学阅读。

## 本轮中文新读

从现行build/manifests/paragraphs.jsonl抽取并显示，由本C逐段作文学回读，范围如下，共818个不同段。段内保持B571原字；read-evidence.jsonl保存全字段源证，read-ranges.jsonl保存各次请求及实际返回ID。请求超过单元末尾的部分没有伪造段落，以下按实际返回范围列出。所有实际源文工具输出均完整显示；最初合并的P载荷输出截断已另读patches、issues及后继头部补齐。

| 稳定单元 | 实际新读段 | 不同段数 |
|---|---|---:|
| SU-000444 | P0034—P0056 | 23 |
| SU-000450 | P0010—P0027 | 18 |
| SU-000451 | P0051—P0062 | 12 |
| SU-000452 | P0028—P0044 | 17 |
| SU-000505 | P0039—P0053 | 15 |
| SU-000506 | P0001—P0008 | 8 |
| SU-000526 | P0043—P0059 | 17 |
| SU-000550 | P0023—P0055 | 33 |
| SU-000551 | P0001—P0034 | 34 |
| SU-000582 | P0028—P0069 | 42 |
| SU-000583 | P0001—P0033 | 33 |
| SU-000594 | P0028—P0042 | 15 |
| SU-000616 | P0001—P0035 | 35 |
| SU-000987 | P0039—P0056 | 18 |
| SU-000988 | P0001—P0035 | 35 |
| SU-001102 | P0039—P0065 | 27 |
| SU-001103 | P0001—P0032 | 32 |
| SU-001106 | P0001—P0022 | 22 |
| SU-001127 | P0001—P0016 | 16 |
| SU-001131 | P0015—P0028 | 14 |
| SU-001142 | P0015—P0030 | 16 |
| SU-001413 | P0019—P0051 | 33 |
| SU-001414 | P0018—P0074 | 57 |
| SU-001448 | P0046—P0059 | 14 |
| SU-001664 | P0001—P0055 | 55 |
| SU-001665 | P0001—P0020 | 20 |
| SU-001677 | P0037—P0064 | 28 |
| SU-001678 | P0001—P0018 | 18 |
| SU-001739 | P0015—P0034 | 20 |
| SU-002026 | P0040—P0055 | 16 |
| SU-002027 | P0040—P0047 | 8 |
| SU-002028 | P0001—P0049 | 49 |
| SU-002029 | P0001—P0018 | 18 |

另新读不可变基线第62065—62074行，其中第62068行为“第1001章 第二分身（上）”，以核987章题的实际文字和邻接位置；这些基线行单存heading-evidence.json，不计入818段。这是基线直接取证，不从清洗日志或桌面见证取文。十五个目标的完整基线行、定本段和拟新行另外已逐一读核。

## 受审P新读

完整阅读producer.md（含十五点论证、两条结构解释、版本和限度）、handoff.md、input-locks.json、handoff-locks.json、source-anchors.md、patches.proposed.json、issues.proposed.tsv、nomenclature-successors.proposed.json、name-successors.proposed.tsv、payload-manifest.json、verify_proposal.py。patch-anchors.json的重复完整行与source-anchors及patch载荷互校，其余全部位置/哈希/状态元数据单独读核。

没有运行P的read_evidence.py、build_proposal.py或verify_proposal.py，也没有覆盖P文件。P的window与evidence分批副本、source-evidence.jsonl及verification.json沿冻结锁继承；未将其全集称作文学新读。verify_review.py机械核了source-evidence.jsonl全部848行与正式段清单相同，不能据此把848计为本C阅读量。

## 前置依赖新读及继承

- 根AGENTS.md全文、宿主摘入的现行入口、本份短任务；未重读continuation页面或历史。
- data/governance/schema.md全文；data/nomenclature/schema.md定向查看NAME分类、status及历史不可覆写等匹配条文，未全文重审schema。
- data/nomenclature/batches/attempts/M3-persons-20261007-complete/adjudication.md全文，重点消费“尚须闭合”第3和第5点；不重判其199项文学或英语结论。
- bh/job-02/use-review.md第33行两项说明及E4全文（43—64行），仅消费十五点局部冲突与旧C未新读506P2的限制；未完整重读其余E1/E2/E3/E5。
- ay/job-06/decisions.md第108行两项说明和末节129—149行，作为本次依赖；没有全读其199人物新旧研究。
- 当前name-analysis.tsv只显示两项目各一条旧行，items.tsv只显示两项目完整行，chinese-origins.tsv只显示ZHOR-005071、ZHOR-005266完整行。P提案old_row、现行claim快照和notes旧新值均独立核一致。
- 标准novel_pipeline.py读导入区1—76行、validate_patch_ledger及apply_patches入口2134—2375行，了解安全读写界线；只调用validate_patch_ledger，未调用apply_patches。导入依赖由sys.dont_write_bytecode禁止产生根目录缓存。

M1/M2已通过状态继承宿主现行入口；M2 projection只核快照声明，未重新计算。P关于M2 screening、n/job-01与n/job-03未另有后继的定向研究说明继承本P，不自称重读这些研究内容。本C判断结构修复必要性另由当前NAME/items/claim实值及新读原文承担，未展开旧M2、TP、N0或人物全史。

## 纯机械读取

交接中64个输入/输出和dispatch条目核字节哈希，不等于64份全文文学阅读。基线、定本、段清单、旧patch账、issues、正式NAME/items/origins在脚本中为锚和差分核验而完整解析。有限NAME编号搜索范围为data/nomenclature与build/cli-construction中的*.tsv和*proposed*.json；非全球预留。搜索没有打开无关匹配文件内容。

本轮未外访、无新外源claim、未使用既有英译。新源证访问日为2026-10-07；旧claim日期和收据仅继承，不改写。没有自行安装提案、修改根、上游或宿主管理文件。
