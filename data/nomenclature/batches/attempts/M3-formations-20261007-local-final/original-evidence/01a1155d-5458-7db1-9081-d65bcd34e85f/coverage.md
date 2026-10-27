# 精确覆盖与消费次序

本稿只对原P锁稿作旁置覆盖，旧文件不改字。`precise-delta.json`给出文件、定位键、旧值、新值和必需匹配数；`local-use-decisions.tsv`为实际英语的逐span生产选择。两者与原P完整基底合用，不能只取局部英语表而丢掉其余78/13的条件。

同一位置先用本次精确局部规则；同span的完整喝令优先于裸名片段。未触及位置继续按原P最终两表/有效handoff覆盖其历史暂选，decisions剩余判断仍有效，use-trace是索引。原稿原P的第一人称和9194锚阅读实绩仍归原P；本次没有将这些署属变成本人。

|事项|原有效断言位置|本次覆盖|
|---|---|---|
|R1|formation-handoff.md原83行，将1502与1508一起作为阵体异字|R1-H分开两处；1508战争span用this turn in the war，同段this formation保留；1502原阵体英语不撤。|
|R1|formation-renderings.tsv NOM-000897.n4_application笼统“异字封界大战当地同指”|R1-T完整字段替换；surface中相同239条非form application由R1-S-application同步覆盖。|
|R1|formation-decisions.md原121行“1502P51/1508P08…回指同物”|R1-D-active只换这一断言，保同一行1512额印、1495雷域的原判断。|
|R1|surface L2065/NOM-000075/阵法及use-trace L2065|R1-S-preserve仅更新application；english=formation、lexical-use、位置[61]均不变。this formation在局部表给出。该段原来没有897规范形surface记录，战争短语不得新增为897正例。use-trace仍指有效decisions，不删锚。|
|R1|formation-forms.tsv FORM-000013的受限封界之阵路线|原字节继承；不能借该form反添1508战争span。1502 L2035锚及其原文继承。|
|R2|formation-handoff.md原57行无Great的改序英语|R2-H只换改序说明为1649带大长形；原无大主名保留。|
|R2|formation-decisions.md原30行S2790漏Great|R2-D精确覆盖这一句；同批S2798等其它封界异字不变。|
|R2|formation-renderings.tsv NOM-001256.morphology_test及n4_application|R2-T-morphology、R2-T保改序及大；原main_english不变。surface中该项唯一规范形记录的application同步R2-S，其英语仍是1639无大主名，不误把局部长式放入主名列。|
|R2|shorts S2790及use-trace S2790|原始中文摘录/索引不改；原surface无该非规范形，局部表R2-long直接按锚和完整中文span可消费，无需伪增form或复制图。|
|D1|formation-handoff.md原42行“611只射神车相关，1005等另印另指”|D1-H缩为第二辆本例，第三辆仍属射神车；保所有其它封印构式。|
|D1|formation-renderings.tsv NOM-000611.ecology_test/misassociation_test/n4_application|三个字段分别D1-T-ecology、D1-T-misassociation、D1-T；主名/口令/题名不变，金银角与五彩六彩分开。相同16条surface application同步覆盖。|
|D1|formation-decisions.md原100行“蝶的重新计算封印”|D1-D明确第三辆自身的第二封；同句其它天运子封印原排除照留，同段3128/3143历史记录不动。|
|D1|surface L1345/NOM-000611.producer_disposition“非射神车封印”|D1-S-disposition只改此一条；english=the second seal及other-referent保留。其余7条原有非射神车排除理由逐值不变；不全局替换该字串。|
|D1|index_uses.py原53–54行给8条共用旧理由|代码仅历史复现证据，不作为本轮有效生成器执行。L1345的一条理由由D1-S-disposition替代；重投影必须最后施加delta，不能重跑旧脚本把理由覆盖回来。没有改旧脚本或标准代码。|
|D2|formation-handoff.md原71行1273权限/瞬到概括|D2-H写明1274P42/P43/P44/P51；原1219限制、其他线路和后续1563等全部保留。|
|D2|formation-renderings.tsv NOM-000157.n4_application“1219/1273权限”|D2-T改成具体段和条件；surface中599条非form application由D2-S同步。FORM-000414两条small用途的application保原字节。|
|D2|formation-decisions.md原112行“半时辰常态/自主/瞬到”|D2-D区分启动、前段传送、直达后段；同一行1286神念、1288比拟雷域说明不动。|
|D2|surface的1274P42/43/51普通阵法记录、use-trace及P44非规范形条件|普通阵法和传送阵english保持原构词，局部表精确绑定方向、自启权、容量、审核、处罚、几乎及计时层；P44没有原surface记录也须随P43消费，不由机械命中决定删省。|

`rows-from-operation`不是交给机械猜值：它的old/new逐字取自values_from指定的同份已定操作；selector和count仍须完全满足。599/16/239/1是重复字段覆盖数，不是本次重新作出这些段落的语义判断或亲读数。

`located/shorts/supplement/seal-gaps`均为原始已锁摘录，里面出现源字“封界大战”“生死因果真假大阵”不是待替换的英语错误。`inputs.json`的旧中文/旧层说明、旧C/A引述、旧P的原始QA/锁及程序均保持历史证据身份；它们不能越过本次明确覆盖重新产生英语规范。没有因本次差分把旧错误伪称从未存在。

C1不在此次差分内。原2146两链不等号原样有效：260天云山/周武泰108柱不与斗邪山刻龙—李慕婉玉简链认作同一物理本体；1111P36 surface需与原handoff的该限制合读。Great Azure Dragon Formation/Azure Dragon Formation共享词根不授权实体等号。当前中文成员句的处理另走其真实P/C/A，本稿没有接受任何未来中文解释。
