# SU756–771 A：本人的实际阅读与成本边界

实际作者 `/root/advance_translation_m6/adjudicate_v07_756_771`。本记录只写本人工作，不接收P、C或旧作者的已读数量为自己的阅读。

## 两遍主稿及接口

- 954段逐段 critical中文／current英语对读；在同锚实际对照原P候选，3条英语 after 与一条完整段注 after 全读。全部954段再按756至771顺序独立连续候选英语读一遍，不把第一遍当第二遍。主稿按单元或半单元输出，连续英语按相邻两单元输出，正文阅读输出均完整。
- 单元段数依次为756:52、757:67、758:47、759:60、760:78、761:58、762:57、763:39、764:64、765:60、766:57、767:75、768:57、769:83、770:37、771:63。前八458、后八496，总954。
- 16中英文题名、16完整unit.notes实际读完。756–763指向第一份production-notes，764–771指向第二份。全954段的notes键存在性实际核查：仅757P57一条现有完整字符串，另953缺键保持缺键。候选只整串replace这一既存注，未新增、删除或制造null。
- 接口仅755P37–54共18段、772P1–12共12段完整双语，共30段。不声称两章全读或接受接口的其余正文。755P47失臂而P48剑伤／元神的差别直接核实；772只用于771末断臂遭遇的承接。

## 完整有效链和生产依赖

本人完整读取本轮P根、producer-reading.md、changes.json、input-locks.json，以及C根、counter-review.md、reading-scope.md、input-locks.json，合计八件。初次并显delta有极少元数据截断，另读对应75–115行补齐；P/C各输入manifest均单独完整显示。没有用四条diff替代完整载体。

完整读 `data/editorial/m5/local-20261029/v07-756-763/production-notes.md` 和 `v07-764-771/production-notes.md` 两件，含全部累计后继、三组完整源注及丑叔限制。旧作者记录的全读、验证、外部词典研究不计作我的新工作。

22份局部原件均全文实际读完，路径与准确身份见input-locks的interfaces：

1. 第一生产域 `local-issues/` 的丑叔：producer/address-proposal.json、address-proposal-p2.json；counter-review/address-counter-review.md；adjudication/address-adjudication.md，共4件。
2. 第二生产域 `local-issues-01/` 的石化：producer/producer.md、proposals.jsonl；counter-review/counter-review.md；adjudication/adjudication.md，共4件。
3. 同域多数：producer/producer-majority.md、proposals-majority.jsonl；counter-review/majority-counter-review.md；adjudication/majority-adjudication.md，共4件。
4. 同域润笔：producer/producer-brush.md及proposals-brush.jsonl，P2、P3、P4各一md一jsonl，再counter-review/brush-counter-review.md及adjudication/brush-adjudication.md，共10件。旧正文／旧注与有效P4完整组合分别处理，不复活被替代的we或his/he。

前片 `data/editorial/m6/v07/adjudication-740-755-continuation-20261110/` 的根和adjudication.md，以及该片准确安装记录全文读完；未新读前片全878段、其全部P/C祖先或旧外证。当前前片边界按有效原责任继承。

## 命名资料：8件，只读下列具体范围

路径共同前缀 `data/nomenclature/batches/attempts/`：

- `M3-cultural-20261011-complete/P-BZ-use-decisions.md`：L1–22、L62–64。气／力、门槛与感应的相关边，不宣读完整3803用例。
- `m3-artifact-naming-20261007/resumed-natural-producers/artifact-naming.md`：L314–319，含完整L317子母道枯记录。
- `M3-places-20261007-local-issues/original-evidence/01a1146c-1b1a-74d2-b4c8-9b0d8c312534/producer.md`：L474–485，含三阁称面、引仙府及收＋藏品阁的关系。
- `M3-techniques-20261011-delegated-final/original-evidence/01a11600-c1a8-7021-beb5-2532c12b1479/selections.tsv`：完整L15、25、56、67、178、193、194、293，分别是瞬移、缩地成寸、大挪移、撒豆、山崩、地裂、阴月有晴、元龙吞。
- `M3-abilities-20261007-complete/counter-item-review.md`：L25–30，含完整呼风／唤雨实际边。
- `M3-N2N4-20261011-TECHNIQUES.m5-eight-source-20261023-adjudication/adjudication.json`：完整 `/item_adjudications/23`、54、65、176、191、192。
- `M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023-adjudication/adjudication.json`：完整 `/item_adjudications/63`。
- `M3-N2N4-20261011-ABILITIES.cultural-20261022-adjudication/adjudication.json`：完整 `/item_adjudications/20`、22。

这些A条有明确继承性质，读完整当前条并不等于读完整旧链。本次没有重新择所有人名、全词库检索、旧英译查询或新开外部词典。全文字节核锁与上述实际文学阅读范围严格不同。

## 过程、当前身份和有限成本

完整读AGENTS及combined-adjudication当前合同；早期AGENTS尾段另补读至结尾。602–617 A仅查看root与input manifest字段结构，不复制其作者声明或借其文学结论。为执行已准有界读源，查看现有Snapshot／scoped_source接口；没有调用prepare、QA或重建。

读源Snapshot为 `ea319b2d1b2cc3af923b723bd1c3dfd3ec5ed606`。本次仅一次scoped_source.read，锁定既定index SHA `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`；实际range读取721295 B，index读取539241 B。18个源单元（755–772）解析1061段，作为有界索引的完整单元载入；本人实际文学读954主段＋30接口，并未把多载入的77段算已读。源大文件没有整件hash、复制或Git blob读取，源历史SHA承已认证索引，当前两源与patches／仙逆底本的Git身份另核。

只对选定55个当前非源路径（16目标＋39依赖）作字节／SHA和当前Git blob核合，每轮1850875 B，两轮相同；八件P/C各核其锁身份。第二轮当前HEAD与读源Snapshot相同，未因派发HEAD较早而重读无关工作。没有将原P历史commit当成待恢复版本。上述是可明确计数的访问，不冒总token、所有重复文档显示或所有底层I/O成本测量。

项目导入在单一持久Python解释器内，使用 `python3 -B -X pycache_prefix=[historical staging path omitted]`，该路径开始时不存在；未删cache、未向仓库写pyc。较早一个非交互启动在输入前退出，未作项目导入或源读取。源与候选仅在内存组织，未落地第二份正文、源范围或镜像表。

实际新增持久文件仅本域四件。本人读回三个子件全部文字及JSON字段后，才确认最终裁决；首冻前只运行一次既定check_role_draft，读取仅本域四件。其结果在根记录，不能代文学判断或外部依赖验证。不存在正式QA、cold/native、旧build恢复、全链／整表／整库复制、全局hash搜、Git/index/remote写入、spawn或同伴通信。未更改其他作者冻结件，首冻后不再修改本域四件。
