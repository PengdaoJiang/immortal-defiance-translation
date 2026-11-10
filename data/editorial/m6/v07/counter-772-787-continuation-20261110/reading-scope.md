# SU772–787 C：本人实际阅读范围与成本

实际作者 `/root/advance_translation_m6/review_v07_772_787`。本文是本人读取记录，不继承其他作者的已读数量。

## 主片、候选与接口

1. generated critical中文／current英语逐段完整双语阅读828段，同锚读55项完整before、after和全部metadata；变化作用与773保留段共同判断。第二轮另按772至787顺序连续读828段候选英语，不以首轮或diff代替。16中英文题名及16完整unit.notes字符串均读，828段notes键均缺失，无现存整段注被遗漏。
2. 每章段数与改／留：772 53（1／52）；773 74（3／71）；774 43（0／43）；775 70（0／70）；776 36（0／36）；777 56（0／56）；778 33（0／33）；779 35（0／35）；780 77（13／64）；781 39（2／37）；782 36（13／23）；783 50（7／43）；784 52（1／51）；785 47（8／39）；786 70（5／65）；787 57（2／55）。前八400、后八428，合828。
3. 首轮两个较大显示有中段截断，已从同一内存缓存完整补显772P41–53、773P1–28及780P72–75；不能把截断当读完。第二轮八次相邻两单元输出均完整，无遗漏。补显不另计已读段数。
4. 接口仅771P50–63（14段）与788P1–15（15段）完整双语，共29段；两接口题名／unit.notes指针已读，不宣称其余正文或指向的完整生产记录已读，不扩展接受。

## 精确P与直接生产原件

完整读准确P根和三个孩子。changes.json按同锚完整before／after及其余字段展开读，input-locks全部字段此前已读；其后一次重复清单显示截断不充作新阅读。原四件字节SHA与目标基线逐项核合。未重跑P的checker。

完整读两件 `data/editorial/m5/local-20261029/v07-772-779/production-notes.md`、`v07-780-787/production-notes.md`，包括完整源疑／字形／命名限制，不只看unit.notes的文件名。

完整直接局部原件9件：第一域`local-issues/`的producer/li-yuan-source-surface.md、counter-review/li-yuan-source-surface-counter-review.md、adjudication/li-yuan-source-surface-adjudication.md；第二域`local-issues-01/`的producer/producer.md、proposals.jsonl、producer-p2.md、proposals-p2.jsonl、counter-review/counter-review.md、adjudication/adjudication.md。实际从原址读，不重造旧build，不以摘要或引用当读原文。

前片756–771有效A根、完整adjudication.md、完整reading-scope.md和安装记录全文读完，只继承有效界面。其954段、其P/C祖先、外部词典研究均非本人新读。

## 命名原件的实际范围

全部路径以 `data/nomenclature/batches/attempts/` 为前缀，输入锁给准确文件身份；整文件读入／hash不等于全文文学阅读。

- 当前P薄载体：ORGANIZATIONS.cultural的完整item36、OTHER.cultural的完整item5、PERSONS.cultural的完整item30、TECHNIQUES.m5-eight的完整item54。完整读选中条不等于读完它引用的祖先链。
- 当前A完整item_adjudications：ORGANIZATIONS36；OTHER5；PLACES11、70、71、72、73、92、106、209；TECHNIQUES13、23、54、55、56、158、159、160、163、191、197、198、199、204、292；PERSONS27、30、31；ARTIFACTS57、61、63、123、138、192；ABILITIES20、22、26。这是局部使用当前命名裁决，不重裁这些包的整表。
- `M3-organizations-20261007-complete/item-opinions.tsv` L35–40；group-opinions.md L35–48（完整G03）；adjudication.md全文。非本片旧hold不升级为本片新hold。
- `M3-places-20261007-local-issues/original-evidence/01a1146c-1b1a-74d2-b4c8-9b0d8c312534/producer.md` 完整L321、390–406、468、490–499；`M3-places-20261011-delegated-final/adjudication.md` L21–42完整A01/A02。
- `M3-other-20261007-complete/original-evidence/01a115a4-fd20-7ed3-adef-4851dc6fbba5/literary.md` L187–199；该域adjudication.md L18–30。
- `M3-persons-20261007-complete/current-decisions.md` L26–34，包含完整清水／清风竞争与炎雷子名字条。
- `M3-techniques-20261011-delegated-final/dispositions.tsv` 仅完整L55–59。Greater Transposition与Luo-Severing Sword Form的局部边界实际读，不声称重读其余全表或旧大P。
- `M3-abilities-20261007-complete/counter-item-review.md` L1–32；`M3-cultural-20261011-complete/P-BZ-use-decisions.md` L1–32，气力、仙元与呼风唤雨的限制按原归属读取。
- `m3-artifact-naming-20261007/resumed-natural-producers/artifact-naming.md` L314–319；`three-natural-packages/artifact-naming.md` L390–403，含子母道枯、碎片印、封印之漩的完整选中原记录。

没有新访外部词典、旧英译、全词库搜查或链式hash搜回。P多读的PLACES大镜像和TECHNIQUES大旧P未重开。本次批量缓存曾多载入当前PLACES薄P271886 B，仅身份／结构，未作其条目的文学阅读；不拿它作新的裁决依据，其成本仍记入总载入量。其余未变根由当前有效A在已列范围继承，不冒本人逐项重作原N2/N4。

## 可计量成本与限制

AGENTS及combined-adjudication完整已读；AGENTS初次尾部截断已补完，canonical C节另复核。最初一次命令工作目录错误而未读到文件，随后使用明确repo路径；未改文件。现有有界reader接口曾只读查看，没有调用prepare或QA。

项目导入只在单一持久解释器内，启动为 `python3 -B -X pycache_prefix=[historical staging path omitted]`，开始前路径不存在。未删缓存，未写repo pyc。单次scoped_source.read：source range 661503 B，index 539241 B，解析771–788共18单元967段。真正文学已读828主段＋29接口；另110段只是载入，绝不计已读。两源大文件只作既准索引及Git身份核对，不全件读取/hash，不复制源正文。

首次非源缓存62路径，实载入并SHA 11192353 B；含16目标、2接口、P四件、生产／局部原件、选择的命名载体及前片A界面。源、候选和记录仅在内存，没有第二套正文或全链镜像。13:24:24 UTC最终选中身份检查：读取snapshot为33735d887105c0bb8fb197d2dcdc0d7d110c3990，最新HEAD为49d0b003c8dfcc8faa99e40df2176d46e0d8a853；62个缓存字节计算出的Git对象均等于最新HEAD对应对象，四个源／guard对象一致。仅16当前目标＋P四件再读402668 B确认实际worktree字节不变，其余42件不重新读大正文，只核缓存对最新Git身份。未把它说成对42件worktree内容的第二次读取。

这些数字仅是明确计量的内容访问，不是所有shell文档显示、解释器导入、Git内部I/O或总token的成本。首冻前可选结构检查只跑自己根＋三子件一次，真实read_bytes与seconds在根记录，不能认证文学阅读、作者或外部依赖。个人须完整读回三个自件，实质确认后才首冻；不复制别人确认。

持久写入严格只有本域四件。无正式译文、源、旧锁、源码、账本、Git/index或远端修改，无全库QA、cold/native、prepare/rebuild、缓存删除、上传或再派工。首冻后不改本域文件；父线程负责最终A及正式接收。
