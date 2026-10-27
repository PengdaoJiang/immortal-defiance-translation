# Job 04 冻结交付

状态：326项准备完成，可供最终生产者消费；不是最终PROJECT P、独立核验或accepted。当前M2版本后继待审，不等待未来M2、不新增英文研究、不进入M4。

本次真实准备身份为 `01a12ac6-f9fd-7903-b8fb-30e011fe6d87`，只取本job宿主首条thread.started；未代签文学P/C/A或正式receipt。

- 入口：`representation-report.md`；逐项可读稿：`readable/places.md`、`readable/materials.md`、`readable/formations.md`、`readable/measures.md`。
- 可消费局部行：`local-entities.tsv`（175）、`local-terms.tsv`（151）。原表主键列换成local_owner_key，除此按现有termbase表头；status=provisional只表示准备状态。不得当正式ID表直接导入。
- 全实值及精确P/A/中文解释/源锚：`item-representations.jsonl`、`source-anchors.jsonl`、`forms-unchanged.jsonl`；`scope-and-current-values.tsv`保完整EX现值。
- 315个现行英文已承载；11项主字段保留空值，详见`field-conflicts-and-holds.jsonl`。10个具体投影冲突可局部处理，不回退其余316项的资料准备。无新英文被选入。
- 拼音确证复用43、空值283；逐行依据见`pinyin-evidence.tsv`及JSON。旧同形owner核对见`old-owner-comparisons.jsonl`，复用建议0。
- 四多构式及跨包边界：`four-multiple-expression-boundaries.jsonl`、`boundary-interfaces.json`。原A/实际用法及共享语境在`evidence/`，不能只拿英文主表替换全书字串。
- 输入锁：`input-locks.json`；输出锁：`output-locks.json`；检查实数与未核范围：`self-check-report.json`。

复现：`python build/prepare_owner_representation.py`。冻结后该命令只核既有输入/输出，不覆写文件。最终出口须先处理所列字段边界、分配标准ID，再按原契约独立核验和适用P/C/A；本稿未跑完整正式pipeline，未改变任何正式文件、输入、他人稿或宿主文件。
