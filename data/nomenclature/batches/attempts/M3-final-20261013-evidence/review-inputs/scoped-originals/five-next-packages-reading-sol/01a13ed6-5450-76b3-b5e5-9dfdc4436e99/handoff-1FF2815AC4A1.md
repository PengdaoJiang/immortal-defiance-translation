五包 unsigned 阅读材料与标准 C 待填前件已完成机械准备。本任务只整理准确字节，不承担文学 P/C/A，不产生采纳或返修意见，也不签署未来 P。真实整理身份见 identity-evidence.json，唯一身份来源为本 job 的 thread.started；宿主配置为 GPT-6.1 Sol/xhigh，未冒称另有服务端模型证明。

|包|成员|顺序全文分段|入口|
|---|---:|---:|---|
|ARTIFACTS|316|56|[reading-index](ARTIFACTS/reading-index.md)|
|SPECIES|106|79|[reading-index](SPECIES/reading-index.md)|
|ABILITIES|171|57|[reading-index](ABILITIES/reading-index.md)|
|MATERIALS|146|38|[reading-index](MATERIALS/reading-index.md)|
|OTHER|129|44|[reading-index](OTHER/reading-index.md)|

两份准确外层锁为 prepared-artifacts-rework-v24/output-locks.json（74C07D1E30266F270BFC720CE93B4E88C9EA58381D3191480FB8CB128F175D85）和 prepared-hau-independent-packages-v25/output-locks.json（3A9933A53AAD26BCD4A9EA3D5AD53E3DE1BAF07B2FE4A963B4A2D77F52FBF7E9），根均为 build/native-construction/m3-final-combination-astra-20261013/。全部索引内文件、准确 unsigned P、subject、manifest、预留收据和附件均按原 qa 绑定，未新分配编号。准确逐包输入及全部依赖见 [input-locks.json](input-locks.json)。

每包 read-chunk 按约36KB顺序显示全部独有全文值；field-context 是按来源与完整 pointer 的关系导航。lossless-view-map 保留所有原字段、空/null/false、数量、原行关系和容器路径。长内嵌 JSON/JSONL 保原整串并可逐字段展开，只折叠逐字相同的完整值。导航、hash、数量及机械 QA 均不代表文学已读或采用。逐包 selected-source-bindings、inherited-records 保完整原理由、旧 C/A 逐项意见、真实责任、实际用法及完整限制，不把旧关闭尝试改作当前接受。

ARTIFACTS 保准确旧 A95ACC…的313采用／3返修及完整 C/A，完整承入原 P 六落点理由、13字段和 before/after，连同2290的中文 remaining／DS／DY／two-notes 后继。SPECIES 105条及 ABILITIES 170条完整记录逐字等值；后者完整绑定 E8AD／52A／BD53 及明确继承的旧168／3链。OTHER 126条等值，两处禁栏及1524／1526的 HAU after 按 pointer 核实。MATERIALS 保37条 AX→BG 关系、十处完整说明、12 owner、树本体／死魂／Essence、四中文绑定与第五处未决及完整原优先说明。MATERIALS 的145记录比较只取准确旧物化稿记录，旧 v15 元数据没有作为当前签名或当前责任沿用；当前责任／附件始终来自本次准确 v25。

四包 HAU 共享记录准确承入三原 P 的完整责任标签及12消费者具体处理、出版字段协调、141有限正文资格、摘要／未访／失败／日期限制。正确题名与旧误题历史并存；没有新外访，也没有把一人的实读责任移署他人。八个无关 source 拟变未加入。实际／条件／共享载体按逐包 unchanged-equivalence 检查准确等值，不拿数量作文学证据。材料另有 unchanged-item-records.json。源语言阅读判断留给后续真实 P/C/A。

每包 C-format-predecessor.json 使用现有 M3 required keys 和准确 item 集合；新 C task、recommendation、reason、report及真正 P receipt 全为空。已有预留号只按原资料保留，不能代替实际收据。主任务送达原 P 的准确最终签稿、确认附件、hash和元数据后，先依 reuse-boundary.json 对合；新确认文字须补读。文学字段或附件漂移必须明确实际影响并补准确差异／必要完整上下文，不能沿本 unsigned 锁预签。

后续真实 C 在自己的同次活动任务内完整阅读，写清楚逐项意见和整体处置后，可直接调用本 job 的既有格式兼容入口，无须另开发读取／登记脚本：

```powershell
python -B <本job>/format_review.py --scope ARTIFACTS --signed-producer <主任务送达的准确签P> --expected-p-sha256 <该签P的准确SHA256> --c-log <该真实C自己job的stdout.jsonl> --format-existing-review <该C本人明确写出的标准意见JSON> --out-dir <该C自己job的新目录>
```

其余四包仅换 scope。可先在自己 job 使用相应待填前件表达判断；不得由程序批量填接受。入口复用已冻 TITLES actual-C 的 required keys／membership／身份／序列化方法，只作包参数和继承字段兼容；检查准确签 P、全部 item/附件等值和实际 C thread.started，拒绝空理由或缺意见，不生成结论。输出后仍须该 C 本人阅读、确认准确标准字节，再在其 job 按原流程冻结交回；本整理者不代签。没有精确签 P，不能运行依赖它的成形调用。

工具直接在内存复用已冻双域 reader、原 pure helpers、完整值去重及 walker；[reader-compatibility.diff](reader-compatibility.diff) 列出局部兼容，未复制整套工具、修改受审根或设置新验收层。0080/WANGLIN参考 job 在检查时未冻，没有读取其在改源码作为锁定输入。

[verification-report.json](verification-report.json) 与 [limited-qa.json](limited-qa.json) 记录实际机械覆盖。只读核验：`python -B verify_handoff.py`。本 job 的准备→核验→冻结入口分别为 prepare_reading.py、verify_handoff.py --report、freeze_handoff.py；冻结后原入口只核验，零改写。全部交付由 output-locks.json 冻结，宿主维护文件及 request.tmp 不在交付锁内，且未改写。没有全 M2/M3 guard、正式表／registry写入或接受声明；止 M3。
