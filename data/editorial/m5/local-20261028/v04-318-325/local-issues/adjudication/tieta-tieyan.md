# SU318P1 铁塔／铁岩：独立局部文学 A

裁决者：`/root/adjudicate_su310_local_names`。
真实 P：`/root/draft_su270_277_scenes`；真实 C：`/root/review_su318_source_name`。
日期：2026-10-28。
正式意向：`data/editorial/m5/local-20261028/v04-318-325/local-issues/adjudication/tieta-tieyan.md`。

## 裁决

**接受 P2 的 SU-000318-P0001 完整英文与 P2 新必保注这一联合对象，原字不改；无剩余必修。** 不接受原 P 的 `the other man` 方案及其排除 Tieta 的理由；同一真实作者已明确撤回并给出后继。原 P 未变的源文、近邻与未决边界仍有效。

这是本人独立阅读后的局部 A，不是把 C 的支持自动转为接受。只处分本段的实际英文及必须保留的说明，不批准整章、其他专名或 M5 全书。root 是唯一正式落库与 Git 出口；本件只是仓外冻结候选。

## 精确输入与本人实读

以下均为仓库相对路径。本人完整读了原 P、P2 和最终 C，包括两代完整英文、两代完整说明、修改理由、撤回与各项限度，并核验实际字节身份。

| 有效链文件 | 字节数 | SHA-256 |
|---|---:|---|
| `data/editorial/m5/local-20261028/v04-318-325/local-issues/producer/tieta-tieyan.md` | 4566 | `6BF05BF38AC759FECC5AAD0CF34B1029A49C596972460EBF7635D80A4B3E8ECC` |
| `data/editorial/m5/local-20261028/v04-318-325/local-issues/producer/tieta-tieyan-p2.md` | 2846 | `7C4E8D8257248F962AB3905C4096D636C118F8043FE47FD7D35D47EF8305AA46` |
| `data/editorial/m5/local-20261028/v04-318-325/local-issues/counter-review/tieta-tieyan.md` | 7852 | `E6CD4D7FC1AC754AD93F853D752F3C04D2EB061758ECC03D4BCE2B980A7F7FC9` |

实际生成源为 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，80836528 B，SHA-256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。本人直接读其 **43 个完整 critical 段落**：SU317P55–66、SU318P1–24、SU318P58–64；不是声称继承 P/C 的本人阅读，也不是声称重读318全章。所读43段的 patch 列表均为空。

本载体 SU-000318-P0001 的实际段 SHA-256 为 `F1C95091402B4FC4C7B0871FEDF9B09E8F4DD54F63DC9B7634444A0F13968027`，原文确为“吕非与铁塔二人”。317P59、318P16/P22等实际源文和 P 所引相符。P2 首句只把 `Lü Fei and the other man` 改为 `Lü Fei and Tieta`，其余整段英文字节未变；本人已独立核对此差分。

### 必要已准 Tieyan 接口

只沿本问题所需的 PERSONS118 边读取，不把旧包全史或全部实际用途当成本次重审任务：

- `data/nomenclature/batches/attempts/M3-persons-20261007-complete/inherited-producer.md`，62920 B，SHA-256 `3162554030AF5E430D97F93AFE24011A8CDF2310493117B2B27939C005E52F16`：本人读 L70–84，所需 L81 明确317–377铁岩的随行长老连续性及不据铁字拆姓。
- 同域 `inherited-decisions.md`，39430 B，SHA-256 `C2DE3DDC8296CB157CA9E59E9B847524E38FC3D3D1A548D377E371E06578F966`：本人读 L150–168，所需 L164 是 NOM-001902 铁岩／Tieyan，含 Grandpa Tieyan 的实呼限制、非岩石材料、非吕非 alias 等界限。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.reading.json`，1963574 B，SHA-256 `57409324FBF6714A7DA1548F5FA8D39C159D44F96B3DCB24715D9F7ADCECF683`：读取明确原件身份与固定 Git 来源，作为精确读取的定位，不声称通读整个表示件。
- 随后通过现有 `scripts/editorial_delta.py` 的 `read_evidence_selection`，读取固定 Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 中 `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.json` 的完整 `/item_records/118`。原件3574418 B，SHA-256 `766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E`。该项的 current projection、旧/新 NAME 状态、有效继承和用途接口全部实读；未恢复旧树或读取全包。有效姓名结构是整体称名、姓界未定；旧的姓铁名岩分析已标 superseded，不能从保留的历史对象误取为当前许可。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022-counter/counter-review.json`，53763 B，SHA-256 `F0EF86B4F3F6FF8AD3B136DB9DCF812134C75D65F1C0AF7C3B2596570C2B242E`，完整读 `/item_reviews/118`。
- `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022-adjudication/adjudication.json`，142149 B，SHA-256 `6F33D5AFAF8A067939CC9C4C269C37DE7B05FD85B8A9E2E0900120E27E67AFF9`，完整读 `/item_adjudications/118`。其 accepted/inherited 对象为 NOM-001902、REND-005646、ENT-1119 的 Tieyan；旧责任、条件、用途与未决仍随继承保留。

以上已准边确认的是铁岩的当前整体称名及其接口，不能把317–377的连续性概括扩大为本段“铁塔”已经有直接处置。本人也不从空的结构用途索引推导“无实际用途”，不据本次有限阅读声称全史从未出现其他处分。这里只需独立处理当前显名的真实冲突，无须重开整个 PERSONS。

## 文学判断

### 一、连续性很强，但尚不足以校字或定身份

317P59明确吕非与铁岩同行；P63–66是宝塔落地、波纹散开与周佚一丝意念笼罩。318P1的“这环形波纹”接续该动作，P2仍为二人的反应，P16/P22/P24及P61/P64又用铁岩与吕非。没有必要把这些连接说成很弱：读者据此倾向同指是自然的。

但现场连续性与文字恢复是两件事。它没有给出“铁塔”必错、必是绰号、必为既有别名的确定证据，也没有正面介绍一个新到的第三人。保留这个不协调，比用英译预先选择一种身份解法更稳妥。邻段确有一座宝塔，然而本句“二人”已经把铁塔放在人的显名位置；不能因为附近有塔便把它译成那座建筑，或据字面解释此人身形、功法和称号来源。

### 二、采用 Tieta，而非代指、暗校或新实体

我同意撤回 `the other man`，不只因为它少了两个汉字的音形。承接已点名的一对人时，英语的定指结构实质增强了“就是那个另一人”的回指；正文失去源中尚可保存的显名跳变。原 P 的注虽诚实呈示冲突，也不足以使这种正文选择优于可行的保名方案。因此旧正文及其旧注不与 P2 并行获准。

P2 的 Tieta 把本段可确定的表层称名保在英语叙述中，又让读者看见它与 Tieyan 的差异。**转写一个实际称名，不等于确认一个独立人物。** 单写 Tieta 不拆作 Tie Ta，不确认铁为姓、塔为名，也不把拼写升格为作者特定称名史。不能因此新增已确认 owner，或把 Tieta 安装到 ENT-1119 为已确认别名。

直接写 Tieyan 会以既准词根掩盖当前“塔”字，故不接受。Iron Tower 有字面意象，不是永久禁用的译法；本处却未提供体貌或昵称说明，选择它会额外突出绰号式语义。在这个身份未决的一次称名位置，整体保音是较少附加判断的文学选择。该理由不是要求一切义译都必须有完整取名史，也不是对有充分文化或文本支持的其他路线设禁令。

### 三、完整英文的压力场景成立

本人不只审首句名字。完整三句保留了两人的共同反应、扩散的环形波纹、近于面对天威的感觉、体内元婴似受压缩与崩溃征兆。`paled` 比“面色大变”更具体，但在突然受强大威压的情境中是可接受的惊惧外显，没有新增动作或伤势；`as ... spread` 仍使变色与波纹的侵临紧密相接。

`almost as though` 与 `seemed to be` 保住“几乎……一般”及“好似”的感受模态。`the might of heaven itself` 在这层比拟内有力度，但未改写为天道已经亲自审判，亦未把压迫来源另造为一位天神。`The Primordial Infants within them` 在此是两人体内受压的实体，而不是他们各自的修炼阶段；`showing signs of collapse` 保留兆头，不宣告元婴已经崩毁。紧接P2的感觉消散也与这一未完成的危险相容，不能回倒为本段从未有危险。句子自然、指向清楚，不需为这次单词替换改写其余正文。

### 四、新注是接受的必要组成

P2“取代原 P 对应说明的必保注”整段须原字保留。它同时记录原显名、采用的 Tieta、邻段铁岩／Tieyan及身份未决；明确不认同指、异名或不同人、不改中文、不授权全书替换。这不是装饰性说明，而是本次保留显名却不固定人物关系的必要界限。

该注应随318章 `production-notes.md` 留存，并准确锚定 SU-000318-P0001；本 A 通过精确 P2 引用其全部字节，不另抄一份产生竞争版本。不得只取英文删注，不得以旧注替代新注，也不得把新注缩成“原文笔误，已改正”。读者仍可能自行作同指推断；本接受保留这种阅读可能，不把它写成已证事实。

## 最终处分与安装边界

1. **P2 完整英文＋P2 完整新注：接受，不改字。** 当前有效对象以已锁 P2 的“完整修后载体”和“取代原 P 对应说明的必保注”两节为准。
2. **原 P `the other man` 正文、旧对应注及排除 Tieta 的原理由：不采用，按真实 P2 的撤回与替代办理。** 其未变证据和禁止默校的界限保留，不覆写旧锁。
3. **最终 C 的支持及无余修结论：经本人独立实读后接受。** 不扩大 C 或本 A 的读域，不把旧角色的实读算作本人的实读。
4. 铁岩其他实际载体继续沿既准 Tieyan 条件；本段 Tieta 只是此次获准的局部源面转写，不是全书异名安装或新增人物许可。不得修改 baseline、generated Chinese 或 patches，也不据本件自动改写其他同形词。
5. 本 A 只关闭这一个联合载体的文学接受环节。正式安装、必要自动核验和其他局部待办仍由 root 按原流程办理；不授予整章或全书 approved 状态。

未使用旧英译或平台目录，未作全史负证搜索，未改变任何已锁原件。本件保留可读的独立判断，不嵌入整份 P/C 副本。
