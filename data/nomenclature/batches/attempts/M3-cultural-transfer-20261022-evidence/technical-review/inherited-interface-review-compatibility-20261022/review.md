# 继承 C 格式兼容窄修：独立技术核验

任务 `/root/m3_install_compatibility_independent_sol`；GPT-6.1 Sol／xhigh／ordinary。实际测试完成：2026-10-22T09:15:01Z。

## 结论与一个具体问题

准确候选 `7C55DA17FDAD49FC439CAFBA6B1ADCDA51932E7A3F45975D12085552AAC2CC28` 对**当前已锁同序材料**的372接口局部重放通过，旧尾部的99个 C reason 错误消失；未发现它改动文学、subject、当前用法或原链检查。但不能无条件称为完整格式兼容：发现一处可复现的**仅物理顺序变化被误拒**问题，建议最小修正后再确认候选。

**[P2] candidate 第9391–9392行把阅读记录的两个项集合按列表顺序比较。** 上方 P/C 的文学／route 范围已经用 set 比较；这里 `matched[0].literary_item_ids == scoped_ids[1]`、route 对应行却要求同序。实际 MATERIALS 的四项文学集合反序仍是同一准确范围，本分支误报 NOM-000469 缺 current review reason。这与 AGENTS“物理记录顺序是兼容细节”不符。当前实际锁稿恰好同序，因此这**不是当前372接口仍失败**，也不是新的文学冲突。

两种独立正例均触发同一错误：

1. 私有小 reading-scope fixture 仅反序四个项；文件真实存在且经过原 `_m2_locked_reference` 的准确 SHA 解析，没有 mock 读者或伪造 acceptance proof。
2. P/C 的 current 文学列表同时反序，双方集合仍同值；真实原 reading-scope 不变，仍被尾部误拒。

建议只改这两处比较：对阅读记录的对应值先检查 `list`、每项为非空字符串、无重复，再比较集合。不要只用裸 `set` 吞掉重复。可以沿现有表达式写为：

```python
and all(
    isinstance(ids, list)
    and all(isinstance(member, str) and member for member in ids)
    and len(ids) == len(set(ids))
    and set(ids) == set(expected)
    for ids, expected in (
        (matched[0].get("literary_item_ids"), scoped_ids[1]),
        (matched[0].get("route_only_item_ids"), scoped_ids[2]),
    )
)
```

本人没有改作者冻稿、补丁或正式源码。本报告中的建议不是已冻结的新实现；须以实际后继字节复验。

## 独立实读和实测

- 原 review、patch、before、candidate、11输出锁全与派单 SHA 相符；正式代码仍为 before 的 `B10E9EC5…255B1`。候选可编译，规范化 diff 精确等于补丁。替回一个原 AST 尾部后整份源码 AST 相同；没有修改收据验证、M2 guard、subject、来源／载体／REND 或当前链验证。
- 完整阅读实际当前可读 C；特别核第9节明确含469。实际 P `/item_records/33`、C 的 `bounded-proper-names-sixteen`、真实 reading-scope `confirmed_package_scope[6]` 的 P hash／变化集，以及 `inherited_prior_actual_reading[7]` 的469所属完整词族链相接。98项未变继承不能替代这一个当前消费分支。
- 通过导入作者测试类复跑 **21项，全部通过**；未执行其会重写冻结文件的 `__main__`，新日志只写本私有目录。这是复现，不冒充独立设计全部测试。
- 本人另外从实际资格重新枚举并比对372接口键集合：99 N4、273 N2，旧尾部99个 reason 错、候选尾部0错。完整小清单沿作者原 `interface-replay.json`（`B64C6B3CBB624D778301BAB9AB7CFE35DEFD3E0CCA13CA271D38E3DBF7CACB6C`）引用，不复制其全部载荷，也不把372称为全装配诊断类别。
- 自有36例中**34项合同性质通过，2项顺序兼容正例失败**。旧逐项 reason 不需新 scope；空包级理由、仅标签、非 accepted、缺显式继承成员、P/C变化集合不一致、把变化项伪作继承、重复／坏列表、错主体、错 P/C 指针、无效 family、坏可读 C／reading-scope hash、阅读记录错 C／错 P／缺项，以及 A 缺理由／非接受／错REND 均保拒绝。例名、期望、实际错误完整保留在 `results.json`。
- 当前／历史作者的准确字节继承、载体及所选 REND 的原前置检查、实际 selected receipt validator 和372 subject 的原有针对性重放均运行；本补丁只改变最后 reason 读取形式，没有返回伪造逐项 reason。完整函数的实际当前链和输出 hash 验证未改，孤立尾部 fixture 不被拿来替代它们。

## 执行代码后继与旧锁

继承上份 install-ready 治理 T 结论，不重做两表治理或390归档。其原21输出文件仍与原锁逐字节相符；原 input-locks 直接声明 `scripts/novel_pipeline.py=A1B9CDA3…BCA4`，这是历史形成事实，**不能称旧输入全部零漂移**。

原 A1B9 字节仍可直接读取：`build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/source-tier-compatibility-20261022/novel_pipeline.py`，实际 SHA 为完整 A1B9。A1B9→当前 B10E 的主脚本定义差异只有 `validate_task_receipts` 的可选 byte_reader 传递；本次 B10E→7C55 又只改上述继承尾部。其他 storage 窄修及其56项代码回归按根已完成结果继承，未在此重测或改写其历史。实际执行版本必须由根按后继如实记录，不重签旧 P、不回写旧 input-locks。

## 边界与输出

147个实际直接读域／fixture锁见 `input-locks.json`；原文件只引用 path/hash，完整源码没有复制到本目录。小 fixture 最大不足1KiB。作者冻结目录结束时逐项重核无改；正式代码、表、P/C/A、registry、gate、快照和M5未写入。并行SU41/42、M5/status不是本次输入，未判为漂移。

未运行全 N2–N4 validator、public M2 guard、M2事务、assemble、整库 QA 或 Git，未建立 reuse proof、新平台或接受层。没有重读3355文学或作文学终裁；也不预称完整安装成功。输出本核验与具体修正建议后即交接。
