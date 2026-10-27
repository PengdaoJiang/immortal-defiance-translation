# 材料 R3-09 单句返修：独立双语反审

2026-10-07。本次 C 已完成，**建议采用直接 P 的唯一新句，无需再返修**。该建议仅及锁定差分 `/relations/2/english/8/text` 及其与既有 R3-10 的承接，不是 A 裁定、正式接受或材料整包的新验收。

本 C 真实 task_id 为 `01a11586-e815-7890-a90f-9ffccedbd850`，来自本 job 首条 `thread.started.thread_id`。直接 P 为 `01a11577-a35b-72b2-9c94-40dc1a48e0c7`；本 C 与该 P、上游 ax P、bd C、根 A 均不同。身份原事件及摘要见 [identity-evidence.json](identity-evidence.json)，不用 owner 或继承环境 ID 代签。

## 受审版本与明确意见

直接 P 目录为 `build/cli-construction/m3-bounded-closeout-20261007-bg/job-02`；三项宿主指定锁均已按实际字节核实：

|文件|SHA-256|
|---|---|
|handoff-locks.json|AC90F01A0018A15F3770126A05A831276A0D6394A943A48F1046E536D446D7DD|
|producer.md|62313E0F5A57CF6A89B4EB08DA51EF72C14FB816F506C962D628505DA144B38C|
|precise-delta.json|3D65717A0DD6EB55B6F91D942D9DDCB924846A05E35CB914BABE77FE24411E9F|

唯一目标是 ax/job-06 的 `precise-delta.json`（锁 `32E0BEB6E71DB9EE1DA5257EAE642BE70D49EB35745D5CF734D17516A99A4FA0`）内 `/relations/2/english/8/text`。旧值完整为：

> he failed to absorb the ancient god qi in the finger bone: a will within it resisted being consumed

建议采用的新值完整为：

> a will within the finger bone's ancient god qi thwarted Wang Lin's attempt to absorb the qi

新值 UTF-8 文本锁为 `B1EE13682B73C84325B7186CFD584A4077F97CFF576A3442A05CC25437C8AE09`。本意见采用 P 的现存精确字节，不另造英语变体。替换只及 text，不及 R3-09 的 anchors、voice、R3 组说明和 limits，也不及 R3-10 的任何字段。

## 中文回读与实际英语判断

本 C 从锁定生成段落 manifest 完整展示并读了 `SU-001309-P0019`—`SU-001309-P0028`，共十个原段。P19—21由前事转至眼下危机；P22—23取出半截指骨，交代其古神属性；P24—26是本句动作及邻句认知的直接依据；P27—28转为取出白发老者元神。以下判断来自这次实际回读，不把 P 或旧 C 的阅读量移记给本人。

P24写“这指骨内蕴含的古神气息”以及“在那气息内，依稀有一道意志存在，不容别人吞噬”。气息是吸收对象，意志是在其中施加阻碍者。新句的主语 `a will`、谓语 `thwarted` 和不定式宾语 `the qi` 把这三层分开：意志挫败了尝试，王林试图吸收的是气息。旧句的 `resisted being consumed` 会把意志写成被吞噬对象，新句已实际消除该错误，不能把它理解成仅靠中文旁注补救。

`within the finger bone's ancient god qi` 表示意志处于该指骨所含古神气息之内；所有格标出本场气息的归属，不把指骨本体变成吸收对象，也不增加血缘或材料分类。P24的“依稀”是意志显现的微弱程度；本条是受原锚和声源约束的局部关系英语，不是该段完整译文。新句未添加可清楚辨认意志、知道其身份或强度等断语，沿用 `a will` 可支持，不须为本次修正重开词根或全段翻译。

P25明写王林以眉心古神星点“试图去吸收，但最终还是失败”。`Wang Lin's attempt to absorb the qi` 明示行动者与未成的尝试；`thwarted` 在此比单说 resisted 更明确地表达该次尝试受阻而失败，因果由 P24紧接P25支持。单数 `attempt` 加过去时，把判断落在这一事件。句中没有 cannot、never 或全部吸收者一概不能吸收的概括，也没有气息耗尽、意志被吞噬或王林已成功吸收的含义。因此，既保本次失败，也没有扩成永久禁吸。

紧接 `/relations/2/english/9/text` 的完整原句仍是：

> he nevertheless believed he had a way to absorb it

新句末尾 `the qi` 为这里的 `it` 提供清楚的对象承接。前一句 `Wang Lin's attempt` 已给出人物，邻句两处 `he` 均为王林；不能把 `it` 改回意志或整个指骨。`nevertheless` 对应尝试失败后仍自信有办法，不是已有方法奏效的转折。P26“我并非没有办法吸收”是王林自言，`believed he had a way` 把它留在人物认知层，没有由叙述者担保方法有效。P26的再次伸手和 P27—28的取出元神并不陈述已实行该吸收办法；邻句只报告自信，没有宣布实行或成功。该段中王林对拓森吞噬也会艰难的推断，不应转成全知永久规则；本次新句与邻句均未作这种扩张。

已核原 R3-09 的 anchors 正是 P24、P25，voice 为“指骨当地尝试受阻；he=王林，不作材料永恒定义”。换入新句后，原 voice 的当地尝试限制仍相符；其中旧 he 绑定虽在新句改为明示 Wang Lin 后不再需要，也不构成错误指向或新文字指令，无须扩改。R3-10 的 P26锚及“王林想法而非已经成功”仍准确。R3 的事件分离、古神气息词根、九星推测及未判定物料耗尽等组限度全部保留。

## 实际新读与继承范围

本次完整读了仓库 AGENTS、宿主摘入的现行入口、治理身份契约、直接 bg P 的 producer 与唯一 delta、handoff 和输入／阅读记录；另完整读 ax P 的 producer、bd C 的 counter-review 以及根局部 A。对 ax delta 新读了完整 R3 组实际英语、全部本组锚／voice／limits、R3-usage-events 的完整 old/new，及适用的优先级、保留与版本字段。十个源段均完整显示，无截断待补，无本任务待读。

上游 ax P 为 `01a11549-735b-72d0-94ef-76cb75a54baa`，handoff `9832374639820D447F9AB10C646C4BEFA8D3225445DA05F19F53BF174784F860`；bd C 为 `01a11560-6498-7403-a37a-5575b89a66c0`，counter-review `31F076DB3D790566171E028DAED09621FB337FBCCB6C9568BEAE84B2A540E1E1`；根 A 为 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85`，`data/nomenclature/batches/attempts/M3-materials-20261007-local-rework/adjudication.md` 锁 `6FDD16EE8ED3307DBD74FEF1832639E725C4328D4797D55EDA9B6E918E865B67`。旧 C/A 对施阻者／受事的意见经本次回源及英语核读可独立支持，直接 P 已完成其要求。

其余36条英语、10处有效解释、4处历史退出及146主名／9 forms，承接上述锁链的实际判断与限度。本次读过 R3 中前八条英语和旧 C 的全包理由，不等于重读其原段或重开其文学验收。旧2973锚、1217锚及279段等数量不属于本 C；原 ac choices、usage-map、N2仅核文件锁，不称本次全文复审。历史解释退出仍不回写旧稿；av未冻稿不构成竞争版。组合顺序仍为原 ac 有效稿、ax 的既定覆盖及 relations、最后仅替换本次指定 text。

旧 N2 来源 ID、URL、2026-10-07访问日及适用限度按原锁 N2及P/C继承，没有新外访或新增外源主张；来源锁列于 input-locks。此次英语句法与书内动作关系可由指定源段直接核定，不需要新增词典或文化研究。未使用小说既有英译、平台目录或衍生译名表。化灵草中文另链，不预签其新义或消费未来源修；其它未决及跨包接口保原。

## 有限核验与交接

绑定 B571 定本 `B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`、段落 manifest `4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD`、M2快照 `D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA`，及其 F0CA 字段 `F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`。F0CA只核该快照字段，不称重新计算全库投影。

本 C 独立的 [verify-review.py](verify-review.py) 只作只读输入核验及本 job 报告生成。实际结果见 [qa.json](qa.json)：直接 P handoff及7份输出、它所锁16份输入共24个去重文件的哈希和既定长度相符；本 C、直接 P及上游 P/C首事件分别核实；十个源段文本锁及三个相关稳定锚有效。内存应用唯一 replacement 后，递归比较只有 `/relations/2/english/8/text` 变化，old值唯一命中且新旧文本锁相符；R3-09其它字段、R3-10全部字段、其余36英语、10处解释及4处历史退出均未变。146主名／9forms在原锁链继承，本次只证其输入字节未漂移，不冒作重新抽取或独立逐项复审。

有限脚本不是文学裁定，也不是标准 pipeline、全包复现、正式 subject 或 PROJECT QA。实际受审输入见 [input-locks.json](input-locks.json)，十段源文的个人阅读记录见 [source-read-scope.json](source-read-scope.json)。全部本次产物由 handoff-locks.json 冻结；冻结后即停。本 C 未派 helper，未写他人稿、输入、正式表、收据、底本或宿主维护文件。后续由适格第三任务读取该锁定 P/C 明确裁定；不代签 A，不批准未来装配、subject、receipt、中文修订或 M3正式接受。
