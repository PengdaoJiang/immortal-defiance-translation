# unit.notes 最小候选交付，尚待独立审查

结果：底层 `mainline_bridge.apply_content_changes` 原来就支持 `/notes`，未改它或扩大 FIELD。只给 combined、scoped source 锚计数、局部草稿 checker、接收器补有界接入。最终规范见 `UNIT_NOTES_CONTRACT.md`，差分 `UNIT_NOTES.patch`。这是技术候选，不是文学接受、真实 QA 或安装完成。

精确新增操作：changes[] 内 `/notes`，18个唯一指定字段，完整 unit target/source critical 身份、当前 whole target bytes/SHA/blob、与 delta 一致的完整 base revision、恰一实际受影响原段标准四字段锚、完整非空 before/after、双 presence=true 与双 UTF-8 value hash。只 replace，拒 add/remove/null/空/非字符串、段ID、title/field别名及其他新字段。规范化 `field_kind=unit_notes`，不冒充段 notes。P/C/A 内容责任与冻结原件不变。

接收器独立 `unit_note_replacements` 和 `accepted_unit_note_replacements`，计数不进入 en、段注新增/替换或累计新增。仅添加 v04-353-368 配置：3en、SU353 /notes。每个单元对所有选中操作逆恢复后做完整对象比较，保留其他全部字段及 missing/null/empty。一次 QA 校全16unit/1077段；新操作绑定同时核完整unit及实际原段，计为独立1个unit-note操作锚，另3个paragraph锚。安装新增QA=0；native标明不支持。

56项局部合成及旧纯函数/局部草稿测试 PASS，最终运行1.392秒（工具命令壁钟2.005秒）。新combined用mock source与内存角色/目标；未读取任何真实文学链或源正文。包含内存16unit/1077段、3en+1unit-note分账、错完整身份/base/blob/双hash/原段锚/presence/type、完整before误用、完整unit逆恢复、全部未选字段、一次全scope QA计数、独立外A/外scope参数、新增或混账拒绝及旧en/title/段注add/replace。

静态AST证明：接收器 preflight、PROTECTED、外pins、latest HEAD及双重绑定、pycache、semantic_plan、totals 整体未变；combined除现有prepare窄分支外的原有函数未变；source read/build/check_basis与KNOWN_BASIS/SOURCE_FILES/SOURCE_GUARDS未变；scoped QA的唯一 validate_translation_units 调用完整AST相同；草稿checker read边界和main未变。实际草稿测试仍≤4自己文件，dependency_files_read=0，不读源、不给文学通过。没有运行真实reader/prepare/QA/install/native/cold，Git/remote调用为0。未改正式代码、源、正文、冻结旧件或 applied runtime。

读取范围：AGENTS；README和workflow协议的相关段；scripts/tests中的局部代码搜索与指定相关文件；精确configured v2基线。额外确认 entry.verify_pipeline 的原代码约束。没有读全书、文学树、真实P/C/A、整链/历史。读码及推理总耗时未单独仪表化，不报虚假的全链耗时；最终静态元数据生成耗时见RESULTS.json。

代码候选各保一份，共142789B，相对四个精确基线净增14150B；不另存旧源码副本。附一份必要合成测试、一份零上下文小patch（21332B）、一份最终测试log、短规范和报告/manifest。目录总bytes与全部精确sha见RESULTS.json；无文学树复制。

父应用事项：以RESULTS的精确基线/候选hash交独立审。接收器patch基于已审configured v2，不要覆盖正式applied runtime后加的 v07-740-755、v09-1179-1194及后来真实小配置。新P保持未首冻；审后按最终18字段规范填其真实数据与完整note值，保原production-notes路径，旧production note原件不改，现有正确meat不改。三份repository Python须先进入精确本地scripts提交，再做未来真实entry prepare，以维持verify_pipeline拒未提交代码的旧保护。不上传GitHub。

复验（路径由调用者显式指定，无永久临时目录依赖）：

    python -B -X pycache_prefix=[historical staging path omitted]一个从未存在的新路径 test_unit_note_replacement.py --repository <R> --baseline-receiver <精确v2文件> [--candidate-directory <四份候选目录>]
