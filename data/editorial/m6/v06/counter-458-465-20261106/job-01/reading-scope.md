**TR-V06 SU458—465：C 实际阅读范围与交付边界**

C task_id：`01a1aed2-6f7a-7a41-8cda-091b4da2aac9`。身份来源为本 job `stdout.jsonl` 首记录 `thread.started`，77 bytes，SHA-256 `75B2E73C793AA6798FCC7EECE84FFE7C87E77752699B346381C440E674CD2352`；仅锁事件，不锁宿主仍可追加的整日志。不同于本轮 P `01a1aeb4-7b65-7bf2-b68e-e9c11cc72c42`。未采用 owner 或继承环境 ID。

范围内完整审读已完成，未只审十差分；英文顺读是精确叠加后的候选，不是只读旧基底。顺序为 SU458→459→460→461→462→463→464→465，双语全读后又按此顺序连续读候选英语。unit/segment notes 在实际单元中全文读取；所需输出发生截断时补读指定部分，未把截断文本算作完整阅读。

| 源单元 | 完整双语实际段域 | 精确候选英语实际段域 | 题／全部 unit/segment notes | 变更／不变 |
| --- | --- | --- | --- | --- |
| SU-000458 | P0001—P0069，69/69 | P0001—P0069，69/69 | 完整 | 3／66 |
| SU-000459 | P0001—P0058，58/58 | P0001—P0058，58/58 | 完整 | 1／57 |
| SU-000460 | P0001—P0058，58/58 | P0001—P0058，58/58 | 完整，含两条非空段注 | 1／57 |
| SU-000461 | P0001—P0067，67/67 | P0001—P0067，67/67 | 完整，含一条非空段注 | 0／67 |
| SU-000462 | P0001—P0073，73/73 | P0001—P0073，73/73 | 完整，含一条非空段注 | 3／70 |
| SU-000463 | P0001—P0050，50/50 | P0001—P0050，50/50 | 完整，含两条非空段注 | 0／50 |
| SU-000464 | P0001—P0067，67/67 | P0001—P0067，67/67 | 完整 | 1／66 |
| SU-000465 | P0001—P0069，69/69 | P0001—P0069，69/69 | 完整，含一条非空段注 | 1／68 |
| 合计 | 511/511 | 511/511 | 八题、八份 unit notes、七条完整非空 segment notes | 10／501 |

接口另读四段：`SU-000457-P0048/P0049`、`SU-000466-P0001/P0002` 的中英。前接口为朱雀星留下的传闻与离开，后接口为女子阻止入住后王林平静询问及更强的拒绝。此四段不计 511；不声明 SU457、SU466 或 V05 得到本 C 完整阅读／批准。

**准确候选和直接 P 输入**

候选基底 Git：`edb8cca217b424e02b647f79716cbddfaba9e7fc`，路径为 `translation/en/units/SU-000458.json` 至 `SU-000465.json`。八文件当前字节逐份同该修订的明确 Git 原件。只叠加下表 changes.json 的十条 `en` after，逐条核 `field` 精确 pointer、before、target_segment_id、source_paragraph_ids。没有重写旧锁、另存整章候选或设新的合成出口。

P 领域目录为 `data/editorial/m6/v06/read-458-465-20261106/job-01/`，四件均全文读过：

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| producer-reading.md | 16002 | F4BB82F5FF08D4B7C24C3D99EC7C4825D5A9A10ADFDCCBCF57082D008C42B248 |
| changes.json | 8519 | AD7293BC9E647B0A2989ABD9E7362FDD52307213D892B789B4F7325E4F2BC4DD |
| input-locks.json | 31767 | B0689E88135AE4D526FCE8D485EC6B9265475F7E72F42854B119565613B218CF |
| output-locks.json | 2429 | 31602ACE649FD6C7431B9DBDE3480E20E3CFB6F09C274EAA38ED6EDC36F0C0CE |

P output-locks 对前三件的字节锁复核通过。以下引用 P input-locks 内原有完整 file_locks 表，而不再复制七十行锁表。本 C 的 [input-locks.json](input-locks.json) 同时锁定该表所在文件并记录各表项的本次实际读域；其 indices 从零起，只是精确定位现有表。读域不沿用 P 的自述。

**源、规约和 M5 原件实际消费**

中文只取 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 的实际 ID／zh_critical 记录，题和单元信息取同域 `source-units-8E0A7047DCB2.jsonl` 的八条完整记录。不以 source_line 定位 JSONL 物理行，不用 source-cleaning-log 充当小说。整文件 SHA 分别为 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD` 和 `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`。生成 critical txt 仅作整字节身份核验，SHA `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`，不额外声称读了全文。

根 AGENTS.md、translation-production、style-guide、taste-profile 均完整读过，并核同准确输入版。未默认读整 continuation 页面、其他角色 backlog 或历史流水。

`data/editorial/m5/local-20261029/v06-458-465/production-notes.md` 全文读至累计末尾，包含全部 511 段交付和 461P47 的最终 Heaven-Defiance 后继。相邻责任域 `v06-642-643/volume-producer-dossier.md` 仅消费本片责任入口与适用状态：L1—29、103—110、132—144，以及检索显示的适用完整行 L61、65、73、75；不声称完整文学重审该卷 dossier。

以下四链 P／后继／C／A 全文阅读，正文、旧审读理由、后继改变及限定都已实际消费：

- local-issues：`producer/source-proposals.jsonl`、`source-proposals-p2.json`，`counter-review/counter-review.md`，`adjudication/adjudication.md`。
- local-issues-02：`producer/proposals.jsonl`、`proposals-p2.json`、`proposals-p3.json`、`proposals-p4.json`，同名 C／A 原件。
- local-issues-03：`producer/proposals.jsonl`、`proposals-p2.json`，同名 C／A 原件。
- local-issues-04：`producer/proposals.jsonl`、`proposals-p2.json`，同名 C／A 原件。

上述全路径和全字节锁为 P 输入表 indices19—36。十八有效载体的逐项原件路径另列本 job input-locks 的 effective_local_carriers；采用次序严格依本次派工：01 前三 P1、有余 P2；02 六处 P1加460P26 P2／461P6 P3／463P31 P4；03 的460P51 P2、460P56及461P19 P1；04 的464P16 P1、P22 P2。七条注全文与相应原件相等。读链不意味着把旧 A 视作读过其后 P4；该时序在 C 报告中明确区分。

**必要命名原件：读过的适用范围，不是整库阅读**

各路径及具体行／索引逐项列在本 job input-locks 的 counter_read_scopes，映射现存 P 输入表 indices37—69。实际用途包括：星／城／宗及地点准根，Heaven-Defiance、star compass、Kunwood、Confining-Seal Charm，cultivation／domain／道与试炼语汇，人名与姓名结构，Qiuhe、Tianyun School、registered disciple／Grand Elder，以及度量和文化比拟。只读与本片相关的准确原件／行，不递归打开整个命名历史或恢复缺失 build。

重点说明两个显式 Git 边：

- ABILITIES 原 P：Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674`，`data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.cultural-20261022.producer.json`，1550878 bytes，SHA `2B8F45C8A6AFCBCB0C89209A99EC96185AD746B36D2B661FF44D7B6345480955`。使用现有 reading.json 与 `scripts/judgment_references.py` reader 验证完整对象等价，文学实读限 indices1／4／5／162 的 item、selection、name_analysis 及对应 A 的完整处置。原 abilities P L150、391—400、618，C L8、11—12、169，A 全文亦读。
- TITLES AH261：Git `242df26b1efe6139c420bf3d34b7f1e602ccaccb`，`data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.cultural-20261022/current-assets/M3-N2N4-20261011-TITLES.final-m2-20261015/exact-P-scope-handoffs.jsonl`，3592376 bytes，SHA `DFC8C8CCDDD4F03B77C4BD9738DF1B4BFA410D272C17568CBF325B4E9FE03FCB`。实际完整读 L170 的 `/effective_sources/strategy_P`，含原 AH261 全行，不声明全 handoff 档案文学阅读。

TITLES 当前 reading.json 的 item_records[21]／[169]、CULTURE 当前 reading.json 的 item_records[51] 经同一现成 reader 展开并核原对象等价，所列三记录全文读过。展开过程中对原档全字节的机械核验不等于其余几百记录已经文学复审。0080 人名六条 JSONL L36—41完整读过，不借同拼合并不同人物。其他文化来源和判断沿已存证据使用，没有新引外部结论，因此未新增外部检索或伪造访问日期。

**核验结果、处置与停止点**

本 C 实际完成的只读窄核验：P 四件锁及引用表全部 70 项字节相符；八目标同指定 Git；八个 unit critical 与 511 个 paragraph critical 哈希吻合；映射有序、单段一一对应且不空；十 before 精确匹配，只改十处 en；其余 501 段及所有非 en 字段、八题、八份 unit notes 和七条 segment notes 不动；十八个有效局部正文／七条注等于选定原件。范围内现有源补丁仅 458P18 PATCH-GLOBAL-0132、464P1 PATCH-GLOBAL-0001。复用现有 novel_pipeline.sha256_text 和译文键常量，没有调用全库 QA 或正式安装／收据流程。

文学结论、十条差分逐项意见、全部其余场景、四链处置与未决见 [counter-review.md](counter-review.md)。没有必须交回 P 的新改文要求，没有新开源／命名裁判；这不撤销既有未决、不减少完整注、不扩大 M6 授权。未变正文、完整旧表与 P/C/A 论证继续引用其准确领域原件，不在 C 输出另造展开镜像。

本人确认三件是本次 C 原始交付，已在授权领域 job；output-locks.json 只锁此三件的准确字节供下一独立 A 消费。主任务仍是唯一派工、正式合成、ID、安装、Git 出口；不由 C 给最终片段／全卷／M6 接受。交付后停止，不派生、不互投、不续办 SU466、M7 或远端操作。

