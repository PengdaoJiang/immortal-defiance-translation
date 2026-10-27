# MEASURES18 A 有限 QA

执行者：`01a13eca-eb2b-7a12-8b0c-57150c9148bf`。2026-10-15。此文件记录机械检查，不充当文学裁定或整包接受 gate。

已完成：

- 读取本 job 首条 `thread.started`，真实 A 与 P `/root/m3_p_places_materials`、C `01a13e93-1807-7352-bae4-e7ce5fa8a522` 三方不同。
- 准确 P、C 七归档、P confirmation 及其签署元数据附件的 SHA 校验。输入锁记录 30 个直接输入；完整上游 53 源、读稿片段及指针关系沿准确整理锁传递。当前 critical/paragraphs 分别匹配 D9A4…005A / EBE4…9204。
- 复用现有 `python -B build/cli-construction/m3-next-reading-format-two-scopes-sol-20261013/job-01/verify_handoff.py`，只读，无 `--report`。返回：`Read-only deterministic QA passed: exact inputs, every source leaf/embedded leaf, complete displayed text, inherited item linkage, pending C schema, and available output locks.` 其中 pending C 是旧整理模板状态，不冒充本 A 的验收。
- 签 P 与 unsigned 读稿 P 按全部顶层属性比较，只有 candidate_state、mechanical_preparation、producer_task_id、actual_producer_confirmation 不同；实质 item/attachments/subject/manifest 同值。新增作者确认已实际补读。
- 六完整原图的 ALL/all-target 选择器已直接核对。当前 1068 条 k4 payload 的 record_number 顺序与完整原图一致；原字段差异仅五条（零起算 58/674/884/885/922），分别为已读的1567、1859、1931两处、1969后继；26 条 AA 新入口另按完整优先关系阅读。此比较不批准底层历史 projection 越过后继使用。
- 导入既有 `scripts/novel_pipeline.py` 的 `M3_N2N4_ADJUDICATION_REQUIRED_KEYS` 和 `M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS`，核 schema_version、dossier_type、stage、batch、P/C subject；18项无缺无重，每项 subject、REND、owner、主名与准确 P 相符。
- 顶层为 rework-required；逐项12 accepted、6 rework-required（026/034/090/109/381/434）。逐项 reason、C采驳、最小返修落点和完整报告均存在；真实身份与 full-context 一致。
- 1969 的 projection/english/full_phrase=null，clean_sentence_use=false，modifier=null、numeral_precision_unresolved=true，known-component独立保留。报告没有把组件提升为整句。
- 最小返修字段经原行回查：815 `/364/targets/0/note` 本身准确，保留；只修 projection 的数字及关系。1810明确定位 english_route/disposition，不由A强填阈值。1166仅作整例消费边界，不新增item。

本文及本人的确认只在本 job 成形；输入、其他作者、冻结稿、正式表/收据、源文、宿主文件均未改动。未开发读取/拼装工具，未建管理服务或辅助任务。

未执行依赖正式安装及 accepted 收据的全库接受流程，也没有伪造 receipt/guard 令其通过。本包的六图 archive 完整副本依赖是交付层事项；其未来新字节不在本输出签名内。输入锁、标准稿和所有本地交付文件的最终字节由本人确认并在 output-locks.json 机械记录、复核；不作自引用哈希。
