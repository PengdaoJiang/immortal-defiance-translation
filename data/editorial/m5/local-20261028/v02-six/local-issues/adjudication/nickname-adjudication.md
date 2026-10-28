# SU060 宋行外号与三个完整载体：独立终裁

实际 A：`/root/adjudicate_m5_local_names`。本包实际 P：`/root/complete_su220_draft`；实际 C：`/root/review_m5_local_names`。三者为不同真实任务。日期：2026-10-28（UTC）。

**终裁：接受 P2 的 `Song Xing the Vulture / the Vulture` 当地外号选择及 SU060P13、P15、P20 三个完整英语载体。C1 所指出的藏参者回指必修成立；P2 已明确修复，C2 闭合判断接受，无剩余必修。** 同人、本名、首次披露与声源条件仍在；本案不重审已接受的 P25 联合方案，也不批准 SU060 全章。

拟正式落域：`data/editorial/m5/local-20261028/v02-six/local-issues/adjudication/nickname-adjudication.md`。这是独立文件，不覆盖 P25 的 `adjudication.md`。本人确认并冻结本候选交付的准确字节；交付消息给出 bytes/SHA256。root 核同原样安装即可接收，无需未变字节第二次 cmp；只在内容变更或版本冲突时另行处理。本文件不宣称正式安装已发生。

## 一、有效锁链与实际阅读

下列 P1、C1、P2、C2 四文件已由本人完整实读，包含所有字段、三个旧／新完整英文、全部必要源、词义依据、备选、条件及修订说明。P1/C1 留作问题与处置历史，**当前正文以 P2 为准，当前 C 为 C1 未变部分加 C2 修订闭合**，不以 C2 短件替代全链。

| 正式输入（均在 `data/editorial/m5/local-20261028/v02-six/local-issues/` 下） | bytes | SHA256 |
|---|---:|---|
| `producer/nickname-proposal.json` | 9472 | `02518A5C89E165787DECDB73A8A7D569702B0ADA0228F05A99E7272621322A9A` |
| `counter-review/nickname-counter-review.md` | 9901 | `331CB849DEEF4FD33DA20537EB4BC93060CDA73F01F160B03FAAF2853AB4560A` |
| `producer/nickname-proposal-v2.json` | 11066 | `6AEE72889ED3D73F9F9AC9D7E91BE7E4A84AD889C2E45C6BF934B1B20462A2C0` |
| `counter-review/nickname-counter-review-v2.md` | 2943 | `CFAFA3F96225676D98A5A70BD2586CC69657F2F7938A8F58A33EB89D9B45FA84` |

本人递归比较两个 P 对象：只有正式地址、状态、确认时间、新增 `revision_v2` 说明与 `/actual_uses/1/complete_english` 有差异。**唯一文学文本变动是 `the ginseng he had hidden so carefully` → `the ginseng Liusan had hidden so carefully`。** P13/P20 英语、三段中文及hash、词义依据、外号与身份条件、所有邻域保持相同；没有仅凭作者“其余未变”自述作判断。

### 1. 实际源读域

直接读取 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 的 **SU060P12–22共11个不同完整段**。文件80836528 B，SHA `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`，已重算核同。P2所有 actual_uses／necessary_context 的原文及 critical SHA 与实际保留源逐一相同。P20/P21带既有 `PATCH-M5-20261022-L2280/L2281`；读的是大当家，不倒回补丁前大当年。

| 三完整载体源锚 | 当前 critical SHA256 |
|---|---|
| SU-000060-P0013 | `DC495C01D48A15DAB3409A1D53520C0E97B4038B335C773530EA20846AF5FF96` |
| SU-000060-P0015 | `8F2EE94CDF2E42EBA43530C86993CD1D1616204B153BD97D405F7FA003DC6891` |
| SU-000060-P0020 | `0757E5C7C363BFA9221B2A3796A400304C7CE47F85C7BA934E22254E00E324DC` |

源文件解析及hash校验不等于文学全书阅读。本次没有通读全章，也未把 P 的 Git242/L171 阅读或 C 的历史读域归为本人。

### 2. 既有身份与普通首领接口

以下精确必要原件已读，不重开其未变文学选择：

- `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025.producer.reading.json`，219502 B，SHA `B09F0049724632C2B5E19931DCF65ADF7E75B321A1ADA638DCC44667329935C8`：完整 `/document/item_records/170` 的明确原件引用。
- 该引用所指 `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013.producer.json`，6997281 B，SHA `8CE1A825687F30A12D67B23DB7477116E8903647340882B9642A72F960DEF0F4`：`/item_records/170` 内 item_id、selected_rendering_id、完整 n4_system_review、exact_current_projection、actual_uses。所读包括 Song Xing 选择、宋／行边界、绰称与本名的ENT-0902同链、披露及声读不确定性，不是只搜到名字。
- 当前 `data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025/adjudication/dot-20261028/adjudication.json`，365226 B，SHA `90C8F9E90978252ADD0820036D604B6EBCD63CC2308379A46CEB9D7F991BBEA4`：完整 `/item_adjudications/170`，明确接受 NOM-002068／REND-004154、ENT-0902，模式为未变有效文学继承。此项本名获准不等于新外号英语早已获准；本件才处分所提外号。
- `data/editorial/pilots/attempts/M4-20261018/m5-su60-local-interfaces-20261022/adjudication.md`，9089 B，SHA `79AAF435A0CF3168BB0CE1B57AC77191C49A19061B4A9F571F67C10636C3C9EE`：本人在紧前P25终裁工作中已完整实际读过，本件沿用其中 CN-SU60-03 的首领同指、三行四字与不提前姓名的限度，不重审旧中文或P25英语。旧A真实作者 `/root/m3_final_places_wanglin_a_20261018` 的责任保持不变。

已全文读过的现行 `AGENTS.md` 为17742 B，SHA `DEF9D54BB3FFEC04549C8B76CC3F1CD36DAA5EDAFBAA85C2BA4B05D9944B7E93`。Liusan、Song Xing、Wang Lin 等未变组件按原有效条件继承；不重裁柳三拼写、宋／行切分或把 Xing 说成已有作者亲定读音。未递归重审旧0080整包，未进行Git读写、正式文件修改或外部英译查询。

## 二、外部词义的独立消费与文学限度

2026-10-28（UTC）本人实际打开 [Merriam-Webster：vulture](https://www.merriam-webster.com/dictionary/vulture)，直接读主名词词头及义项1／2（本次工具页第31–46行）。该词可承主要食腐的大型鸟类形象，也可比拟掠夺性人物；词头读音与两音节形态亦与P的简短可记取舍相容。

本案只采用这有限的词义和形式依据，不采用网页自动汇集新闻例句、词源、最早年份或其它链接作小说证据。它不是整个 `Song Xing the Vulture` 的外部实见专名证明，更不证明人物名字源于该词典、人物实际食尸或中文作者命名动机。鸟类义用于绰称不要求此人真是鸟或具有鸟的所有性状。中文两称面同指另有小说和已准身份支持，不能由英语词典制造。

**对 P/C 的正面词义主张：有界接受。** 接受其鸟意象和人物比拟可用性，不接受由此推出具体物种、秃头、招式、食性、残暴生平或名字由来。这里没有新增这些事实的根据，也不需要为拒绝这些无据扩大而另开生物分类研究。

## 三、名称、同人及三载体明确处分

### A. 名称与构式：接受

**`Song Xing the Vulture`** 让本名和绰号的语法身份一眼可辨；冠词加大写 Vulture 是该敌对江湖称呼，不是新增姓名组成。**`the Vulture`** 作为已揭示、同一人清楚时的短呼构式接受；但本次三个实际载体全部采用完整附名式，不因此声称审过任何未提供的短呼场景。

ENT-0902已经把秃鹫宋行、秃鹰宋行及宋行放在同一链，不与宗门宋师叔合并。实际P12无名枯瘦老者、P13柳三认出并呼名、P14老者继续说话、P15柳三疑心、P16直接称宋行、P20同人笑声与威胁，连续性也独立支持本场景不另生第二人。

当前选择以 **Vulture** 承两种中文称面，是同一已定绰称链的文学表达，**不修改秃鹫／秃鹰源字，不判其中一字为讹误，不准全书所有秃鹰一律替换**。本名短称处照原源短称，不强加绰号。首次实际披露仍在P13，P12不可提前添名。

备选处分：

- `Vulture Song Xing` 意义可行，后置式在本句英语认敌呼语中更顺，不裁前置式普遍错误。
- `the Bald Eagle` 不选：会将当前主要秃鹫意象引向另一种更具体的英语鸟名联想，给同一链增加无必要偏移；不是声称绰号必须对应真实物种。
- `the Bald Vulture` 不选：Bald 对此处所需意象收益很小，反易过度突出未证的人物头发。C提醒其并非语法上必然断言此人无发，这一点正确；拒绝的是本处不必要风险，不是“一见Bald即人物事实”的规则。
- `Tujiu / Tuying` 不选：在已定同一绰称链的三载体中增加两套拼写，降低形象与照应的可读性；并不构成动物外号或文化词永禁保音的原则。

P12只写枯瘦，不能据此认定秃头；外号由谁所起、何时所起、何种外观／行为／战技得名，均仍未知。

### B. SU060P13：完整 P2 英语接受

面沉以 grim 传达阴沉紧绷，识认问意以 `So it's you` 凝练，“我道是谁”的转折不必机械复述为长问答。姓名外号由柳三当面说出，随后低声发话的标识与紧绷面色维持认敌场景，不变轻松招呼。

`said in a low voice` 比某些“喝问”动词更节制，但与完整语境合读，低沉发话及敌意仍清楚；本案没有因这一可替换风格选择丢失事件或关系。C1所提更紧力度只是可选润色，本人独立判定不升为必修。P2未采用该润色不阻断接受。

### C. SU060P15：接受 P2 全段；C1必修由 P2闭合

**C1对P1的指摘成立。** 源“我深藏人参”明确是柳三的内心话；英语问句主语先出现宋行，再接 `he had hidden`，给读者增加了源文没有的藏参者摇摆。不能靠读者揣测谁更可能持参来替译文解决明确关系。

P2改为 `the ginseng Liusan had hidden so carefully`，将藏参行为明确还给柳三。全文先以柳三皱眉看身边人建立视角，问句再点出他所藏，继而 `his companions` 及 `His gaze` 顺承同一怀疑—扫视过程；修复后没有留下需要额外返工的代词断链。人名复现略重，但在这里有直接辨指收益，尚不妨碍顺读。

**三人称自由间接内心体可以保留。** “There must be a spy”仍是柳三认为既然消息泄露，同行者必有内奸的判断，不是叙述者保证内奸存在，更不是断定王林就是内奸。末句扫向王林并冷笑呈现其怀疑对象，不替他核验事实。P17黑脸汉子靠向王林、P18书生反对的紧邻行为，与这个未获旁白证实的猜测相容。

全段同时保住皱眉、看众人、疑问藏参秘密如何被知、猜内奸、转向王林与冷笑的顺序。当前既无需强改第一人称，也无需强加 thought 来把人物判断重新钉牢。接受 C2 对这一窄修的闭合；不将C1原问题降格为无关紧要，也不凭C1曾有问题而重写已正确的另两段。

### D. SU060P20：完整 P2 英语接受

宋行大笑发话，承认自己打不过柳三，转而倚靠首领亲自出手，退后高声恭迎并极敬匍匐，这整条动作和声腔都在。`Liu`作为当面威胁中的姓氏呼语承“姓柳的”，不新增姓氏研究或另一个人；`You're dead!` 是威胁“你死定了”，不是旁白已死事实。

`our chief / the chief` 是既有中文A所定该首领的普通职位表达，原目标实际小写；不造宗门正式位阶、世袭制度、帮派完整组织或额外人名。`taking a hand himself` 保亲自介入，不提前宣谁施哪一个火球。恭迎与匍匐对象是自己的首领，不是向柳三认输；对敌的气焰与对上级的极敬并存，未被译成统一客气或统一嘲弄。

C1对本全段的支持接受。大当家已定中文义界提供的是当前普通首领关系，不是泛许可任何未来制度化称号或每个场景固定同样语气。

## 四、最终执行边界

| 对象 | 明确处分 |
|---|---|
| Vulture称形及完整附名式 | 接受，仅当前ENT-0902及披露条件内。 |
| the Vulture短呼构式 | 接受条件式语法许可；未提供的实际短呼场景不冒签。 |
| P13与P20完整 target | 接受P2原字；两段与P1相同，无必修。 |
| P15完整 target | 接受P2；P1的新增回指歧义不再作为可用版本。 |
| C1必修与C2闭合 | 均接受，问题真实且修复充分；未变支持按本A上述独立判断接受。 |
| P25既有联合方案 | 不重裁、不覆盖；其正文与不可删注及源残损条件保持原结论。 |
| 其它英语／整章状态 | 不附带批准；本包关闭不等于全部hold已解除，M5 draft不升approved。 |

本次无剩余文学必修或资料访问阻断，没有helpers、中文变更、正式ID分配、正式文件或Git操作。root按准确版本作唯一正式接收；后续整章责任不由本小包代签。
