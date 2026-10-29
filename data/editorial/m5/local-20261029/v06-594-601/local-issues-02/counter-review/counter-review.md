# SU596P33 朱雀晶：独立完整载体反审

- C：`/root/review_heavenly_prison`；P：`/root/complete_su219_221_drafts`。本件为独立 C 意见，非 A 裁定。
- 唯一范围：`V06-596-VERMILION-BIRD-CRYSTAL`，`SU-000596-P0033` 一完整中英载体、其中两次“朱雀晶”。不批准整章，不重选未变旧名，也不建立新的器物 owner 或实体关系。
- 正式目标：`data/editorial/m5/local-20261029/v06-594-601/local-issues-02/counter-review/counter-review.md`。

## 结论先行

**支持 P 的 Vermilion Bird Crystal 及所交完整 P33；未发现实质必修。** 支持的对象是老人此处传闻里的当地称形，不是“它必为第三件宝物”，也不是对它与 Cultivation-Star Crystal／Cultivation-Star Heart 作全局同一或不同一裁定。既准晶、心的区别继续有效；本次不把“换了英语表面”当作建立、合并或拆分实体的证据。交独立 A 处置。

## 1. 实读与精确输入

### 新 P 与生成源

本人完整读正式域两件，实际核字节／SHA256：

| 正式相对路径 | 字节 | SHA256 |
|---|---:|---|
| `data/editorial/m5/local-20261029/v06-594-601/local-issues-02/producer/producer.md` | 2870 | `15ADB01FE5B336846CFA213D15DE0C82DA7B2FA71DCD2D4093A3743695639790` |
| `data/editorial/m5/local-20261029/v06-594-601/local-issues-02/producer/proposals.jsonl` | 1263 | `754F844B09FE8988BACBAA5DA949B14A472B2629F70E3449FABCD410F6BDD7AB` |

实际读 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 中 **596P27–38** 的完整 `zh_critical`，不是只看“朱雀晶”命中。源库 SHA256：`BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。P33 的 `critical_sha256` 为 `58920EDEFA962A282E537F56639DE3A3B5AB938C4B99E90BC3F32842E22C7AAD`，`patch_ids=[]`；P 的 `source_zh` 与生成源逐字相同，包含开头两个全角空格，声明的段 SHA 亦匹配。完整英文以该 JSONL 为唯一载体，不另复制一份造成后继歧义。

### 必要旧根的实际阅读边

以下相对路径均在本仓库。旧判断不重裁；所列实读边用于本句接口和不合并检查，不声称本次重读其整包历史。

1. `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023.producer.reading.json`，SHA `9110A3F6864E71E3757A9DE2DC5F16CB7ADDCABCA1337873A4D862F7B1A79A66`；显式原件为同 stem 的 `.producer.json`，P SHA `6F8B859A26F2A3ED8CE789524CB3F9ECE471187A8F3B55925F393FC22B42F7DD`。实际读 `/document/item_records/42`、`/51` 的 item、选择、owner、有效继承边和实际用法边界；reader 中旧候选的原件指针不冒称为本次已读全文。
2. `data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023-adjudication/adjudication.json`，SHA `32064F5F3B5EAAD29B1B097C17D9A3A75E537604916615353E016410CE6C2CC6`，实际读 `/item_adjudications/42`、`/51`：二者 accepted，明确继承原判断、全部实际用法、声源、条件、排除与未决；不是仅凭 reader 存在就认定批准。
3. `data/nomenclature/batches/attempts/m3-artifact-naming-20261007/resumed-natural-producers/artifact-naming.md`，SHA `5340299ABAFFC96D408DBE7A81149DBD263840F7388CC7208210BC7E0FEC53F6`，实际读 **L314、L316 完整条目**。NOM-000376／ENT-0137 为 Cultivation-Star Crystal：233 传说、414 控制、449 实取，447 误认照角色；NOM-000490／ENT-0191 为 Cultivation-Star Heart：心形传承权器、与晶有关联但不混名，453 归周武泰。不能用两个条目同属晶石这一点抹掉区别。
4. 为验证 P 所称“已准朱雀构件”及载体内墓名，定点读 `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.reading.json`（SHA `C8F7D232A69BEBBAAEEB4FDFC2072E744BAB5ABA860C585DC509BA3A45A696D4`）的 **/15、/333 item 与 selection**。所需原件实际由 reader 引到 `data/nomenclature/batches/attempts/M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/M3-N2N4-20261011-PLACES.producer-C7CB673C39D4.json`（SHA `C7CB673C39D4D91A5441E290A7F29361AD65BDAA70F1224D27D31A45FA4EAC6A`），只输出、阅读这两个选定条目，不把技术解析其他记录称为文学阅读。current P 身份为 `D0792B0B36D25608C3D5231BCB552126C6B3408459702C967A22EC16CCF32948`；同 stem `-adjudication/adjudication.json` 的 **/15、/333** 实读，SHA `CB9D7C561C3D25F3550C6206BF458AF11DC57616C7CC90F1593B1FEB43F58E10`，均 accepted。
5. 同一构件实际选择的保留原文：`data/nomenclature/batches/attempts/M3-places-20261007-local-issues/original-evidence/01a1146c-1b1a-74d2-b4c8-9b0d8c312534/producer.md`（SHA `B2512546D88AE5277E11EB1612C416BE17F8DEF43E0B1C15362B9D296455C6EE`），**L71、L273 完整条目**：Vermilion Bird Planet 为整颗星体，不是神鸟本体；the Vermilion Bird Tomb 为传承葬域，不是神鸟尸体、入口山或内部首代墓的无差别总称。实际读 `data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md`（SHA `4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93`）**L5、L11** 的采用边。此处继承已准构件，不借“作品对象不是神鸟”排除其文化语义路线。

P 和 root 对明确旧域的有限检索未取“朱雀晶”旧短面，只是检索边界说明。本 C **没有**重跑全史检索，也不把此说写成“从未批准”或“全书无同名”。局部新称形之所以可支持，依据是下面的正面语义、声源和载体判断，而不是旧表空缺。若后续找到准确有效的既准同一表面，应沿原根承接，不为保留本案而另造门槛。

## 2. 称形的独立反审

**Vermilion Bird Crystal 保住两项可直接读出的区别。** “朱雀”与紧邻的“朱雀墓”、上段“朱雀星”共享源面；“晶”仍是器物中心。使用已准 Vermilion Bird 构件和 Crystal，能让英语读者当场读出这一词面关联，不需要添写星球领属、神鸟材料或控制命魂等机制。定冠词和大写表示老人正在讲的具体宝物，不自行证明真实来历、神性或独立 owner。

**替代路线有得有失，而非一概禁用。** Zhuquejing 可以保存声音和当地简称感，音译路线并非一概不可用；但本地源已反复使用可读的朱雀构件，转成单个音串会无必要地遮掉与墓／星的明示词面关系，也把“晶”的中心义藏掉。the crystal of Vermilion Bird Planet 更能解释某种可能的领属关系，却把原文没展开的星球关系塞入称形；本句不需要以这种解释取代简称。直接规范为 Cultivation-Star Crystal 有体系统一的收益，且相关墓域和往事确有既准器物背景，不能说二者“不可能相指”；然而眼前表面明确是朱雀晶，且是老人转述传闻。没有必要为了统一词表抹掉这一表面变化。改成 Cultivation-Star Heart 则连晶／心的源面和既准区分也一并改变，更不取。

**不把保留表面变成过强的不可知论。** 这不是宣称全书关系永远不可判断，也不是否认它可能指向既知 Cultivation-Star Crystal。本案只不靠译名、大小写或局部简称自行作实体归并。旧根已经明确的对象／控制关联照旧有效；这里只对所提英语表面的可用性给出支持意见，不派生全局 alias、不新增第三宝物、不分配 owner、不补“另一个”“真正的”或“又一件”。两次同称一致保留，不在第二处擅换 Heart／Crystal 规范全称。

## 3. 完整 P33 的逐义处分

| 源义／风险 | 对完整英语的判断 |
|---|---|
| 596P27–38 为一老一少在云天宗下看雕像，老人追忆；P32、P33 各有“传闻”，P38 才明说王林名字 | `They say` 在 P33 首句明示传闻，后面连续叙述仍在同一老人引语内。未将此段改成独立旁白的客观人物小传；也未提前插入 Wang Lin 名字替代 `he`。不能因现在知道旧事细节而替老人纠正说法。 |
| 入仙界、斩红蝶、败柳眉、战乾风 | `entered / slew / defeated / fought` 分别保留动作强度。特别是乾风只写 `fought`，未把“战”偷换为打败或击杀；红蝶被斩仍是老人所传，未由 C 对史实补背书。 |
| 更是拜炼魂宗遁天为师；驱雪域、灭巨魔老祖 | `took Duntian of Soul-Refining School as his master` 保师承方向，未倒成收徒。`drove out the Snowlands forces` 对“驱雪域”的行动对象作合乎本句战绩串列的群体转喻，不把土地搬走，不补屠尽居民、摧毁整域或永久统治。`destroyed the Giant Demon Ancestor` 保被灭的是老祖，不扩大为整个巨魔族。`He also` 虽较平直，仍有战绩递加，不构成必修漏义。 |
| 在仙遗族之战中更是声名赫赫 | `In the war involving the Immortal-Forsaken Clan, his fame resounded far and wide` 保战争关联及声名，不凭这句补齐阵营、战争唯一成因或无敌事实；语调仍是老人赞叹战绩。 |
| 朱雀墓内取朱雀晶；战群雄连连得手 | `went into ... to take ...` 先给取物行动所向，随后结句明确 `obtain`，合读并未把源中取得改为未果企图。`one mighty opponent after another with repeated success` 保群雄和接连得手的累积感，不另写他独自一次同时击毙全部对手，也不暗示每战必杀。墓仍为既准葬域，未改称墓内首代墓或墓外朱雀山。 |
| 第一个获得了朱雀晶 | `He was the first to obtain ...` 明保“第一”和已得结果；没有改成唯一拥有者、永久主人或得到整颗星。重复完整称名保持原段两次强调，不额外解释命魂／控星／心形等旧史。 |
| 多段引语及语气 | P33 英语开引号而不在段末关引号，与源 P32 起、P34 结束的连续老人发言兼容；独立审片段不据此强补结束引号。末感叹保老人夸赞与少年的后续惊呼条件，未把“传闻”变成讥讽或不信。 |

旧人名、宗派名、仙界等在此按未变现准接口消费；本 C 对整句意义负责，但没有将每个未变旧根重新命名或重新批准。P 提及本章 P17／P23 的国／星、宗派／国家源面张力不在此载体，不由本案静校或追认其完整英语。

## 4. 冻结与交接边界

本人完整读上述新 P、唯一完整载体、必要生成源及列明旧边，独立作出本件支持意见。没有使用旧英译，没有新增外部历史／神话考证结论，因此不借新检索另造本词的文化权威；朱雀构件依已准具体用法继承。

本 C 候选内容、必要引用和正式目标在交付时由本人冻结；准确候选字节数／SHA256 另随交付回执给 root。root 可据精确内容核合落域后直接交不同任务的 A；不等待重复作者域内 cmp，也不冒称本人已读取尚未复制的正式 C 地址。旧 P／C／A 不改字节，本件只成为这一局部新称形及完整载体的独立反审输入。
