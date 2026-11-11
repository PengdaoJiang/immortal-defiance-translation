# 灾后 scoped builder 新候选

这是灾后新候选，不是原 r28 原字节，不声称等价复原。仅交独立技术 review，未授权运行正式备份、提交、上传或推进 M6 终验。

## 已读证据与对应

- 已读真实末包 `packages/m6-continuation-1834-units-2e0224a-20261111` 的 CHECKPOINT、README、manifest、strict-pack 输出和 bundle 头；前包 `m6-continuation-1786-units-v08-approved-595c893-20261111` 的 manifest；已有 inventory/imported-chain 仅用于定位。没有重下载、重验整链或全源重哈希。
- HEAD 技术目录文件名检索未发现较早 checkpoint/backup builder Python；精确 builder 文件名 Git 路径历史查询无结果。因此没有可宣称原字节恢复的来源。
- 原六成员不变：CHECKPOINT.json、README.txt、project.bundle、verification/committed-diff-manifest.json、verification/git-bundle-verify.txt、verification/strict-pack-index.txt。CHECKPOINT 的 v1 字段及五成员哈希列表、committed manifest 的 status/path/bytes/sha256/git_blob 字段均沿用。
- BASE/PREV/PREVSHA 默认绑定最后真实包：2e0224a1669463cc569e62a559620132805a0d7b / private-drive-7e3fad610d6db5e42d / d44471130a998e14b5f203970e41a025d4599a6f4d01b1449d009d6eb646df97（已知原包927985B）。其前置595c893b7623ead0bad7f3a83d693d0d49cc02ac / 1f-tu35GTzmqq9iFN5FtJc71w50eKODJQ / c669d4d324799f93ffffbb80c4ef15ab1bf27a833ed0051e0d734216c51cf19d（3372331B）。不把前前包误当下次BASE。
- 继承 <13 正文卷、TR-META approved、PROJECT 未开始且未批准、M7 未批准。明确拒绝13卷及最终四路径；不改终验适配。包控制从固定 commit 读，不读 WIP，不执行文学QA。
- 旧 allowlist 原代码不可得；本次保守白名单由末两包实际路径和已知 M6 域构成，并非声称还原全部旧白名单：data/editorial/m6/、六位SU单元JSON，以及status.tsv、package control、receipts.tsv、原执行入口四个精确文件。新增 metadata/issues 或其他必要路径必须独立有界review后明确适配，不能静默放宽。

## 使用与范围

独立 review 通过后，正式 writer 可 importlib 加载并设置 BASE/PREV/PREVSHA，然后调用 main；既有 --head/--output/--units/--paragraphs/--summary 保留，新增必须 --previous-zip 和可选 --repo。--output 是不存在的 .zip，父目录必须已存在。必须传40位固定cut。summary及覆盖数由正式 writer 提供，候选只检查计数范围，README明确它们未被重新计算，不把这些输入当文学接受证明。

输入上包只核验这一包的raw SHA、6成员、全member SHA、cut/schema；Drive身份依靠正式 writer 已核上传记录，脚本不联网验证。输出旁附 `.zip.identity.json`，保存上包及新包完整 raw/member 哈希和bytes。新Drive ID在上传前不可能存在，因此 current.drive_id=null、not_uploaded；实际上传者须在原有上传回执中绑定真实Drive ID及相同原包SHA，不能声称本候选已上传。此侧车不是ZIP新成员，也不假冒原CHECKPOINT schema。

精确 BASE..head bundle；临时bare仓库只借源objects只读alternate，生成及strict index-pack --fix-thin均写临时对象库。逐commit检查路径，拒绝merge/root、删除、非普通文件及净diff隐藏的越域变更；最终manifest为端点真实Git blob。先用对象元信息限体积，再读取增量blob及打包。硬上限：300 commits / 2000 touched paths / 10000 objects / 单object8MiB / objects合计32MiB / bundle16MiB / ZIP17MiB。它们是新候选保守限制，不是捏造r28旧常量；超过停止review，不能自动增大。

包不含LFS payload、历史基线、补链bridge、源索引或运行资产镜像。恢复必须已有真实前置Git及LFS基线。不创建定时任务，不改约40+分钟原私有Drive频率，不上传GitHub。

## 验证与限制

仅 `python -B test_candidate.py`，7个tiny临时Gitfixture：精确cut/WIP排除/真实bundle恢复、错误上包raw哈希拒绝、非固定SHA拒绝、先改后删core隐藏变更拒绝、13卷边界拒绝、对象大小限额拒绝、最终snapshot路径拒绝。初次strict thin-pack缺--fix-thin失败，已在临时对象库修正后全部通过；没有改正式对象库。

未执行正式builder、正式backup、整库test suite、全源hash、全库QA、cold/native、全文学评审、终验、安装、commit或任何上传。候选未获独立review。它恢复安全的未终验增量能力，不证明当前M6完成或所有灾后资产已恢复。
