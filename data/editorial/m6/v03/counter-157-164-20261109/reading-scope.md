# M6 SU157—164 C 真实阅读范围

C真实身份：`/root/integrate_optimized_mainline/review_v03_157_164`。本会话角色已核对；无子代理、无人代读。P为另一实际身份，后续A尚未由本人实施。

## 固定版本与读法

- 固定 Git：`7a3f2955087cddee28d3ab58af0ed0371fb1b018`。P基稿：`5c2ce6a692762d9532bbc56718d93596e4151d0d`。八章及两个接口文件逐字核同，不追后续HEAD。
- 完整阅读 `data/editorial/m6/v03/read-157-164-20261109/` 下P四件。input-locks全文分段输出，不用其hash代读。后续有重复显示发生截断，未把那个重复输出算作新的完整阅读；最初完整四件已全部读清。
- 先读AGENTS全件。mainline_bridge.py仅实读1—170行以核Snapshot/API，scoped_source.py全件。运行时所用两个脚本另核与固定Git字节相同。
- critical只经 `scoped_source.read(Snapshot(...), index, index_sha, unit_ids)` 定域。Snapshot固定上述7a3并传admission；外部索引为项目相对 `../pinned-source-index-v2.json`，539241B，SHA `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`。未全读或重建82MB源。
- 源数据大文件的整体bytes/SHA是准入的不可变身份，并核固定Git blob及所读块／段hash；不声称本C为它们新作整文件内容通读或全量哈希。baseline source_line不是JSONL行号。
- 候选只有固定基稿加P七条after，内存生成以供阅读，没有写正式候选文件。七个before均与固定基稿一致；没有顺便改notes、题名、段序、ID或其他字段。输入锁精确绑定完整P输出根，不能只认七条局部摘句。

## 真实双语通读

每一项均读当前critical、其对应完整候选en、段ID／源ID及notes状态，并读完整单元元数据、题名和unit notes。七条改动还在场景内并排看了before／after。以下范围无段落跳过：

- SU157：P1—48、P49—92，合92段。baseline源行7782—7873。
- SU158：P1—45、P46—87，合87段。源行7877—7963。
- SU159：P1—49，49段。源行7967—8015。
- SU160：P1—49、P50—92，合92段。源行8019—8110。
- SU161：P1—49，49段。源行8114—8162。
- SU162：P1—52、P53—102，合102段。源行8166—8267。
- SU163：P1—54，54段。源行8271—8324。
- SU164：P1—50、P51—99，合99段。源行8328—8426。

总计624段，八题名：The Earth Domain；The Second Fiend；The Fiend's Transformation；Seizing Treasure；Seizing the Whirlwinds；The Poison King Cauldron；Warding Mountain；Studying Restrictions。没有因P57未决跳过该句或其邻接，也没有以P原来的624段声明冒充本人阅读。

随后另按 SU157→SU158→SU159→SU160→SU161→SU162→SU163→SU164 的连续顺序，完整读唯一候选的624段英文，全部包含七个after以及617个原字段。显示分为157、158、159+160、161、162、163+164六次，未穿插别套英文或遗漏其余未改段。此轮检查声音、动作承接、叙事节奏、人物知识与说明段落，不冒称另一独立角色。

## 接口，仅24段

- SU156 P33—44：12段完整双语，源行7767—7778。当前已经安装149—156后的文件身份用7a3固定；这里只核无可退回、极品灵石的得失和沿石群继续前往漩涡，接157的谨慎测试。不重签整156。
- SU165 P1—12：12段完整双语，源行8430—8441。核164七年钻研后的能力、研习与强破对比及神识眼承接；不使用后续身份、结局或机制倒改164。不重签整165。
- 两个接口的完整JSON文件为技术身份核验而取字节，文学阅读仅上述段及完整顶层元数据。源reader按单元索引取得邻章数据也不等于通读全章。

## notes的实读与保全

624个目标segment notes全部缺键：缺键624、null0、空串0、非空串0。不能将缺键改成空串或补解释。八个unit notes均为现存非空字符串；下列整值连同原有历史路径和追加说明原样保留。路径是原责任记录，不因旧目录名称而改写。


SU-000157：

data/editorial/m5/local-20261028/v03-153-162/production-notes.md

SU-000158：

data/editorial/m5/local-20261028/v03-153-162/production-notes.md

SU-000159：

build/native-construction/m3-final-four-repairs-c-20261018/m5-v03h-20261024/production-notes-SU159.md

SU-000160：

data/editorial/m5/local-20261028/v03-153-162/production-notes.md

SU-000161：

build/native-construction/m3-final-four-repairs-c-20261018/m5-v03i-20261024/production-notes-SU161.md Narrow current-root correction by /root/complete_su219_221_drafts; original authorship and all other prose retained. See data/editorial/m5/local-20261028/v03-180-184/volume-root-alignment-SU161.md.

SU-000162：

data/editorial/m5/local-20261028/v03-153-162/production-notes.md

SU-000163：

Production scope and author confirmation: build/native-construction/m3-final-four-repairs-c-20261018/m5-v03i-20261024/production-notes-SU163.md

SU-000164：

data/editorial/m5/local-20261028/v03-164-171/production-notes.md

## 有效依赖的实际范围

本域input-locks.json逐项列出49个直接文件的真实Git身份、bytes/SHA、实际选择器。文件整体哈希只是所读成员的外壳身份，JSON选项、行范围不冒充全文。未变的整表或整包只精确引用，不另复制为新接受包。

1. AGENTS、风格、taste、gate、M5总批准、M3命名快照、命名manifest、149—156安装记载完整读；patches仅/patches/217。未读整份continuation；本C没有把P读过的workflow整篇、M5全稿snapshot表或task-receipts表写成自己已读。
2. SU157/158/160/162的M5累计production-notes全件；159、161、163各自现存原note全件；161根称修正记载全件；164—171累计note只引言及完整SU164节，不及SU165后章节。完整读取旧162note和output-locks，确认成句hold与当时无全稿是两个问题。
3. local-issues-02的producer.md、proposals.jsonl、producer-revision-02.md、counter-review.md和adjudication.md全部读，包括五记录及重叠载体。其含155P16与104祖魔准根的文字作为继承背景读到，不宣自己另通读155或104的生成源。P43的局部A不外推P57。
4. TECHNIQUES历史原P在340d的/item_records/146、154、155完整读；PLACES原P同Git的26、27、224、237、238项，只读item_id、n2/n3/n4、effective_inherited_literary_chain与exact_current_projection的item/selection；ABILITIES原P同Git的39、51、52亦只上述字段。相应当前C/A这些项均完整读。Five-Element的后出真A在242d，只读/item_adjudications/237。没有恢复旧工作树、全局搜hash或把reading包装当原件。
5. PLACES原W105—123行、use-review134—140行；TECH dispositions144—158行；ABILITIES原P210—220及428—446行、原C43—47及57—59行。显示的邻条不构成本轮对其所有用途的新准入。NEXT-LOCALS第4项P/C/A及actual-use57—58行完整读。
6. items.tsv表头及NOM000022/000050/000233/000285/001758/002813六条；TP4材料85—91、101—107行；TP3-b006的5—17行、b005的12—18行，只有当地适用内容作为本片依据。M2 successor的/dispositions/2028完整读，取得TP021中文限制。cauldron-furnace-retrieval.json只/115，它只有162P57源句，不是文化处分。

本C未新作P所称的162P57全项目定点搜索，未读其另引的整个final-project阅读视图，亦不声称全项目无证据。只根据实读旧hold、后出notes和局部A的准确范围判断当前依赖尚未提供闭合。冻结不消费父任务另派文化P未闭合稿。未访问既有英译、平台目录或新外部页面。

## 处分与技术检查区别

- 文学：7处after支持；616个未改段支持保留；162P57原字保留但文化依赖待闭合。详细具体理由在counter-review.md，不能只据本表计数放行。
- 技术：七条before核同；仅七en字段候选变化；元数据／八unit notes／624缺键notes不变；源段、目标段一一对应。input-locks对各单位所读critical ID/hash序列和候选英文序列另给可复算摘要。
- 角色：C已完成上述独立阅读与意见，不代A。没有正式安装、中文／命名／台账／Git／Drive改写或M7工作。
- 冻结：四件全文回读后提交准确bytes/SHA。输出锁不递归哈希自己，自己的最终身份在交接中另给。后继如有新P57输入，另按实际范围处理，不倒改旧冻件。
