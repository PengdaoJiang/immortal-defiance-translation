# M1 三字标准候选装配交接

状态：标准候选装配及QA通过；未正式安装、未登记本job收据、未改变接受状态。候选根位于 `build/candidate-root/`。本handoff只报告既有P/C/A裁定的机械表示，不增加文学决定。

## 输入锁与旧job续接

- 根A：`data/alignment/carryover/m3-local-three-20261006/adjudication.md`，SHA-256 `53779B70C90B8DECAA4A77AF088DE151C43D52DEEF321010EAB7F5EB93E79451`，真实A任务 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85`。
- P冻结handoff：`C6C24DC8BB5CD0D87990FBB14CCDC2639D200B096F82F31CB8EC6E1C52F22330`，真实P任务 `01a1109f-db65-7b52-b0f2-79b38596b972`。C冻结handoff：`F84D45556B8E15A735946156C94F3C46B0286E4FBDF750CF9E239A36E0B8879B`，真实C任务 `01a110b5-7d60-78e0-b98b-b51109b6b92c`。P/C各自的冻结输出锁全部匹配：756/566项；输入锁中分别775/776、1532/1533项匹配。
- P/C各有且仅有一项当前输入锁差异：历史 `AGENTS.md` SHA `8DE8BF93BDF59AEE9A98BFC83B8EF8EB185C1EC67D4BBA843FFE98D274411FB5`，当前SHA `6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F`。按本任务提供的10月7日授权规则变化保留历史锁，不回写P/C handoff；其余被锁输入和全部输出无差异。
- 已读取并核锁共同A、`inheritance.md`、`counter-review.md`及三个182批index。Index SHA依次为：`batch-index.json` `2F62B49F7B7EA276E90037B9EFDE81CC8158A372A67E8836CBF839268C7D4F0D`；`counter-review-index.json` `DBF42807360CDA964A79709230C44C9E8FA74B88E2D774D71FB1AF2D5BCE6BCB`；`adjudication-index.json` `50C2C5B43DC5868F609B2AD5BC1EC65EBD213231F08A5247170D6C849BA9CC63`。三索引顺序、批范围及A共同裁定锁一致；覆盖182批、2093范围。完整核锁见 `build/upstream-lock-audit.json` 与 `build/resume-preflight.json`。
- 旧assembly job的`stdout.jsonl`末条仍是item_45命令`in_progress`，没有完成事件；其候选registry还是正式前态SHA `F97295CDFA338F14576458D37C341806344461F3DC937C74D74773EB8358B6F7`，缺少生成critical和标准QA结果。因此旧job候选不作为完成交付。本job在进程内把锁定旧辅助脚本的输出根重定向到自身`build/candidate-root/`，没有运行旧位置、改旧脚本或让旧身份签署新行为。锁定pipeline `scripts/novel_pipeline.py` SHA为 `B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A`。

## 标准装配与QA结果

- `validate_task_receipts`：有效；候选registry 2835行、0错误。其由正式2289行前态、原546条旧M1行仅改`status/notes`为`superseded`、再按`created_at`追加真实P/C/A各182行组成。旧行身份、输入/输出锁和边保持；新行使用已存在的P1001—1182、C2001—2182、A3001—3182，不制造任务身份或本job收据。
- `validate_m1_alignment_batch_artifacts`：标准账本装配路径中364次调用（182批各两轮），随后最终显式校验182批；均无错误。
- `assemble_m1_alignment_ledger`：标准函数生成候选`zh-review.tsv`，覆盖182批、2093范围。候选critical由标准patch投影生成，SHA为锁定值`B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`，与P冻结critical逐字节相同；底本SHA `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`未变。
- `validate_chinese_alignment`：`valid=true`、`complete_for_translation=true`、0错误/警告；182/182批、2093/2093范围。状态为approved 2036、unresolvable 57；59条`unresolved-source-condition`关系保留。三处改字对应段落仍只有裁定的三段。标准结果及完整逐批调用记录见`build/standard-validation-results.json`。
- 首次恢复运行在标准validator返回后，旧辅助脚本因错误读取`scopes[].review_status`而在汇总处抛`KeyError`；标准validator实际以`status_counts`返回状态。最小适配仅按候选ledger的`scope_id`把`review_status`加入辅助报告中的结构scope，用于计数，不改validator、QA语义或候选内容。第二次标准QA完整通过并落盘。
- 随后的旧辅助脚本gate比较又把预期变化的hash本身误判为“非hash字段变化”。本job的finalizer只比较其余字段，并另核每个新hash精确匹配候选文件；五个M1锁之外的gate内容全部保持原值。未修改pipeline、validator、P/C/A稿或根gate。

## 精确候选及受控安装清单

以下为根当前前态与本候选的精确文件映射。该清单仅供根任务在授权安全点安装；本job没有执行安装。

| 根相对路径 | 根前态SHA-256 | 候选SHA-256 | 候选字节 |
| --- | --- | --- | ---: |
| `data/editorial/patches.json` | `CCF4550029DC1DA158FC13C296035D728D94B4C7A119D321596EF99F6D19B5ED` | `7A44AE5DE77FC6EAD45235B8E885F72B08D7EE810AD1F063808ECFCFF01CF4CA` | 170866 |
| `data/editorial/issues.tsv` | `228E3085D6F340F65FC3AF4F412FA18E9F32F57DBE2D62D8C6DBFED9806AB585` | `FAD28F800C353D86C1B900B63D7341E8858D6F2FA3E46506C16BE15564B5DBEB` | 44437 |
| `data/editorial/issue-scopes.tsv` | `6FEFD756E1158BBAE64D18A0A0DCCC6A5DCCDF76C8B6BA05E15E937AC9ED722C` | `43511281A43DD4E1DACEE54C2256F817EF21985D8EB25CEC44A040CBC11E1F50` | 32891 |
| `data/alignment/zh-review.tsv` | `182F74A31138400843FEB5146B7BD34323C5CD028388999D33A3C38A699B6601` | `2BCFD849AFF18959611F0FBE9119038BEE1392EB427BE68DBE461FAFCD3CD550` | 845695 |
| `data/governance/task-receipts.tsv` | `F97295CDFA338F14576458D37C341806344461F3DC937C74D74773EB8358B6F7` | `5EEFE9C5E05001FA6E0A408D32CC2ADFA6E0B6C7403E8FC630126698DA6E9BC8` | 1472179 |
| `data/editorial/gate.json` | `DEB800E2C48A6D43B7C7B6FDABC23526973AA69F865631A2C3724D1A0EF9A92D` | `57AAD0597534C078E5BD7451785FA96D86BCADD7DFC323C46DB271E6F876ED18` | 6481 |
| `build/zh-critical.txt` | `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00` | `B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0` | 20375172 |
| `build/manifests/paragraphs.jsonl` | `86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB` | `4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD` | 80835297 |

候选gate只更新原M1五项artifact lock的hash；`typo-candidates.tsv`保持SHA `F141003D6ED2999CB58BA0DE817C4EAF4BC471F2E6C5D33F21391E5EA4E87FA3`。M0及其它gate内容不变。546份P/C/A受审输出均已在根目标路径以其收据SHA精确存在，根操作是保留原字节，不重写dossier。完整锁差分见`build/gate-m1-lock-diff.json`，逐文件根安装表见`build/root-install-plan.json`。

`build/final-integrity-audit.json`核对了2857条副本记录：2854项只读依赖保持原字节；ledger、gate、registry三项源副本仍匹配复制时原锁，其候选替换值匹配安装计划；546份受审输出均匹配收据锁。根registry仍为前态SHA。保护文件与原保护hash见`build/root-protection-hashes.json`，包括M2 snapshot原SHA `104BB46B31D62A64D2AAC727DB822A62C08563DDC6D4506C3D2FB6739B9BD29B`。M1源更新安装后会使该M2 snapshot过期；此候选不更新snapshot、不声称M2或M3通过。根gate及其它保护项的复核无漂移。

## 交付边界与文件锁

所有候选、报告及安装资料都在本job。根正式registry、gate、校改表和定本均未写；`仙逆.txt`、冻结P/C/A、正式registry前态、pipeline及validator均未修改。交付状态不是自动accepted；正式安装和状态写入由根任务独立完成。

本文件的SHA与本job产物锁列于`handoff-locks.json`。该锁文件自身自排除；其余产物及上游关键锁逐项列明。
