# 实际阅读范围与顺序

C：/root/continue_m6_correction/review_v12_1881_1904
P：/root/continue_m6_correction/produce_v12_1881_1904
固定C快照：b3a9020a855438b16fe6fdc803fc55a89490a057；P原BASE：7878b6f94b35626b9747862fb8e66aeb7903a504。
仅 TR-V12:SU1881-1904，不是V12整卷声明。以下均为本人实际阅读，不将P的读量继承为C的读量。

## 两轮正文

第一轮逐章完整双语对照：1320个 critical 中文段及对应BASE英语；diplomatic差异、patch_ids和现载注释一并辨认。全部24个双语章题、完整unit.notes、44个完整segment.notes及1276处无notes键均读到。
第二轮在第一轮全部结束后，逐章连续读最终候选英语1320段，应用冻结P的25个完整after而非C改写；重新读英语章题、unit.notes和全部段注/缺键。这一轮用完整文本，不以diff或哈希代读。
表中每单位第一轮/第二轮读量相同，注位置为目标段序号。

| 单元 | 每轮段数 | 完整段注位置 | 无notes键 |
|---|---:|---|---:|
| SU-001881 | 51 | 1 | 50 |
| SU-001882 | 46 | 18, 22, 23, 29, 44 | 41 |
| SU-001883 | 46 | 无 | 46 |
| SU-001884 | 49 | 41 | 48 |
| SU-001885 | 60 | 29, 50 | 58 |
| SU-001886 | 53 | 38 | 52 |
| SU-001887 | 28 | 10 | 27 |
| SU-001888 | 53 | 无 | 53 |
| SU-001889 | 67 | 24, 42, 46, 55 | 63 |
| SU-001890 | 50 | 37 | 49 |
| SU-001891 | 43 | 39 | 42 |
| SU-001892 | 58 | 52 | 57 |
| SU-001893 | 60 | 4 | 59 |
| SU-001894 | 58 | 46 | 57 |
| SU-001895 | 53 | 29 | 52 |
| SU-001896 | 56 | 3, 33 | 54 |
| SU-001897 | 102 | 36, 66, 92 | 99 |
| SU-001898 | 54 | 7, 30, 51 | 51 |
| SU-001899 | 62 | 39, 43, 48 | 59 |
| SU-001900 | 53 | 8 | 52 |
| SU-001901 | 54 | 6, 11, 21 | 51 |
| SU-001902 | 52 | 1, 3, 29, 30 | 48 |
| SU-001903 | 55 | 42, 50 | 53 |
| SU-001904 | 57 | 25, 49 | 55 |

两轮总量不是2640个不同源段，而是相同1320段的双语轮及最终英语轮。被工具输出截断的材料在进入结论前另行补读；没有将被截部分计作已读。26个BASE目标文件及24个候选的精确身份比较只是定位，不能替代上述阅读。

## 必要接口

- SU1880 P50–60：11段双语及该单元双语题、完整unit.notes。P52名称不一致已单列。未声明阅读1880其余49段。
- SU1905 P1–8：8段双语及该单元双语题、完整unit.notes。与海龙出场、七成/全力及祖师力量接口连读。未声明阅读1905其余45段。
- 两接口合19段，不计入1320。reader为这两个单元加载有界整单位源范围不是本人全读这两章。

## 有效P与关键原件

有效P四件均完整读过：producer-reading.md、changes.json全部25项及完整before/after、input-locks.json全部、output-locks.json全部。身份见input-locks.json，P四件未改。首冻2026-11-11T17:28:50.957604+00:00不改写为本C时间。
1887原P/C/A三件完整亲读，对旧439字节载体与本次实际后继分别判断。1882 production-notes只读72–123完整Delivery02，另完整读1882-eight-joints-A.md；没有声称1882原P/C或整本production-notes读完。
命名材料读取当前有效selected records和必要原始item/candidates/selection及旧判边界。精确路径/文件身份通过冻结P input的/literary_evidence/N绑定，实际范围逐条列在本C input的literary_evidence_reading；不重复复制大型P清单。additional_literary_evidence另锁P清单未含的三件。

具体族：ORGANIZATIONS记录113；TITLES86；PLACES354；CULTURE11/47；ABILITIES17/24；OTHER93，所列当前P/C/A各selected record完整读过。OTHER原93、ABILITIES原17/24、TITLES原86的item/candidates/selection读取完整；PLACES原354完整读取。旧原判的具体段/行范围见C input；不是整个命名包全读或全书所有使用检查。
8条适用patch完整记录读过，作用于本片11段：1882P10/P24、1883P8/P44、1884P1、1887P22、1888P7、1889P59、1890P26、1891P27、1892P36。全球patch的全书出现次数为旧记录数据，不在本C重新检查。

## 指令及元数据

AGENTS.md、docs/editorial/translation-style-guide.md、docs/editorial/taste-profile.md完整读取并应用；写作通用skill不替代项目文学尺度。source读取经scoped_source.py及mainline_bridge.py，认证索引SHA256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca。全量历史源文件的SHA来自索引，不重算全源。元数据参考本仓当前combined_adjudication.py role/root/input helpers（含45–115行），不使用H目录legacy版，不运行整库QA。
移动工作树HEAD不冒充固定C输入。26个目标基底与冻结P基底逐一相等，因此既可保P原BASE7878…，也可明确C固定b3a9…；不通过改P BASE消除这一区别。

## 没有做的事

没有替读P先前1857–1880全链；没有读取P清单3–6及8–23各生产原件并冒称全读。读到unit.notes中的文件路径只是完整读该字段，不等于读完被引用文件。未复制全源、未做全库QA、未重验全部历史。未安装正文、分ID、commit、上传、prepare、native/cold；M7未启。
此目录只能产生四件。三子件最终写毕后须本人从盘上全读回，再以真实UTC首冻root；在root出现前仍明确未冻结。最终root只锁最终三子件，不追溯锁旧稿。范围外1880P52需后续窄P/C；本C25项支持不代替该工作。
