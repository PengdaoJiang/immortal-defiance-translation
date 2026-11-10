# 本次 C 的实际阅读范围

## 身份、输入与四件出口

C 为 /root/continue_m6_translation/review_v05_452_457；P 为 /root/continue_m6_translation/produce_v05_volume_tail；父端 /root/continue_m6_translation 为唯一正式出口。固定输入 HEAD 90a10e5718d7bb4435a4a97e3761f639a6c1cc01。P 基底 a1ca4a6187c92e4b358520c975fa0687d916cc01。仅在 data/editorial/m6/v05/counter-452-457-continuation-20261110/ 写 counter-review.md、reading-scope.md、input-locks.json、output-locks.json；不修改 P、译文、源、旧锁或接收状态。

P 的 output-locks.json、producer-reading.md、changes.json、input-locks.json 四件均完整亲读并独立核验准确 bytes/SHA。目标六文件与接口两文件从固定 Snapshot 读取；P 列出的 41 个直接输入身份均校验，但“身份校验”不等于全部文档都作文学阅读。下列实际范围和 input-locks.json 的 actual_consumption 才定义本 C 消费范围；前片 P 的三件 shape 输入仅核验身份，不冒充亲读。

## 小说与候选独立连续阅读

- SU452：P1–72，72 段完整中英。只支持 P6 的准确 P after，71 段留。基线 source_line 29168–29239。
- SU453：P1–68，68 段完整中英。只支持 P12 的准确 P after，67 段留。source_line 29243–29310。
- SU454：P1–68，68 段完整中英。只支持 P17 的准确 P after，67 段留。source_line 29314–29381。
- SU455：P1–81，81 段完整中英，全部留。source_line 29385–29465。
- SU456：P1–73，73 段完整中英，全部留。source_line 29469–29541。
- SU457：P1–49，49 段完整中英，全部留。source_line 29545–29593。

411 段中英对读不是只读三提案或抽样保留。之后另轮将三个 P after 仅施加于内存中的候选，顺序连续读完 SU452–457 全 411 段英文，关注追逃、突现使者、墓中复原、年份跳转、遣散、归家与离星的声音和动作承接。P after 字节与其锁定原件相同，不输出 C 版替代 payload。

SU451P59–66 与 SU458P1–8 共 16 段完整中英另加独立英文，只作接口。完整邻章 JSON 和中文范围的认证不等于邻章全部文学阅读。411+16=427 是实际两轮段落范围，批准建议计数仍为 411。读了八条完整 source unit 记录以及目标／接口元数据；只六个目标标题／完整 unit.notes 和其全部段注状态计入本片。

## 源与读取方式

源 critical B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0。外部钉死索引 ../pinned-source-index-v2.json 为 539241 bytes，SHA256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca。使用 Snapshot/scoped_source.read 对 SU451–458 指定范围认证；未整源扫描或重建。source_line 是原基线定位，不是 JSONL 物理行号。

每次项目 import 前执行指定 reject_legacy_pyc.sh，Python -B 并给新不存在的 /tmp pycache_prefix。不删缓存、不跑 full QA/cold/rebuild/native。代码仅核验源和译文绑定、原件身份、三个准确 before/after、四个完整局部载体、注释全文和非 en 字段保留；不替我作文学判断。

## 完整阅读的约束和当前直接链

完整亲读 AGENTS.md、optimized-translation.md、combined-adjudication.md、translation-style-guide.md、taste-profile.md。scoped_source.py 和 judgment_references.py 完整读；mainline_bridge.py 只读 1–180 行。工具的其余模块不冒充文学证据。

完整阅读两份 production-notes：v05-447-454（34778 bytes）和 v05-455-457（26401 bytes）。这包括全部段落而非只有术语命中及末尾源注。前者被 SU452–454 三个 unit.notes 指向，后者被 SU455–457 指向。411 个 segment.notes 均为键缺席；没有以此把存在于 production-notes 的强制源注当成不存在。

完整阅读 v05-447-454/local-issues 的 six-local-carriers.md、six-local-carriers-02.md、counter-review/counter-review.md、adjudication/adjudication.md；完整阅读 v05-455-457/local-issues 的 457-gales-and-broken-phrase.md、其 p2、counter-review/counter-review.md、adjudication/adjudication.md。P2 后继与 P1 有效剩余项分开：SU454P21/P31 使用原 P1，P68 用 P2；SU457P20 用 P2 全段，同时保留原 P1 完整强制注。源不确定性、Lord Tiger 与 celestial/astral 竞争以及 gales 的代价均继承，不由 C 重新抹消。

前片仅完整读 installation-436-451、adjudication-436-451 的 adjudication.md/reading-scope.md/output-locks.json，以及 read-436-451/adjudication-receipt.md。消费已安装 14/981 的准确边界与原 P 回接，不重读 995 段，不复活旧角色出口；也不将先前 next-slice checkpoint 当本片批准。

## 命名必要直接原件与准确历史域

当前四个 authenticated reading views 的适用项为 0079 /document/item_records/4（NOM-000055）、CULTURE /27（NOM-000301）、OTHER /63（NOM-001801）、PLACES /14（NOM-000195）。通过 read_judgment_view 核验声明原件身份，逐项完整读语义、选择、N2/N3/N4、有效继承与 actual-use 条件，并完整读对应当前 /item_adjudications/4、/27、/63、/14。0079 的巨大 source-key 清单属机械认证，非逐个文学阅读。其他家族项不称已完整读。

另完整读 0079 remaining 的 P-BA-field-rationale.md 与 adjudication.md，P-n-item-choices.jsonl 只读 NOM-000055 的完整行。CULTURE P-BL-producer.md 261–280、P-BL-use-decisions.md 172–179；OTHER 原 literary.md 194–204、usage.md 121–130，以及其完整 adjudication.md；PLACES 原 producer.md 24–29、use-review.md 375–415。CULTURE 原 adjudication.md 只读定位输出中第 43、49 行的适用完整段。此前定位出来的其他句子不升级成完整文档阅读。

C 额外亲读 actual-use-current 的有效记录，均以完整文件身份绑定：

- 0079：声明历史 pin 340d9c4e502b9ae3a60f0f9593f50b4d82941674，49914248 bytes，SHA256 d51004f4b8832bcf4ff3220088315b5da91ccd1ab6b747c5b1f23abd18b2d988。完整读第 473、4655 记录；4655 是准确 SU452P6 语境。全资产与命中名单不计为小说阅读。
- CULTURE：同历史 pin，1901091 bytes，SHA256 45e3cc9969331c3bf4b06e169555a1bb2c9c31ca16e5cc5719cc4e252d9fe704。完整读第 35、241 记录，区分历史例与有效用法，不冒称逐列含 SU452。
- OTHER：当前固定 pin，1139910 bytes，SHA256 91348326c038c5cbd13e87d5b65c6b27767181d6aace606578a9a5faba8c5607。完整读第 64、239 记录，保留适用 SU437–453 的边界。
- PLACES：当前固定 pin，2078238 bytes，SHA256 eca33bac5405025991c25a5023feef45132aa39cad519a9acbdfe45657176c31。只作结构定位，NOM-000195 没有返回行，另看首行形状；未把该文件当完整文学消费或空值反证。有效原 P 段与 use-review 已另读。

0079/CULTURE 资产由 C 在准确历史域直接读到，不是重建、拷贝回项目或改写 P 的缺失报告。原件内“literal scan/unread”是旧资产的状态文字，不是新 C 的判断，也不是借此自动通过。无新外部词典／文化检索；旧 A 所做的词典观察只能继承为其当时观察，不冒称本人做了新检索。

## 四件首冻与仍待步骤

v04/counter-225-240 的 output-locks 全件、input-locks 局部仅作已有 C 载体形状参考，没有采用其文学结论。当前三子件写后必须本人全文读回，最后才生成本 C output-locks 首冻根。所有输入准确身份／实际范围在自有 input-locks 中写明；其余卷 HEAD 变化仅记录，不要求不变字节重复文学阅读。

本 C 不派生、不互投、不启 CLI 代理、不使用其他人代判。未触 target/source、旧锁、状态、receipts、scripts、Git 或 remote。没有安装、整卷批准、M7、上传、共享、清退或效率实验。没有新强制修改或新 hold，但三提案仍待独立最终 A；完整继承源注与既有未决问题持续有效。
