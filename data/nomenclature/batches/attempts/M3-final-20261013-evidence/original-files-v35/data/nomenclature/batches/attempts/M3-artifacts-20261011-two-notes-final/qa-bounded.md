# 本份终裁的有限字节核验

2026-10-11。A `01a129b9-00ac-7560-b874-5a3688c443f0`。核验以标准库 Python 的只读内联命令完成，仅读取输入、解析JSON/TSV、计算SHA256、定位正文及向stdout报告；未生成或安装候选文本，未修改上游脚本。本文件记录核验事实，不替代 `adjudication.md` 的文学裁定。

| 核验对象 | 实际结果 |
| --- | --- |
| 32个去重输入文件 | 本份 `input-locks.json` 所列当前字节全部相符；31个仍等于上游期望锁。 |
| 唯一规则差分 | AGENTS从 `B4B7989FB8779EFD3008A0B6DFD43093FEB78C8E7F6A5B01F3CF648EC6D4DB8E` 更新至 `BEEA3016B68396553EC7D3CEB39D5FDA505FA161B55B8870304EDF337D9D2D80`。从DS日志第5行的AGENTS读取事件恢复旧内容（aggregated_output去终端额外行尾，再附一个LF），哈希恰等旧锁；按行比较仅第9行调度段不同。它是已授权的并发安排／职责分工变化，未改本案文学规范。事件行单独锁定，不冻结整份运行日志。 |
| 五个CLI身份 | 本A、DS P、本C、CJ P、CV C均核各自首条thread.started；全部互异，原根A身份按锁定裁定继承。 |
| P/C冻结输出 | P handoff及6个输出、C handoff及5个输出，连同指定载荷、主稿和review锁相符。两份handoff不以自哈希制造循环绑定。 |
| 完整三层notes | 两条正式items.notes＝DS old＝CJ old；DS cj_proposed_old＝CJ new；CV reviewed_delta＝CJ对应完整记录。 |
| 三处差分 | D08首句一次，D12义界一次及末尾锚一次，各旧片段出现一次，逐字替换结果等于完整DS new；未列字节保持不变。 |
| 本C受审字节 | 两条reviewed_new_value与DS完整new相同，六个字段字符串哈希相符，required_replacement均为null、残留意见为空。没有新C措辞被冒当已审P文本。 |
| 源文及锚 | 十九个实读段的文字、manifest_line、source_line、段落哈希和生成读本唯一字节位置全符；P证据引文和C记录亦相符。21个basis锚可定位且段哈希相符，其中回鼎10锚仅机械定位、按原责任继承。 |
| 历史接口 | ZHOR-005863完整行实读，accessed_at仍为2026-08-28，SRC-LOCAL-CRITICAL为本地来源；本份无外访或新外部结论。 |
| 本A草稿索引 | 两个完整字段采纳指针、六个字段哈希、三个差分指针及排除指针都能解析到冻结P载荷；本A身份、P/C互异、十九条源读记录和两条正式旧值再次核符。 |

首次输入核验如实报告1项AGENTS锁差，随后核实并记录现行授权；未篡改上游输入锁，也未把旧脚本在当前环境冒报为无差通过。已全文读取P的只读验证代码；由于其固定AGENTS旧锁已过时，本A未运行未经修改必然在该处中止的整脚本，而以只读核验保留其适用的文件、身份、三层值、替换、引文与basis比对，并增核本C和本A的定位字段。这不是对正式管线的替换。

最近一次本A草稿核验退出码0，stdout状态为 `adjudication-draft-byte-checks-pass`：input_files=32，unchanged_upstream_locks=31，resolved_authorization_deltas=1，identity_events=5，complete_field_adoptions=2，exact_delta_pointers=3，field_string_hashes=6，source_read_records=19，formal_old_values_match=2，writes=0，literary_judgment_automated=false。

本份没有运行PROJECT门禁、重算中文projection、建立新forms枚举、预签未来正式subject/收据或检查尚未发生的安装。中文B571和M2 D82B是当前锁，不把已裁未装30源修改称已接受后继源。

输出以最终 `handoff-locks.json` 记录实际文件哈希与字节数；它写成后仅作只读复核并对外交付自身哈希。归档与受控安装仍由主任务进行。核验不增加文学接受门槛，也不改变原有效责任。
