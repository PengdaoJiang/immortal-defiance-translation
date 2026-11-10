# 下一片 receiver 独立窄技术审查

结论：**本准确候选在其原单注范围内技术可接受，未发现需要退回作者的缺陷。**

独立审查身份：`/root/continue_m6_reading/review_next_scope_reception`。
唯一正式出口：`/root/continue_m6_reading`。本报告不是文学判断、实际 A 接受、正式准备、QA 或安装。

## 准确对象与最新范围限制

- 作者目录：H/`next-scope-reception-compat-20261110/`。
- 作者 PINS：4632 bytes，SHA256 `f80cf40e7f10fb122fc4c75e3468eb3f65da2687b094e8d292a666037b757486`。
- 候选 `receive_title_aware_rolling_slices_20261110.py`：37213 bytes，SHA256 `04c8e99f06e54b4b619237e6a69e2d9ce1f032d6e1d725c3ca3b75a9e4bfc6fb`。
- 基线 R/`data/editorial/m6/technical-20261106/v08-joint-reception-compat-20261110/implementation/receive_title_aware_rolling_slices_20261110.py`：36125 bytes，SHA256 `6a71f2322c2a5f734653d5d891d6a630123f3e3ed9095789595aee25beb56d79`。
- 审查始末观察 HEAD 均为 `28f42ddb54a393a685d18bd22b137ce43982ad97`。R 为本次 checkout，H 为其父目录。后续并行正式工作不由本审查冻结。

本结论仅覆盖：

1. V07 692–707、previous 691，完整 16 单元；必须有且只有 SU704 `/chapter_title_en` 一处题名操作、notes 新增 0。
2. V09 1131–1146、previous 1130，完整 16 单元；必须有且只有 SU1141 `/segments/38/notes` 即 P39 的完整 typed missing→present note 新增 1，题名操作 0。

**审查期间正式出口告知：V09 SU1141 P19 正在形成有界 P 后继，可能需要第二整注。该后继不在本准确候选或本审查内。不得将本报告当成 P19、任意第二注或未来新完整 A 的接收兼容批准，也不得提前放宽任意 notes。** 后续须待真实冻结范围明确后，另行最小源码差分及相应有界检查。

## 静态差分与保护边界

`REVIEWED_DIFF.patch` 与作者实际候选逐字比较：14 增、5 删。独立 AST 和每个顶层源码域的原始字符比较，都仅发现 `SLICES`、`check_scope_input`、`census` 改动。19 个原 scope 的注册值及地址保持。

所有其余域逐字节不变，包含 fresh pycache 启动防护、`PROTECTED`、`pinned`、`preflight`、`semantic_plan`、`validate_qa`、`checked_totals`、`plain_target`、`install`。因此本补丁没有改动：

- 唯一正式出口、精确 HEAD/clean tracked prestate、当前 source index 和完整 pipeline 身份。
- 当前完整最终 A、实际独立 role IDs、直接 P/C/A/source/base 证据以及 authenticated combined-A 重新绑定和 exact payload 集。
- 全单位 inverse census、既有完整 notes 的值与 missing/null/empty presence、unit notes、source/TID、presentation、draft 状态。
- 完整 scope 的既有 QA 证据核对、prepared tree/target blob 比对和 protected originals。
- existing evidence-handoff + 单次 file-set writer、写前再核对、写后 exact-byte 验证及 ordinary-Exception rollback。

本审查确认这些边界没有被该差分削弱，不是对历史 receiver 或未改动 writer 的重新全面认证。crash/power-loss/KeyboardInterrupt 多文件原子性仍不在声明内。

## 一次独立有界执行

独立新写测试 `independent_scope_review.py`，未导入或执行作者测试 harness，未执行项目旧 39/100 测试或全史。仅导入实际 `mainline_bridge` 的只读辅助定义，并 AST 提取待审 receiver 的明确函数；不调用 receiver main/preflight/install，不调用实际 combined prepare、QA pipeline 或 file writer。

2026-11-10 06:00:29–06:00:31 UTC，**14/14，通过，0 error/0 failure，1.704 秒**。只有这一轮测试执行，无失败重跑。

- 两片分别生成完整 16-unit、1010/856 paragraph 的独立虚构对象，覆盖 37 en + 1 title、7 en + 1 note。计数分别 973/849 unchanged en，合成 source-anchor 数 38/8。V09 exact note carrier 的 English 不变，七个既有 note keys（含 null、空串、完整多行 Unicode）原样保留。
- 78 个新合同拒绝：严格 int、字段全集、题名/注必需计数、exact path/pointer、V08/V09 串注、当前 base/最终 A 根/role 独立性及有序 scope。
- 134 个新 census 拒绝（日志 helper 通用计数 144 另含 8 个 totals、2 个旧 scope 注册拒绝）：错题名地址、遗漏/重复操作、错 presence/operation/hash、partial/null/empty 新注、已有注替换、改变 joint English、未选完整 notes、unit notes、source/TID、presentation、draft、段落增删、精确计数和顺序。
- 22 个仅对**虚构 QA 对象**的既有 validator 负例，验证 38/8 anchor、调用数、完整 ordered scope、zero warnings/errors、非批准 flags 和逐文件完整计数；没有运行真实 QA。
- 全部 19 个旧 scope：各 1 成功 + 6 非法合同与 1 成功 + 6 非法 census，合计 **133 合同差分 + 133 census 差分**。基线/候选成功返回 canonical bytes 与拒绝类型及完整消息逐一一致，包括 V06 原题名和 V08 原题名+SU914 P54 单注。没有把新 SU704 或 SU1141 约束倒灌旧域。
- 单次 cumulative totals 推进、exact previous boundary、重复/错界拒绝及 unrelated dispatch 文本保留。

每次涉及项目 Python 的调用前，shell 确认一个从未存在、非 symlink 的新绝对 `[historical staging path omitted]` prefix，然后 `python -B -X pycache_prefix=...`；测试后 prefix 仍不存在。准确启动命令及 prefix 在 `INDEPENDENT_TEST.log`。脚本里的合成 snapshot、role 和最终 A 数据没有真实文学权威，也不落入 R。

## 冻结 P 的窄只读观察

仅校验原始 P 根及其自身 outputs 的 bytes/SHA，解析操作形状，不作文学评价；未读取任何实际 C/A，不沿 input/history 递归。

- V07 P 根 SHA256 `868a903aac9c46020a8254afe929ac6159bbd21bd0aea6745b7a430d0b4b0d42`，4 自身 outputs 完整校验：37 en、1010 段、SU704 一整题名、notes 0。
- 原 V09 P 根 SHA256 `399d743aa8abb4486bafda22dc0db1aeeba7057aedb2266c24ec04b233f557da`，3 自身 outputs 完整校验：7 en、856 段、SU1141 P39 一注。完整注 UTF-8 465 bytes，SHA256 `2b7f708f3305c9ef224ec01a071f2f823c8b9cc209133b83e594cd1f3bb105ae`，complete before/after carrier 及 joint carrier English 相同，joint note 全值一致。

这些是原冻结 P 的技术输入观察，不预断 C/A，也不覆盖正在形成的 V09 P19 后继。真实最终接收的 en/notes/changed-files 计数必须从其实际完整 A、authenticated plan/payload 与 scope contract 重新准确绑定；不把现 P 数量硬编码成文学批准。

## 交付与未执行

- 完整脚本、一次日志、`TEST_SUMMARY.json`、全部实际读取输入的 `INPUT_PINS.json`、reviewed diff、始末观察，以及本 `REPORT.md`。
- `PINS.json` 给出全部交付件与关键输入身份。combined reader 在本轮的 SHA256 为 `ab331d708a0709ba13e19bc92bf20460a0dd60a47c791c9f6333c0bf6ec375a6`；并行 V06 role-evidence 修复不在本审查内。
- 没有改 R、作者目录、原 receiver 或冻结 P/C/A；所有新增文件只在 H/`next-scope-reception-review-20261110/`。
- 未 spawn/互发 helper、commit/upload/native/remote 写；未正式 prepare、QA、install、文学接受或 M6 接受。

正式出口可以据此采用准确候选的 V07 和原 V09 单注技术范围；实际安装仍需真实完整链、当前正确源码和最新冻结范围。本报告不授予第二正式出口或提前安装权。
