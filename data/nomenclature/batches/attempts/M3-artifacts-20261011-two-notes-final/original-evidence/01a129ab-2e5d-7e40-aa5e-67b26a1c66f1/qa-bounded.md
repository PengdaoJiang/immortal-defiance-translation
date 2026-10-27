# 两句后继 C：有限核验

2026-10-11，C `01a129ab-2e5d-7e40-aa5e-67b26a1c66f1`。

已完整读受审 P 的 `verify-readonly.py`：仅标准库读取、断言和 stdout 输出，无文件写入、子进程、动态执行或安装操作。以 `python -B .\build\cli-construction\m3-artifacts-two-sentences-producer-20261011-ds\job-01\verify-readonly.py` 执行，退出码0，返回 `byte-checks-pass`。未执行会重建冻结产物的脚本。

| 实际核验 | 结果与范围 |
| --- | --- |
| P直接锁 | 派单指定handoff、producer、完整载荷、source-evidence四个摘要全部相符；handoff锁定的六个输出逐一核字节数和哈希。 |
| 上游19锁 | P清单内13直接输入、2历史范围文件、4保护文件全部相符；含当前源B571、段落4D6960、M2 D82B、CJ/CV六稿、根A及正式表。历史范围文件仅核哈希，不算新读。 |
| 身份 | 本C、新P、CJ、CV四条首个thread.started分别核到且互异；根A身份据指定锁定稿继承，与本P/C不同。未采用owner或环境ID。 |
| 三层值 | 两条正式notes与P old_value及CJ old_value相等；P cj_proposed_old_value与CJ new_value相等；CV reviewed_delta等于CJ完整对应记录。 |
| 精确替换 | D08首句1处；D12义界及末尾证据锚各1处。每个旧片段仅一次，替后与P完整new_value逐字相等，其余字节未变。 |
| 19源段 | 除完整读P证据外，另从当前paragraphs提取并完整显示19段；段落SHA256及生成正文唯一字节位置全符。亲读范围逐段记录在source-read-scope.json。 |
| 21 basis锚 | 受审P的全部basis可定位且段哈希相符。回鼎10个继承锚只是定位，未扩大本C实读量。 |
| 历史日期 | 只读核ZHOR-005863正式行仍为2026-08-28；M2行和全表哈希不变。 |

只读脚本的数值结果为：input_and_protected_file_locks=19，formal_old_values_and_cj_values=2，exact_replacements=3，source_excerpt_hashes_and_unique_critical_locations=19，listed_basis_anchors_located_and_hashed=21，current_and_historical_identity_records=3，frozen_output_locks=6，writes=0。脚本的3身份指P/CJ/CV；本C首行由本次另行核对。

本 C 的 field-dispositions 对每条指向冻结载荷的确切JSON位置，另保存完整受审new_value及三层字段摘要。其精确替换只作审查记录，不能把重复展示的new_value当成额外安装项。输出锁及最终复核由handoff记录；本报告不把尚未生成的handoff自哈希当成已核结果。

本 C 输出写成后另作只读核验，退出码0，结果 `counter-output-checks-pass`：26个输入锁（P七文件及其19个上游锁）相符；两条完整new_value、六个字段字符串摘要、三处精确替换均与受审P一致；D08其余四部分未变，D12本书义/构形/不确定性未变且basis唯一新增780P74；19条本C源读记录的段号、清单行、源行、哈希和正文位置重新相符；四个CLI身份及根A互异，历史日期一致。核验未写文件，结果不裁句义。

这些是身份、版本、锚点和字节核验。句义与声源判断在review及逐字段意见中，由本C承担；未重跑PROJECT门禁，未重算中文projection，未验证未来收据、forms枚举或正式安装结果，未据QA声称文学accepted。
