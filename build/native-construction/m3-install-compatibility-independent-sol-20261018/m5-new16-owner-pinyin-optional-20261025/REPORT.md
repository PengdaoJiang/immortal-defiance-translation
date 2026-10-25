# Canonical owner 音写非通用必填：单行私有兼容

`/root/m3_install_compatibility_independent_sol` · GPT-6.1 Sol / xhigh / ordinary · 2026-10-25。

结论：termbase 五表校验不持 NAME/REND 的已选策略或文学责任链，不应在这里猜读音或重新裁选择。现政策没有所有 owner 一律须填音写的规则；实际所选 pinyin 由原 approved NAME.pinyin_form、REND英文一致性和完整 M3 P/C/A／subject检查约束。本补丁仅把 `validate_termbase` 的 owner 通用 required tuple 中 `pinyin` 一项移除；ID、中文、category、English、status及所有其他schema/锚点/引用检查原样。pinyin列仍保留。不是通用忽略空值，更不是任意空音写已获文学许可。

精确基底 raw `2799AB9A732A754378FE1B8BFDCEBF3AF1F143FADC5AAAC49FD1B645AC310EA2`；候选 LF `730EB8FC370427D63CCBC8A299A4D37DD305E349EA21413DB45F0A1C0F8377D0`。`candidate.patch` 恰1增1减；AST仅上述一个 tuple 元素变化，无 helper、schema、接口、policy字段或新gate。NAME/REND和P/C/A/subject代码完全未改，正式代码未写。

## 实际范围与结果

读取唯一候选bindings `748EF1445331A503E9FCF65162CFFE6B7722FE8DBF888AA4A5E34E11D1B38E33`，仅取本接口需要的实体、术语、NAME及REND原件。P `8DA42A88F4322A7DA3056CBD71760CFCA3A691D315786242D4997CA585752113` 的八个空音写 owner逐字段等于候选：ENT1564与TERM1996—2002。当前P这八项的NAME投影是空数组；旧表示为null的通知不冒充当前布局。真实7691/7692/7693三方的独立身份、锁定输出、subject及accepted A用现成selected receipt validator核通；没有改写任何原稿或接受状态。

19项窄检查通过，详见 `results.json`：

- 将八条准确已锁行物化成小型五表fixture（共8 owners，aliases/relations/variants为空）；使用标准metadata中实际首见单元10/20/26/29/30/31的正文，加回归owner单元1，共七单元295段。真调原 `validate_termbase` 恰复现八个pinyin非空错误；候选同输入0错、8 owners通过，未伪造源锚。
- entity和term两类分别缺ID、中文、English、status、category时十个反例均拒；去掉pinyin列仍被原schema拒绝。实际非空音写owner的原/新校验路线均通过。
- 精确抽取并执行生产代码原有approved NAME与REND所选名字分支（不是另写判断，也不是完整nomenclature QA）。实际所选拼音正例通过；缺pinyin_form、英文与其不等、approved NAME缺strategy均拒。未取Mingrixiang等未选备选当许可。
- 真实失败记录 `3758F52FE92C4CF410B4EAAA63FF53F5D3E213D46F557979BB2CEF61F4D478AF` 中21文件before/after相同。本轮七个直接正式保护输入前后同hash，P字节及其subject未动；不冒称另跑了整套21后态/文学审裁。

测试只对实际受影响字段与有限分支。元数据只取上述单元；输入锁记整件hash，不冒全书新读源。temporary fixture均在本私域，结束即清理；没有复制完整候选表、源码或证据树。首次两次test harness分别误把当前空数组当旧null、误取前一个同名REND循环而停止；按真实布局/正确生产分支定位修正后19项过，单行生产候选一直未变。这不是两次生产故障。

## 限制与交接

没有 fullQA、whole source/M1、guard、assemble/capture、Git或正式写入。本次term-base“小fixture通过”和NAME/REND“分支通过”不等于完整候选或阶段通过；实际完整P/C/A/subject、成员、来源、用途、晋升与当前源绑定仍全部由原正常流程检查。若未采音写本身是文学疑点，应由实际责任链处理，不能从本修复推出通用文学放行。

23个直接输入见 `input-locks.json`，五项输出见输出锁。可交不同真实技术身份独立窄核；正式接入与唯一标准重试仍只由根执行。
