# 四处源修：只读安装准备

责任 `/root/m3_install_compatibility_independent_sol`，GPT-6.1 Sol／xhigh／ordinary。结论：**精确补丁生成能力现成；同时保留未变 M1—M3 接受的局部源修后继接线还不够，不能直接“追加四条＋build”就称标准安装完成。** 下列是源码／当前数据检查，不是实际事务失败回执或新的文学判断。

## 准确范围与当前事实

P/C/A 及四候选 SHA 均与派单相符；A 接受四条准确 expected/replacement。当前生成段落流读到源线2060，四锚均与 critical／diplomatic 精确相同且 patch_ids=[]：

| 源锚 | 基线行 | 当前 M1 包 |
| --- | ---: | --- |
| SU5P23 | 276 | M1-V01-01 |
| SU47P21 | 1753 | M1-V01-04 |
| SU48P12 | 1783 | M1-V01-04 |
| SU55P13 | 2060 | M1-V01-05 |

SU48P20／1791保原礼俗句不是第五补丁。四候选仍 proposed、patch_id/issue_id为空，A也明言未发行收据／未安装；唯一出口仍须按既有合同给准确编号、关联问题与适用正式治理。不能把 build/ 可读 A 当作已经写入正式补丁或 M1 canonical ledger subject 的收据。

当前代码 `4946CF6E…603A8` 未改；M2为 `2698C003…E23CA`；新 M3 snapshot `A90B52DC…68ED` 已 captured，7551—7553已登记，registry为3620行／`8DA6988D…AD61`。M4当前 stale 是合法待后继态，不是应改回真值的bug。

## 现成入口与具体缺口

1. **补丁引擎够用。** `scripts/novel_pipeline.py:2188` 的 `validate_patch_ledger` 要求非空唯一 patch_id、已存在 issue_id、正确基线hash；只返回 approved 项。`:2335` 的 `apply_patches` 支持当前四条 replace_line，并强核不可变基线整行 expected。四条各替换一行，不需新补丁schema。`run_build:16884`／`command_build:22836` 会生成源、manifest、搜索库，但也运行完整 M1／命名／快照检查并写报告，**不是轻量只生成或接受继承入口**；本次未执行。
2. **M1存在全局锁牵连。** `M1_ALIGNMENT_INPUT_PATHS:4296`、`chinese_alignment_batch_input_manifest:4304` 给每包锁 patches/issues/issue-scopes/typo 四张全局文件，另锁本包段落、patch_ids和前后邻scope。`:4517`／`:4580`附近强求旧 P／receipt input 等于当前重算manifest；`m1-assemble:17226`逐包要求当前 accepted 链，`:17439`没有局部source-successor参数。四条入账后，哪怕远端scope内容完全未变，账本byte hash变化也会使其旧 input 不再相等。现成函数没有把这种包装差异按准确旧新补丁增量与未变scope继承的分支。不能据此要求重读／重签全部M1，也不能静默忽略旧锁。
3. **M2有声明材料，但不等于现成跨源事务。** `validate_m2_external_screening:10347`支持 `tp_source_migration`（`:10378`），可引用四处真实已裁局部迁移证据并继承原427材料及原限制，不重跑TP。然而`:10372`仍要求manifest／screening全局critical hash同当前源；`:12796`的 Chinese projection自身也含全局critical；M2 snapshot在`:13169`检查当前critical。现 `m2-repair-assemble` 的 accepted-successor路线（`:10998`）以当前已接受旧源／M2／M3和完成或未开始M4为前置，且它的24文件事务不包括 patches 与 M1 ledger。当前M4 stale不应被伪复活来适配它；它并非这四条源修的一体入口。
4. **当前M3继承明确限同源。** M3 item subject函数`:7962`并不简单把全书critical或全表byte hash当每项文学内容；但 batch input `:8468`绑定整个M2 snapshot，English projection`:12915`的构造又含全局critical／M2快照hash。现 `_m3_inherited_m2_input_sha256:10873`走 `_m2_accepted_successor_evidence`；其`:10859`明确要求旧／新 `source_critical_sha256`相同，所以不能原封不动套用跨源hash变化。现 `m3-assemble --successor-registry`（`:20837`起）及 `m3-snapshot-capture --replace-stale`（`:13418`起）是后续组合／控制入口，不会自行补好这条源迁移继承边。

`receipts-assemble:21496`可按真实已存在的正式工件追加合规收据，但不替代上述源／M1／M2／M3后继绑定。实验 current-view 的 mechanical-pass也不是正式接受替身，不启用暂停的效率研究。

## 应当保留与实际更新边界

- 正文字节／段落hash／unit critical hash只涉及四处及其四单元；都是单元素整行替换，不改题头或段数。M1邻域引用还涉及SU4/6、46/49、54/56；当前这些邻域也落在上述三包。后续生成须核稳定ID／分包未漂移。全局 patches／issues hash与critical总hash变动，不是其他单元文学内容改变的证据。
- SU5旧 `unresolvable` 是另一个L264“人头怂恿”竞争恢复；SU55旧 `unresolvable` 是64—70范围题头无内部章界。四修不解决它们，不应把这两行一概改approved或清空其issue。原未决和原链保留。
- 已裁链已指明需要核承的实际命名消费包括NOM103／FORM266与NOM2029等。只更新真实受影响的源引用、锚／用途绑定及必要后继，不从全局projection变化推论3355名称或全部外源结论需重裁。反过来，也不能只见原名字不变就跳过这些具体源接口。
- M0 foundation `:2905`特意排除critical wording、只锁不可变基线与结构拓扑；四个非题头替换无理由重开M0。termbase corpus-manifest计数基底仍是不可变diplomatic baseline，不因新critical自动重算旧全池计数。M5单元源hash检查`:3616`／`:3770`本来就是unit级，不能把未变稿一概判成内容过期；四受影响单元有稿时仍须按真实新源处理，当前待办不在本任务放行。

**交给根的最小技术事项：** 先补足上述“准确源修delta→受影响M1 scope/邻域→全局M2/M3版本后继、未变实质沿原真链”的受控接线，再由唯一出口编号与安装；不新造接受层、全池研究或绕过真实新旧hash／身份检查。这里未实现任何代码、未制造新canonical输入或未来收据。

实读范围及版本列于input-locks：四项P/C/A、现行代码相关函数、四账本及局部M1行／问题、当前控制；paragraphs.jsonl仅流读早部到L2060核四锚，整文件SHA仅作身份锁，不代表全文阅读。无guard／full QA／装配／Git／正式写入／M5状态读取或修改；只保存本短稿与锁，完成交根即停。
