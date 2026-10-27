# 剩余53项promotion：有界诊断及原样读稿视图

`/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol/xhigh，2026-10-18。未做文学终裁、未改变代码或数据。

## 实际复现

从正式564C2A2E…代码的AST直接抽取`validate_nomenclature`第9656—9708行局部计算，用锁定最终候选的实际item/REND/四张termbase表和第二次失败report中的47个`accepted_promotion_representations`原样执行，精确得到3302/3355，余53。没有调用`validate_nomenclature`、publicguard或assemble。第二次真实完整candidate report只含这一条error；这句话限于根已保存的该次report，不是未来运行承诺。

|准确当前包|未计入项数|实际当前P与直接prior P作者|
|---|---:|---|
|PLACES|40|`/root/m3_p_places_materials`|
|FORMATIONS|7|同上|
|MATERIALS|4|同上|
|MEASURES|1|同上|
|WANGLIN|1|同上|

全部53已在`READ-VIEW.md`完整列出现行owner ID/英文、selected REND/英文；`residual-interface-matrix.json`逐项给实际完整owner、alias/variant/form、当前P/C/A准确路径/hash/指针与处分，以及相关当前P额外字段。`group-responsibilities.json`给五组完整有效scope、当前三方真实身份、当前P确认与直接prior P/C/A的准确来源，不把旧rework A当整包接受。

## 共同根因与可判边界

53项均有approved owner及approved REND，selected English与对应owner或alias英文不完全相同；都没有当前N4 `promotion_representation`。53个现行owner行、matching alias/variant与当前P的`exact_current_projection/promotion`逐值相同。其N4均只有`canonical_owner_id`与`canonical_rendering`，后者等于所选REND，并同直接prior P相等。

所以：这些不是此前47旧作者声明未接，也不是最后候选出口漏抄53个当前P owner行；但它们没有可让现行promotion逻辑消费的“为何允许owner和所选形不同”的准确关系载体。当前P→候选传递一致，不能自动证明更早有效文学选择→当前owner已正确承接。那一层如有真正漏接，须由原P明确指出并由唯一出口处理；如是合法词头/正文/标题/构式关系，也须有原P准确映射，而非本技术任务猜定。

具体已见的区别：

- WANGLIN/NOM-001430：当前C/A明确继承`black-haired Wang Lin`正文描述与标题/索引分工、披露限度；ALIAS-0013仍为`Black-Haired Wang Lin`，ENT-0001主名仍为`Wang Lin`。这是有明确已裁关系的例子，但当前标准N4没有该准确alias显示关系的表示载体。不能改ENT主名、全局改alias或提前替为Lumo。
- PLACES/NOM-000032是`Zhao`/`Zhao State`，NOM-001455是`Mount Gudao`/`Gudao Mountain`；MATERIALS/NOM-001285是`the Ancient Ancestor's soul blood`/`Ancient Ancestor Soulblood`。这些实值关系不能靠casefold或数量补齐解释。
- MEASURES/NOM-000109为`breath`/`a breath`；其它大小写、冠词、连字符等差异仍仅是定位事实，不是等价或误选判决。原P `final-v6-carrier-return-20261013/producer.md`已明确说owner-main观察清单不是所有差异的操作授权，不能借那份清单批准本53项。

本轮没有为53项自写任何promotion声明，也没有提出通用放宽比较的代码候选。根已确认同一原P可用，建议只交这53原样视图给其窄确认：逐项说明保留现行owner所依据的已裁关系，或指出旧有效after确实漏接的准确owner/alias/表示操作。它不需要开发读稿脚本，不重选已裁英语，不重做其它13包。真正新文学关系按适用独立C/A处理；已有关系只按有效原链继承，不能由技术任务补文学理由。

## 实读、机械核验与继承

已读当前53对照、当前相关C/A处分与不同理由形状、五份当前P确认及必要共同说明，特别核到1430标题/正文边界及v6定位清单的非授权性质。准确当前P/C/A和直接prior P的hash、53项N4、owner/alias/variant投影、当前A选择及subject相等、原选择来源指针/hash是机械全集核验。`residual-53.jsonl`保全53项相关当前P/C/A与直接prior P原记录；`prior-dispositions.json`仅沿实际显式直接引用导出82个可定位旧C/A记录；不把这些导出/解析字节冒称全部旧链新的人类式全文阅读。旧已核未变文学与交付结论直接继承，不重读全史、3355原文或复审既定词义。

`source-selection-fragments.json`仅从这53明确selection_locator/hash导出必要原P片段作为读稿导航，不用它覆盖后来A，也不声称片段能代完整P/C/A。遇到原旧A rework-required时仍保其状态，并以当前有效后继处分优先。

## 保护与复现

本轮只写本目录。正式代码仍564C2A2E…；registry仍3488/C8EB5A5A…；M2仍4D4DC085…、manifest仍DCA6017B…、gate仍E6F6266D…，54尚未正式安装。未重跑先前320接口、完整QA、publicguard或assemble；未调用文学作者以外的新合成出口。

复现仅需本目录`diagnose_residual.py`、`trace_residual.py`；`freeze_diagnostics.py`核保护锁与必要输入并冻结本次结果。它们不是标准QA的替代品。原P返回准确关系/真正漏接后，再由主任务协调唯一出口和所需独立核验；本报告不预签该后继或M3完成。
