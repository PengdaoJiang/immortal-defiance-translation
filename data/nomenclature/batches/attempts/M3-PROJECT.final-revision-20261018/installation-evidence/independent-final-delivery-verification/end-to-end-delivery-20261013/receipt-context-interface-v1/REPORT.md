# ABILITIES收据上下文：有界技术接口结论

2026-10-13。实际独立核验 `/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol/xhigh。本报告只解释既有收据字段与实际证据的相容性，不作新的文学A、不改正式文件或原稿。

## 结论

主任务可以在本件**首次正式登记**时，将实际A `01a133ff-110d-78f1-9523-b5369f87ddd5` 的6012收据记录为 `full-context`，前提是同时如实保留和说明锁定A的 `isolated-context` 自报：该自报描述独立、新CLI会话；正式字段记录其实际可见项目上下文、准确P/C及上游论证并完成综合终裁。不是把独立身份改成继承生产任务，也不是以notes代替证据消错。

依据是完整读取的 `docs/editorial/codex-governance.md` 和 `data/governance/schema.md`：full-context没有要求继承P会话；三角色必须不同且实际独立，A必须同时调和生产和反审。现行 `pipeline_governance.validate_task_receipts` 要求A reconcile with full-context，检查registry字段；没有要求锁定文学正文、identity-witness或未发行receipt-candidate的这三个自报字段与registry重复相等。schema明确立即上游与处分由registry承载，不强迫正文重复机器元数据。这里是首次按实际合同准确发行，不允许改动已经正式登记的不可变provenance字段。

真实正式registry中尚无RCP-20261013-6012及本A task ID。保持A原adjudication.json SHA `206E33F43C09DE18CE66B43D6195C94DF006B3B51CAB538E12483F8819F2DF9D`、identity-witness、receipt-candidate及全部锁字节。保持P E397 / C F2D2、subject、三distinct task、顶层 `rework-required` 和036/066/2695三返修。不生成新A，不把168项采用改作整包accepted，不在原链上签未来修稿；后继仍依既有新链/有效继承合同。

## 实际核验和阅读边界

全文读治理/schema、本A原始prompt、adjudication.md、reading-scope.md及身份/收据候选/QA元数据，核本A自身thread.started第一行原字节摘要和真实ID相同。A阅读记录明确区分本人完整P/C/有效链及当前用法、外包有界依赖、未重读范围；终裁正文明确回应C并提出2695独立发现，支持“可见完整上游论证并调和”的事实。这里未重新全文逐项审读或裁定171项reason；结构核171真实ID与准确P/C同序，168 adopted/3 rework的现有处分保留。之前一次过量JSON显示被截断，不以该显示声称完整JSON文学阅读。

独立重新核A输入112项/输出19项hash无差；旧技术报告未变。原A代码把context自报固定为isolated-context，已沿其实际原始行字节hash方法检查身份，没有改这个旧代码或标签。完整独立P/C是否满足文学质量仍由实际A承担，不由哈希或本技术报告重签。

在自己目录仅复制稳定 `completed-receipts-v4.tsv` 做受控fixture，直接执行未改现行真实收据校验器：原样唯一错误为第7行A非full-context；只变6012的context_policy和notes后零错，准确6010→6011→6012的rework-required链零错，accepted链数不变。正式pipeline、governance代码、registry、准备v4和A原稿前后hash不变。这个小收据fixture不是整个正式registry/M3验收，也不是放宽validator或清空其errors。

推荐首次发行的note原文保存在 `checks.json`；实际复现脚本 `verify_context.py` 可在新隔离目录运行。输入锁记录本次真实依赖；output锁保本报告、检查和隔离fixture。本报告不替主任务登记，M1/M2已通过、M3未通过、M4不授权。
