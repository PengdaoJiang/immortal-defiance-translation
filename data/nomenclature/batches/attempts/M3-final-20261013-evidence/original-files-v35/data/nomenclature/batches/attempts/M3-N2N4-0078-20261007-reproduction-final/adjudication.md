# 0078现存内容复现：技术裁定与不可变更正

2026-10-07。A：`01a0b8cd-4168-7bb2-a7fd-afa33b150d85`。采纳独立技术C的计算性重建结论，并在本记录明确更正C1/C2。该有限复现缺口据此关闭；旧源码缺存的历史事实不关闭、不改写。本次不是重新文学研究、正式安装或M3接受。

直接机械P `01a1158d-3271-7892-b1be-2c4c69357abb`，`build/cli-construction/m3-0078-reproduction-20261007-bk/job-01/`：handoff `FB6FBCC5ABAC82294C0ADE0DEF03B1F8E38DE8234A81C2DB8D66DF9363104E13`，reproduction-report `3A00A8E6C8418096E7D877CBCDF13B9004A3CAADC078C1D924E955A9FA004C7A`，实际生成器reproduce_0078.py `8D65364EC074D6AD7F6A5C115ACE120858AB9E0CD24897A5AD35EB6C7E710AB2`。

独立技术C `01a115a2-f4b6-7e20-a1ac-faa95d49cdd9`，`build/cli-construction/m3-local-representation-counters-20261007-bo/job-02/`：handoff `FA12D1742D3A4F06A51A83504B76B56084A6CEEBA204664498EAE84740F81BED`，counter-review `19ADEAB487100B9D2E3CACF57CFBE3F1B33F2299997334636B0A61A9657E6C9B`。P/C/A真实互异。这是机械责任链，原文学P/C/A仍按原 `M3-N2N4-0078-20261007-representation/adjudication.md`（`272D209D7EB0E7A988254B266C8DBE71E141F87A5D2E0456018D7809C20D6501`）继承。

## 采用的确切表示与证据

采用BK候选 `3B9B9304BF8DB2E126177CC4710D208BD3159C9AE9494BA22B15FBB760BEA4E8` 作为原AT候选 `738DF06A912C091D7776A6FCD513954F4A2940F92050C812FB4324534D685F57` 的现存可复现后继表示；不是声称旧文学P/C预签了新路径。唯一差异是18个item的effective_use_file及整包full_use_file共19路径，全部解析到同一实际完整用法内容。将这些路径仅在比较中还原，原始字节相等；不是依靠解析后的语义近似。

row-diff（96行，`E4F88F3F1F89576956E68CA6547C6F237651DB6992AF7F9F56837885F933777F`）、effective-uses（2041行，`4A15326CE0C142B1F749CC2BCC08A20B3B27EC73E32E2BF6D77310846EFBFDEA`）和六行差分（`A9F4A618AB9C9EA4F791F38C7C820E825829C8BE3BECEC49DA4B3AFFF9063FD8`）在AT、BK、C隔离运行之间逐字节一致。2040属于18主项，另1为1080接口，不升级为第19完整对象。115处置、四未决题名、八题名适配、14场景及来源勘误边界不变。

C实际隔离重跑禁读AT/BK目录并限制所有写入本隔离目录，使用锁定AO/V/N/e输入而非复制目标输出；两次生成器差异只涉及实际身份说明，JOB原本由文件位置决定。标准subject维持 `CE3B438A8A026714BA7939DECF68AD541F115BF5775FBD4B6C6D2998AF823EE5`，input manifest维持 `38862CCDF4D2BBC7B54C93585B6F911133D19D554A516F188E86107E7EC6B7F2`。哈希本身不能代用法证明，故同时采纳全文件比较。

## C1/C2：本记录的明确更正

本A即C要求的**新的不可变更正记录**，只更正证据接触层级与导航，不改任何英文文学选择、受审候选、旧报告或旧锁：

- BK `current-m2-gate-check.json.report_body_captured=true` 和 `standard-function-checks.json.current_m2_gate.report_body_captured=true` 两项声明均撤销其“已保存完整返回正文”含义。正确事实是：**BK只记录valid/complete及版本等选定摘要，完整返回对象未归档；按完整归档意义该字段应为false。** 已实际观察的摘要不撤销，也不把它扩大为全文。
- BK `materialization.md` 第25行所称本地 `materialize_0078.py`不存在；正确执行文件是上述锁定的 **reproduce_0078.py**。旧文字保历史，本记录优先于其导航。

C的新 `current-C-gate-return.json`（`D731FB32CE7ECF5EC80BFF197FF2522332A3157A8C8C9C5A0C43CEBFB6212270`）是C本次一次调用的新完整返回，只可按C观察使用；不得补造为BK或AT当时的正文。C隔离运行的模板诊断输出也受以上说明限制，不当作新生产交接。将来正式生成若复用相关逻辑，须使摘要字段和脚本导航与实际产物相符；不能再次复制这两处已撤销表述。此为正常准确交付要求，不重开文学批次或另建门槛。

## 历史、阅读与后继边界

AT旧锁 `3E14DFB5FFE4806DF9B917B8828FE010906FBF031AACCCB72E89098875799AFD` 对应50,634字节源码仍无存档；当前AT为50,466字节 `BAA8AC51E65CF7693F1C05ABF1546670162931372C5B5A0F64198A14AA8EE5F0`。新证据证明现行锁定代码能重建内容，不能证明旧运行源码已找回或差异仅为缓存。AZ原49引用47相符、两个失配同属旧源码重复引用的事实保留。

A全文读机械P报告、完整技术C、C1/C2证据及两份源码差异，并读19实际路径差异、三份字节比较、输入副本、范围附表及标准检查差异；其余源码执行事实依独立技术C的实际审计，不冒A重新执行全部代码或重审2041英语。重算C交接113引用无漂移。原文学范围和源声、条件、歧义及N2限度全部继续有效；171 owner去向依另链已裁内容，不由复现代签。

当前源文、M2快照、正式表及收据未变。后继全项目装配将再绑定实际最终路径、中文版本及真实收据；实质内容若变，不能借本次仅路径等价裁定提前接受。
