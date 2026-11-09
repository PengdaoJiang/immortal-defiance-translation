# A 的两处场景摘要更正

作者：`/root/continue_m6_translation/adjudicate_v02_next_slice`。这是原实际A对P接回终裁时所提异议的有界核实与独立更正。**两项异议均成立，错误在我的报告摘要；所核当前英语正确。** 不修改冻结原四件或既有source-location-clarification，不重签输出根。

核实快照为 `453c9365f13b6cec85a25e1eccb10f7f89a9834b`，观察HEAD相同。以Snapshot/scoped_source.read及原锁定v2索引（SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`）获取SU109、110认证范围，实际重读109P22—27、110P9—19的中英语境；没有重新阅读全书或整条责任链。执行均用fresh且不存在的外部pycache_prefix及python -B，未生成该缓存目录。

## 1. SU109：杨雄是踢尸者，不是尸身主人

`adjudication.md` 第50行“踢动杨姓尸身”错误，撤回此说法。

- 109P23写变异游魂扑上“一个修士”，该修士惨叫并迅速化为干尸；P24游魂离体后化灰，P25众修士看着干尸。当地没有给被害者姓杨或名字。
- **SU-000109-P0026**，底本原行锚source_line=4820，原文：“杨雄暗叹一声，上前一脚把那干尸踢出传送阵。” critical SHA256：`D7A12E3491F288FB2797F6E9A3D645001DC8859F960596C7702F759E0F3835A0`。
- 当前SU-000109-T0026完整英语：“Yang Xiong sighed inwardly, stepped forward and kicked the corpse out of the formation.” 主语、动作与目标均正确。

准确摘要应为：**杨雄叹息后上前，将先前被变异游魂害死的未具名修士的干尸踢出传送阵。** 不能理解为王林踢杨姓人的尸身，也不能据我的旧摘要给该尸身新增姓氏。这里明确保留杨雄仍活着并执行动作，以及死者与他的区别。

## 2. SU110：近九百修饰被冲破的符号，不是黑丝

`adjudication.md` 第54行“最初四十三符文和后来近九百黑丝”错误，撤回整项数量对照，避免继续把四十三当成初始符号总数。

- 110P11先出现四十九个防御符号；P12一条黑丝连续冲破其中四十三个，随后耗尽消失。
- P15第一秒出现几十道黑丝；P16多套阵法各由四十九个符号组成；P17扣除先前损耗的一套，近一千个符号防御。
- **SU-000110-P0018**，底本原行锚source_line=4865，原文关键句：“一秒钟的时间，几十道黑丝在冲破了近九百个符号后，能量散尽消失。” critical SHA256：`24E599311711A2F732C9DCAD0D5184552E59CE6C2E3B02A4B490E6B4630B9593`。
- 当前SU-000110-T0018完整英语：“A continuous sound like breaking mirrors rang out. The symbols around him shattered at tremendous speed. Within that single second, the dozens of black threads pierced nearly nine hundred symbols, exhausted their energy, and disappeared.” 数量各归其对象，时序与耗尽结果正确。

准确摘要应为：**先是一条黑丝冲破四十九个符号中的四十三个；随后第一秒内，几十道黑丝冲破近九百个符号后耗尽消失。** 黑丝的“几十道”和被冲破符号的“近九百”不能交换。数字的近似表达可以保留，但不能以“不强凑精算”为由混淆被计数对象。

## 3. 对候选、保留范围与终裁的影响

已核当前文件与原A所读目标身份相同：

- `translation/en/units/SU-000109.json`，18799B，SHA256 `d903c634272dd6a92511e54d343db5bcbe1e41611c99b83d2849acf8ca1606e7`。
- `translation/en/units/SU-000110.json`，19967B，SHA256 `5bd62e650f26900a8b5c8e2e839486e6846d8c4448c996207d3ae35c5533d3c7`。

这两项是施事/受事和数量对象的实质性摘要错误，不是无关紧要的措辞差别。我对照完整当地场景及当前英文后确认，它们没有进入所核正文；两处英文明确保存了正确关系。因此没有需另报安装文本修复的锚。

原21条P delta仅涉及113P32及114的20段original spirit候选，逐条锚集合核对无109/110修改。结论不只是“两处不在delta中”：上述109/110的保留英语本身也经重新核实正确，故437段保留不需缩减，21条候选、22次术语替换及原最终接受维持。111P31整注、11旧承载段、源疑及文化限制均不变。本件不新增after、源补丁、hold或修订任务，也不声称据此重新证明所有437段。

原A中的上述两项错误摘要不得继续充当场景事实依据；本件以实际源和现英语明确取代它们。此前source-line定位澄清继续独立有效。已核原四件及source-location-clarification的bytes/hash不变；本次只新增本文件，未改正文、冻结原件、状态、receipt或Git。本人承担并记下这两项摘要错误，今后写概括时同样逐项核实施事、受事和数量所修饰的对象。
