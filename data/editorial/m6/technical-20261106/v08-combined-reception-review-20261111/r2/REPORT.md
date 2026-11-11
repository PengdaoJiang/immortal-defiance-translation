# V08 r2 独立技术差分复审

## 结论

**PASS，仅限下列 exact r2 技术候选。** r1 两项必修问题均已关闭；没有额外函数、非函数语句或正式写入口变化。实际新 P/C 两视图的纯 metadata 形状亦与 r2 reader相容。父可据此对 exact full patch 作正式应用决定；本审没有应用，也不代表真实 final-A、prepare、一次QA或apply已经通过。

审者仍为 `/root/continue_m6_correction/review_v08_combined_reception`；原候选作者仍为 `/root/continue_m6_correction/prepare_v08_combined_reception`；唯一正式 writer仍为 `/root/continue_m6_correction`。

## 精确审查对象

| 对象 | bytes | SHA256 |
|---|---:|---|
| r2作者identity.json | 3915 | d5f467411e78fe051db381428076ce05d804a261999b908fc2d696b986be6128 |
| r1-to-r2.patch | 1722 | 370ab709219d17416bb67f4db7fecb0aca528d4822f637b492e174ec4eb78982 |
| 完整receiver-v08-r2.patch | 17421 | 6451c2b82e8c6977339b2959b30c059d6ecef0e971c7fc8a4cbe661d5f931726 |
| 完整r2 receiver候选 | 120190 | 0608c4e2a45aa13fa0b7c2b05003e6f63131e30367cc3f4f9602f8209b766a15 |
| 当前未替换receiver基底 | 106062 | d40d8245db018d61631b1ce0618d950098e264b2a69d5f522b7892a7b20151e8 |
| r1 receiver候选 | 119646 | 0841c271f3c82f7dfe1d16ccb7708f7c067cd43b6fc95f3e384678dfa2fa69c6 |

r2作者域为 `data/editorial/m6/technical-20261106/v08-combined-reception-candidate-r2-20261111/`。完整候选仅在 checkout父目录的 `v08-combined-reception-r2-testing-20261111/receive_volume_candidate_r2.py`；该临时位置不是新的文学持久地址。

作者identity列出的所有outputs已逐件校验。由实际r1→r2、基底→r2重新生成的两份完整unified diff分别逐字等于上述patch。r1独立审报告SHA `d033caa32e6ebe61792a7efa620962cd1a647d1a5bc108807ec658d2e465b030`、身份SHA `6abd2f28014eba36672911c0fa5f6f8b8e8d606001754980c44c4c8b5973edb9`已再核验，原件未改。

## 两项问题关闭

1. **R1-1，A首冻不得早于所选新C。** r2只在严格V08的`v08_role_views`中解析`roots[2].first_frozen_at_utc`，要求A为aware UTC、所选C为UTC，并比较A≥C。原件/P/C已有aware检查仍在。相等UTC与更晚的微秒`+00:00`接受；原复现的早一秒、naive A和非UTC C拒绝。缺失或坏A时间按KeyError/ValueError失败关闭，不会当作通过。没有自动写入、生成或调整任何文学时间。
2. **R1-2，C subject alias一致性。** P的mandatory subject约束不变。新C可以不带`subject_sha256`；若出现，必须与已经强制等于FINAL的`candidate_subject_sha256`一致。矛盾值与显式null现在拒绝；不存在仍兼容。没有要求旧C原件新增字段或重新签名。

AST逐函数比较证实仅`v08_role_views`不同。其余所有函数包括r1 `prepare`、`main`、完整`apply`、普通whole-volume与V07函数全同；所有非函数顶层AST亦全同。因此r1已审的exact原件/直接边、五身份/两组件/三primaryreceipts、全subject/census、notes/254retention、单次selected QA、allowedwrites与原writer rollback结论可继承，不需要重跑整套旧suite。

## 实际新P/C视图纯metadata核对

实际读取且核对以下两根、其own children和input manifests，没有递归跟随source/naming/history引用：

- P：`data/editorial/m6/v08/volume-producer-names-reception-view-20261111/output-locks.json`，12177 bytes，SHA `d4d3b3fc1b32cfd45cf8df63819d657fbf9c7d1cf9198806ba7605a7cea649f1`。input12721 bytes，SHA `712bd4b66b6e48640e3039c130f65443c23d5bc4e459ed22a8533e45be4847d3`；首冻`2026-11-11T16:44:06.059320+00:00`。
- C：`data/editorial/m6/v08/volume-counter-names-reception-view-20261111/output-locks.json`，13493 bytes，SHA `0fb68a3e5306e2bdf3c5289b62fda901896ec30b6822a37f11f3d1f2c48e9675`。input15454 bytes，SHA `5d8bb0c9fee61db9708b5cb0dbf3a151d788c047623575e0f433a3efa237dec4`；首冻`2026-11-11T16:49:30.659763+00:00`。

上述实际两根通过r2 `v08_role_views`的P/C部分、`v08_producer_fields`、实际`governance.verify_handoff_files`，以及现有combined reader的`_role`和`_counter_producer`纯metadata检查。新C直接绑定上述新P根与其全部own outputs。四原根及全部own children的保护集合与原根输出逐项相符（共17个独立地址，未写死每根都是三个孩子）。原文学孩子身份不变，实际P26/26与C31/31分别保留、full-volume personal read为false，scope精确SU875–1122/248。三种subject身份一致为BASE、EIGHT与父供FINAL12 `A49F8259127450553BAB2F9272433762C24860A14EA422E435B49C5D7129CE86`，实际P的string confirmation可由原governance解析。

**没有读取或运行真实final A。** 为调用这一个P/C shape helper，测试在内存中明确标注一个“synthetic metadata only, not final A”时间哨兵，时间等于实际C。它不是A artifact、不是A实际冻结、不是最终A接受，也没有落地为文学证据。正式接收仍必须另行使用实际A根、其真实晚于C的首冻、完整阅读处置及exact direct selections。本审不提前证明未来A协议或正式contract。

## 实际测试与边界

命令：`python -B -X pycache_prefix=<本审r2目录>/fresh-cache-never-created <本审r2目录>/check_r2.py`。

最终10项exit0，0.221s，见`test-results.txt`：2项独立exact diff/AST和实际P/C metadata检查；8项只取作者r2 fixture中的相关反例/边界。不运行其完整12项，也不重跑r1 28+4、独立r1 13或旧V07 suite。作者完整12项结果仅作为hash锁定既有记录阅读和复用。

本审同10项共跑两轮。首轮有一个本审harness断言错误：把四原根/孩子的unique保护地址数假定为16，而实际为17；原receiver/helper未失败。已把本审断言改为从四个exact原根的真实outputs导出的完整集合相等，不再假定孩子数。第二轮10项均通过。这不是修改候选、文学证据或缩小原有保护集合。

真实prepare0、apply0、target QA0、源container读取/重hash0、cold/native0、Git/remote0、正式ID分配0、正文写入0。没有复制整卷或整repo。本审仅新写本目录；r1冻结审件、r1/r2候选、当前receiver、scripts、实际P/C视图及其文学原件均未改。本PASS仅解决技术候选可应用性，不是文学C/A或正式接收结果。
