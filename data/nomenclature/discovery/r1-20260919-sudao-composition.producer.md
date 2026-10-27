# R1 苏道：两项已审修改的显式合成生产

2026-09-19；新 producer：`/root`；`context_policy=full-context`。状态 proposed-for-independent-counter-review，待另一 counter 和第三任务裁定。本稿不对自己的合成作接受决定，也不覆盖两条原链。

## 为什么需要单列合成

NOM-001237／M2-N1-0062 有两个已经分别审理的载荷，同时修改 novel_sense：

- terminal `/item_corrections/8`（canonical `59ED4CE08E46344ED23951249E3736D3795F315EF02537D3E3692126C0B5582F`）补全第三魂轮回、谢青师生因果及人格阶段边界，另改 notes、counterexamples、uncertainty_confidence、search_scope；经 terminal 裁定受控采纳。
- 苏道最小修订（payload `3CA403BB29183E7B8D6D0AA3B50734777121DBCCDAEC85E2E71C9F0C36709FFB`）撤回“刻像受拜，使苏城成为文墨之都”，改用1585-P0002的正面原句；其裁定刻意没有决定与 terminal 的覆盖顺序。

这不是两个等价字段值。直接先后套用，会使后一个整字段覆盖前一个，并掩盖两个不同判断的责任。本稿选择明确合成：保留 terminal 的关系层次，同时保留最小修订的城市正证。没有新认定姓界或把不同人格阶段合并。

## 唯一重合字段的新全值

> 赵国大儒苏道在王林梦道中为师；他的存在，使得苏城近年来成为赵国文墨之都。1737证为七彩第三魂轮回的一世，1738解释谢青在现实为王林弟子而梦中苏道为其师的因果循环。与七彩原人 NOM-003337 按人格阶段分层。

这里是在 terminal 主释第一分句后插入最小修订已接受的城市因果句。terminal 的第三魂、师生循环、人格阶段三项判断没有删改；城市句保留“近年来”“赵国”限制，不恢复刻像／受拜，不添加独占或永久地位。句中“他”承接赵国大儒苏道，不跳指后出的七彩原人。

## 其他字段的明确选择

| 字段 | 本次选择 |
| --- | --- |
| counterexamples | 完整采用 terminal 值：不无差别并人格，也不说纯巧合同名；原人1740首锚不替大儒1585 |
| uncertainty_confidence | 完整采用 terminal 值：保留姓名边界与作者同名修辞余疑 |
| search_scope | 保留 terminal 已审锚列表；本合成实际也重读所有列明锚。全书literal说明是继承旧定位方法，未声称本次重新搜索全部同名 |
| items.notes | 采用 terminal 原提案字面；最小修订没有 notes delta，不存在后写覆盖。notes未含刻像因果，与新主释相容 |
| 形态、构形理由、ID、类别、首锚与摘句 | 完整继承原文学行，不将苏城得名转成独立姓氏证据 |
| producer_task_id、status | 新完整稿明确署本次真实 producer `/root`，status=proposed；旧完整记录保留原作者，不将任何旧作者代签新合成 |

同一处城市事实在 notes 中没有重复并非遗漏；notes承载 terminal 的人格边界，本稿不为重复所有句子再造表行内容。未增中文claim、姓名或形式，不重分任何稳定ID；本稿不重新裁NOM-003337。

## 文学核验

亲读50段：1585-P0001—P0004、1588-P0030—P0038、1737-P0036—P0052、1738-P0040—P0050、1740-P0017—P0025。全部为稳定SU号，非对正文题号的改写。来源 SRC-LOCAL-CRITICAL，访问2026-09-19；未用外部材料。

1585-P0002直接说明城名及文墨地位，1588-P0035、P0038补文人聚集与声望，均不需造一个刻像中介。1737-P0047—P0052由追寻轮回指明赵国大儒苏道一世，并保留王林在该处尚不解梦道相遇的时点；1738-P0044—P0049随后给出谢青／师生倒置的因果解释；1740-P0021、P0024则由谢青坚持自我，不等于否认第三魂联系。合成只让译者研究记录通贯早晚，并不许可译文在1585提前揭示1737以后的身份。

本轮没有再读全苏道人物史或所有雕像用例；这并非上述两个有界提案合成的必需条件。root曾审／裁有关原链的角色不冒作本新稿的独立反审。将由两个别的真实任务检查这份新锁稿，必要时可退回。

## 锁定与交付

配套 `r1-20260919-sudao-composition.producer.json` 文件 SHA `FE79F0E0A3D66ABB2D79061D8151482170E387E3B564847FADD7FEFDC25D5770`。payload canonical `41FB0D7A48DC9DDC6C13B6D927130D116FD8EF43017AEBCCE4016C448D8E5DD3`；input_manifest `6A43337531F2945B64EF3C81F505C7B3739E349F573B35C8835496D620EFA19E`；新完整N1记录 `01B7225D9317B7DDE172D2710495C608D3ED78910370B097D76982A8CAEAC799`；notes合成行 `EF9602433CCE7BF16BAB03AEFB9C2B73C1C1CDC3B68F94DD1A5C7FF73F46E15E`。

JSON保留完整原文学行、完整新行、notes原行和新值、逐字段选择、16个输入文件锁及关键源段。50段阅读投影 hash `662851E109A6702CA3E5813ADD52E5492DA6C4BEB83449F7F1F1C76A86FA0846`。所有canonical值通过仓库 `canonical_payload_sha256` 复算。基线未动，critical仍 `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46`。

若本合成获独立链接受，后继受控装配应对1237使用本完整新版及说明，不再把两个旧 novel_sense delta 顺序盲套；其他 terminal 成员和既有修订链不受此决定影响。当前仅新增本MD/JSON，未正式落表、登记receipt、回锁gate、修改源文或补丁。装配冲突在本稿交付时仍待counter／第三裁定，不能由producer自行标作已闭合。
