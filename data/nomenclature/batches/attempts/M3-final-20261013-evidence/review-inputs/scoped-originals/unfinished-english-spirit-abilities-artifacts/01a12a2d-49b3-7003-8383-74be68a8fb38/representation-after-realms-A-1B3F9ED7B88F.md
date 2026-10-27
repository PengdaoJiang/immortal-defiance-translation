# M3-N2N4-0079 保义表示合成稿（未接受）

## 产物与边界

本 job 将 W 的 94 项 item choices 与完整使用路由作为基稿，依次应用 D 的明确覆盖和 J 对 U04-GRADE-40 的单处覆盖。输出是可供真正文学 P 确认的合成候选，不是正式 subject、receipt、QA 通过或 M3 accepted。旧英文冲突值已从当前字段移除；锁定输入仍保存历史。

- [94 项选择及其 alternatives、N2 source IDs/claim IDs、scope、forms 与精确使用绑定](item-choices.jsonl)
- [243 条 d1 + 1,034 条 d2 路由、完整实际用法 overlays、局部条件与排除](derived-use-routing.jsonl)
- [输入/输出 SHA-256、范围化 P/C/A 来源链与机械核验](handoff-locks.json)
- [可复现的受控合成脚本](assemble_representation.py)

## 14 个现行 forms

下表由 94 项 JSONL 中的 `current_forms` 原结构逐条提取，未新增 form 或正式 ID。

| Form | Chinese | English | Parent item |
|---|---|---|---|
| FORM-000027 | 我意劫 | My-Will Trial | NOM-001244 |
| FORM-000128 | 九转业火之劫 | Ordeal of the Nine-Turn Karmic Fire | NOM-001684 |
| FORM-000129 | 九转业火 | Nine-Turn Karmic Fire | NOM-001684 |
| FORM-000130 | 业火三劫 | Three Karmic-Fire Ordeals | NOM-001684 |
| FORM-000179 | 灵动期 | Lingdong Stage | NOM-000053 |
| FORM-000190 | 空之四境 | Four Void Realms | NOM-001051 |
| FORM-000391 | 肉衰 | Flesh Decline | NOM-000911 |
| FORM-000412 | 踏天之道 | Heaven-Treading Way | NOM-001016 |
| FORM-000478 | 空之大门 | Great Void Gate | NOM-001120 |
| FORM-000479 | 极劫之雷 | Thunder of the Extreme Ordeal | NOM-000151 |
| FORM-000522 | 一损二劫 | First Impairment, Two Ordeals | NOM-000952 |
| FORM-000523 | 第一损二劫 | First Impairment, Two Ordeals | NOM-000952 |
| FORM-000530 | 肉之劫 | Ordeal of the Flesh | NOM-003320 |
| FORM-000531 | 骨之劫 | Ordeal of the Bones | NOM-003276 |

## 六项文学测试的承接

原独立 C 的六项结论按其锁定范围作为组级证据保留；没有把它们扩写成 94 份新的逐项评语或分数。当前行保留每项 `meaningful_alternative`、N3 比较、producer rationale、N2 边界和用法限制；D 只在 decisions.md 明确覆盖的争点应用新决定。

1. **语义与叙事生态：**可在本书局部造名，不把专业构件证据冒充整词认证；早期/后期阶梯、阴虚阳实/阴阳二意、境阶/过程、不同类别劫不合并。
2. **声源与披露：**保十四层不同说话者、空灵/空劫问句、神之始与卖方概率、朱雀猜测到成就再到温养等局部知识界限。
3. **语法与形态：**实际区分期/过程、层/期、初中后、半步、单次劫/九次集合；D 的复数、约数、数量边界和短语头词已写入具体行。
4. **声律、节奏与语域：**保留独立 C 对短境名及长仪式性专名的既有判断；不以个人偏好自动阻断可读构式。
5. **误联想：**Nie 不强制扩成 Nirvana；Void 不证明空等于虚；Ordeal 不改为 kalpa；阴阳、半/假神及空灵不引入未证本体。
6. **备选路线：**94 项 `meaningful_alternative` 及其 disposition/comparison 原样保留；五项 D 明确替换选择/备选的条目在当前 JSONL 中仅保留一个可竞争的未选路线。

## 已合成的关键交叉规则

- **选择器优先级：**锁定根 A 的范围/限制 → D 的明确决定覆盖 W → J 的 U04-GRADE-40 精确差分覆盖 D/W。未列差异处继承 W 的有效选择与 C 限制。J 的 `[49,61)` 完整消费“甚至很有可能是圆满次空涅”；U04-39 `[38,47)` 独立消费上品判断，省略号和后续引语不吞入。
- **109 层位：**17×NOM-002783、3×NOM-002786、22×NOM-002795、4×NOM-000110、63×NOM-000053 父模板。含“左右”的 73/76/104/105 保留 around，104/105 回退到父模板；d2 n58 使用 Second Step of Cultivation，术法为 it、提问为未来意愿。
- **三步：**三步短称实际增加 SU-001393-P0020、SU-001460-P0061、SU-001653-P0017；另把 SU-000480-P0036、SU-000694-P0015、SU-000836-P0010 的“三步集合”明确路由到已有三个 step items。U03-NIE-08—13 保当地涅空/三步关系。欺骗之道的三环节不路由宏观 NOM-002974；“十三步”中的三字不算该项。D 的有界扫描记有 89 个迈步/退步实际运动匹配，不把它们算作命名对象或重新展开成 9,666 路由。
- **核心词与边界：**元婴按实体/境阶/修士句法区分；婴变分别保留早期司徒南与 406 章声源/顺序；问鼎境名、争雄动词和晶石分开；阴阳二意是 The Two Insights: Yin and Yang；Void Ordeal 不预答 Apex；Half-/False-Spirit-Transformation 两项保全 Spirit Transformation 词根但不合并；Nine-Turn 的三劫计数只限 1399P34。
- **实际使用：**玄劫 145 个 selector 按单次、计数、序数、未知、总集合或修为尺度投影，绝不从邻近词头推定；次空涅 77 项限定为 artifact grade，保存气息/假品级/真玉佩、十九斩击、两个独立估计；踏天 69 项区分裸根、Way、桥、目、动作、境、One Heaven-Treading Step。
- **不确定及跨接口：**空灵俱灭的气息为 `an aura of utter extinction` 且 target 为空；7 个涅空丹仍交 NOM-000963，6 个境界/身份用法调用 NOM-001055 与 NOM-002974；三处单字绑定仍锁旧 D758 span，需当前 M2 通过后重锁 B571 段；383P77 只保留“seek a breakthrough”这一不完整谓词片段，完整命名单位不进入无条件英语装配。

## 责任链和当前待办

W 与原 0079 P/C/A 署属仍在来源 JSONL 和输入 locks 中；59 项继承项不重署为本次新研究。W 行内的 `producer_rework_task_id` 和 `p_rework_disposition` 保留的是 W 基稿当时的署属与状态；当前裁定链见 handoff-locks.json，不能把 W 当时的“待 C/A”读成现在仍待审。D 的 P/C/A 链负责 32 项续修、R01—R08/U01—U06 的明确覆盖及实际用法；J 的独立 P/C/A 链仅负责 U04-GRADE-40。具体真实 `task_id`、锁稿路径和 hash 在 handoff-locks.json 按 scope 对应。

最终表示还须由真正 P 确认本 JSONL 的实际合成值、由另一真实 C 审查当前锁稿、由有资格 A 明确裁定并完成原标准 QA。此合成任务未签 task_id、未改写任何锁稿或根表，也未把 M2 当前版本接受写成已完成。

机械计数：94 项，14 forms；d1 243 行，d2 1034 行，literary overlays 356 行；实际锚跨度核对 1632 处。W 历史分流为继承 59、续修 32、条件 3；其旧条件项为 NOM-000177, NOM-000193, NOM-001009。当前三处 M1 源绑定条件为 NOM-000096, NOM-000177, NOM-000193。D 的有界 A 已裁定 W 续修项中 31 项；NOM-001055 的 U04-GRADE-40 由 J/A 随后单独裁定。历史 W 条件项的本地处理见 D/J 决定，当前 M1 重绑定仍须等 M2 通过后锁定新段。
