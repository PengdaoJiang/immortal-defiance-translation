# SU1785–1788 最终 A：实读范围与窄核

A：`01a1aefe-6cf7-7a12-a1af-6952413b09db`；2026-11-06。身份取本job宿主stdout首条thread.started。仅执行本份M6最终A，主任务唯一正式出口；无暂停不解除其它局部hold，完成本份即停。

|范围|完整双语段数|另轮完整候选英语段数|已完整读的题／unit notes目标|整段注|
|---|---:|---:|---|---|
|SU1785 P1–51|51|51|章题及production-SU-001785.md全文|P39、P51|
|SU1786 P1–58|58|58|章题及production-SU-001786.md全文|P4、P25、P57|
|SU1787 P1–53|53|53|章题、production全文及有效集称后继|P12、P33、P38|
|SU1788 P1–55|55|55|章题、production全文及P50有效P2链|P50|
|总计|217|217|四题、四目标原件|九条|

第一轮逐章按稳定source ID显示完整zh_critical与候选en、存在的完整notes；另显示并读四个实际source-units完整记录。217段patch_ids逐条为空、critical哈希逐条核符。第二轮另按1785→1786、1787→1788连续显示完整英语、四题和九注，全部输出无截断，不以第一轮或四差分代替。正式目标未写，准确候选只在内存重建。

前接只读1784 P59–62四段中英及缺注状态，另计；没读1784其它正文或其unit notes目标。1789未读。解析输入中的其它记录不计文学阅读。

准确原件表复用P `data/editorial/m6/v12/read-1785-1788-20261106/job-01/input-locks.json`（22064 B，08909909DD6E3F23C50525BBA3520F878A2EF3CB4A3D83D6356E5898129CC2A1）的`/files`。本 A 实读的范围如下，引用不是代读：

- 0–3：根AGENTS、production、style、taste全文，各只需一次；未读整执行入口。49项锁全部匹配，根规则与P所锁版本相同。
- 本次P四件和C四件全文。P的实际文学文件名为producer-reading.md；最初尝试不存在的reading-scope.md未产生输入，随后用正确原件完整读取。首个合并输出截断的P input及C各锁／reading-scope已分读补全；完整C counter-review正文亦已实读。未显示的截断内容不计阅读。
- 4–7：从指定Git edb8cca217b424e02b647f79716cbddfaba9e7fc读取四份准确基底，在内存断言P changes的pointer、field、target对应实际target_segment_id、sourceIDs对应source_paragraph_ids及before后，逐一替换一次JSON字符串token。其它字节不重新序列化。完整目标字段／有无键均检查，正文和注按上表实读。
- 8–10：1784同pin仅前接四段；history paragraphs按ID取217＋4原生zh_critical；source-units四个完整实际记录。source_line不作JSONL物理行号。
- 11–14：四份M5 production全文，包括旧whole、准根、责任、局部取舍与限制；1787后继优先。
- 15：production-shared-inputs仅L1–14、23、27、29、31、55；16：volume-producer-dossier仅L1–14、16、36、38、40、44、46、100、102、118。仅导航／责任／开卷／后继接收范围，不读全页或接回历史待办。
- 17–28：1785-P51、1786-three-joints、1787-five-joints各自P、C、A及全部carrier全文。
- 29–36：1788-P50原P/C/A RETURN_P及旧carrier、P2及新carrier、C2、A2全文。旧完整对象只作退史，现行252／243原联合逐字段匹配。
- 37：集称后继P说明全文；38：field_changes中1787 P12 en／notes和P13 en三个完整对象。39：C1 L1–30、45–55、66–68；40：A L1–30、45–57、70–76。共同条件、两段处分和准确whole已读，其它用途未作为本次文学覆盖。
- 41：ORGANIZATIONS reader original/source_git_commit；document/item_records的0／112中除actual_uses机械索引外的完整字段，含exact_current_projection、effective_inherited_literary_chain及N2/N3/N4。42：item_reviews 0／112；43：item_adjudications 0／112。
- 44：原P完整L32、139；45：TSV表头及完整L2、114；46：完整G01即L7–23；47：完整L15、21、23、29；48：旧A全文。只继承本片恒岳／归一及相关约束，不恢复旧未决派工或旧集称。
- 明确Git 340d9c4e502b9ae3a60f0f9593f50b4d82941674中的data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013.producer.json，2201042 B／61FFC1672077FE94288E7B9EAF353A188D84E82748D3B5957BDB326FAE01BD58：实际读item_records/0/exact_current_projection/item、同0/rendering_candidates、0/effective_inherited_literary_chain/current_original_P_operations/0/basis、112/exact_current_projection/rendering_candidates。没有checkout、恢复旧树或全局hash搜索。

窄核结果：P/C各manifest及其所锁输出身份匹配；P原表49个直接文件身份和一个指定Git命名原件身份匹配；四候选whole与P输出表匹配。217个源／目标顺序与ID、四unit绑定、217源段critical哈希及空patch均符。只1787 P4/P49、1788 P32/P39四个en改变，213未变；四题、unit notes、九segment notes、缺键、source绑定、status及全部非en字段相同。四组有效carrier的源／en／notes逐项匹配，九宗后继三个字段匹配。前三无注carrier只比较文学空注态，同时确认native仍无notes键，没有规范化旧字节。

这些检查不判文学，不是全库QA、源重建或freeze-stage。本裁未查既有英译、平台目录或外源，也未把旧角色的全部外证／全书实际用途冒作本次新阅读。其它上游依实际责任继承，新增判断与所有处分留在adjudication.md。三件经本人回读后以output-locks.json所列字节首次冻结，不重嵌全章或全链。
