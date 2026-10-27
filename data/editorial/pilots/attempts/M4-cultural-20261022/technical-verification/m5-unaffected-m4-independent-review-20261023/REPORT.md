# 未受影响 M4 继承候选：独立技术核验

实际核验身份 `/root/m3_final_delivery_verification_sol`；GPT-6.1 Sol / xhigh / ordinary。核另一作者的冻结候选，不作文学生产或裁定。**本版暂不能接入：54 项原局部测试复跑通过，但新增 4 个有限反例均未被拒绝，归为以下三个接口缺口。** 没有发现当前三项文学稿本身错误；不能据此重开原文学链。

## 准确输入与已成立部分

完整读取冻结 REPORT、candidate.patch、构造器、局部测试、实际载荷核查及真实原 P 的完整 M4 适用说明。核全部 11 输出锁零差。基底正式脚本仍为 `48367CC45EF2C0ED2BEE80F7941EFE227FEE3E3414433AD82245657FB903B546`，补丁为 `0C0E6A1256133424C6A8917EDB3EBB575A8FAC2A020FB6BD8E8261D27F9B855C`；内存候选 LF 源码为 `BD2EDDD070922F7DB714E377FE9DE2ADC3CC2120072283ED7D9A84159ED853B5`。未复制源码、未操作 Git。

独立在本目录运行作者的 30 个有界样例、18 个既有 successor/stale 测试、6 个原件绑定测试：54/54 通过。AST 核对仍只有三函数变化及一个 helper；candidate_bindings/current_view、只读 scope 写前拒绝、未变跳写、原事务与回滚路径未被替换。无共同声明仍关闭，有坏声明/链/控制/源/hash 的已测反例会拒绝；M3 PROJECT 必须关闭，不能以保留 M4 绕过真实 PROJECT 后继。

对准确准备稿作机械核对：两包 685 项为 3 变 / 682 同；15 个逻辑文件中 13 个原字节同；变化仅已报两实体主名和两旧/两新 REND。新增资产为 10→12、0→4 条且旧字节前缀保留，369 项 mirror 只变 2791/2792。**另独立逐 item/key 核实当前真实六记录正确对应各 P 的新增键、顶层/association 关联相同，六锚与当前 corpus 的逐段 hash 一致且不交七样本49锚。** 现有 `_current_corpus_for_assembly` 只读计算 critical 为 `D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`；当前六件 M4 收据 selected 验证与两控制完整真链有效，源和三/五内容绑定相合。结果见 `actual-bounded-checks.json`。

上述是准备稿物理接口和旧 M4 真链，不是两包新 P/C/A 的端到端验证。带准确共同附件的最终小后继、原作者确认及不同 C/A 仍未完成；没有造收据或把 prepared 当 accepted。

## 必修 1：新增键只比全集，漏逐项关联

`_m3_unaffected_m4_inputs` 将各项新增键并成 `actual_added_keys`，核新增行时仅要求 linked IDs 是 changed 子集、projection.item_id 在 linked 内。反例把某新增键从其 P 声明的 item1 改挂到另一个同在 changed 的 item2，六键全集、hash、真实源锚、附件和 fixture 链均重新准确绑定，helper 仍返回两 M4 保留范围。

最小修复：在现有读取内保留 `item_id → 新增 keys`，要求每个新增行的实际关联与这个现成逐项声明一致，并核该记录已有的顶层/association key 与关联同值。不新建关系表、不重扫全书；当前六条原稿可直接通过此检查。

## 必修 2：其他用途域可以藏在已声明变化项中

helper 仅要求 `source_key_sha256s/current_use_asset/explicit_dependency_edges` 三字段不变。新增反例分别在同一已声明变化项中改 `shared_root_interface_source_keys`、新增实际支持的 `current_reviewed_use_assets`，其余六键及声明不变；两者均被允许保留 M4。后者能改变既有主用途的现行读取域，不应因 item 属 changed 就自动归入六用途说明。

最小修复：只对本次既有 `actual_uses` 接口做差分封闭，除真实已发生且有原件绑定的 additional keys/asset、exact handoff pointer 及必要 conditional carrier 外，其余字段必须同准确前驱。当前 2792/45 的 conditional_carrier 确有合法变化，不能粗暴禁止；应保持其既有项/用途/条件/附件绑定。不得借此新设文学判断字段或扩全包研究。

## 必修 3：被省写 M4 的证据未延续到事务写后校验

写前原字节检查存在；但保留控制既不进入 payloads，也不进入 `inherited_payloads`。准确原 `verify_formal_projection` callback 只重核 candidate view、inherited_payloads 和 M3/termbase 报告，不重核保留 M4/observed 证据。反例在写前基准检查之后改变保留 pilot 字节，抽取的真实 callback 不报错。

此测试仅将已有命名/termbase报告设为成功以隔离 callback 的缺口，**未运行或冒称真实完整安装**。最小修复是在现有 callback 重核被保留的 controls 及本次 observed 输入；对确实由本事务更新的目标按新 payload 校验，不拿旧值误拒合法更新。失配抛错，复用现有原子事务回滚，无需新事务平台。

## 实果、读域与停止点

`independent_checks.py` 可复现：`frozen-54-replay.log` 全过，`independent-boundaries.log` 四项均是 `PipelineError not raised`，非运行错误。原失败结果保留，不调期望制造全绿。有限反例是明确合成 fixture，不是生产收据；前三项证明 helper 边界不足，第四项证明提交回调缺少该保护，不断言全 assembler 对这些合成稿会接受。

只核上述最小安装接口；没有完整 validate_nomenclature、guard、assemble、build，没有重读全3355或重审文学、TP5，也没有改正式代码、源、表、gate、registry、控制、M5 或作者冻结目录。当前真实三项/六用法本身符合更严格逐项关系。根转原作者只修这三个缺口即可；本报告不要求用户劳动、新文学门禁、全书关系表或有效稿重签。
