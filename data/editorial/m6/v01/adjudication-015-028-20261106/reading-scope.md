# SU15—28 最终 A：真实阅读范围

真实A：`/root/m6_v01_adjudicator_astra`。本次原生canonical状态返回同一路径；与原P `01a1aeaf-2dab-7552-8459-d5141003c345`、原C `/root/m6_v01_counter_astra`、后继P `/root/m6_metadata_adjudicator_astra`、后继C `/root/m6_v03_counter_next_astra` 均不同。配置沿根已核Astra/xhigh，不声称本次测得不可见服务层。

## 完整新读对象

四域各四件共16件均全文读取：

- `data/editorial/m6/v01/read-015-028-20261106/job-01/`：producer-reading.md、changes.json、input-locks.json、output-locks.json。
- `data/editorial/m6/v01/counter-015-028-20261106/`：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。
- `data/editorial/m6/v01/revision-SU17-P2-20261106/`：producer-reading.md、changes.json、input-locks.json、output-locks.json。
- `data/editorial/m6/v01/revision-SU17-P2-counter-20261106/`：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。

本A实际新读完整452段zh_critical及对应完整候选en，不把后继C的12段读域冒成452，不把原P/C报告当小说正文。中文来自 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，按source_unit_id/paragraph_id取实际zh_critical；题名、源unit hash及完整元数据取 `source-units-8E0A7047DCB2.jsonl`。source_line只作元数据，不充JSONL行号。

| SU | 完整段数 | 章题中英 |
|---|---:|---|
| 15 | 27 | 怀疑 / Suspicion |
| 16 | 28 | 弟子 / A Disciple |
| 17 | 32 | 修仙 / Cultivation toward Immortality |
| 18 | 29 | 葫芦 / The Gourd |
| 19 | 34 | 逐门 / Turned Out |
| 20 | 32 | 九云 / Nine Clouds |
| 21 | 33 | 夺灵 / Spirit-Seizing |
| 22 | 31 | 散功 / Dissipation of Cultivation |
| 23 | 35 | 十云 / Ten Clouds |
| 24 | 39 | 修炼 / Cultivation |
| 25 | 33 | 凝气 / Qi Condensation |
| 26 | 33 | 歹意 / Malice |
| 27 | 33 | 来访 / A Visitor |
| 28 | 33 | 杂务 / General Duties |
| 合计 | 452 | 14题 |

每个unit从P0001到该表末段完整读取，无抽样。双语显示批次15—16、17—18、19—20、21—22、23—24、25—26、27—28；17P2以锁定完整after取代基底en，其before亦已从changes完整读。随后另按15—18、19—22、23—25、26—28四批连续纯英语顺读，所有段与题完整至片尾，无以计数替代阅读。显示均完整；SU21原件第一次使用错误字段筛选没有返回段，随后以实际segments索引5/6/8完整补读三段，不把空选择充作读取。

14个unit notes完整字符串均实读，包括SU21作者显式后继说明、SU20/SU26短历史指针和各章历史M5说明。有限结构核验显示段级notes字段为0，不声称存在而未读。

## 邻接（不计452）

SU14P30—33及SU29P1—4共8段完整中英，另两对题、两项完整notes和source-unit对象。SU14使用根已安装的current bytes `AACD3926356F5AAC5AA5595B7C6980981E0F780FDE07F8B15362A0857B8F4313`，只检查怕珠/口渴接缝，不重判前片。SU29用于未完求饶被打断、兄弟争先讨好接口，不计新整章或新片接受；未读该章其余小说段。没有扩读SU30及全卷。

## 必要旧领域原件的实际选择器

- `data/editorial/m5/local-20261028/v01-eight/volume-producer-reference-correction.md`全文；同域volume-producer-dossier.md实际物理行1—26、36—44、68—146。消费原生产责任、本片场景/声音/源张力、有效后继的指向及限制；不把显示的别章摘要算小说新覆盖。
- `data/editorial/m5/local-20261022/v01/original-evidence/m3-final-four-repairs-c-20261018/production-notes.md`物理行1—21、65—69、87—157。含通则及SU15—28全部适用节；旧20/26未成稿被下列完整后继替代，不复活旧hold。
- `data/editorial/m5/local-20261025/early-new16-next/original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU020.md`和SU026.md全文。
- `data/editorial/m5/local-20261022/v01/original-evidence/m3-final-four-repairs-c-20261018/units/SU-000021.author-successor.json`完整notes及T0006/T0007/T0009；整文件与已全读当前SU21同hash，旧作者的修正责任保原。
- `data/editorial/m5/local-20261025/early-new16-29-31/original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU029.md`全文，只消费上述邻接中的名称/关系/说者限制；不声称本A读完33段SU29。
- 现行items.tsv的NOM-001997、forms.tsv的FORM-000254、name-analysis.tsv的NAME-000528、entities.tsv的ENT-0896完整行与四表表头；分别物理1994、253、529、800行。
- 0080 `final-20261013.producer.json#/item_records/164`完整记录及生产者顶层身份，包含六项审查、孙｜大柱、N2正字限度、原有效链和actual_uses边界；不是只读english_main。
- 同包 `final-20261013-adjudication/adjudication.json#/item_adjudications/164`完整原处分与顶层身份/范围；final-m2-20261015 C的 `/item_reviews/164`、A的 `/item_adjudications/164` 全记录及责任、状态、继承规则、overall_reason/counter_findings_disposition。
- final-m2-20261015和next-locals-20261025两个producer.reading的/original、/source_git_commit、/document/item_records/164以及完整final_binding_and_inheritance；后者另读current_producer_confirmation。两reader均指向已实读retained 20261013原项；不拉取整个旧Git文件、不复原build。next-locals只改NOM-000199，孙项属于279未变项。
- `M3-PROJECT.final-20261018/current18-P-C-A-bindings.json#/packages`中0080完整条目，保原P/C/A身份，不当新命名批准。

以上完整相对路径、SHA/bytes和各选择器记input-locks。旧英文命名的原URL、访问日期是继承历史证据；本次无外部访问，不宣称新查词源/真实发音。其余有效命名和背景通过适用原作者完整生产说明继承并核本片实际用法；没有新冲突就不重开全M1—M5。

AGENTS.md、translation-production、style-guide、taste-profile由同一canonical本人此前已完整阅读，本次56输入核同字节后继承本职规则；不冒新全文读，未开全continuation或别人的backlog。

## 有限核验及结论界限

56个必要直接文件的SHA和bytes全匹配；四域输出清单各3件匹配。另独立读原Pstdout首条thread.started原字节，77B / SHA DD53278EFB5118053B4C8D22392EB4E2D7E33DDF15EA9C71FBDCCEAB6B9E1A66；不依赖可变整日志。

14unit、452唯一有序源锚、452非空英语、14题、14完整unit notes、0段级notes，源unit hash与当前基底均核同。六个patch段锚为18P3/P13/P20、20P18、22P9、23P1；不新增patch。17P2 before准确，唯一指定句替换恰得完整after，单en撤回还原所有字段；该段实际critical hash为0ADBE4B8114CEB50FE0747FEA177684494E515A997160D91DB91055EDF470423，无patch。机械核验不是完整语义或无缺点保证。

本次没有调用Git；原P明示edb8cca逐文件比较与后继P16/17两Git比较保原责任，本A读取并核同现存领域字节。无候选全章副本、全局hash搜、旧build恢复、全库QA、正式翻译/源/表/状态/收据写入。只在指定A域以apply_patch写四件。

最终接受准确全片候选，17P2旧姓名附着必修已响应；16P8具体音色损失可接受而未新增返修。其余源疑、mandatory notes、未知符用途、人物声源/披露和数值张力不关闭。全卷及TR-META责任、跨片连续性仍在，不冒已读全卷或M6整体完成。本人确认精确输出后冻结，交根即停。
