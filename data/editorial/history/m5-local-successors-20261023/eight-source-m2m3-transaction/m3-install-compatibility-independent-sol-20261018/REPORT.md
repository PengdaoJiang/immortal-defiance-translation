# 八源/M2事务：旧源选择与显式M1前检安全部件

责任：`/root/m3_install_compatibility_independent_sol`，GPT-6.1 Sol / xhigh / ordinary。技术准备；无正式写入或文学裁定。

结论：两个最少前检部件及其局部实测已完成，**不是完整M2跨源事务或已接通的安装入口**。既有事务、同源相等、24项前态、M3当前guard、M4失效语义均未改。原独立者可先审本小件；不能仅应用本patch便宣称跨源安装就绪。

## 准确输入与代码

正式基底raw `552FD26135F5926ACC8E232500D1233FC7294DEB8C0D396D4C029561620E3A07`，LF `25EF8C4BFCAF98AB9F8ED34D89101D4155FD002EB20223488AD839C930F5A8FE`。本私有部件候选LF `0831388886E0D7248F0712ED945FD9858842587A08703C7615DD4E1A3E74F542`；`component.patch` SHA256 `89327A474F37EBB454BF2937CEA3B7FCBDD179FD4A7DF7C7DDA673AC389F354C`。只有两个新增函数，正式基底所有原函数/类AST全同；没有复制完整源码或新候选树。

已完整读唯一出口当前小件：`m5-eight-source-successor-combination-20261023/` 的准确三行、`source-bindings.json` D16AFF…664C及24项 `prestate-plan.json` 07AB…2306。与真实中文P的三字段/两用途吻合，FORM266、主名、两外源组不改。已读真正中文A `A40A9E471231757EEB6CC25534E838FF86486C5565EBC26699B837512BB6B803`：接受两用途及三准确后值，不是M2 PROJECT或英语接受。当前小件不是完整physical M2 candidate或签定前态；没有把其4EC3观察当未来registry后态。

1. `_m2_source_predecessor_corpus`：先核三路径和精确D9→B180，再实际执行已并的完整源/四M1前检；最后只用标准基线/旧patch重算旧critical及corpus，要求字节等于不可变旧critical。返回旧数据，不返回M2/M3/M4批准或guard结果。
2. `_m2_signed_source_transaction_context`：要求真正新M2 PROJECT P/C/A及完整24项实际签定前态，复用 `_m2_signed_successor_inputs` 核P/input/root/candidate绑定；从新P签定的既有 `accepted_successor.source_inputs` 提取三引用，再选旧源，并显式调用 `validate_chinese_alignment(new_corpus, source_inputs=...)`。这避免在新snapshot落盘前误从旧PROJECT发现None。缺新链/前态即拒绝；此函数没有调用或替代旧M2/M3/M4验证器。

## 实际局部结果

`checks.py` 复用独立者原 `real_chain_check.py` 原字节，只改其加载目标及本次输出目录。fixture仍仅内存关闭旧四M1链12行、接唯一出口真实7601—7612；四账本只读精确映射到已冻after；不改manifest/hash/validator结果，不编新ID或第二registry候选。

真实12行/27选中输出校验通过；本新增旧源函数内部完整前检实际执行一次，并由标准patch引擎重建出准确旧D9源/旧corpus，after仍B180。观察器只保存真实前检原返回凭据，未伪造其返回。该原凭据再用于V01-02，完整artifact校验 `errors=[]`；四个变化包旧输入回退仍分别拒绝。

另8个窄拒绝：缺引用、越界路径、错旧hash、错新hash、同源误当本跨源上下文、缺实际四M1链、用当前旧PROJECT冒新源接受、缺24前态，均拒绝。`component-results.json` 记录准确错误。

新PROJECT尚无，故第二函数的**真实新PROJECT正向与全M1 validation调用未执行**；仅AST核显式参数与先验责任链/签定输入顺序。没有把参数、routing fixture或中文局部A冒作PROJECT P/C/A。没有运行完整QA/guard/assemble/build，原9/29/61不重跑。

## 尚未接入的真实阻断

正式 `_assemble_m2_external_repair` 约11515起，仍在旧前态段用当前corpus验旧M2/M3；本部件尚未替换这些调用。即使外层传旧corpus，`validate_nomenclature` 约12317的M3 guard还会调用 `require_m2_external_acceptance_for_m3`，后者约11140再取正式当前corpus/M1。源/M1先装后，这是新B180/M1，不是旧D9前态。因此只换外层critical不够，也不能删11376附近的old/new同源相等。

待真正physical M2 candidate及新PROJECT P/input/C/A到件后，须把新P签定的源见证、24项完整旧控制与对应旧corpus一起沿现有事务限定消费，精确接原guard调用；不能用任意callback、公共token、跳M1/M2布尔或仅旧hash字符串充当旧接受。当前未有这些实际新工件，不制造通用历史view/guard proof体系。两外源组已明确不变，不预先改组比较。

103/2029的M2/M3 subject变化结论继承上一实测，两M3当前包仍需真实新源英语适用责任；旧链不能因主名不变自动通过。源变化的M4适用性未裁：根49锚/8改段机械交集0不是文学批准，本件不自动豁免或重做M4。

最少顺序、现成函数参数及首段rollback边界见 `INSTALLATION-SEQUENCE.md`。未生成全量registry或最终安装候选，P1仍唯一出口。

## 锁与保护

正式552FD、基线、四账本、zh-review和critical均保持旧字节。registry测试起止仍4EC3/3635，仅为读时事实；源/M1实际+12后及新PROJECT未来追加不得被此旧全局观察覆盖。旧冻件均未改，输出只在本新目录。没有Git、子派、横向消息或正式写入。

复现：仓库根运行本目录 `candidate_loader.py`、`checks.py`；只写本目录patch/有限结果。完整源处理只是纯函数和只读fixture，不调用run_build/guard/assemble。本人完成安全部件后停止，后续实际候选另作准确增量。
