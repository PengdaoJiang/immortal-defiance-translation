# TP96独立反审交接

2026-10-04。本C真实任务 `01a1052a-3773-7242-a88d-0f82ff575e72`，Astra/xhigh；原P真实任务 `01a104d5-e3d1-7950-9301-2f89d7871c2a`。二者均由各自宿主stdout首个thread.started核定，不以owner代签。原P的5400秒超时失败、无handoff状态保留。

**结论：原包装不能原样采用；提交本C三份完整替换载荷，等待独立A明确裁定。** 无正式receipt、无M2接受。本任务在此交接停止。

主锁为 [handoff-lock.json](handoff-lock.json)，SHA-256：
`9450BF9742734A59CF24EE550255B0AD8986339BB7A511780E4EAF75B73985F2`

主锁列明受审输入、九份冻结输出及其字节数／哈希。交接后不改写；本handoff是阅读入口，不另造验收层。

| 完整替换文件 | SHA-256 |
|---|---|
| [chinese-origins.tsv](payload/chinese-origins.tsv) | `D20E52917D5DF294E024476EE40A4D26F673BAAA1BAC4CCD59600A671E0E46E2` |
| [sources.tsv](payload/sources.tsv) | `8625033B174B62C311496F84FD718F875DE7DF46B59F0A3EBEFE887A07245AE9` |
| [input-dispositions.fragment.json](payload/input-dispositions.fragment.json) | `2C8566003B60B581C4E9815B71C4A3A81600EF9D3C04C9B332D45A818B8C918B` |

[完整反审](counter-review.md)说明来源支持、当地适用、译前价值和限制的判断；[96项逐项判断](checked-inputs.md)、[实际范围与锁](checked-inputs.json)、[字段差分](field-diff.json)供逐项复核。后者对较大旧对象仅给精确指纹和成员定位，不重复下发撤挂正文。未将整篇旧A尾文的统一清理转成本批新研究义务。

最终96组／96输入均保有具体有限正向证据，实际挂9个NOM、13条NOM claim；88个TP-only组内有141条完整八字符串external_claims，来源表100行。没有新增NOM、form、称名或英文候选。原101来源中058此前只在旁包，不是已实际挂接的第101条证据。

裁定须覆盖完整载荷与字段差分，尤其是逐输入来源选择、真实来源题名／载体／locator／原访问日修正，以及以下适用差异：

- TP-067／178按后出六接口C/A实际挂接，符、轮回、印器／手势分构件；不认证曼荼罗、九曜或宗派印契。来源102—104承接前链实读，本C无外查。
- TP-274把已审李白序文058实质附至现有“浮生若梦”NOM-001154，新claim仅019266；须由A审理本次挂接，不能倒署原P已交付。
- TP-422的吼辞／轮回背景改为TP-only，移除本片段误附NOM-002251的019264、019265；占号保留。2251具体天劫的既裁独立链及太上长老声源仍有效，由其既有组件合并，不因本片段少一NOM而退案。
- TP-162恢复已裁鱼网譬喻时点；TP-271保梦境中县试语境。基准3285旧notes的既裁中文差分仍应随其原独立A合并，本C未改基准。

[校验记录](validation.json)为锁定pipeline真实运行：局部只缩96输入census及9个实际owner，`valid=true / complete=true`；全3765输入校验为`valid=false / complete=false`，本片段覆盖96、未覆盖3669。该差额仅描述独立片段，不代表根当前合并草稿缺额。来源表枚举／tier、八字符串、空receipt、引用及D758锚核验通过。六份数据和审查记录可逐字节重建，文学判断仍在本C及原锁链中，不由代码代判。

[复现脚本](revise_payload.py)只读锁定输入、内存重建、向stdout输出，无文件写入。可在本job运行：

```text
python -B revise_payload.py list
python -B revise_payload.py validate
python -B revise_payload.py chunk --artifact payload/chinese-origins.tsv --offset 0 --count 20000
```

chunk按字符offset续读；重建任何新交付时由调用方使用apply_patch，本冻结稿不覆盖。脚本未运行失败P的构建脚本。本轮全部产物写入均限本job并用apply_patch；宿主维护文件未改。

实际checked与未读界见完整反审：核本批拟采用结论、必要现用C/A段及来源资格；仅因TP422的具体冲突短核7段当地文本。网页访问0；无全负向复审、TP/N0重做、完整关系网补研或对未访问页面的本轮成功声明。

主任务以独立真实A裁定后，沿现有m2-repair-assemble合并，使用实际names重算真正PROJECT。此局部包装不替未来合并稿签名，不晋升M2，不进入M3或翻译。
