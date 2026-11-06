# 本 C 的实际阅读范围

实际 task_id：`/root/m6_v03_counter_next_astra`；角色：TR-V03 的 SU132—139 独立 M6 C。所审 P：`01a1ae69-228b-7761-b831-2136b1a39834`。本件是阅读说明，不是另一个接受链、收据或正式 ID。

## 正文完整覆盖

| 单元 | 完整中文／候选英文段 | 段数 | 标题及全部 notes | 另行连续英语顺读 |
|---|---|---:|---|---|
| SU-000132 | P0001—P0053 / T0001—T0053 | 53 | 已读 | 已读 |
| SU-000133 | P0001—P0049 / T0001—T0049 | 49 | 已读 | 已读 |
| SU-000134 | P0001—P0046 / T0001—T0046 | 46 | 已读 | 已读 |
| SU-000135 | P0001—P0045 / T0001—T0045 | 45 | 已读 | 已读 |
| SU-000136 | P0001—P0046 / T0001—T0046 | 46 | 已读 | 已读 |
| SU-000137 | P0001—P0049 / T0001—T0049 | 49 | 已读 | 已读 |
| SU-000138 | P0001—P0045 / T0001—T0045 | 45 | 已读 | 已读 |
| SU-000139 | P0001—P0047 / T0001—T0047 | 47 | 已读 | 已读 |

合计 380 个唯一稳定源段、380 个对应 target segment、8 个题名；不是只读六个改段。中文由 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 按 paragraph_id 提取 `zh_critical`；source_line 未当作 JSONL 行号。题名与单元 hash 取同域 `source-units-8E0A7047DCB2.jsonl`。英文由锁定基底加六条 exact after 在内存组合；其余字段不动，没有存全文镜像。

全部双语读完后，再按132→139连续读取候选英语：132—135一组、136—139一组，所有段按原顺序，没有跳过未改段。六项在完整场景中比较；139P33的保留意见见 counter-review，不借连续顺读完成声称整候选通过。

## 必要邻读及定向前情

- SU131：P0001—P0048全部48段中英、题名与完整 unit notes；用于交易、卫三猜测及131末→132首接话。不是新审生产范围，不计380。
- SU140：P0001—P0005五段中英、题名和完整 unit notes；用于139距离弱点→两炷香耗半、再退十丈、认输、汇力回流。不计380，不批准140。第一次邻读截取的下标错误曾多输出140段落并在输出中段截断；随后已纠正范围重新完整读P1—5。意外显示和截断部分未用于本片判断，不登记为140全章审读或批准。
- SU130：仅中文P0005—P0011、P0020—P0024、P0035—P0039、P0081—P0086，共23完整段；用于133P2冰焰消融对象。未读130英文，不计本片，不重裁130三喻。

有意完成的中文正文阅读共456段，其中433段有本 C 中英对读（380+48+5），23段中文定向前情。这个数字不包括解析文件时经过的其他记录、意外输出或其他人的阅读。

## 必要有效链的实读

完整读取根 AGENTS、translation-production、translation-style-guide、taste-profile；未读全续作执行入口或其他角色 backlog。当前派工所给 M6 本机授权、仅到M6及根唯一派工／正式写入边界适用。

完整读取本次 P 四件；M5 卷 registration 和完整 dossier；`v03-126-134/production-notes.md`、`v03-135-141/production-notes.md` 与132/137留域原作者 production notes、input locks。一次合并输出中 production-notes 的少量截断已用原文窄段补读；没有以截断代完整阅读。

两局部链：

1. `data/editorial/m5/local-20261028/v03-126-134/local-issues-02/`：producer.md、counter-review.md、adjudication.md全文；proposals.jsonl只消费V03-P10—P13四记录的全部元数据／理由／限制及完整载体。27载体行=23唯一段；载体 source_zh/target_en与本 C 已全文读的133/134完全相同，采用显式等文比对后引用原件，不重复展开全链副本。P06—P09不作为本片重新研究范围；旧C/A全文含其处分不等于本次重签它们。
2. `data/editorial/m5/local-20261028/v03-135-141/local-issues-01/`：P、proposals、P2 revision、P2 proposals、final C、final A全文；有效组合明确为Chen Hai原两载体加Five Strongmen Peak后继四载体，六段当前正文逐字核同。旧Wuding理由已撤回，不作有效依据。

命名只按指定局部必要边读取：

- 0079当前P reading接口的NOM-002821；对应当前C/A完整条目；remaining旧A的L23；Git `242df26b1efe6139c420bf3d34b7f1e602ccaccb` 所锁actual-use-current的L1679/L1680完整current_projection.payload（139P16/P17）。
- TECHNIQUES当前P reading接口的NOM-000247、NOM-000264；对应当前C/A完整条目；dispositions.tsv L22/L23完整行；NOM-000264原件指针实际解到 `TECHNIQUES.final-20261013.producer.json /item_records/21/exact_current_projection/item`。n2字段在这些当前条目为null，不把它包装成新外部对应研究。
- 0078当前P的NOM-001836及其对应当前C/A完整条目、representation旧A的L11/L13；同一Git242 revision下actual-use-current的L143/L144/L146/L147/L164完整current_projection.payload（136P32/P34/P37、138P4）。包含实际短语、声源、披露和非稳定贬称限制，不只读取词头。

上述完整原件路径、字节和hash，以及选择指针、行号与Git reader，逐项列在input-locks。旧锁内部build或其他历史引用仅保来源；未全局按hash寻址、复活build或递归取全旧史。未查外部英译／平台目录，未作网络研究。

## 窄机械核查与文学判断分开

独立核同本次P三输出及output-lock自身；核同47个实际必要当前文件；10份131—140目标均直接与指定edb8cca Git blob逐字节相等。另直接读取并核同两个Git242实际用法blob，总7所选行。不把这些hash数量当文学全读证明。

候选窄核为8文件、380唯一源锚和同序target、6个唯一exact before/after、8单元源hash相合；所有英文非空，所有段均只有target_segment_id/source_paragraph_ids/en三个字段，无segment附注遗漏。P10—P13的27行／23唯一段及另一局部链的6有效载体与当前全文核同。没有调用全库QA、stage freeze或自行升级台账；P已记录的pipeline窄验证不冒本C再次运行。

全局canonical表、源全文及其他命名包未被重新文学阅读或接受。唯一新必修建议是139P33受震者指代；其余既裁未知与限制见counter-review。没有新源／命名依赖hold，没有把SU128P35另片返修纳入本片。

本人已完整核读本件与counter-review、input-locks并确认其精确内容；三件由同域output-locks冻结。无正式收据分配，无P/A代签，无整卷接受。
