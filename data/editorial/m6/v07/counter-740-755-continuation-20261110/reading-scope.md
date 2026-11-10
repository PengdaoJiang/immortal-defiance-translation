# V07 SU740–755：C 实际阅读范围

本人 `/root/advance_translation_m6/review_v07_740_755` 独立完成下列阅读。未派助手，未联系 P 或兄弟任务获取代读意见。父任务的范围说明和先前意见只是定位，不代本文实读。

## 当前文本

740:42；741:41；742:78；743:56；744:78；745:37；746:58；747:55；748:57；749:57；750:45；751:79；752:37；753:45；754:59；755:54。合计 16 单元、878 段，均亲读 critical 中文、基线英语与完整 P 候选。9 条改变后的整段而非仅差异已读，其余 869 段不是抽样。

全部 16 个中英章题已读，其中 749、750 均为空题；全部 16 条 unit.notes 路径和值已读；878 段逐一查看 notes 键存在性，实际全部缺键，无既有段注被漏读。两份 production-notes 全文分别分 1–130/131–149 行及 1–85/86–170 行读完，不将路径名当成注正文。

第一轮中 747–748 合并显示有截断，已另读 747P48–55、748P1–8 补齐。P changes/input 的首次合并输出亦有截断，已补 changes.json 第145–320行与 input-locks.json 第1–80行，余部已在初次输出实读。四件 P 原件均完整读过。

第二轮仅候选英语按 740–742、743–745、746–748、749–751、752–755 五组连续通读，878 段输出完整，非再次抽查9条。标题与 unit.notes 也随读。文学意见见 counter-review.md。

739P59–68、756P1–12 是唯一相邻中英接口，共22段。scoped_source 认证读取按整 source-unit 范围取得这18单元的容器片段，674209 bytes；只声明上述22接口段的亲读，不把接口余段计为阅读或批准。本片段数不含接口，不继承前853段读量。

## 原件实读

P output-locks.json 全文及其 outputs 三子件全文：producer-reading.md、changes.json、input-locks.json。前一724–739 A 的 output-locks.json、adjudication.md 和 installation-724-739-continuation-20261110.md 全文，用作已安装接口，不重开其853段正文。

四条源疑原链全部读：744 yigeng-dates 的 producer、dictionary-extracts、counter-review、adjudication；749 lightning-link 的 P/C/A；753 bright-eyes-and-evasion 的初P、P2、C、A；755 xia-address 的 P/C/A。共14件原链文件。正文与两 production-notes 全注联合判断；未访外部新网页或寻找英文版，历史文件内的原摘录与意见实际阅读不冒充重新访问原网站。

必要命名文化原件共10件，准确路径与身份见 input-locks.json 的 interfaces：

- 0079 cultural-20261022 producer.reading.json 的 item_records 28、39、40、76、77、87，各记录实质字段全读，排除庞大的 actual_uses；对应 C 的 item_reviews、A 的 item_adjudications 同六项完整读，另读其身份、范围和链字段。不把指向旧文件的说明算作旧原件已经亲读。
- remaining/P-n-item-choices.jsonl 的 NOM-000355、NOM-002698、NOM-002699、NOM-002974 四条完整原记录；remaining/adjudication.md 全文。旧 Nie 路线及旧限制性理由不复活为当前准则。
- wanglin representation.md 第55–82行；species decisions-inherited.md 第1–56行。
- cultural P-BZ-use-decisions.md 第1–23及114–122行；P-BL-producer.md 第208–232及290–304行。
- places 原 producer.md 第465–474行。所读场景用于本片 original body、古神、元气/元力/元神、化元、禁眼、逆修、雷界链条与小碎片例外；不声明读过这些文件的其他部分、全部 actual_uses 或整命名库。

规范：AGENTS.md、optimized-translation.md 全文，以及 combined-adjudication.md 末段含新稿统一契约。check_role_draft.py 第1–180行作为结构参考阅读并核准确工具身份，不作文学证据。mainline_bridge.py 和 scoped_source.py 的相关函数仅为源范围访问与局部核对的技术说明。

## 验证与写入界限

读时精确快照 7d5cc6f3391c9586d1a4d5e4c13b4b7de32f19f2，局部核对时 HEAD ecf756062542a73855baf30cff2d175c35d85168，依赖无漂移。核对55个非源文件共3239354 bytes（16正文、35接口/依赖、P根和三子件），不把全文件哈希核对算作全文亲读。源索引539241 bytes用于认证，两个source guard仅查Git身份。9条原before、after、源锚与目标段身份相符，内存中逆替换恢复全部16基线对象。

本任务只写自己的 counter-review.md、reading-scope.md、input-locks.json、output-locks.json。根的 author_confirmation 在三子件全文回读后由实际作者填实；首冻前仅一次自己的四件草稿结构检查，stdout不持久化另报告。结构检查实测文件数、bytes、秒数留在根中，不是接受或作者实读证明。无正文、源、旧锁、代码、Git/index或远端改动，无QA/prepare/native/cold/镜像/全库扫描/M7。
