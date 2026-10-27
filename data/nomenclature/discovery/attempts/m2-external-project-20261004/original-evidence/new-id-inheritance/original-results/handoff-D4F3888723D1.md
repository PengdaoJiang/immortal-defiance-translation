# 最小消费及复现说明

本候选以 `8A68D1C1BB4BFCB54CCF26177B80B47204363550564B6B3BF4053045AA5C6951` 主线为唯一基线，仅改继承 helper 与筛查调用；主任务 A 后方可合并。主线若已变化，应按 `main-to-candidate.pipeline.diff` 合必要小段并保其他受审变更，不能整包覆盖。无需修改旧 P/C/A、重新分配旧条目或建立 N1 重复审批。

`inherited_chain.schema_version` 继续为2。member 原字段全部保留，仅在原 `reviewed_scope` 中可选增加 `original_member_token`。例（仅表示映射，不是已合格完整载荷）：

```json
{
  "item_id": "NOM-003339",
  "input_ids": ["item:NOM-003339"],
  "reviewed_scope": {
    "artifact": {
      "path": "data/nomenclature/discovery/r1-20260920-three-social-idioms.counter-review.md",
      "sha256": "44D65F3A72681FFF61E07F2480A3E98618ABBDD51075E8296C9E5F17AE9AECCF"
    },
    "start_line": 69,
    "end_line": 76,
    "sha256": "7C701A151BF5F9A401A7780289E9B7E46CF0FF12352B8BB58B37EF0BA12D1272",
    "original_member_token": "N11982-C-NEARMOON"
  }
}
```

当前 member 的 projection_sha256 继续由原 helper 计算，它已覆盖 reviewed_scope，无需另造哈希算法。映射必须属于固定两表之外、census 真正认定的 actual-addition；输入只能是该新增对象本身。参数 `actual_addition_ids` 是筛查调用从 census 计算的内部集合，不是分流稿可填写的豁免名单。普通 NOM／TP 不填新字段，保持原条件。

原成员范围应选完整适用 C 行／节，或 C 确锁 P／原附件里的完整成员记录，保所有来源、锚与限义。token 是原稿逐字旧键或完整中文词形，不能用后来包装才出现的临时键，不能从长名称截取子串。相同原 P 哈希＋token 在整个 screening 内唯一指向一个新 NOM，即使原稿另有相同字节的路径也不能重复分配。

当前 PROJECT 必须独立核完整实际新增 ID 映射、A 明定差分、C 完整判断及 P 未冲突部分，核全组当前 checked_input_ids 与 group hash。代码只验证结构与锁，不判断词义同一或确认21项全部分配。分配稳定 ID 本身不是新的文学结论，不要求旧任务签未来载荷。

两份真实夹具仍有明确的独立身份拒绝，详 counter-review.md。三社会的 A UUID 已在 assembly-input 中提供但未写入旧 A 正文；七项的 A 身份在指定 mechanical-draft 中缺少，旧 A 正文也说由宿主绑定。保原拒绝，未猜补 UUID、未放宽三任务／锁。十八新增机械稿的 stable IDs 仍 null，本 job 的 NOM-003341 等仅为技术测试配对，不替代主任务的实际正式映射。两夹具不能直接作为已合格正式装配输入。

在本 job 目录复现：

```powershell
& '[historical staging]/nlp-py313/Scripts/python.exe' -B -X utf8 candidate/tests/run_targeted.py
```

最终 `tests-final-04.log`：104项通过，原57＋13＋18共88项源码未改，新16项。runner 校验 baseline-locks，显式加载本 job 候选并将临时写入限制在本 job；既有真实夹具只读比较，不覆盖。主线将来合并后其 SHA 会变化，复现者应使用本交稿基线环境或在自己的未冻测试 runner 中明确指定新的受审基线；不能为让检查通过改本冻结包。

建议合并范围只有两个生产函数的43增／3删差分和新增测试；本地 runner 是复现工具，不需替换项目测试基础设施。正式接收继续走标准 `m2-repair-assemble` 和真实 PROJECT 链。本稿不执行装配，不表示 M2 接受。
