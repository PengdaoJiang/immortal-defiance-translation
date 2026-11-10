# SU436—451最终A：实际阅读与来源边界

实际阅读／裁决者：`/root/continue_m6_translation/adjudicate_v05_continuous_slice`。只负责本包，不安装。初始认证snapshot：`33e8785850903b5c0307438c2299ac8829b7732b`。

## 两轮正文与接口

第一轮从435P52—59接口起，依次完整阅读436—451每段critical中文与采用14个P after的候选英文，显示完整源unit header、英文题及全部target unit metadata；逐段显示完整segment notes或ABSENT。然后读452P1—8接口。第二轮单独依436—451连续显示并读完全部候选英文，最后单独读双侧16段英文接口。两轮都是本人文学阅读，非代码核数替代。

准确覆盖（每行依次为段数、中文底本原行锚、改段、保留数；行锚不是JSONL物理行）：

- SU436：62；28125—28186；无；62。Wan'er's Life-Soul。
- SU437：56；28190—28245；20、34、39、42、44；51。Seizing the Soul。
- SU438：53；28249—28301；34、36；51。Tuosen's Emissary。
- SU439：61；28305—28365；无；61。An Extraordinary Treasure。
- SU440：59；28369—28427；无；59。Red Butterfly。
- SU441：64；28431—28494；无；64。Vivid Red。
- SU442：72；28498—28569；40；71。Like a Butterfly。
- SU443：66；28573—28638；无；66。The Gathering。
- SU444：65；28642—28706；7、43；63。A Man of Iron and Stone。
- SU445：64；28710—28773；无；64。The Man in Golden Armor。
- SU446：54；28777—28830；无；54。Killing Intent。
- SU447：64；28834—28897；无；64。Ye Wuyou。
- SU448：60；28901—28960；27；59。The Scramble。
- SU449：70；28964—29033；7、14；68。The Vermilion Bird Inheritance。
- SU450：59；29037—29095；无；59。Fighting Qian Feng。
- SU451：66；29099—29164；61；65。Tuosen's Killing Intent。

合计16单元995段，14改／981肯定保留。现存3条segment notes为442P16、443P8、444P48，其他992段没有notes键，缺键不换空字符串。16个unit.notes指向的三份production-notes全文已读，包括436P5和438P11两条完整强制源注。题、unit notes、segment notes及所有非en字段不变。

435P52—59和452P1—8共16段，只作接口；两邻章的header和target metadata已读，未读完整两章正文，更未批准两章。scoped_source为认证字节范围取435—452共18个unit的存储数据及header，唯一范围总量733345 bytes；机械取得邻章其他记录不构成其文学阅读。critical总基准`B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`，外置index `../pinned-source-index-v2.json`539241 bytes，SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`。全源文件SHA取认证index及未变Git身份，不作新全源散列扫描。

## 有效P/C及必要旧权威

完整本人阅读P的output-locks、producer-reading、changes、input-locks，以及C的output-locks、counter-review、reading-scope、input-locks。P完整14段before/after、源锚、理由及16单元retained声明均读；C对14改和所有保留范围的判断、每项限制均读。所有旧作者阅读声明只属于各作者，未据它们填本人的读域。

下列原件准确身份由P input-locks的`/selected_inputs`原表引用，本包不镜像整链；每项也核对当前相同字节：

- 0—4：AGENTS、translation-production、style guide、taste profile、optimized-translation均全文。初次组合显示的production中段截断后来整件补读；taste尾部另补读。
- 5：scoped_source模块全文。6：mainline_bridge的Snapshot及支持定义；第一次读至110行，后来额外显示到prepare_existing_adjudication开头，不声称整模块阅读或运行prepare。7：judgment_references全文。
- 8：真实V05 volume-producer-dossier全文。9：volume-input-manifest的非files字段及436—451的16条files记录；另意外显示第一条files记录仅为元数据，不增加正文读域。不重验整个M5卷subject。
- 10—12：431—438、439—446、447—454三份production-notes完整；域外叙事提要是文档阅读，不冒作域外小说重读。
- 13—15：三组local A全文；只消费本片和必要入界实际依赖，既有P/C角色及原裁决责任照存，不递归全部旧史。
- 16—18：proposals-p2 line1、proposals-p3 line1、proposals line3与line8完整有效记录；不用已替换的436旧提案。
- 19：source-proposals.jsonl全部三条完整记录，含英文、全部强制note、语境、理由、限制。
- 20：six-local-carriers.md开头及第1、2节全文，完整448P21/P22与449P11、邻句和替代方案；后续四老等载体不在读域。
- 21—23：直接前A adjudication、output-locks和installation全文；无前片428—435全篇或深层P/C重读声明。
- 24—31：OTHER item8/63、PLACES item14/28/267、CULTURE item27、ABILITIES item1/4，四组命名view经read_judgment_view认证展开原件后，完整所选item_records及对应完整item_adjudications。PLACES item28一次显示的projection截断已完整补读。完整实际用途descriptor、文化竞争、反例、来源局限和披露条件包含在所读条目中；未另读全actual-use资产、整个族文件或远处源正文。原件可追至P `/current_naming_originals/0`—`/3`的准确身份和commit，不还原整个旧树。
- 32：PLACES原文学P完整行27、46、114。33：OTHER原literary完整行163、200。34：OTHER原usage完整行19、127。35：P-BL-producer第261—280行整节，尤其NOM-000301完整行270。36：abilities counter-item-review完整行8、11。

此外，完整读docs/workflow/combined-adjudication.md；combined_adjudication.py只读direct-edge／role／candidate输入验证及相关结构段，不执行。v03/adjudication-181-185-continuation-20261110仅为已实接协议先例：读根、reading-scope和input结构，未读其文学adjudication正文，不参与本片判断，不移用其作者确认。没有V04依赖。

## 核验与不混同

本人分别核对995个源段ID、target ID、顺序、原行锚、critical／diplomatic hash与unit源hash；14个before及after散列、完整before／源文本、pointer和锚；在内存仅替换14个en并确认非en字段完全相同。十旧完整载体与当前英文逐字核同，五条完整必注核同／核在，不借P/C布尔值。摘要中的437P44时序和449P58白光／血量差异在adjudication中独立处分，不重写旧锁或正确正文。

源码读取在已通过reject_legacy_pyc、确认全新外部pycache prefix不存在之后，以`python -B -X pycache_prefix=...`启动的认证进程中进行；一个前置H路径错误在Python启动前失败，另一次非tty进程正常EOF退出，随后保持tty认证进程。未删除缓存或改全局设置。当前HEAD即使因其他工作前进，只核选定输入身份，不重读同字节小说。

本包source/target及role身份是机械护栏；14改／981留是本人文学裁决。无助手、无同伴交换、无自动裁决、无现成英译对照、无完整续作历史页、无全书QA／冷构建／全源扫描。唯一写域为本目录四件，未安装、改正式正文／源／状态／receipt／Git／native／remote，未M7、分享发布、清退或效率试验。三子件完整读回后首次冻结；最终根另完整核读。
