# 交接：既裁英文表示准备（job-03）

本份为本路冻结交稿，非最终PROJECT P、非accepted。宿主从本次thread.started绑定真实身份；没有借owner键、环境ID或继承P/A身份代签。M2当前版本后继仍待独立接受；本稿只整理已有英语与中文解释，不等待未来M2，也不改变M1/M2/M3状态。

已交85项空standard_owner_id的局部terms/other路线、类别与拼音；未分配标准ID。另交TERM-0789—1309全部521行字段草案：520个拼音补值、1个读音保留，132个空类别补值，389个已有类别原样继承。所有既有TERM编号、中文kind/称名边界及英文preferred不动。

- `other-local-owner-drafts.tsv`：85行局部可消费值，键为原LOCAL-OWNER-NOM-*。不直接安装为正式表。
- `existing-term-field-drafts.tsv`：521行完整before/after字段准备；`existing-term-field-deltas.tsv`：652个实际字段差分（520拼音、132类别）。
- `representation-dossiers.md`：85项逐项承载理由及既有P/A表示，521项类别与转写说明。
- `item-source-locks.jsonl`：606项逐项锁，含精确输入行、原P/A定位、当前锚文本和摘要；完整旧载荷在`scoped-evidence.jsonl`，补充P/A原文在`supplemental-context.json`。历史原稿未改。
- `holds.tsv`：三处保留；`boundary-guards.json`保存特别边界；`self-check.json`只报告生成者自检。

TERM-1284“千金散去还复来”的“还”读音未据既有材料定妥，pinyin留空。NOM-001765当前ex为fragments of Tu Si's consciousness，但继承局部A D055为fragments of Tusi's consciousness；NOM-002662当前ex为spirit of the Profound Yin Cauldron，但D053为spirit of the Mystic Yin Cauldron。两项当前值原样携带，冲突只退回英文接口，路线／类别／转写仍有独立可消费草案，不在本路择优改写。

NOM-003033、NOM-003042及只读核对的NOM-000936后继值保留；SU-001344-P0008魂飞破散属于NOM-002009当地用法，不是NOM-001344 Yunkong，不迁包。不得从无调拼音反向校字。普通名词、凝句、群体、灵体没有被程序强制改成人物或组织。

机械自检核606当前锚的文本／摘要、521既有编号与preferred一致性、132类别在既有pipeline兼容枚举内及389类别不变。未把这当独立核验或文学接受；未运行正式PROJECT完整validator、未安装表、未写task-receipts。最终生产者须确认本稿确切值，后续仍需三身份有效P/C/A及唯一编号／正式写出口。

准确基底为ex/job-01/build。candidate-combination/output-locks.json摘要201FED683EF047D4A5908EB34A1F0E27E338C4D4F2E737820FB010A66CA22182；build/output-locks.json摘要DD9F0C1EB74E51E043206B75B06BA76255783F7B6DB48C70ADC5570B8BAED773。本路只实核所用源文件与606项；不把宿主所述9输入／506输出核验冒作本任务重新全核，也不拿旧ED 3338行声称完整M2，37新增未正式入表状态未改。

交稿即冻结。`output-locks.json`绑定本build交付文件；`source-file-locks.json`锁本路所读仓库源，`input-locks.json`保最初抽取基底。运行`python build/finalize.py verify`只读复核。可复现输入为三份手工字段文件与三个脚本；如需重建，只在新的未交审同层job副本运行prepare.py、context.py、finalize.py，本交稿不得覆写。脚本仅生成局部准备，不绕开正式novel_pipeline.py接受校验，不新增规则或修改validator。
