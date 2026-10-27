# 计都既裁中文回代：最小受控后继方案（只读）

准备者 `/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol/xhigh。依据当前代码 `5C9F6B5622510A5EFE3111EC9DD337F8C11A672A715F03472EBC4D84FBC76DD1`。**现无可直接执行且保留全部既有接受合同的零改动入口。** 建议扩展现有 M2 v2 repair 事务的严格 accepted-successor 分支，再用现有 M3 successor 恢复；不新建工作流、接受层或全18包文学重审。本文是实现建议，不是安装指令、候选批准或新接受。

## 实际依据与准确修复边界

- 当前 M2 snapshot `data/editorial/m2-chinese-nomenclature-snapshot.json` raw **`4D4DC08565F74F1E07C38214E16FADFD005F968DC0DD60CC5DE67DEEF9DD5418`**，captured；PROJECT链7004→7005→7006，中文投影 `4A03BAC55B9A15BEF702AAFE49FC6C35BE1CE98300937D24DC2FFAB03E81BC48`。M0–M4正式接受尚未改变。
- 现行 screening 文件 SHA **`2627A97D64541BDCAA59F17388C73E2A29B94923A40E88F25859237C9098888E`**：准确 **`/dispositions/482` = M2-SCREEN-M391-0017**，原P/C/A及限义完整明确；该 member 的 `name_analysis_ids=[]`。`/dispositions/564` = M391-0099 对应1445，亦未列NAME。因此不能把修NAME自动说成必须重写该组旧裁或旧 member hash；仍须对新候选证明全部继承记录真实不变。
- 原 P `r1-20261004-items-1101-2200-external-screening.producer.md:40,737–738`；C `r1-20261004-middle-remaining-positive.counter-review.md:145,178,267`；A `r1-20261004-middle-remaining-positive.adjudication.md:27` 已有准确结论。其真实作者、字节和全部适用限制保留。新A `screening-1726-adjudication.md` **第100–108行**，SHA `15061E6B752167BA3BEC82B600AC86CF4A697AD801E18A75AE75B039BAC2ABE8`，明确这是既裁漏接，不是新族属研究。
- 当前 `items.tsv` 的1444/1445 notes确有旧属称/率团推断；`NAME-001275.literal_elements`仍带旧属称，`NAME-001276`本身不需改。准确 after 文字及实际镜像由原责任链/唯一出口冻结，本通道不代写。
- `nomenclature_item_subject_sha256`（5664）把 **items.notes** 纳入 M2/M3逐项 subject；M2还纳入NAME中文字段/notes。全局中文投影（9928–10061）确实含 `literal_elements`，但items.notes不在该全局items字段表。故“只改notes所以无需处理M2逐项依赖”也不成立。

## 已核现有接口限制

| 现函数 | 实际限制及可复用部分 |
|---|---|
| `assemble_m2_repair`（17103）→ `_assemble_m2_external_repair`（8213） | v2直接分派，不必走v1完整性A。现分支却只容旧M2 lifecycle、要求M2/M3 gate false及正式stale M2与prior raw完全相等；当前accepted前态不能直接用。可复用其中文QA、新PROJECT验证、snapshot/gate组装、dry-run和 `_atomic_replace_file_set`。 |
| `validate_m2_external_screening`（7871） | prior允许 **captured或stale**，须准确hash命名的 `data/editorial/history/m2-chinese-nomenclature-snapshot-{sha}.json`。新后继可直接锁旧captured的4D4…原件，不应凭空写stale伪前态。 |
| `_m2_external_accepted_name_view`（7237） | 只在正式accepted M2链上，凭原P→input/output locks取原NAME字节；除英文三字段及review receipt外的所有中文字段须相同。因此默认必须继续拒绝未裁中文漂移，不能全局加中文豁免。 |
| `_m2_external_english_permission`（7137）、`validate_nomenclature`（8440–8475） | 候选registry关闭旧7004–6后，旧正式snapshot不再有accepted链，会误把已接受M3英文视为早启；`_chinese_only=True`不会绕过前面的英文资格检查。需严格区分保全现有英文与产生新英文。 |
| `_prepare_m3_successor_registry`（17828）、`assemble_m3_naming_system`（17981） | v2要求当前captured/accepted M3和完整有效当前投影；M2修复后旧M3 snapshot已应stale，不能再套同一前态判断。不可把old snapshot冒作当前，也不能手改gate来先通过。 |
| `m3_n2n4_batch_input_manifest_sha256`（6170）、`validate_m3_n2n4_batch_artifacts`（6552） | 每包input同时含全局M2 raw、全局中文projection及逐项item_inputs；换M2会使18包旧input hash机械变化，即使只有两个item受影响。必须验证受控继承，不能删掉两全局字段比较或改写18份旧P/hash。 |

## 推荐最小实现：现有两个事务的有界后继

### 1. M2现事务增加显式 accepted-successor 分支

在 `assemble_m2_repair` / `_assemble_m2_external_repair` 加一个默认关闭、由现CLI薄转发的显式参数（例如 `accepted_successor`）；原stale/v1路径不改。参数不是授权证明：分支必须先用**实际当前正式输入**核accepted M2、accepted M3、适用M4控制及gate锁，记录并比较完整前态。只接新M2 P/C/A明确锁定的中文字段差分、精确旧快照及真实下游依赖。

- 新M2 PROJECT三份真实不同身份，签准确新subject/输入/输出；旧7004–6只整体转同一终态及说明，身份、hash、时间、边不变。未变M2组与原阅读责任完整继承；不重研究全池、不扩大旧checked集合。苍龙旧P示范的是2155未变组；本次若2156组本体都不变，应按实同比较继承，不能机械照抄2155。
- 现有13条origin指旧P7004、106条NAME指旧C7005（本次已只读定位确认），旧链关闭后须由新P/C明确承接其完整未变内容，治理引用再接真实新链；不能清空、借已关闭签名或给未产生C/A预填完成。新修NAME1275本身的实际中文反审责任另由新链明确，不能被119条“未变承接”计数吞掉。
- 同一语义提交中：换入已验新M2 snapshot及M2 gate锁；归档旧M2/M3/pilot/style准确原字节；M3 snapshot、pilot、style均stale，M3及M4两gate false。旧M3 PROJECT7231–3及现M4两链7301–3、7311–3只整体lifecycle关闭；M0/M1、无关旧行及所有M3包原链先保留。新snapshot的prior指准确旧captured 4D4…历史原件。原字节历史别名可在签P/验证前由根安全归档，不改变现行status；表/登记/控制接受态仍必须一次事务切换并失败回滚。
- 复用 `_prepare_m2_repair_registry` 的行序/immutable/new-ID/全链规则或提取同一小校验器；**不要直接把legacy函数放宽为任意stage可关闭**。只允许已验证当前M2 PROJECT及上述控制实际指向的三个下游scope，且关闭集合必须精确相等。新追加仍只有本次M2链，不混入未来M3签名。
- 扩入当前/候选全输入前态漂移检查、历史碰撞拒绝、写后验证；不能只验证candidate后再读可能变动的正式表。M1 source critical不变、M0–M1锁和所有未授权行列须严格保全。结束时M2可重新accepted，下游仍明确未恢复，不能报总交付完成。

### 2. 中文/英文双视图只限该受控事务

不要撤去 `_m2_external_accepted_name_view` 的默认中文严格性，也不要给其任意after/allowlist。可小拆“从准确accepted P提取原NAME witness”的现有代码，由上述已验证前态在本调用内使用：逐列证实仅已签中文delta变化，所有其他中文逐字不变；英文三字段 `pinyin_form/recommended_strategy/status` 及现有ENPR/REND、termbase严格保留正式前态。

一种保持**现有P格式与安装后helper**的较小表示：新M2 P的candidate NAME witness保“已裁新中文 + 原M2英文占位三字段”；事务写正式NAME时仅接其获裁中文及真实治理引用，保留正式原M3英文三字段，不把整份M2 witness覆盖到正式NAME。这个stage-owned splice及完整before/after须签入现有输入/输出锁和P说明，不能伪称candidate witness与正式整行字节相同。当前实例：旧M2 NAME1275的英文值是空/空/proposed，正式却是Jidu/pinyin/approved；直接整表覆写会真实抹掉已接受M3。

这样新M2接受后，现有helper仍可从**新P自己的准确candidate锁**恢复正确M2视图，允许正式approved提升而严格核新中文；不依赖未来会变的正式英文作永久基底。候选/写后验证期间，`validate_nomenclature`可接内部已验证前态上下文，仅允许上述**既有英文原字节保全**，不改变公共英文授权函数的普通语义、不伪造跨调用M2 reuse proof、不接受新英文。另一种实现若改P显式witness引用也须同等严格，但不是本次必须新增的格式。

### 3. M3继续原链，不为全局M2 hash重办未变文学

在现有 `--successor-registry` 分支内识别“本次实际accepted M2后继已关闭M3/M4控制”的前态：必须从**新M2真实P/C/A及其锁定输入**解析准确旧M2/M3/控制原件和closure，而非看到stale便放行。`_prepare_m3_successor_registry`须识别这几条已关闭链，禁止复活或重复关闭；变化包仍在该M3事务里全链关闭并接真实新P/C/A。`assemble_m3_naming_system`此分支以已核旧M3原件、当前真M2 guard及精确新旧delta替代“不可能再成立的当前旧M3完整”前置；普通v2路线不变。

保留manifest规范计算本身。只在 `validate_m3_n2n4_batch_artifacts` 的**未变包输入继承**处小接现成真实材料：先通过当前M2真guard，再核新M2的准确prior链、原P锁定的完整input-manifest及原收据；逐项 `item_inputs`、M2/M3 subject、完整英语/owner/关联/用法及实际依赖仍同值，方承认旧input责任继续有效。不能只忽略全局两字段，也不能把新M2旧raw冒作当前guard。现成0079 manifest raw `5E198EE9BAA3BBBEA684964BD89DF5A7C96DCB29A478082D71BDFA5933BAD4BF`，canonical `2B84AD02E76590FAA6B0B9DDF7C5C28FB4A9DA6CAE1796AA581D511CF386F197`，确含旧4D4…/4A03…及94完整item_inputs，可复用该合同；本次没有重验18包全部manifest。

1444属于PERSONS（7137–7139），1445属于TITLES（7149–7151）；这些item的中文/notes改变会使逐项subject失配，必须接准确新P/C/A及内层镜像，不能走未变继承。其他本轮已有文学变更照各自真实后继处理，不能先假设其包未变。未变包仍保持旧三行字节和原作者，不重签。最终完整18包结构QA仍须成立，但不等于18包重新文学研究。

M3装配后沿既有标准PROJECT新P/C/A登记；`capture_m3_naming_snapshot(replace_stale=True)`复用已核v2的旧链/档案/原子替换。之后只恢复实际受影响M4试译/guide/taste及style控制的真实后继链，旧TP5原始实验不回写、不重跑；所有最终绑定与门禁按现有标准QA恢复后停止。

## 根实现后的必要有限测试

优先扩现有 `tests/test_m2_external_route.py`（含既有 `test_versioned_repair_transaction_preserves_m1_and_atomic_acceptance`）和 `tests/test_m3_successor.py`；NAME视图实形参照既有M2视图测试，不改旧测试期望消错。

1. 真accepted前态→新M2链→下游stale、四份exact原件归档、M0/M1/未变行保全；dry-run零写、归档碰撞/中途写失败/前态漂移全回滚。
2. 任意stale、无有效旧链、错prior hash、同身份/未接受新C/A、缺完整继承、少关/多关/只关一行、改旧provenance、追加非M2或复活旧链均拒。
3. NAME1275获裁中文能进入新M2 subject；NAME1276及所有未授权中文/notes/source漂移仍拒。正式M3英文不丢；新英文偷渡拒；安装后及再次英语-only变更的M2视图仍稳定，不靠当前正式英语常量缓存。
4. 新M2 raw/projection变化但完整逐项subject与依赖不变包可保原P/C/A；仅忽略两全局字段、篡改input_manifest、错P/收据、共享依赖变化或1444/1445错走继承均拒。旧hash合同不变。
5. M3已受控关闭前态可继续、未知关闭不可继续；普通M3 v2负测仍有效；末段新PROJECT capture与M4恢复不绕既有完整QA。

## 本次实际读域及未做

代码读到上述函数及相邻Chinese/English资格、member/global投影、PROJECT artifacts验证、既有原子事务/registry lifecycle接口；旧苍龙P JSON/可读P及准确输入/输出锁、旧NAME witness1275、当前五行对象、M391-0017完整组及1445依赖定位、原P/C/A上述相关段、新1726 A相关完整小节、0079输入manifest完整结构。测试只阅读现有相关fixture/用例，**本次没有运行测试、QA、guard、build、assembly或任何写入正式状态**。未遍历原史、未重裁文学、未生成候选after、未预签任何未来接受；候选与新实现产生后再独立核验。
