# SU1291—1306 同一真实 A 的输入关系元数据后继

status: completed-final-literary-adjudication; exact selected candidate accepted; not installed

本人仍为 `/root/resume_m6_and_backup/adjudicate_v09_1291_1306`，唯一接收安装者仍为 `/root/resume_m6_and_backup`。本件不覆盖原 `adjudication-1291-1306-resumed-20261111/` 四件，不改变其中任何文学判断、准确候选、阅读事实或 C01 历史。

## 修正对象

原 A 的 input-locks 将两个组件的直接输入写成四条 role-group。现有 combined_adjudication.py 的该分支只接受单组件双角色，因而父层首次正式 prepare 在进入 QA 和正文改动之前拒绝 `explicit participating role direct inputs`。这是本人输入关系表达的错误，不是915段内容判断失败。本后继记录并修正这一点，保留旧根原样，不伪称首次 prepare 已通过。

本人已读现有 `_selected_edges` 和两组件分派实现。本件使用既有 canonical 形式：direct_P_C_inputs 恰为两条记录，每条仅有 component_id、producer_inputs、counter_inputs；不再出现 role-group，也不更改 reader。每条所选边均在相应准确冻结 P/C input manifest 的实际 collect_rows 中逐项核对 path、bytes、SHA256。当前角色自身输出不冒充自身输入；后继角色明确声明继承的旧角色根和子件才作为真实旧输入保留。

- 原组件 `v09-1291-1306-original-16`：P为16目标基底、3接口和2源身份，共21条；C为准确原 P 根及其3子件，共4条。
- 注释后继组件 `v09-1291-1306-1300p51-note-successor-1`：P为1基底、1对照接口、2源身份、原 P 根及3子件、原 C 根与完整 review，共10条；C为准确新 P 根及3子件、原 P 根及3子件、原 C 根及3子件，共12条。

两组件仍由原来同一真实 P 与同一真实 C 负责。candidate.components 的4个角色根、2个 changes 文件及17个 accepted pointers 与原 A 完全相同；各根继续绑定其准确3子件，既不丢掉有效16件，也不造新的 P/C。父层可按现有 reader 重新选择本后继，是否通过正式 prepare 由父层实际执行，不在本件预断。

## 完整继承而不重审

原 A 根：`data/editorial/m6/v09/adjudication-1291-1306-resumed-20261111/output-locks.json`，10351字节，SHA256 `07c34a4e16d513355214efc33a959fce119f3abde17fbdf7019f33addb2f09d2`。该根及其3子件的准确身份列于新 input-locks 的 inherited_final_A。

本人完整继承原 adjudication.md 全部章节：原16处英语替换与1300P51准确完整新注联合接收，899段英语原值保留；24旧段注、16题及16完整 unit.notes 不变，最终25注存在、890缺键。两悟道状态、Ancient Demon、Heavenly Dao、五地名、1297P44受话对象、美式拼写的原处分，以及 Supreme Elder、完整五尊尊号与 Primeval Immortal Sovereign 的语境边界全部保留。所有源疑、文化竞争、语义损失、声源、条件和未校中文的限制不缩减。

原 C01 仍是当时真实必修，原 C只支持16英语替换和898个完整留文对象。1300P51原英语与同 P 的准确新完整注，在原 A 已独立判断的出缝语境、深处位置义损失及伸出重建竞争下联合接收，才关闭该项。不得把原 C 根追写成899无条件通过。本件无新的 after、文学结论、必修或 hold。

原本本人完成的915段完整双语、另轮915段连续最终英语、25段接口、16题、16完整 unit.notes、24旧完整段注及新增完整注的阅读事实一字不增；本轮没有重复读915，也没有将元数据核对计作新文学阅读。完整原读域和领域原件范围继续由原 reading-scope.md 及 input-locks.json 承载。

本件只新写当前域4件并本人读回后首冻，不改源文、正文、旧锁、reader、台账、入口或 Git，不运行 formal prepare／QA／native／cold、全测试、全源哈希或历史重放。未安装、未批准整卷或M6；父层仍是唯一正式接收出口。
