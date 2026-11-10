# 本人实读范围、身份与成本

C：`/root/advance_translation_m6/review_v09_1211_1226`。P：`/root/advance_translation_m6/produce_v09_1211_1226`。本件记录本人这一轮，不移用P或旧作者的第一人称。

## 完整实读

先读AGENTS与combined-adjudication当前规范，并读taste-profile、translation-style-guide。P根与其producer-reading.md、changes.json、input-locks.json四件全文实读。初次长输出有截断，已按缺口补读；截断显示本身不算完成。

逐单元853段generated critical中文/current英文全读，七处另读完整after并放回场景。之后另一轮仅沿最终候选英语顺序从1211读到1226，853段全部完整显示并实读，不用双语首轮或七段抽读替代。第二轮没有再自称全读源文或注。

单元段数依序为54、56、62、52、52、50、46、51、64、53、44、63、45、54、51、56，合853。每一单元的题、完整unit.notes都已实读；每段notes如存在则读完整字符串，缺键则辨明缺席。计16题、16完整unit.notes、24非空段注、829缺键，无新增空注替代缺键。

接口仅1210P40–51的12段、1227P1–8的8段，均完整双语、另读各题与unit.notes；20段皆无段注。物理读取邻章完整JSON和对应索引整单元范围，不等于个人实读邻章其余内容或给邻章批准。

首轮1210–1212合并显示中1211P35至1212P6部分被截断，随后把这一范围完整补读。其余853段覆盖不以脚本打印数量自动宣布；本人在完整输出上作判断。

## 必要原件

input-locks.json的41项current_necessary_originals逐项read_scope是本人实际范围：完整规则/风格四件，前段A与根两件，完整M5生产说明/R3四件，源疑实际P/C/A原件16件，必要命名原件15件。JSON容器读取/核hash不等于整包文学实读。

- 源疑16件：1211 P2/C2/A；1212 P/P2/C2/A；1216 P/P2/C2/A；1222–1223 P-r2/P2/C/C2/A。未读早期额外P1/C1不因这些原件的引用算已读。
- WANGLIN当前P/C/A的第1条完整记录，含P actual_uses、C/A完整继承载荷；旧王林A全文。空用途索引不证明没有用途，旧build引用不复活。
- PERSONS原P第7条的文学字段、完整选择/备选/限制/actual_uses元数据；当前A第7条；旧人物A全文；current-decisions14–19行含第17整行。未读整个PERSONS包或它的全体用途。
- 0079原P第35条同样完整文学字段，309个纯source-key hash不冒充逐处读用途；当前A第35条。净涅文化转用主题域P/C/A三份全文已读，未重新访问DILA、SEP或声称读其原作者没读过的部分。
- CULTURE原P第76条文学字段和actual_uses元数据，旧final P第76条完整记录，当前A第76条。旧文化A只1–60行、P-BL只12–21行。未重读文化206项证据或整包用途。
- 三个当前producer.reading.json在P输入锁中作为定位背景出现；本 C 直接取指定历史原P，不另把这三个派生整容器计入本人实读原件或复制落盘。

精确历史Git版本为340d9c4e502b9ae3a60f0f9593f50b4d82941674。只取指定PERSONS/0079/CULTURE三原容器各一次于内存，分别3,574,418、2,480,558、2,525,413 bytes，取回/核验/选条耗时约0.142、0.043、0.129秒；仅上述条目进入文学实读。没有checkout旧树、恢复build或另存镜像。

同一指定版本的0079 actual-use-current.jsonl原容器52,492,847 bytes仅取一次，内存取回、核验并分行耗时0.6251827739179134秒。本人只完整实读7484（1215P5，5926 bytes含换行，SHA-256 004d1de9e84c96c7b321a326d5b3fa60538c10dfe618e71bac1cbb7818ced8a7）及7487（1215P32，5867 bytes含换行，SHA-256 32e61d58be21ebfab391f6ef9257b0cbb6547bec30e446ab0f375f757d1c92bc），合11,793 bytes。其raw provenance、完整exact_use_record、旧候选reader状态、完整当前use policy、current_producer_successor、name binding、派生与优先级均读，不只词头；其余原容器未文学实读。不隐去为了两条而取52.49MB容器的成本。

## 身份核对与成本界线

派工HEAD为9ae478e0178411de12a9ce16afe3adedc983d7ee，P基底为1de2677ebd0f6f15c12b29ba70d2b5ba9ef5f3f0。本轮后续核对观察到HEAD已推进到31ec24dcbbeed70a2a506ec8aff42874aea29881；18个目标/接口Git blob与P相同，P四件及41必要当前原件的字节/hash亦与P锁相同，非本C修改。记录这一并行前进，不因此重复旧文学链。

生成本C输入锁时HEAD再进至a809555d42947aba012ea47512346bc03c4b8112；16目标字节/hash再次逐项相同。七项路径、完整before、source IDs、target IDs与presence/op均在内存核对，逆回七个值可还原全部16基底对象，耗时0.006839344976469874秒。这只是定点身份/保留检查，不是pipeline QA。

source index只使用`../pinned-source-index-v2.json`的固定539241 bytes及SHA-256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca。18个选中unit/paragraph范围与索引逐项相等，读取时各范围hash已核。源整文件身份来自固定索引、文件大小与Git blob元数据，未全源hash/整blob读取；patches和仙逆基线只核Git身份。

去重的直接输入体量：P四件79,767 bytes；16目标306,869 bytes；两接口36,719 bytes；41当前必要原件容器合3,710,613 bytes；固定索引539,241 bytes；选中的源范围683,798 bytes；四个历史Git容器合61,073,236 bytes。容器体量不是个人全文实读数量。重复显示、补读、元数据和零散小文件重读的累计I/O未全程计量，不将去重总数冒充总I/O或认知计时。

身份检查曾在已核完P/目标/41原件/索引后，对无bytes字段的source_guard条目错误取bytes而KeyError退出；随后只补核guard Git身份。该脚本错误不是P缺陷或文学阻断，不需要重读任何大历史容器。

内存保留检查的首次尝试误取segment_id字段，在输出文件写入前停止；改用实际target_segment_id后才完成上述检查和输入锁。两次都是本C读取脚本字段错误，没有改P或目标，也不计作文学返修。

所有Python都用-B和此前不存在的独有/tmp pycache_prefix；普通读取/组装仅stdlib。没有删除缓存，没有全库QA、native、cold、rebuild、prepare、P checker、镜像或上传。唯一可选shape check限本C四自件，若运行，其精确read_bytes/耗时及结果随最后交接报告；不读依赖、不替文学审理。

## 未读与交接边界

1190 nirvana旧build P/C/A未取回、未读，沿前A明确界线保留；没有全局按hash找链。1195–1210 A全文和根已读，但不重新冒签该前段所有正文。源疑与命名继承中的其他旧树、全用途库、外部文章及其未返回页段皆没有因引用自动算作本人阅读。没有既有英文小说或平台目录输入。

全853段推荐只在七个P后继加846保留段这一候选中成立，所有24整段注和16整unit.notes不可拆。三件自子件完成后由本人完整读回，再首冻output-locks；冻结后不改写旧锁。最终A、正式接收及安装不属于本C权限。
