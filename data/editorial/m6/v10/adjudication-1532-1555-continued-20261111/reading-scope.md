# 独立 A 实际阅读域

实际 A：/root/continue_m6_correction/adjudicate_v10_1532_1555。
context_policy = full-context。固定派发 e7a8f187edf3854e06224162344c16ca074c81d7；准确 BASE 180ba09a36aa20cca428b02ded199bba97847f38。

## 接受范围和本人读量分开

接受范围只为 V10 SU1532–1555，24单元1364段。本人实际完成：

1. 全1364段逐段完整 critical 中文、准确 BASE 英文与当前28条替换后的最终候选英文对读。保留1336段也逐段审，不是只看修改处。
2. 另起一轮连续读完整1364段最终候选英语，包含 Greedy Wolf 后继字节；该轮现已完成，之后没有改候选。未把双语轮算成两个源段，也未由代码核对代读英语。
3. 全24双语章题、24完整 unit.notes、20完整 segment.notes，逐一核1344缺键与0空串。全部标题/注/缺键不改。
4. 相邻接口：1531 P44–53十段，1556 P1–14十四段，均完整双语读。两接口的双语题与完整 unit.notes 已读；1556 P12的整注另读，其余13缺键。1531十段均缺键；附带读了P43整注但未读P43段文，不增计双语段。

各单元全读段数：1532 52；1533 57；1534 66；1535 61；1536 54；1537 47；1538 58；1539 55；1540 58；1541 56；1542 60；1543 56；1544 53；1545 58；1546 50；1547 54；1548 54；1549 61；1550 59；1551 56；1552 60；1553 57；1554 61；1555 61。合计1364。每单元整注位置和其余缺键数见 input-locks.json。

源经 repo/scripts/optimized_translation/scoped_source.py 与 mainline_bridge.py 的 Snapshot 读取。H 的 pinned-source-index-v2.json 为539241 B、SHA256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca；source-container bytes/hash是索引元数据，不是重新通读或重hash80MB源。实际取了1531–1556的认证单元区间，范围访问粒度不等于接口全章阅读。未用H legacy脚本。

## 当前两角色与历史责任

当前 P 目录 read-1532-1555-followup-greedy-wolf-20261111：根和三个子件全部实读。changes.json顶层及28个完整记录的before/after、完整源、源ID/hash/patch、nested BASE、note presence和理由均完整读，未以28个词头代替载体。input-locks.json整件完整读。

当前 C 目录 counter-1532-1555-final-followup-20261111：根、counter-review、reading-scope、input-locks整件完整读。它是唯一最终C，不与旧checkpoint并列成两个完成C。

原 P read-1532-1555-continued-20261111：完整根和producer-reading已读；旧delta顶层与原索引7完整记录已读，其余27条与当前已完整读记录逐对象字节相等。旧input97KB只读选定的scope/source/access/base/reading-unit/dependency/naming元数据，不冒全文读回。

原 C counter-1532-1555-continued-20261111：根、counter-review、reading-scope全文读；旧input47KB只取必要身份和读域元数据，不冒全文。其first_freeze_at仍null，新P引用该检查点不使它倒成正式冻C。

原 P 的1364/1364轮和新P15/15属于P；C原1364/1364和新15/15属于同一C。两方原轮1541P39含Tanlang，新Greedy Wolf只在各自窄补读中出现，不能倒写成早先已读新字节。A自身完整新1364/1364另负责任。原P0079的P项范围51/52/87与其C/A字段51/52/87/76/77不合并；WANGLIN10的P限定也不扩大。旧原件不重构。

## 实际必要旧原件

- AGENTS、taste-profile和translation-style-guide均全文读。
- 当前命名：PLACES71/106、0079 51/52/87、ARTIFACTS115、ABILITIES24/25、OTHER28/93、PERSONS18、WANGLIN7/10。本人读所选P的实质设计、词项/选项/N2–N4/有效继承和对应完整C/A项；不读全部actual_uses/actual_use_decisions/all_use_decisions数组，不冒全包。PLACES引用的原71/106及OTHER93的原词项按明确固定Git实际展开；候选比较项的未展开原件指针不算已读全文。
- 雷/雨原W两处完整行与上下文、地理A适用段及1537我彼后继原P/C讨论，Dao Fruit原行，真假/杀戮和生死/因果原行及当前后继，旧WANGLIN A全文、旧PERSONS A全文与贪狼准确P/C行及指定评论段均实际读。各路径、行段和字节锁逐件列在input。引用到更早原作者自己的源读量不转记本人。
- 四象原P/C/P2/C2/最终A全部全文读，留存C研究全文读。旧P2的来源撤回及本地动物/战将/帝号/器物边界实质消费。
- 归墟原P/C/A全文与研究全文读。1554姓名反转P、文化材料P、理由补正、两C和八载体A全部全文读，两研究全文读。Peng原P/C/A及两研究全文读。没有将它们引用的所有更早命名链递归展开，也没有把旧网页访问署为本A新访问。
- M5生产说明只实际读必要选段：1537的37/39行，1540–1547的25/35–36行，1548–1555的指定原判闭合段；1532路径勘误全文。它们不是本A全十篇M5生产记录重读。unit.notes字段虽完整读，也不等所指各文件全部打开。
- 三处全局源疑只全文读问题元数据；未读范围外源章。源疑未决不影响本片当前可接受英语，也未被本A解除。

## 技术观察与未执行事项

所读当前combined_adjudication实现仅用于根、direct_P_C_inputs、target_bases、nested delta等格式理解，不是文学依据，不锁整scripts树。未执行其prepare/QA/admission。没有native、cold、全库校验、全源重hash、全历史回放、镜像候选全文或改源。

写件前工作树HEAD已推进，A仍绑定派发e7a8f和原BASE；只对24目标、2接口及所选实际输入做有限身份核同，结果未漂移。具体观察HEAD记在input，不称自己检查过其他新提交。

三份最终子件须由本人完整读回后才取真实UTC写首冻root；随后本人再读完整root。最终handoff报告四件实际bytes/SHA。输入锁和计算身份不能替代这一步阅读。只新增四件，未安装、commit、upload、写ID或启M7；父是唯一正式出口。
