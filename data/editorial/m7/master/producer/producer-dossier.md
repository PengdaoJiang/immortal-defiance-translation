# M7 MASTER 独立生产：完整本地母版，而非复用 QA 签名

producer_task_id: /root/prepare_master_p
stage: M7
scope_id: MASTER
role: producer
context_policy: full-context
subject_sha256: FFB853EB51DFC72039579D0FF2EC1EC51172C3B5CAD177A07B306F3C2AF3C9B3
input_manifest: data/editorial/m7/master/producer/input-manifest.json
input_sha256: ACA37CE784968CC01D0011F1F6C5180B84786380AF1DA501DB4DF8FA6A1341BA

**我提议将本件锁定的准确本地整书母版送独立 MASTER C/A 接收。新增必修 0，未闭合 hold 0。** 这是新的 MASTER 生产判断，不是最终 QA 的另一份签名，不是本人已接受 M7。本人来自本次 collaboration 的真实 canonical task name，没有参与该最终 QA 的 P/C/A，也不借用其身份、产物或收据。

唯一控制为同域 `book-master-approval.json`，严格沿正式 book-master-approval 形状，status 为 in-review，三个 receipt 字段均为 null。其独立 governed subject 如上，与已批准 QA 的 F974FE575851EC1262FA91894DB0B8274ADFC11AA3CFCEC73C3C32EC86DE2258 不同。之后仅可由唯一正式出口依真实独立 C/A 填治理字段及状态；控制 notes 内的准确母版、reader、QA、继承条件和交付限度不能顺手修改。本文不分配收据，不代 C 或 A。

## 1. 接收的对象、既成状态和本人的新检查

当前 HEAD 是 eb244ae9c47a297dfa4ac1695c1503001430b7bf。正式 final-qa.json 确为 3103 B / 150DF6A34F0DF7ECC882A72893EA4FBE8A0F8C239FFFD7635336A584F13CDC7C，status=approved，真实链为 RCP-20261114-0013、0014、0015。三人分别为 /root/prepare_final_qa_p、/root/review_final_qa_astra、/root/adjudicate_final_qa。接受的是它们已经完成的六项，不把旧报告中当时的 not-started 改写成当时已接收。

我完整读了 QA P/C/A 的三个判断、实际六项控制、A 逐项处分与机证、真实初次阻断和 reader 后继补验、正式接收记录；核了三根与全部被选输出。完整读七份有效选注 A（V09 只用 job-02）和两组正文最终 A，承接其有界决定，不从“approved”一个标签猜出其内容。亲读当前 canonical 的十二个完整中英记录：216T38/T43、920T33、1740T34/T35、1761T49、1927-H、1997T49、2065T22、2073T29/T34、2074T1。前一次控制台默认 GBK 显示失败后已用明确 UTF-8 重读，未把乱码当源字节损坏。

自己的完整实测于 2026-11-14 05:19:02–05:20:21 UTC 完成，准确记录在 machine-evidence.json。108 个去重直接引用在运行前后核 bytes/SHA；这不是108篇文学通读，更不是完整历史原件总数。原 prepare_current 实际验证当前完整源、译、metadata、issues、既准 M6 及两条真实 M7 局部链。现有 canonical reader 在内存新生成三件并与实际递归文件集合和各件字节比较，**原正式 QA validator 真正返回 valid=true、complete=true、receipt_chain_accepted=true、6/6、errors=[]**。我没有手填这个“complete”，也没有运行旧 master 写入命令。

源 critical 为 B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0；当前 M7 snapshot 为 9140D45C3BAE345CA67331DBB1DCAA0E275A011364C59B9E675ED9E5DB01A809；含 issue ledger 的当前树为 E0866A03C0C2A0D05F356B9941333A765D87A7F5189E8684DA1DA3DB7CF024A5。固定 M6 树 CDE20DE6CADB2283C6C0F0F3B9BDDCB7A6596353AB6301F4D88BB0094A1C05D6 只作为继承基底。三种摘要不互换；selection、checksum、issues、正式 QA 及 reader 单独锁入本人的新输入清单。

## 2. 本地母版的完整性与真正可用的组合

| 准确规范件 | 字节 | SHA256 |
| --- | ---: | --- |
| build/master/immortal-defiance.en.txt | 23459597 | E9B51A902A715F2CA5876AD289FDD8B055BF10159A62347868E085DE32A4A575 |
| build/master/immortal-defiance.bilingual.jsonl | 58068566 | 0D0CD35EABE17980792C2AB13037E5431423479A6A5239EB2B0371E755710263 |
| build/master/manifest.json | 697 | 02DD03734C9DC46981492FBE3343F6EC26DC910AEFD96E9B178F2E9F10112726 |

三件之外无其他 master 成员。checksum 原件为970 B / E44CD74E8870FF657C3A1C64A471DF0DDD878891A81852ECED18DF686AF9B5C1；清单树摘要为71B50C4E807DB3C43EBC0B6108DAAA6648D00BE81D4503681C0A813DA3BE1132。reader 为 scripts/read_master_chapter.py / 9864C66A4411D1657D46DBA48743EA96E5DFB0477F6686168DB7E904FA19B865，共用注解与样式脚本也有准确输入锁。

2079单元、120697正文段、23 metadata 均完整；实际 JSONL 有23 metadata、2079章题、120697正文，共122799个不同目标记录。数量与原完整验证一致，未用缺省覆盖标签填空。三件各有职责：TXT 给连续文字，JSONL 保稳定锚、源对照、注与样式载体，manifest 给它们的明确身份。母版可用性的判断及本控制约束的是这组准确规范件与所锁 reader 的共同使用，不宣称单独 TXT 或一张 HTML 自动具备全部样式、跨章注身和原件查询功能。

现有完整接受链上的未改正文继续成立。仅三个 en 后值来自两个独立局部链，不是新的两卷 M6：920T33 先有可听裂响再见裂隙；1761T49 是四门争取退避时间且她已在千丈之外，不是单一千丈路程；1740T34 在省略号前明确说 die，接到T35对师尊的 you will die，两个条件及未具名者仍分别成立。我对真实成品核其落实，不另拟第三稿、补名称或改回旧值。

## 3. 对七组选注决定的完整承接

正式 selection 为734356 B / BE78B08112F0E8FCBE095765F452F1B530BF780412AEB3799F2F6217307DCEA5。七组现行 A 的完整 dispositions 与必要原件由本输入精确选定；QA P/C 的实际全组合核等及 A 的明确接受仍是全表落实的责任，不在 MASTER 再虚称完成第三次或第四次全表文学裁决。625 segments、1054 placements 与1640默认外注印次不同，不能以数字相减判漏注或任意合并。

- **V01–V05与META：**438只取724 B完整后继；360/365保双入口共文。369到374T18、436到1908T18的具体释放界线不能换成较早章末。405的真实整注强调保留，不把小说整体按Markdown解释。216四个书名跨度保持，其外叙述、标点与交易口吻仍正体；META23项不新增制作说明或权利声明。
- **V06–V08：**有序parts在完整原注之后依次接补文，完整中文/混合原件的主动层不是读者英语的替身。643T63、874T57、1122T68三个释放点沿实际发生。九静默原锚只免首次提示，不删除后注、索引或979原件，不以同SHA跨场删注。
- **V09：**采用job-02完整唯一组合及one-name准确后继，不回写M6原notes。1297只到2056T30、1376只到2055T31，不换为2079或笼统书末。1339两个原锚留全注入口，T25后共印一次，不删任一原字段。名称主体、声源与身份争议不由接收消除。
- **V10：**1494三诵、1561两观和1563共用按各自owner与释放点，不因主题近似混为一注。1561读完T52才让实物依据落定；1563读完T52才写离去。物理carrier行不再增印；相同文字在另一场景仍各负其责。
- **V11：**232随段与6章末的原决定都保留；1649 P55只能承P54的所有权，不能将P55注册成另一独注。缺键关系依完整段序与原注可查成立，不默许孤段自足。1740正文只由另一真实正文链负责，本次不让选注决定越权代签。
- **V12：**427位置内的两题、1816/1913两个完整后继、三随段和1948到1949T23的跨章点全留。1927题注所解释的空缺不提前改成space；章头可主动早查而默认不展注身。各段缺键与共同注的既有先后条件不因MASTER接收变成取消注的许可。
- **V13：**1997错误字数注及入口撤下，零替注；2065T22完整232 B后继在原段后，不能采已被替代的章末提议。四份完整后值各在已准章末，一注不吞另一注；末尾声音、来人、反复之词不另猜身份。三处源疑各保完整en联合且不再外印第二注。

尤其2073T29仍只说声响的潜能，不制造犯人在场或死亡；2073T34的unclear标志、原短语、推测与未定地域限制一起可读；2074T1的幽哭与哀感不反证凄后应补哪字。原注不是可在“清洁母版”时剥离的编辑垃圾。公开说明让读者看见取舍，并不使取读成为中文唯一答案。

## 4. 真实 QA 缺陷的关闭与本人的有界反证检查

旧reader虽在章末放了完整注与返回链接，却没有原锚主动入口，lookup还拒绝。这一真实失败违反已裁可查条件；checksum相同或台账无high都不足以抹去它。最终QA在首冻前以真正reader-only后继关闭问题，初失败和旧render操作记录仍保历史，不重签成新代码证言。已准QA的全量责任包括2079章/23metadata、477章末入口、377延后查询、26完整original、九静默锚及精确负例；这些不冒称我本次逐一重跑的数量。

我的新增有界检查实际渲染34个接口章和metadata；对360/365双入口、436、1297、1339双入口、1376、1649P54、1681P51、1927题、1948P54共11个原锚，以完整规范流作真实查询并逐个拒绝wrong digest。另核1649、1681、1927的正文前部没有章末注身，原锚命令及真实后段条目在；三源疑en与正式段全等，没有第二外注。四个italic实际为带精确范围的i元素，405整注实际有strong，1997无外注而2065现有新注。它们针对MASTER组合的危险接口，不替代QA的全量履责。

我亲看两张已冻结PNG：四书名图确可分斜体与正体，1927首页有中性章末链接、明确spoilers提示且没有题义注身。没有新捕全书图，没有逐点击所有链接，也没有把空白旧fragment图当成功。视觉边界仍是这两幅有限见证，未认证全设备、字体、无障碍、任意分页或单章孤立分发。原件查询依准确完整流和所锁reader；单独带走HTML不能因此声称随附全书的跨章材料。

## 5. 原件、失败记录与正式接收边界

本次第一次自有脚本在源/当前批准、三件重建及11个原锚查询完成后，误要求样式用em元素，因正式renderer实际正确使用i data-start而停止。这是我自己的未冻断言错误，不是母版失败；读准确样式脚本和HTML后只修自己的断言，第二次完整运行成功。test-attempts.json保留这次未完成及控制台编码失败，没有把二者写成从未发生。我的检查没有改正式reader来迎合测试。

本人的清单直接绑定当前source/snapshot、reader-notes、checksum、issues、正式已准QA、阅读器和全部三规范件。已准QA原输入里的旧receipt registry是其历史输入，当前新清单选本次真实registry；后来经授权的MASTER收据追加不是重签旧QA，也不使历史输入变成现行整库断言。锁里保留当前真正需要的领域原件，不建立整条历史树的复制镜像或新的生命周期登记处。

现在正式 book-master-approval 仍not-started，原validator返回complete=false且无错误；它与本P的in-review候选各有所在。只有独立C读本确切锁、独立A处分完整P/C后，唯一正式出口才能用三条新的真实M7/MASTER收据及原有事务安装，完成门锁和真实M7计算。不能复用QA的三个输出或收据，不能从本P自签passed推出已接受，也不能跳过接收事务的当前输入漂移检查。

我已完成本P的明确接收提议。完整既准M6覆盖、旧外证、研究与命名的实际阅读仍属于其原作者，本次没有再次双语通读全书、访问既有英译、启动native/admission/replay或做Git操作。所有写入止于本producer域。这里不授公共出版、上传、分发或把尚未验证的新格式当成同一母版的权限。首次冻结后，本件的正文与控制不再原地改写。
