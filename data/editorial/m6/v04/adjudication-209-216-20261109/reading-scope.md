# 独立 A 的实际阅读范围

A：/root/integrate_optimized_mainline/adjudicate_v04_209_216。
固定 Git：8dbefc73279dad813d6bf464df72ac9d39f8a68d。2026-11-09。
这份读域是本人实际完成记录，不借 P/C 的阅读数，也不是未来阅读计划。

## 中文／英语正文

通过 Snapshot(R, 固定 commit, 外部索引, 索引 SHA) 与 scoped_source.read 有界读取生成 critical。索引 pinned-source-index-v2.json：539241 bytes，SHA256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca。source_line 是原始源行，不是 JSONL 物理行号。源输入和索引的选定 ranges 见 input-locks.json；没有全源 cat、重新导入或重建。

八个单元逐段全读如下：
- 209P1–103，103 段，source_line 12382–12484。
- 210P1–100，100 段，12488–12587。
- 211P1–134，134 段，12591–12724。
- 212P1–68，68 段，12728–12795。
- 213P1–52，52 段，12799–12850。
- 214P1–32，32 段，12854–12885。
- 215P1–103，103 段，12889–12991。
- 216P1–111，111 段，12995–13105。

合计 703 段；对应八个完整 title、unit.notes、source-unit 元数据和全部 segment.notes presence 状态均看过。逐段英语是固定八个基底在内存上施用准确 original12 加 subjectRepair1；不把原 12 单独候选误作当前十三改。两份 changes.json 的每条完整 before、after、critical 和理由也另行读过。

实际双语显示批次：209P1–52；209P53–103；210P1–50；210P51–100；211P1–47；211P48–93；211P94–134 加 212P1–25；212P26–68 加 213P1–20；213P21–52 加 214P1–32；215P1–54；215P55–103 加 216P1–22；216P23–71；216P72–111。上述批次实际可见，无未补的输出截断。

完整双语读后，另轮去掉中文、按叙事顺序连续读 703 段候选英语：209／210，211P1–80，211P81–134／212全，213全／214全／215P1–30，215P31–103／216P1–45，216P46–111。首个 209／210 英语输出在中段截断，已单独回读 209P90–103 和 210P1–10 补齐缺失及两侧衔接，再继续后文；未把一次截断的输出冒作完整阅读。该二轮不是仅查十三处变化。

## 两端接口

本人读了 208P98–107（10 段，source_line 12369–12378）及 217P1–13（13 段，13109–13121）的完整 critical／英语。208 是当前已安装前片的精确接口，217 是当前固定后片基底。正文独特实读源段总计 726，703 个本片加 23 个接口；接口不计作本片保留段，也不宣称读了 208 或 217 全章。

scoped_source.read 因索引粒度会取所选 unit 的源块；仅块被读取不等于本人文学阅读了全部接口单元。未见、未读的同单元余段不列入阅读数。

## P/C、必要原件与 notes

完整阅读四份 P/C 判断、原十二改与后继一改、两个 C 的 reading-scope、四根的范围／责任／未完成声明。完整核验四根各三件共 16 件直接输出。四 input-locks.json 只对直接 edges、目标、源范围、角色与未决字段作机械核验和选择性人工阅读，不将其大历史索引全部算作新文学阅读。早先显示截断的原 C 第二至第四项意见、SU211 生产说明和 taste-profile 均另次补读了完整相应范围。

AGENTS、translation-production、translation-style-guide、taste-profile 及 optimized-translation 实际全读。生产说明取回 SU209–211 的整段范围和 SU212、储物袋后继、SU213、214、215、216 的完整实际说明。八 unit.notes 全文和 703 个缺段注状态均保存，不把 notes 缺失改为 null／空串。

直接读了 SU209 本地 A 完整处分及 SU215 中文、本地英语 A 的完整判断，保青云丹、朱果 plant、罗月、店阁异地及俗语责任。未再追溯所有旧 P/C 或外证页面，不冒用旧 A 的访问日期为本人访问。名称继续继承有效准件，未新选词。

为 C-P1 直接读有效 ALLUSIONS item 第 133–135 行、group G14、usage U088 与 U141、主 A 第 22–44 行；读 20261022 当前 P 的对应三项 item／selection／有效链字段，C /item_reviews/126–128 和 A /item_adjudications/126–128。别的条目、actual-use 摘要数组或输出截断部分不算本次文学实读。Xu Liguo 和 fiend 的相关选名、原有效 A 与选定继承字段亦按 input-locks.json 的准确 selectors 记录，不扩成全命名重审。

完整 schema 及 build_expected_master_artifacts 的具体实现范围实际检查；没有运行 master 导出、没有声称验证 rendered italics。已读 combined_adjudication.py 和例子只为准确填写双组件根，不让格式校验器替本人作 C-P1 的文学／阶段处分。当前文档里较早的“不支持 V04 source_anchors”说明不当成已运行新版准备的证明，本 A 也不执行安装或测试接入。

## 实际结果和不声称的事项

独立接受 13 个完整 en after，保 690 段、8 题、全部 notes 状态与非 en 字段。C-R1 的准确候选问题解决。C-P1 四次书题斜体 pending 且未实现，文本选择的非阻断处分、理由和不能冒称的边界详见 adjudication.md。

输入 bytes／hash、source anchors、before／after hashes、13 锚不重叠及保留字段作了局部核对；这不是自动化全书 QA，也不因通过这些检查推导文学合格。未运行项目 QA、源重建、cold、全史递归、现成英译或平台目录研究，未修改正文、源、状态、收据、continuation、Git 或 Drive。本任务只写指定域四件。输出正文、读域、输入锁由本人回读后才首次 freeze；旧冻结件不改。
