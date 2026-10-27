# 八源修：复用两部件的限定安装准备

责任 `/root/m3_install_compatibility_independent_sol`；GPT-6.1 Sol／xhigh／ordinary。**部件已对实际八条／四 M1 包适配并测试；仍无生产调用点，不是完整源后继或 install-ready。** 未改正式文件、收据、控制或任何接受状态，未运行 build／guard／全QA／装配／Git。

正式代码基底 raw `2F1E4756C3CF095283610E34351C9CCAAA9DA281B48956A213B8D82DBBDA2F48`，LF `A526A100273B233ED842F8E7727B88C40A6C89C6619328E7F9251FD9DA5DD6DA`。`components.patch` 为 `388EE5EDE433DDBEBD2A1CEDF0AFC621059EFAB68EE639FBFE527F19894350F6`；虚拟 LF 候选为 `7D14CA05DE5093138B18450C936743768946ECF10480BF88F5DAF7F75220B2E8`。直接引用旧两函数文本，不复制源码或证据树。

## 实际适配与实测

原 `_source_anchored_patch_delta` 没有“四条”硬编码，八条已分配 patch／issue ID均能核。唯一必要包装适配：正式 ledger 另有 `policy`，已确认 append 仅有 schema／baseline／application 三个必要头字段。现在仍要求 before／after 完整头逐值一致；reviewed 三必要字段必须存在并同值，其额外声明也必须匹配。既不删除正式 policy，也不修改冻结 append。首次实际433+8测试因原完整头比较拒绝，按这一差异修正后全套重跑通过。

`_m1_reconstruct_unchanged_input_sha256` 原字节复用：只重构四账本锁，其余 scope／段hash／patch IDs／邻域／输入／subject／原真链及输出字节仍严格核对。AST 实比仅新增这两函数，全部原节点和调用不变；M2同源检查、M3跨源保护及刚安装的M4接线完全未改。

11个方法、61个子例，0失败／错误。实测当前433记录、私有433+8=441记录的必要比较、准确已确认编号不可改名、旧完整头不可漂移、未知／缺失reviewed头拒绝；现成补丁引擎在明确合成周边只改准确八行且行数不变。approved只作为临时fixture的执行前提，不改原八条proposed或产生接受。选读四变化包及一个未变对照包的真实15件旧P/C/A，selected字节校验有效；五原链无delta均通过，未变V01-02只换四锁可重构。四变化包只要加入实际已裁段hash／patch ID差分，均拒绝旧输入继承；不得以该部件免真实局部后继。错段、错scope／邻域、旧记录、错基线、漏／第九修、同身份、错链／input、未接受、覆盖缺失和P/C/A字节漂移继续拒绝。

`bounded-results.json` 直接列八锚、真实旧canonical input／链及已裁 replacement 的段hash；这些是纯比较，不是新源／unit总hash／拓扑生成结果。四包映射为：

|真实旧包|源行|改段数|
|---|---|---:|
|M1-V01-01|276|1|
|M1-V01-04|1753、1783|2|
|M1-V01-05|2060|1|
|M1-V02-01|2280、2281、2285、2288|4|

原两完整 issue 行与当前台账逐字段相同；SU5 L264未决、SU55复合章号不动；P25仍为 `unresolved-source-condition`，不解除余疑／hold。SU48P20和班门弄斧背景不是补丁。实际当前名词关系有限核对为 NOM103“莲花剑气”／FORM266“莲花剑意”（SU48）及NOM2029“八块白玉”（SU47）；这里没有重判它们的名称或文化来源。

## 下一步最少真实工件与现有接口

无需重新文学审理全M1—M3；已裁八条及原 P/C/A、编号确认和其余未变责任均直接引用。下面只列缺的准确载荷与接线，不新增统一体系或门禁：

1. **唯一出口的实际前后物化。** 保本次已确认八条和24个既定ID，交四账本完整前／后 `{path, sha256}` 见证（可引用旧不可变文件，不复制全树），保433旧patch及原头、三个旧TSV原行。追加表头只用一次。实际执行状态由真实受控安装承接，不能把当前proposed／detected／review-context包装说成已实施。还需既有纯源处理函数生成的准确新 critical／paragraph与拓扑结果，确认只八行、稳定ID／段数／题头／分包及实际邻域不漂移；本次没有运行这些生成步骤。
2. **四个 M1 真正后继。** 仍用 `m1-alignment-batch` 既有 dossier：`input_manifest_path`、`input_manifest_sha256`、`subject_sha256`、完整 `scope_records`；canonical manifest仍为 schema1／M1／batch_id／scope_inputs／locked_inputs。原文学 P确认准确生成物，真正不同 C/A核实际八改段、必要邻域和未变记录的原链继承。新的完整 scope 主体应准确保上述未决，不自动写全approved。真实未来receipt按原合同登记，不在本稿代拟。其他包仅有四全局锁变时，须先有已签准确delta再使用本部件；不是逐包新签或只凭“未变”放行。
3. **M2 的真正跨源前后见证。** 现有 M2 P `input_manifest`／`candidate_output_locks` 需锁旧新critical、上述账本／生成证据、四M1新链及未变链引用、旧M2 snapshot与准确后继；沿普通锁文件引用，不造“跨源已接受”开关。`accepted_successor.predecessor_files` 仍严格原24目标，不能把源／M1工件硬塞其中；额外见证可由既有input manifest的锁定文件引用承载，真正接线还需据届时确切载荷实现／独立核验。NOM103／FORM266、NOM2029实际源消费必须局部核承，不由全局hash变化重裁3355项。
4. **M3 接真实新 M2，而非删除同源条件。** 目前 `_m2_accepted_successor_evidence` 仍拒旧／新critical不同，`_m3_inherited_m2_input_sha256` 原封不动；这是尚缺跨源接线，不是应绕过的bug。待上述真实签定manifest／链／前后见证到件，才能准确核未变item／shared claim／source／实际用途后接原P/C/A；有实际变化者走真实局部后继。最近M4保留分支也要求源同值，本稿不把它扩成八源修的自动M4通过，更不修改M4或M5状态。

本轮安全交付到两部件和准确接口说明即止，不等待也不伪造后续链。只重读编号确认／唯一出口及最少机械相关工件；没有新读原全书、重开TP或暂停的效率研究。输入／输出锁与实际测试读域一并冻结，交根派真实角色和另一技术核验。
