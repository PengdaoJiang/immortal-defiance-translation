# 地名／材料644对象分包交接

整理完成。真实整理身份为 `01a133b0-8bc5-7ea1-a04f-4c770c5573fb`，取自本job宿主 `stdout.jsonl` 的 `thread.started` 事件；本次请求显式配置 `gpt-6.1-sol/xhigh`。文学P仍为 `/root/m3_p_places_materials`，本稿不代署P、C、A，不写收据、不改变M3接受状态。所有产物仅在本job；输入、正式表、他人稿、历史锁稿及宿主文件均未改写。

范围严格为0078 18、formations 78、materials 146、measures 18、places 369、wanglin 15，共644成员。原P准备、四代表头策略、509项策略补稿及五处载体后继四份指定output-locks均通过校验；共同基底23文件、既留ID映射及指定FS01载荷/独立传递报告也按实际锁核对。原输入锁中的执行入口只记录已知进度漂移，保留其原哈希和本次观察，不重写旧锁，不把进度页当新文学结论。

`field-deltas.jsonl` 是共同基底上的1019条字段净效应，其中962字段改变、57字段已是after并明确幂等。每条有准确table、row_key、field、共同基底before、after、item_id、源文件/行/hash及版本事件链。FN02已提前进入共同基底的字段先核实准确中间值，再接后续原P决定；没有硬套旧before或整行覆盖。四新增REND只引用唯一出口已有的006971、006973、006975、006976映射，交明确item/英文/策略，不另分号、不代填未有原P准确字段的status或可选审查栏。任何来源已有approved/proposed只照录来源，不是本轮接受。

`item-handoffs.jsonl` 每成员保存拟主头、所选REND/策略、owner/alias区别、完整原P行或JSON指针记录、FN成员原载荷、FS01完整源选择载荷、补稿准确记录、结构化条件及实际用法键。源中的英文分号、括号、冠词和构式完整保留；不从一句第一项分发到共享对象。`package-condition-carriers.jsonl` 保存六包31份有效完整用法/选择/例外载体的全文与冻结源hash。未有raw直接对象键的成员仍继承这些载体和各自P/A，不将其用法认作不存在。

`actual-use-mappings.jsonl` 从43723条聚合源记录按结构键选入6626条相关原始记录，保留完整raw对象、原文件/记录号、聚合行/hash、所有关联对象及原routing处分，不按字符串去重。6388条来自raw外层item_id/associated_item_ids；85条为本组routing精确对象关联，其中77条为NOM-001390、8条为跨包源关联。另保留98条NOM-001389的跨范围精确去向和55条原包级/共用去向。NOM-001389不扩入644成员，也不把它的记录改叫“无用”或“包级共享”。已核4447非直接关联池没有重新文学审读。这些都是源记录数，不是独立用法数。

`current-use-deltas.jsonl` 保存116条原P精确current-use交付：原策略补稿的6个对象主头、7个构式与40个精确source-key/JSON-pointer差分，以及五处地名span绑定、58条称号/黑发对应/标题绑定。40处都对照原FB源记录hash和FS01同指针before值；历史raw、旧P/C/A引文及rejected候选不动。11项既裁称号操作另存 `inherited-title-operations.jsonl`，完整承其P/C/A实际记录和after载荷。最终实际投影仍由唯一Astra出口生成，此处是准确映射及差分交接。

保留边界：ENT-0001始终Wang Lin，1417/1522只在ALIAS-0012/0014接续White-Haired Ascendant Heavenly Venerable／White-Haired Heavenly Venerable，完整title-use规则、普通白发、heading片段、rank/声源/冠词限制均在稿。1396/1516/1520准确承Hailuo/Nuoyun/Spirit Dragon Province，1395/1518主译保留；ENT-0742/0740只同步精确旧owner拼法。五处旧isolated-carrier-notices已由冻结后继处置，不再沿用pending。175词头无a但实际a/the有条件；1327的Peak/Mount表层、吴/孙国短式、Li Residence/House of Li/题牌与方位冲突、1525资源Essence、Green Demon接口以及0078原生成器不可复原限度随完整稿继承。owner与main不相同的既有关系不机械统一。

505缺项策略及1294额外策略/五项Five-Element选择保持真实新P提案性质；四代表头及其策略继承本轮原P冻结稿，不能冒称旧A逐字接受。仅8当前NAME的英文recommended_strategy有差分，NAME.notes、全部中文结构、8 superseded NAME及旧收据不动。`retained-conditions-and-controls.json` 保存对照对象、称号规则、11项继承操作和这些限制，`producer-confirmation-view.md` 提供六包摘要及644逐项核对视图。

机械校验见 `validation-report.json`：644确切范围、唯一字段键/共同基底before、完整条件数组/载体、直接键及routing全传递、FN原成员载荷与逐对象raw关联双向保全、40精确指针及11称号操作均通过，未解决机械冲突为0。没有重新选译名、外访或文学反审。此机械交接完整，不等于文学接受；原P仍需核对并确认唯一 `/root/m3_final_combination_astra` 合成出的最终准确字节，再交独立C/A。

复现：在本job运行 `python assemble.py`，冻结前生成本组草稿，冻结后只核input/output locks并零写入；`python verify_handoff.py` 核字段、来源、条件及实际用法对应，冻结后同样零写入。完整输出清单/hash见 `output-locks.json`。这些脚本只生产本job交接，不生成第二个候选根，也不替代正式 `scripts/novel_pipeline.py` 的最终安装验证。任务到此交主任务转唯一出口；不启动M4/TP5、试译或翻译。
