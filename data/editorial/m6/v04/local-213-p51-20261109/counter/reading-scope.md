# 窄 C 的真实阅读范围

身份 `/root/integrate_optimized_mainline/review_v04_213_subject`；固定 Git `9eee864d96e42275723b512c336e679394b39a82`。受审 P 为 `/root/integrate_optimized_mainline/repair_v04_213_subject`，其历史生产基底 `46a33d67b2a2444e7cebed175353771aea69dccd` 原样保留。本人对新候选独立反审，不继承别人的已读计数。

## 读了什么

1. 后继 P 的 producer-reading.md、changes.json、input-locks.json、output-locks.json 四件完整；初次合并输出被截断的 changes/input 另分片完整补读。所有准确 bytes/SHA 及固定快照匹配。
2. 原整片 C 的 counter-review.md、reading-scope.md、output-locks.json 完整，input-locks.json 只读 header、target_bases/4–5、actual_reading_scope/4–5 与完整 C_disposition。C-R1 和 C-P1 的全部相关判断实读。其三个子件均核锁，但未把对输入清单的机器核验记作全清单文学阅读。
3. 原 P 的 changes.json 本轮只机械核其完整身份、12 条 path/pointer 与本变更不重叠；原根及子件身份由后继 P 的直接输入锁有界核验。本 C 没重新审那 12 个 after，也未完整重读原整片 P 报告。
4. AGENTS、style-guide、taste-profile 完整，translation-production 第1–102行（到 M6 完整节），优化入口完整，Snapshot 实现第1–125行、scoped_source 完整用于确认有界 API。
5. 必要姓名／fiend／notes 的准确原件选择器均在 input-locks.json。旧 A 的明确条件继承，没递归旧史、重读所有 actual_uses 或声称新外访。

## 真实正文范围与次序

- 213P24–52：29 段完整 critical／当前英语，源行12822–12850；题“收宠 / Taking a Pet”及完整顶层元数据、unit.notes。派遣、探查、崖壁破开、追击到许立国停声。
- 214P1–22：22 段完整 critical／当前英语，源行12854–12875；题“蚊兽 / The Mosquito Beast”及完整顶层元数据、unit.notes。扑击、后方观察、镜斗、捕获到第一次喂内丹。
- 213P51 的完整 critical／准确 after 单独重新并置，核语法及源锚。
- 随后另轮依相同源序，只显示完整候选英语，连续读完51段。候选仅在213P51使用受审 P after；原12改没有落在这51段，不混入本 C 建议。

这共51个不同段落，不把两轮相加成102。未读213P1–23、214P23–32或209–216全部703段正文。场景足以检验这一次主语移交，并不授予整章、整片、整卷或M6接受。

## 源认证与阅读的区别

使用父目录 pinned-source-index-v2.json（539241B；SHA256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca），调用 Snapshot(R,固定commit,index,indexSHA) 与 scoped_source.read。各次为两 unit 装载84个 paragraph记录、2个 unit记录，源区间共61665B；这些是机器认证量，不是84段文学阅读。source_line 不当 JSONL 行号。没有全源重哈希、重索引或新 admission。

31项 P 直接输入逐文件与其锁及固定快照相同；不递归里面的旧路径。必要当前领域原件才列为本 C 直接阅读边。213／214完整文件字节均与 P、原 C 的基底一致，后继 P 的根和三子件均与本固定快照相同；无需因历史提交号不同而重建旧树。

两章顶层 notes 都是非空历史路径字符串，完整原值保留；52+32个 segment.notes 全 missing，其中51个实读段逐段展示。原 notes 的留存领域说明完整读过，不要求旧 build 工作树存在。

## 输出与尚缺的责任

输出只在本 counter 目录：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。前三件完整回读后首次生成根锁，根锁也完整回读。C 支持恰一个完整 after；不同真实身份的整片最终 A、正式组合／安装和 C-P1 呈现处分仍非本 C 已完成事项。无助手，无正式写入、Git/Drive写入、cold、全库 QA 或 M7。
