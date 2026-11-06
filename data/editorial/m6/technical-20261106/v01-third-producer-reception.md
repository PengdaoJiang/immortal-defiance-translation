# V01 SU15–28 零差分 P：窄接收

技术辅助：`/root/m6_entry_support_sol`。2026-11-06，Asia/Shanghai。仅接已实际交付这一P，不预做尚未交的后续P。根已派不同C，本机械接收不阻挡其独立阅读、不重复派工，也不授文学接受。

## 结论与冻结身份

本P机械就绪。实际UUID `01a1aeaf-2dab-7552-8459-d5141003c345` 与唯一真实thread.started、唯一turn.completed及completed host request一致。requested/启动args明确Astra/xhigh/default；不推断服务端不可见路由或ephemeral身份可继续运行。第一JSONL身份行含终止符77B，SHA `DD53278EFB5118053B4C8D22392EB4E2D7E33DDF15EA9C71FBDCCEAB6B9E1A66`，与原锁精确吻合。

本人冻结确认明确：452段双语与完整英语顺读、14题及notes，准确候选就是原样target_bases，变更0。原 `outputs` 数组（不是files）由现有 `verify_handoff_files(..., kind='outputs')` 核3输出的hash/bytes，未改锁。

| 原件（前缀 data/editorial/m6/v01/read-015-028-20261106/job-01/） | bytes | raw SHA256 |
|---|---:|---|
| output-locks.json | 2491 | 559F24F68DF4E5FD77A47F3704071412BF0BF58098CF1B590E4AC1B305798C60 |
| producer-reading.md | 17706 | 3BA093F09661595C1C7C88C78B4DB5811824C88DBECCCF4E302F76A0B4F22686 |
| changes.json | 665 | 160549FCAA99F3813FA6058CB295BD1096EB36838E5B0059C18350EE4B9FEA9A |
| input-locks.json | 25948 | 70024A43C31491E5560734D8630130ED13D00283FCAF5A8AC8F07E5DA086F0E9 |

## 输入实查范围

原input-locks的三个明确集合分别消费：`files` 12项、`target_bases` 14项、`neighbor_inputs` 2项；不是把非同义字段改成generic aliases。

files中9项与此前V01已核相同公共/准用版本完全同path/hash/bytes，直接复用；只核3个新增必要领域原件：

- `data/editorial/m5/local-20261025/early-new16-next/original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU020.md`：3126B，SHA `E32C83653CD1350A7666B84C3912C3EF5AAE374D4508A71C613D50E014FDFAFC`。
- 同目录 `production-notes-SU026.md`：3614B，SHA `D0A3894A8443CE0F547FE816B14FF00D6AF8E1472B8064FF6366F6212B0D151B`。
- `data/editorial/m5/local-20261022/v01/original-evidence/m3-final-four-repairs-c-20261018/units/SU-000021.author-successor.json`：11269B，SHA `E1216A0D9296337A8FA5663497D61EC77A85612E87A69E05D83FFEA9AC4FBCB7`。

14个target_bases当前raw bytes/hash全部核同其锁；它们各自明确的Git edge均指 `edb8cca217b424e02b647f79716cbddfaba9e7fc` 相同unit路径。仅用现有GitPinnedEditorialView读取这些准确blob并核同14锁，不搜索hash、checkout、恢复旧树或递归历史附件。没有重办上游文学审查。

两邻单元只按P锁的实际版本读取：

- SU14为已经合法M6安装后的当前版本，11973B、SHA `AACD3926356F5AAC5AA5595B7C6980981E0F780FDE07F8B15362A0857B8F4313`，核同。**未拿edb8旧wholeunit SHA要求当前SU14相等**。
- SU29当前11355B、SHA `A14F01EB4F982FB46FD6E03F87927620C99C9D43968BF569EAE64F54EFDC9068`，核同。

邻接只定位SU14P30–33与SU29P1–4的8个源/目标锚，排除在452中，不作SU29新P、全章审查或接受。

## 源覆盖与空delta

既留source-units/paragraphs原件只选assigned SU15–28的稳定ID与元数据；source_line未当JSONL行号。段数依SU顺序为 `27/28/32/29/34/32/33/31/35/39/33/33/33/33 = 452`。各目标的source_critical_sha256、源anchor hash、完整有序source ID数组、首尾target/source IDs、题名与源metadata逐一核同；452个segment均为非空英语，14个unit notes字段存在，status仍draft。源段的zh_critical自身hash也吻合其已锁记录。这是机械覆盖定位，不声称本辅助完成452段文学审读。

`changes.json` 明确 `changes=[]`、`change_count=0`、`retain_exact_locked_bases`，与output/input锁一致。候选精确等于14份target_bases原bytes；不重序列化、不写候选镜像、不为制造修改动notes/题/源映射。没有新实际写入对象、subject或receipt。

## 限度与交接

本次没有调用finalcandidate validator QA、stage QA、prepare或writer；只做这份P所需身份/锁/基底/coverage/零差分断言。将来C/A若仍确认同一零差分候选，可复用已有同态有效QA，不因换角色机械重跑；若有真实新改动，按实际变化另议，不由本件预设新门。

独立C/A仍须履行完整assigned文学职责；零差分不表示独立批准或整卷完成。既有未知、mandatory-note及声源/命名限制不因本P关闭。本文单份结果已先报根；未writer/ID/正式表/Git/远端/派生、新脚本或预做后续片。
