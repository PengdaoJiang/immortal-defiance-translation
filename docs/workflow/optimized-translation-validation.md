# 优化版技术验收记录

本记录对应新增 `scripts/optimized_translation/` 的技术接入。基底为 `5c6c074c56e57c2a550aaed0eca2db27f3c95130`；只新增实现、测试、可重建输入索引和说明，不修改源文、正式译文、P/C/A 原件、批准、hold 或安装状态。四条已裁译文的真实试验发生于隔离候选，不是正式安装。

## 两项硬门槛

- 日常路径不调用全书 cold、build、restore replay。正式热入口将这六个旧重型钩子显式禁用；缺准入或身份不匹配就停止，不自动重建。源索引首次生成后，候选准备只取当前范围和必要直接证据，不递归把旧责任链变成运行依赖。
- 四条已裁正文修订增加 62 个 native 对象。相同无 delta/无复用压缩设置的增量 pack 为 **44,543 字节**，对应 loose 对象实际存储 **44,886 字节**。本次含故障和重复恢复的全部小型 host/journal/checkpoint 证据另为 35,792 字节；没有复制全书或生成第二个 full pack。普通查询不再为每个 root/target 累存完整 SQLite 结果；真实运行没有 query-cache 文件，136 次合成普通查询亦无创建或增长。

## 一次全书新实例验收

最后一次构建使用与发布包相同的最终 runtime/core/build 身份，而不是将旧代码结果改签为新代码。发布传输阶段另将一份大元数据拆成小块；重组字节与实际构建输入逐项完全相同，见下文：

- host SHA-256：`616c7d97ef4313e207f8a86fa19772de3f4e8b32965cf0a531d8fe128fdd8c75`。
- bundle SHA-256：`df427171e4e1d086072ba4b1f73803f80c8a0a4d15949b915fff3f735af16ffe`。
- compound pin：`537edf1b28deb3c5b37ffbab11791edb996dc4cf5fb26ccd847ebd222624b891`。
- N0：`ec54f7cf495154a5232b75f70d33959ac1b07b3a`。
- 独立预期并实际相符的 M：`1296168aa686fe1a65fd09019e5cb0274aaf7db9`。

从精确 Git 原件重建输入：2079 owners，111 份保留旧 target payload，原始 payload 共 69,286,076 字节。捕获基底 `d9d535cf46669c132d00c744d562c7dc798bb853` 与此次合并基底只有三份工作流文档差异，文学/源数据对象未变。

全书构建、闭包核对和有界 full pack 输出共约 659.8 秒。共 365,767 条记录：241,394 nodes、120,697 coverage、3,676 notes。生成 55,373 个 Git 对象，full pack 为 139,594,186 字节；实际 SHA-256 为 `e7b33d3ed1b7173635512d2ee502b6127698307a8309df524664bf027d00a219`，额外 `index-pack --strict` 通过。父进程观察 worker 正常退出并回收，核实际输入、inventory、计数、独立 roots、代码、grant/checkpoint 和 pack 后才签发实例 host。

这是明确的一次新实例准入，不属于日常工作；完整输入、pack、native 数据库和机器身份留在可重建工作目录，不提交项目。既有失败诊断与旧版测试仍作为历史证据保留，没有覆盖成成功或伪改代码 pin。

## 真实小修订与恢复

在同一已准入实例，准确使用既有两份最终 A 的四条 en 修订，覆盖三个单元。CAS 前中断、CAS 后中断、两种恢复、重复恢复、正常 apply、重新打开查询和零变更同步均成功；全过程 5.76 秒，热路径 cold 调用为 0。新 native H 为 `36301b9013bfc89ff5df4479eea2fb47a9503c2a`。H 是技术投影根，不是文学 main commit。

14 条 V12 既有 segment notes 与 200 处 missing 状态逐项与 Git 候选比对一致，版本绑定保持当前。这四个实际改动位置都没有既有 note，因此该试验不冒称“修改带 note target 后的一切语义”已被覆盖。完整准入已核对全书 3676 条 notes。

## 保全与明确限制

Git 领域原件继续是唯一文学权威。真实 P/C/A 身份、结论、适用范围、条件、voice/disclosure、源疑、冻结 M5、当前 M6、已冻结未安装内容都保持原状。native 强制 UNKNOWN/pending 不会授予或撤销文学批准、责任、实际采用或 hold。此次未重新下载或复审全部 Git/LFS 历史，也未删除或重写它们。

当前接入实证两份 V08/V12 A 协议；另有新增/替换/删除 notes 的合成完整直接 P/C/A 测试。未知 A、源 basis 或 schema 明确停止。Git notes 保留 missing/null/空串差异；native 尚不支持 note 新增、删除、改绑定，这类准确领域事实不能静默投影或丢弃，必须失效不适用的投影。Git 与 native 不是跨库原子事务；版本不相符时不能把旧 native 内容当当前。

最终同 pin 的 127 项 runtime 测试、25 项领域/可移植入口测试，以及两 owner 完整可移植工作流通过。后者覆盖 source 变化传播、CAS 两侧恢复和错 host/stale latest 拒绝。独立审查没有当前声明范围内的剩余阻塞。

平台契约按能力而非操作系统名称选择。SQLite 互斥、持久文件/目录写入、ref fence 和有界进程服务被隔离在受 pin 约束的适配层。只在本次环境和注入故障下完成验证；不声称所有其他平台已通过。缺强语义能力会明确失败。fsync 成功不是断电硬件认证；资源限制是每进程而非整个进程树总额；Git 共享 main 回滚用新 revert，不强推。

机器可读计数、身份、增量大小和原始实验摘要 hash 见 `scripts/optimized_translation/TECHNICAL_VALIDATION.json`。具体使用命令见同目录的 `optimized-translation.md`。技术合入不自动任命文学作者；后续由现行唯一出口交接规则记录接管并准确安装既有已裁内容，再继续 M6，仍在 M6 结束处暂停。

## 发布传输包装

单次大 GitHub 写入未完成，因此将 1.07 MB 的压缩 owners 索引拆成 17 个小文件。读取器先核每块身份，再核原完整压缩及展开身份；五份逻辑元数据均逐字节等于真实全书构建的输入。四项破坏负测和完整读取测试通过。runtime/core/build 代码及所有原始文学输入未变，未重跑全书。证明见 `scripts/optimized_translation/provision/TRANSPORT_REPACK_VALIDATION.json`；此处只改变交付包装，不改文学语义或既有运行时 pin。
