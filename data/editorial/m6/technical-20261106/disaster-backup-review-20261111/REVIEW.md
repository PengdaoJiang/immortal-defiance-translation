# 灾后轻量备份 builder 独立技术 review

结论：ACCEPT，限定为当前未终验 M6 的 committed scoped 增量。没有阻止当前用途的必要代码更改；不是原 r28 字节恢复认证，不是文学接受、正式打包或上传回执。

Reviewer：/root/continue_m6_correction/review_scoped_backup_builder。检查时仓库 HEAD 为 2e0224a1669463cc569e62a559620132805a0d7b。候选身份：build_scoped_candidate.py 11678 bytes，SHA256 1a39d8fa9711449640841f1105e5f3a8d9555b59db58db776f4a2ee75f060d82。README.md 与 test_candidate.py 也与作者 CANDIDATE_IDENTITIES.json 相符。本 review 未修改这些文件。

## 已核结论

- 输入必须为完整40位 commit ID；rev-parse commit 校验、BASE ancestry 和非空范围检查有效。只用 pinned Git bytes，不读工作区内容。临时 bare Git 仅借源对象库的 alternate；bundle create 与 strict index-pack --fix-thin 的写入在临时对象库内。bundle 的实际头必须恰为 BASE prerequisite 和指定 HEAD；不通过外部文本假定 prerequisite。
- 每个 BASE..HEAD commit 的单父 diff 均核白名单、A/M及普通文件模式。merge/root、删除、symlink/submodule及先越域后恢复的中间变动均不能被最终净diff隐藏。endpoint manifest 的 blob SHA/bytes 来自指定 HEAD。当前 allowlist 不包含最终 snapshot、PROJECT approval、delivery gate、metadata/issues 等其他路径；未放宽全仓。
- 六成员及 scoped-m6-local-checkpoint/v1 字段沿用末两包，CHECKPOINT 的五成员表和外侧回执六成员表共同闭合；新包 raw SHA 位于外侧回执，避免自指。末包原 ZIP 927985B 实际 raw SHA d44471130a998e14b5f203970e41a025d4599a6f4d01b1449d009d6eb646df97 已核，六成员及所有 bytes/SHA 已核。详细结果见 verified-inputs.json。只核该原包，未重验整条链。
- 上包 BASE/Drive ID/raw SHA 分别为 2e0224a1669463cc569e62a559620132805a0d7b、private-drive-7e3fad610d6db5e42d、上述 d444 SHA。前前包 schema 与末包的 previous 绑定一致，为595c893…/1f-tu35GTzmqq9iFN5FtJc71w50eKODJQ/c669d4…；未把前前包误用作下一次 base。Drive身份采用父方已核记录，不声称重新联网核Drive。新Drive ID正确保持null/not_uploaded；真实上传后必须由上传者把实际ID与同一raw SHA绑定于真实回执。
- 300 commits、2000 touched paths、10000新对象、单新对象8MiB、合计新对象32MiB、bundle16MiB、ZIP17MiB为保守上限；超限拒绝。未引入全源hash、全库QA、cold/native或旧suite。体积检查限定增量对象，不是全仓大小认证。继承对象若复用于新路径不算新传输对象，endpoint读取仍依赖已有受信Git基线。
- committed controls 强制正文 approved 数少于13、TR-META approved、PROJECT not-started、bilingual_edit_approved=false及local_master_accepted=false。这不证明文学正确性，也不能继续到M6终验/M7。units/paragraphs/summary由正式writer提供，README已明示未重新计算；1834/106646及2238en/19note等当前进度不由本review重新认证。
- 父方指定 index、volume helper、rolling candidate 三条持久路径均落在现有m6技术域白名单，合计735889B无需扩白名单或提高限额。仅按其 committed 版本进入增量。539241B index、141818B volume、54830B rolling的内容正确性另由对应技术review负责。本次不复制部署文件。25,743,168B补链bundle是独立已验文件，不塞入此ZIP或放宽schema/上限。

## 新增小测试与证据复用

复用作者7项tiny测试记录，不重演原suite。本review在自己的临时小Git目录独立运行6项新增测试，全部通过，临时目录已清理：symlink拒绝、匹配rawSHA但成员篡改拒绝、已有output不覆写、M7 gate拒绝、无祖先BASE拒绝、新包raw/全members/CP五成员/previous绑定及未上传状态闭合。见 test_additional.py 和 additional-test-results.txt。测试只生成fixture包，不生成项目真实备份。

## 操作限制及说明

正式writer仍须选择已冻结且获授权的实际commit；通用m6路径白名单不识别文学冻结状态，因此不能把未冻结文学WIP先commit后误称可备份的正式接受结果。当前只备份恢复P/C小件、获准技术资产、workflow恢复记录。未提交/未跟踪WIP不会被读取。

README的“不含源索引或运行资产镜像”应理解为不打额外整套运行镜像；本次明确选定并commit的三份小技术资产会随Git增量进入包。建议正式操作说明写清这一点，避免读者误以为白名单会排除它们，不需改变代码或添加整仓路径。

未来whole-volume metadata/issues等必要路径及13卷/PROJECT边界须另作窄review，本结论不先行授权。原约40+分钟频率、私有Drive用途不变，不上传GitHub。不带凭据、不联网、不创建自动化。

未执行：正式builder/备份、上传、commit、安装、文学判断、完整全库验证、全源hash、全链回放、LFS/native重建、恢复完整性终验或实际输出中断/崩溃恢复测试。输出ZIP与identity侧车并非原子二文件事务：侧车写入失败时须视该次为失败并人工核实文件状态，不以ZIP存在视为可上传成功。当前同步流程有显式返回值/异常，不构成当前用途阻塞。

全部工作已停止，无后台读写，父方可迁移工作树。
