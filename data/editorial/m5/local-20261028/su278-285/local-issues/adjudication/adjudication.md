# SU278—285当地称形与WANER-033局部错归独立终裁

adjudicator_task_id: `/root/adjudicate_m5_local_names`  
producer_task_id: `/root/complete_su219_221_drafts`  
counter_reviewer_task_id: `/root/review_m5_local_names`  
role: independent final literary adjudication  
正式留存目标：`data/editorial/m5/local-20261028/su278-285/local-issues/adjudication/adjudication.md`  
范围：七记录、八个当地称形、十三完整载体及279P48一个准确锚的错归后继。

**裁定：接受八称形与P2十三个完整target_en；接受仅对WANER-033／279P48撤销李慕婉确定归属及其分组／解释。C1三处必修均成立且已由P2闭合，无剩余必修。** 原婷／婉字差保留，所有相关身份、声源、药器功效、星名差异和揭示顺序限制随本件生效，不以接受旗标消去。

三个实际任务身份互异。本A未生产或反审此包，未派辅助、未与P/C互投论证。本文是本人完成的最终裁定；本人确认最终交付字节并授权root依交付锁原样正式留存、冻结。root核同落域即可完成本职冻结，不重复cmp索签；仅内容改变或版本冲突另行确认。不冒称尚未发生的正式落盘已完成。

## 一、有效P1→C1→P2→C2链与准确锁

以下六件全部有效内容已消费并核字节／SHA。完整读P1论证、C1、P2修订说明、C2及P2七完整记录；P1 JSON同值内容由P2全记录阅读覆盖，三段旧target亦全文读，并独立确认全文件只作三处精确目标替换即可严格得到P2。不是只读C2摘要或只看差分。

| 项目相对地址 | 字节 | SHA-256 |
|---|---:|---|
| `data/editorial/m5/local-20261028/su278-285/local-issues/producer/producer.md` | 8677 | `68D67CE37307DBCCFEFE05D4ED914C390C25B3ADEC6E896E442B7A9175F0CDCA` |
| `data/editorial/m5/local-20261028/su278-285/local-issues/producer/proposals.jsonl` | 31891 | `4028A127C0EFD2D3EE8AC9CF8360D437B028BBE4C1B130E11ED45F9B5D7992CE` |
| `data/editorial/m5/local-20261028/su278-285/local-issues/counter-review/counter-review.md` | 14001 | `2442AEA2621439D81ACAC2EF990664EF4984292F01D986FA9824E1FD0B2A335C` |
| `data/editorial/m5/local-20261028/su278-285/local-issues/producer-v2/proposals.jsonl` | 31931 | `9551E34D54E44524F87E323DA0F76154107A6948AEB434EA6AE252DE962A4D6A` |
| `data/editorial/m5/local-20261028/su278-285/local-issues/producer-v2/revision.md` | 3769 | `562F03FCF7432E583C8923CADCAFB7274947420EE1EE9940173A6574B13835C8` |
| `data/editorial/m5/local-20261028/su278-285/local-issues/counter-review/counter-review-v2.md` | 4381 | `13FDB08328145C68B3C56F20CC65AFA86A00B75810DB8ABA92F354235C73FE2B` |

递归值比较仅三叶改变：`/0/carriers/0/target_en`、`/2/carriers/1/target_en`、`/2/carriers/3/target_en`；又以三段旧／新完整target对P1原字节替换，重建结果与P2全文件逐字节一致。其余十载体、名称、中文、锚、邻域及结构不变。首次合并显示截短了rain_king_tianhua中的P36，本A已将该记录完整另取补读，未以截断显示冒完整阅读。

## 二、真实源读域及必要旧边

全部93个不同中文段与十三个完整英语载体均已实读：278P16—18、P55—60；279P14—18、P33—50；280P25—43；283P23—29、P48—54；285P19—33、P37—49。并从`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`定向取出同93原段分两段完整显示复读、逐项验zh_critical相同，文本重算critical SHA相符，13载体锚hash均相符。279P38带既存`PATCH-GLOBAL-0102`，其余无补丁，不重裁补丁。

源原件80836528字节，SHA `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`已由本A本轮亲算。AGENTS此前完整实读，本次续任务核SHA仍`DEF9D54BB3FFEC04549C8B76CC3F1CD36DAA5EDAFBAA85C2BA4B05D9944B7E93`。文件散列及定向提取不是全书实读；没有冒领P八章433段的更广阅读。

以下旧原件各按指定行完整读取并亲算锁；只继承本次所需语义／构件，不重裁邻项或未变M3：

| 原件相对地址 | 本A实际读域 | 字节／SHA-256 |
|---|---|---|
| `data/nomenclature/batches/attempts/M3-N2N4-0080-20261006/original-evidence/01a10ff2-8a88-7fb3-bd88-e192940262c2/supplemental-local-form-occurrences.jsonl` | 第33行WANER-033完整记录 | 283820／`90C02DBE373355F383E36F02781D83B5C1A2F27411011CB75C44B3B77B8611FD` |
| `data/nomenclature/batches/attempts/M3-persons-20261007-complete/inherited-decisions.md` | 159—164行，相关162行Ting'er | 39430／`C2DE3DDC8296CB157CA9E59E9B847524E38FC3D3D1A548D377E371E06578F966` |
| `data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BZ-producer.md` | 58—64行，相关61行yin-yang构件 | 33245／`16596B0CB965E5DC203183CBB178064FB729C4FE20CE4A480D69A80D00E2AAD9` |
| `data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md` | 30—34、39—43行；阴阳图式边界实际在41行 | 13044／`0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3` |
| `data/nomenclature/batches/attempts/M3-titles-20261007-local-issues/original-evidence/01a1148f-9ada-7e61-858b-cb220212e74a/producer.md` | 65—90行，Immortal King及品／序区别 | 117586／`4511FF606C1F70447404C362745BE24123BAC49F63520D3991898E769EA39134` |
| `data/nomenclature/batches/attempts/M3-places-20261007-local-issues/original-evidence/01a1146c-1b1a-74d2-b4c8-9b0d8c312534/producer.md` | 219—224、338—342行，相关222／340天盾、天运、大罗关系边界 | 114646／`B2512546D88AE5277E11EB1612C416BE17F8DEF43E0B1C15362B9D296455C6EE` |
| `data/nomenclature/batches/attempts/M3-species-20261007-complete/decisions-inherited.md` | 第28行NOM-000426完整仙麒兽条目 | 42619／`51B40B013E0ADB7330A8D54D8421CFC72ACD8DA14CC26B8BE75898F049CEC984` |

未查既有小说英译、平台目录或新增外部来源；没有全书阴性审计、幽／婉字扫描、名字全史或不相关上游再接受。临时定向阅读视图不作正式证据依赖；必要证据均为上列原件。

## 三、八称形与一个准确错归后继的裁定

### 1. Wan'er：接受表层；仅撤WANER-033／279P48李慕婉确定归属

旧记录的source_anchor与critical SHA `C74194EB36326F18F683CCF80CDAC55E2336A6C66DF38E127B9BAB607BFBFF36`精确匹配当前段，故问题不是误看另一个“婉儿”。其related_item_id `NOM-000226`、`Li-Muwan-intimate-or-referential-short-form`组和确定Li Muwan的referent判断，在这个锚没有源文支持。

278P16是拿葫芦中年人念婷儿、欲续保肉身；278P58—60、279P17延续同一同行饮酒人的形象。279P48仍由此人低叹自语，既不是王林开口，也未给李慕婉全名或能跨到她的关系证据。因此**撤销这一个锚及其下游实际消费的李慕婉确定归属、分组和相应解释**，而不是保留错owner只因英文未变。旧记录原字节仍保史，不借本裁定重做其余WANER用例。

Wan'er保当地声面和亲昵尾，不解释婉的品性；Waner遮掉音节边界，Little Wan额外细化，没有必需替换理由。不能静校成Ting'er，不能由两字不同宣布两女，也不以已有Ting'er、尸体、残魂、青霜关系替本处补一个新别名。受呼对象身份当地未定，不因呼语将其摆到现场；“当年那人”仍不具名、不补生死或旧主人身份。

### 2. yin-yang wheel／wheel technique：接受当地显形与术法表达

P38双手变化后轮在身前成形，P39推雷球而施术者吐血，P40称这手法轮之术；英语小写轮形加technique的后续说明共同保法术性质，不是误作普通车轮。yin-yang沿文化构件，小写与a／the区分首次出现、当物复指，而不另立大写独一术号。没有源证可加双鱼图、善恶二元或佛教实体身份。

采纳C1及P2的比较理由限制：**不能因未证与佛教相同身份，就把Dharma Wheel文化对应一般禁用。** 本处选择wheel的积极理由是显形、动作和technique合起来已传必要意义，非认定文化路线必错。也不强加宗教身份或为了此处重开一个无具体冲突的研究项目。一次雷球缩小回返不建立万能反弹规则，P40依然是王林对对手术法的评价。

### 3. the Fifth Immortal King of Rain：接受序次称号

Fifth保存第五，不混成fifth-grade；旧品阶表给的是构件与品／序分辨，不授权把这里套进后期二品仙王等级。of Rain保域属，不补五王总数、第五任年表、王国疆域或皇冠制度。King为既准称号中心语，不能倒推这位未见人物的生理性别。

P34碑铭直接引用、P35碑文大意、P36王林看后推想各有事实层，英语须分别保留，不将碑文写成译者全知认证，更不能由称号补角色履历。主选可读且庄重，无须改成另一语序。

### 4. Immortal Adept Tianhua／an immortal adept：接受，不造制度阶次

Tianhua保当前未释的完整名根，不凭常见姓猜Tian／Hua分切；Adept传修行者称谓，与King区别而不新增学者职务或礼貌绅士身份。P36明确王林不知其确切地位，只推不及仙王；名称不能补品数、升阶顺序、固定官制或性别。

P35说仙王为其造宫赏赐，P38却由王林问天华为何建在此地，这一叙述角度差保持，不借英译统一施工者或虚构移碑。去无据his不删除受赐关系，因P35仍明给天华与此宫群的关系。

### 5. Mystic Wind Immortal Sword：接受当地宝剑名

Mystic Wind保玄／风意象而不锁成黑色、邪恶或一门教派，Immortal Sword保仙剑；与普通风系剑不同，却不保证所有风能力。Dark Wind、Profound Wind、Xuanfeng等并非在所有语境皆错，但本处传意的辨识力与风暴场面相容，无必要换名。

283P24划空间、P25碎灭成暴风是叙述实际事件，不由剑名推出未写机制；后来蓝剑及裂鞘幻相不能提前证王林三鞘出处、剑主姓名或剑仍完整。目标只叙原段，符合揭示位置。

### 6. Pervasive Search Method：接受持续运诀称名

Pervasive Search保存弥的广布与寻的探察，Method配可持续运转的诀，不把名改为只寻人或只探裂缝的功能标签。keep…running在师兄警告中自然，可传持续运功，不构成电脑程序设定。

P23只呈两人好似提前察知并避开本路裂缝，名字不保证全知、无限范围、无死角或今后必安全。Mixun是可行保音路线，Far-Seeking偏距离，Rift Detection过早以所见作用定全名；不必取代当前主选，也不添口诀、耗费或传承层数。

### 7. Heavenshield Planet：接受天盾原字，不解决天运差异

Heavenshield紧凑地保天／盾名象，Planet落实类别，不凭盾字建立真实护罩。准确旧PLACES原件已保早天盾与后天运的居处张力；Daluo Planet后设的区别也未解早天盾问题。本处应译实际天盾，不私校天运或并入Heavenly Fortune Planet／Daluo Planet；同样不反过来宣判三者永久异星或杜撰迁宗史。

本段所有残灵虚弱、始祖获灵、统一星球与成就威名都仍属三师兄回述与鼓励。xianqi beast继承既准整体词根，明确得到的是它的灵，不补qilin。she由P26“她老人家”直接支持，与280仅由King引入男性的无据代词性质不同；不机械删除有证女性信息。

### 8. Spirit-Cleansing Gourd：接受名象、器形与复数

Spirit-Cleansing保洗灵字面意象，不窄为亡魂净化；Gourd保当场葫芦器形。三件在门派内可用Gourds，首处the指眼前这件，不宣告宇宙唯一。Spirit-Washing较机械，Qi-Cleansing会把灵直接定气，Soul-Purifying又缩为魂，当前主选更少补设。

实际收气、省自行凝练费力，不等于洗魂、去罪、治病或以人魂祭炼。P44足凝两粒的潜在产量与P46效率自夸分别保留，不改写为葫内现有两晶成品。亲制／三件属师兄话语；服下的药是他服药，不是炼葫材料。

## 四、C1三处必修与P2的独立闭合

1. **279P48自语：C1问题成立。** 只有轻叹接引语会漏掉原段明确的喃喃自语，尤其本次修复正以声源避免错归，不能只在说明中补救。P2加入and murmured to himself，保出声低语而非无声心想、传讯或向在场女子说话。此前饮闷酒的沉默转成轻叹低喃，情绪连贯；原句其余含义不变。必修已闭。
2. **280P35仙王性别：C1问题成立。** 本包没有第五仙王男性证据，不能以已准King构件反向证明his。with supernatural powers保神通造宫而去性别，既不损造宫者，也不改赏赐对象、阵法和范围。必修已闭；不需扩查全史以维持一个可避免的代词。
3. **280P38天华性别：C1问题成立。** the palace complex去his palaces的男性指向，准确回指同组宫殿，P35既有受赐关系不丢。段首His gaze仍回指原文明说的王林，不是残留天华性别，也不应机械删去。建宫／碑位疑问仍是王林推想，没有补调和答案。必修已闭。

由此接受C2全部闭合结论；不是C2已支持就代替本A判断。P1三旧载体不获安装许可，P1／C1的原错误及理由保留史料，非争议部分和条件继续有效。

## 五、十三完整载体明确处置

所有下列“接受”均指所锁P2完整target_en，不只批准名字字符串：

| carrier | 独立终裁与整段理由 |
|---|---|
| 279P48 | **接受P2。** 闷酒、轻叹、自语、又见雷蛙和对非旧人的失落齐全；不确定旧人身份，不以Wan'er拼写保留旧Li Muwan错归。 |
| 279P38 | **接受。** 鼓腹吐球、对手退步并变手势、轮成形与球相撞连续清楚；with the speed of a thunderbolt承疾射，不增声响或另一雷击。 |
| 279P39 | **接受。** 对手吐血疾退并未被技术成功遮去；球减逾半而被顶回、蛙吞下后警惕均保，不写双方任何一方全胜。 |
| 279P40 | **接受。** 王林内心叹、对来者本领的认识、对当场术效的惊叹保层。dissipate…power承雷球化去大半，不成永恒灭雷法则；even most语序略重但可辨，非必修。 |
| 280P34 | **接受。** 碑铭用被动排布使受赐者与赐者清楚，不凭省略补宾语或后文制度；序数与称号齐全。 |
| 280P35 | **接受P2。** 保碑文大意、立功、赏赐、神通造宫、阵式布局、十万li收气与事半功倍；不把成语硬当精密效率常数，无据性别已去。 |
| 280P36 | **接受。** 心底震动、未知仙士确位、推低于仙王、由庞大宫群想象仙王居所，认识顺序完整，未替人物得出制度全表。 |
| 280P38 | **接受P2。** 逐字扫碑、何以建宫此处、纪念碑应供外人看却置内的困惑照原保；不替作者归一施工者或补移碑，性别修复不损所有物回指。 |
| 283P24 | **接受。** 无山而似沙漠、昔日山水、灾后宝剑被打落、裂空间成缝的时间因果齐全。mountains and waters稍书面但可传山水，不补河数；不前泄剑鞘身份或袭击者。 |
| 285P21 | **接受。** 两个背剑者出阵、师兄即告初来师弟危险与持续运诀，警告完整；两位兄弟称谓有当地男性语义，不与280未明角色代词混为同类。 |
| 285P30 | **接受。** if any／must保师兄条件推断，觅灵立功与始祖事迹仍在引语；兽灵、女性始祖、天盾和宗派声誉各不串位。 |
| 285P45 | **接受。** nodded、看器物与must…?的询问式确认保“想必……吧”，未提前改旁白鉴定。 |
| 285P46 | **接受。** 服一粒药、晃葫得意说明、始祖亲制、全派仅三、省自炼费力、尽快收气都在；不添药材入葫、现成晶体或洗魂效果。 |

## 六、最终接回与范围上限

本A接受八称形选择、三个后继修复、十三P2完整载体及一个精确错归修复；C1／C2所保的条件全部处置，无未决文本异议或必须新增研究项。279P17／P33／P45、285P29等邻域源面不由本件暗修；婷儿／婉儿原字差尤其不得借错归修复变成源补丁。

root只接回279P38／39／40／48、280P34／35／36／38、283P24、285P21／30／45／46；同时在279P48实际消费中撤WANER-033李慕婉确定归属，不改旧锁定原件、不牵连其它婉儿锚，不新增全书owner或别名等号。此是局部后继，不重新接受未变M3整包。

root为唯一正式出口，核本件准确交付字节同域留存即可冻结，不再索签。局部名称／载体接受不把M5章稿draft改为approved，不预签八章正文、其它段落或自动QA；与已交273和此前已闭小包无连带重审。
