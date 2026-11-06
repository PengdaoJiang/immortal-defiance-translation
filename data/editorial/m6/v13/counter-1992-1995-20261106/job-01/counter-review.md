# TR-V13 SU1992—1995 完整独立 C

counter_reviewer_task_id: 01a1aeec-8fa7-7d10-9ecb-ddfa84f5cceb
producer_task_id: 01a1aeda-b360-7f80-b4f3-b9f918ebf0b6
identity_source: 本 job 的 stdout.jsonl 首条 thread.started.thread_id；未用 owner 或环境身份。
status: 完整独立反审完成；三项新改支持，五处未改正文返原 P；本件不是 A 或文学接受。
date: 2026-11-06（Asia/Shanghai）

## 结论及准确对象

我完成了四单元221/221段（52/50/64/55）的逐段双语阅读，以及另一次按源序、脱离逐段中文对照的完整候选英语顺读；四题、四条 unit.notes、十一条 segment.notes 均两次完整读。结论不是只审三差分：支持 SU1994 P29/P32、SU1995 P40 的新提案；SU1992 P4/P8、SU1993 P4/P6/P20 的未改正文仍需原 P 局部修复。其余213个未改段本次无新增反对意见；27个旧有效联合按其准确对象、整注及缺键状态继续继承，不重签旧 A，也不据此接受整片。

本次审读对象严格为 edb8cca217b424e02b647f79716cbddfaba9e7fc 的四份 translation/en/units/SU-001992.json 至 SU-001995.json，加 P changes.json 三个完整 en after。P 的四件锁稿在 data/editorial/m6/v13/read-1992-1995-20261106/job-01/，全部完整读且核给定 bytes/SHA；未把当前工作树或未来序列化结果混作锁稿。候选是在内存中将原 UTF-8 JSON 的 before 字符串编码唯一替换为 after 后解析得到，四份候选身份与 P output-locks.json 一致。自身 input-locks.json 保留准确输入及实际 reader；reading-scope.md 说明真读域，不保存全章或整链副本。

源只取 data/source/history/paragraphs-BFB1F7BD9B4C.jsonl 的实际 paragraph_id/zh_critical/patch_ids，配 source-units-8E0A7047DCB2.jsonl 的四条实际记录。指定 corpus critical B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0 是继承身份，不冒称重建全库。source_line 是源定位字段，不是 JSONL 物理行。

## 三项新提案的独立处置

**SU-001994-P0029，支持完整 after，notes 继续缺键。** 源“半柱香后将会封城”是守卫预告未来发生的封城时点。候选 in half an incense-span 保这个倒计时；不能因 P32 清场较早而改为 within。NOM-000090/FORM-000247 的既准 incense-span 将物件和时间分开，此处无点香动作，不需补现场燃香。短促急令中复合词有一点陌生感，但比每次展开燃香时长更合口气，也没有固定分钟值。这是本锚的新 C 判断；旧 P61 A 只提供其自身已生效用法，不跨签 P29。

**SU-001994-P0032，支持完整 after，notes 继续缺键。** 源“不到半柱香”限定从先前嘈杂到门外无人所耗时间，in less than half an incense-span 保严格小于的上界。段内先门外空、再入城者散去，随后仍有近百甲士驻关键处；候选没有把“无人”误扩到全部守卫消失。它与 P29 半香时后封城、P61 奉命一香时内清四门是三个叙述关系，不能拉成同一时刻。此处无“多”的附着问题，1810 的完整量未决不因此关闭。

这两项确实消费了当前 MEASURES item5 的 P/C/A，不只把术语表当授权：20261018 reader 的文学投影、当前局部限制和 item5 完整 C/A，20261013 item5 候选，以及 M3-measures-20261007-complete 原论证已读。incense-span 是本项目有解释依据的造词，非冒称固有专业术语；旧包 rework、后继准确 item 接受及1166/1810/1850的各自限度分别保留。没有发起同词全书替换。

**SU-001995-P0040，支持完整 after，notes 继续缺键。** “两旁这近千古族士卒”由指示词“这”回接 P4“两队人，约近千”，总量属于两队；旧 either side 易读成每侧近千。both sides 配 nearly a thousand in all 把位置与合计分开，既不增加第二批士兵，也不计算成两千。as well 仍接 P39 三位首领先跪；后句城门内目击者的恐惧与下跪另有主语，不被 nearly a thousand 限定。插语稍减动作的疾速，却用很小代价修复真实人数歧义。P40 不在旧十五联合内，本判断不借旧 A 接受它。

## 五处未改正文返原 P

共同直接依据是 data/nomenclature/batches/attempts/M3-N2N4-20261011-MEASURES.final-m2-20261015/complete-package-condition-carriers.jsonl 的**第7条物理 JSONL 记录**，其 /current_content_utf8 内第951—955行；这是已留领域载体，不是要求恢复其 source.path 的旧 build 地址。该载体优先规则及 current_effective_overlays 已核，列出的1567/1859/1969后继均不覆盖本五锚。MEASURES 20261018 item0（NOM-000026）和 item2（NOM-000034）的现行 P 文学字段、完整 C/A 保留原实际用法判读；共享构式第61—62行与五条逐锚处置相互吻合。旧一般状态不抹掉这些语义界限。

以下都是现候选的具体意义问题，不是强迫逐字套用 projection，也不是另立命名禁令。我只给锚、影响及返修边界，不代 P 写完整 after。

- **SU-001992-P0004 / SU-001992-T0004 / /segments/3/en。** “万里冰封之地”当前为 a land icebound for ten thousand li。逐锚处置是 metaphorical-total-coverage：北部风雪冰封的广域景象，不量为精确冰封里程。for ten thousand li 把辽阔意象读成可沿地表计量的长度，后接具体洲名更加强了地理统计感。请 P 在本段完整语境恢复广阔冰封景象，不另改北州/寒勐洲的从属，也不把邻段真正百万里的范围一并删数。此段无 notes，不用新增注掩盖正文冲突。

- **SU-001992-P0008 / SU-001992-T0008 / /segments/7/en。** “在这接壤之地的四周，方圆百万里内”当前以 For a million li around this meeting of land and sea 起句。此锚是 regional-extent，百万里仍要保；其约束是不要擅定半径、直径或面积。英语 for N around 接参照地点，通常把 N 读作从该地点向外延伸的距离，尤其这里“接壤”本是海陆边带，不能凭英文另取一个圆心。我的反对是这种径向暗示，不声称它已经明写 mathematical radius。请 P 让数值限定周边地域的广度，保无人/少修士、寒冷、冰水比拟及不能久留的因果；不增加几何轴或平方单位。

- **SU-001993-P0004 / SU-001993-T0004 / /segments/3/en。** “万丈海龙”当前 ten thousand zhang long 多了体长轴。逐锚 body-scale 明说是总体身量、未明示体长。海龙形态适合想象为长条，并不足以覆盖这条准确用法判断，也不能由后文别锚补本处的显式测量。请 P 保万丈尺度、海面游走的敏捷、似比飞行快和头顶白衣人，不指定长/高/宽。不是要把万丈也当套语删掉。

- **SU-001993-P0006 / SU-001993-T0006 / /segments/5/en。** “万里无云”当前 cloudless for ten thousand li。逐锚已判 idiom-not-measure，写晴空而非无云区的里程边界；数字使舒暖天色变为俯瞰范围测量，还让王林刚睁眼似已察知远空精确面积。请 P 恢复天气套语的文学功能，保碧青、明媚、暖洋洋，以及前句“应该”只是对古族行程安全的预想。无须改中文或给本来透明的天气描写加注。

- **SU-001993-P0020 / SU-001993-T0020 / /segments/19/en。** “笼罩方圆千里的海面”当前 engulfing the sea for a thousand li around。逐锚 regional-effect-extent 是被覆盖海域的尺度，不是从血剑到边缘的半径。前句 spread in all directions 确有“向着八方”依据，可保动作方向；问题是再用 for a thousand li around 让数值跟着向外距离走。请 P 区分向八方扩散的动作与千里海域的覆盖量，保似成风暴、隐约虚影及一看即古族的视点，不另造圆面积或更大威力。

这五处均是普通未改正文，不触动本片27个已判准确联合。P 的“1992当前无必要修改”“1993全50无必要新改”及总体“没有新源/命名冲突需另hold”在此局部不能照收；问题不要求重开中文源、整个 M3 或其他卷。保留三项已支持修改，返 P 仅处理五锚及其实际相邻句；后继锁稿仍须独立 C/A。候选当前不宜作为221段无保留通过件交付。

## 全文、旧有效链和未改场景的处置

下述旧链前缀均为 data/editorial/m5/local-20261102/v13-1992-1999/local-issues/。我已完整读四份 production-SU1992.md 至1995.md，以及下列全部有效 P、后继、C、A；这些原件保有完整旧理由与身份，本件不重嵌旧正文和整表。volume-producer-dossier.md 只读责任域，不借它接受本片 M6。

### SU1992：五接口及整章

producer/1992-five-interfaces-P.md、counter-review/1992-five-interfaces-C.md、producer-successor/1992-P24-P2.md、counter-review/1992-P24-C2.md、adjudication/1992-five-interfaces-A.md 的五个现行联合均继承。

P1 的十分比例不能用现代精确加总消掉近五/五成多的源面，331B英文与271B整注共同保界。P20 的衣料、几种花名和宠昵名保持各自 owner；heavenly cotton 未被写成经查实的神物产地，花/红减显、蓝果联想和 Little 的年龄不确定仍是采用成本，不反推姓名身世。P24 确为新156B、缺 notes 键的 taking by force 版本；旧 stole 的拒史不复活。P25 虽同样用强取义，是普通 P 责任，不因紧邻 P24 获同一 A。P38 指向与P42瞪眼所传骂意的竞争由各整注保留，几次瞪眼不等于听见几句骂声。

P1—9 除上列P4/P8外，地域—严寒—无人带的景物次序清楚；P8 血如冰水是比拟，未写已经冻凝。P10—16 先看体形、再露衣物，perhaps 留住“大汉”外观的不确定。P17—36 许的自夸和假送礼需要停顿：P21—23 把“送”拖到“介绍”，P26—28 连续 This one 保住越说越得意的笑点；祖辈式自称是骂人抬身价，不认血缘。刘的告状与许立刻讨好形成声口差别。P37—43 刘不愿入储物空间，怕许独占主人，继而分衣和再行，施受均清楚；直到连许都受不了才说明寒冷加深。P44—52 离冰、回望、转身的镜头在，海风拂发未改成抽象怀旧，三次 Slowly 与似见故人保节奏和假象；未完承诺没有补全。对上述未变场景无新增异议，但它们不抵消五锚中的两处地理表达问题。

### SU1993：必要性联合及整章

producer/1993-necessity-surface-P.md、counter-review/1993-necessity-surface-C.md、adjudication/1993-necessity-surface-A.md 的 P43 联合继承：124B英文＋239B整注，源“不但到不得已”的异常不被猜校。成长、不能轻用和“除非不得已”的所选解释是一组，不能只保英文而删除代价说明；也不能从这句话发明分身的具体消耗或禁止规则。这里 double in the void 的位置说明不否定别锚的 void clone。

P1—5 由海行切到海龙载行，源本身省略搭乘，英语也无需补过桥。两章 Slowly 的复沓有放慢和转入沉思的作用；P4体轴返修不影响这份节奏判断。P6—14 的shouldn't、perhaps以及想办法寻魂/唤醒都还在，担保安全、保证苏醒都没有越界；P6天气计量须另修。P15—22 取剑、破封、煞气扩散、古族虚影出现再消退，主体和归属链可追；道古与烨寞两层关联并存，似欢快/似裂纹不变确证；P20数值辖域须另修。P23—35 把五行具足、金源大成与金木尚未凝身分开，50%的可能仍是条件推演，不等于所有本源已有真身。P36—44 修为与战力、太阳轮廓与凝实各有区别，声称可胜仍承未来条件。P45—50 白发和小头颅的熟悉感未点破身份，resembling 不认证法则，护海龙后数月抵黑土的顺序无漏。余47个未改段无新增异议。

### SU1994：五支持联合、P61后继及整章

producer/1994-command-emperor-and-saints-P.md、counter-review/1994-command-emperor-and-saints-C.md、adjudication/1994-five-supported-A.md 的 P12/P14/P45/P47/P49 继承；另完整读 producer-successor/1994-P61-P2.md、counter-review/1994-P61-C2.md 及真正的 adjudication/1994-P61-A.md。没有寻找或假设 A2。P61 为新254B英文、无 notes；旧255B incense stick 的拒史保持，现行“一香时内”只限定自身清四门命令。

P12 hear 没把耳闻硬改为服从；政治语境偏向服从的阅读损失随245B注保存。P14 Immortal Emperor 虽与古皇上下文相抵，287B英文及257B注保源，不为顺畅改成古皇。P45/P47 的 God Saint 能体现神体相关称号；P49 对另两圣的推断仍由王林以问句提出，214B英文与249B注不可拆开。Saint 的英语宗教联想和复合的生硬是真实成本，未被采用状态抹去；非教会封圣并不是排除文化路线的理由。原研究“神聖”第二义的宽转述须依后 C/A 限为“神仙”，不能拿它单独证成英文 Saint。

P1—16 黑土的压抑在远景开阔处释放，皇权与修为最高者的权能分别论述；灭敌/灭族两个极端保持夸张强度，不改成概率。P17—27 先知识、再观察城市，三政治血系不等于神/妖/魔三体。P28—43 的清场、想走、被截问、九星出现顺序完整；七八人后来余五的源数不自行修正。P44—53 敬畏突然转向与王林的不知风俗相互解释，偏远/罕见仍是他推测；P51 Second Impairment 继承普通 P 修复，不冒入六联合。P54—64 地图详略、上方三角布局、语言限制和使团消息都保视点，未把地图“上方”改成北方。末尾选妃只属守卫听闻。除两项支持的新时间词外，余62段无新增异议。

### SU1995：四组十五联合及整章

完整 producer/1995-names-processes-and-surfaces-P.md 与四组 C/A 已读，按各自真范围继承：

- group1-height-skin 的 P5：196B英文＋280B整注。近/多的复合困难和红色皮肤究竟自体还是披物都未被解决；选 a little over 和 draped in red skin 不能删注。既有逐锚度量行中的 approximate-height 不覆盖掉后出的这份完整局部处置。
- group2-names-and-addresses 的 P11/P13/P14/P23/P26/P28/P42/P51/P54：九联合继续成立；其中P54保281B整注。God Saint, our city lord 是一人同位，非第四人；梁某支持梁云姓界，孔司/孟洛所选姓—名路线不认证同姓同族。Prince Ketu 的当前文化准用可作人名及章题，不因人物并非现实神祇而退回拼音。Tuoge 保整名，ge 为选择，luo/ka 的多音竞争和原文未标音的未知继续存在，不从音节解释古妖性质。
- group3-attunement-merging-refinement 的 P20/P21/P22/P24：四联合继续成立；P22保288B整注，其余缺键。attunement 比原“通”更有调谐味，是已明确承担的代价，不据此补所通对象或固定三阶。P20 是城主猜测，P21 是王林内心回声而未开口，P22 是孟洛讥刺，P24 是城主赔礼；四种声源没有被写成一套旁白定律。
- group4-departure-and-kneeling 的 P39：326B英文＋278B整注。离开再跪保源surface，立即是强竞争而非暗改；后出 A 已限缩旧 C 误将 P38 指作冲下，实际踏地在 P34/P39，P38 是心智/气息比较。本 C 依实际段重核，不把旧误指当证据。

四组总数为1＋9＋4＋1＝15，四注、十一缺键均保持。P40的新总量问题不在这些旧联合内。

P1—4 延续守卫不知道真伪、由皇子同行推皇帝同意的语气，王林的荒唐感另属自身；两队总近千与本次 P40 一致。P5—10 金甲为首、左青衣、右黑衣的位置清楚，仙风道骨是相貌气质，不认现实身份；P7使用现行实际补丁。P11—19 先跪的是七守卫，城主无视他们而礼问来者，Wang回礼/受邀靠近没有提前变全场下跪。P20—27 试探无所得后转冷，摇头也未被解释成缺少某种修炼。P28—38 先王林察觉、孔司随看未见、再天裂及巨像出场，差别保实力观感；P33 devil qi 与 P38 yao qi 各留源面。数万丈的 in size 保总体约数，没有变高度或确定精值；此处不强迫机械叠加 roughly。P39—43 首领、士兵、城内人的跪礼依次扩大，Wang独立是地面场景的对比，不把高处皇子的站立当矛盾。P44—55 皇子与一女子先到，后一古魔上的五男二女另七人；人物视线、问话、城主转杀意、皇子制止后亲自下令都可追。snatched at 和似要捏碎没有提前写抓中或杀死，悬停在右爪/黑线的袭向，不泄露1996。余54个未改段无新增异议。

## 注、研究、接口与后续边界

四条 unit.notes 已读而未改；其中“M5 draft/not accepted”等字样是既存生产记述，不能覆盖已给 M5 接受基线，也不能反过来当 M6 已接受。十一条 segment.notes 的整段字节与缺键态是现候选的一部分，不可压缩成关键词。机械核得27个联合英文逐字出现于各自有效 A、十一整注逐字相符；其余缺键保持，不能补空 notes 键充数。这些核等不代替上文文学处置。

三份 data/research/sources/reading-extracts/20261103-su1992-clothes-and-names.md、20261103-su1994-shensheng.md、20261103-su1995-names-and-processes.md 均完整读。只继承其原访问日期、来源、失败及不确定性，本次没有新外访；没有使用既有英文译本或平台目录。未变命名选择经有效局部链继承，未递归重读所有命名包。度量中的 ancient demon 旧投影片段只供度量原记录定位，不能越权替换现行 Ancient Yao/Ancient Demon owner。

片内三道接口均顺读：1992离冰至1993海行保持源的省略跳接；1993末黑土到1994开场连接明确；1994末“据说选妃”到1995首“不知真假”持续同一守卫限知。本 C 未读1991/1996的源/英段，邻段阅读计0，也不声称独立核准这两道片外接缝。现有问题均能在本片完整源、旧链和准确度量行中定位，无须接写邻章。

2073/2074的三项全书源疑仅保派工给定边界，未读也未关闭。当地比例、代词、源surface、称号、多音及1810附着的未决继续存在。没有中文猜修、删注、补情节或改变披露时点。

本人确认前三件均为本次真实 C 独立形成的完整工作，首次冻结由本 job output-locks.json 标定准确 bytes/SHA；冻结是本角色交付，不是 pipeline freeze-stage、安装或接受。主任务 01a0b8cd-4168-7bb2-a7fd-afa33b150d85 唯一接收、派发原 P 局部修复、组织后继独立检查及正式组合/ID/收据/安装/Git。本 C 不给片、卷或M6最终接受；交付后停止，不派生、不续章、不远端操作。

