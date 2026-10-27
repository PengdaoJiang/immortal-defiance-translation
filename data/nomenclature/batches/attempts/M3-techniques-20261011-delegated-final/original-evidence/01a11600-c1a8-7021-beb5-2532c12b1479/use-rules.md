# 全量实际用法与最终英语消费

本续作P01a11600-c1a8-7021-beb5-2532c12b1479负责本节和两份选择表；原P01a1158f-57ad-7b42-b957-86a869552d37负责锁定原稿的全量阅读与逐段判断。两者共同表示，不能只抽新表删掉原稿声源/否定/条件/歧义。

## 覆盖与如何定位

原锁`candidate-passages.jsonl`8963个完整段/题名/副文，`supplement-passages.jsonl`4408新段，`supplement-overlaps.jsonl`5132重合段，`variant-passages.jsonl`238段（97新、141重合），去重导航13468锚。198个补省称查询与十个末轮别写查询只用于召回，绝非198种获准别名。原P已经逐自然批读并记录真正称名、普通用语、跨词命中、同名异指、前驱和具体例外；本P全文阅读该判断后继承，未把机器计数当文学阅读或真实术名数。

本次对原完成工具输出作整段字符串校核：8963、4408、5132、238条每个完整text都能在实际完成输出中找到，原先被截断的候选均已有补读输出。其作用只确认输出缺口已补，不代替原稿保存的读后判断；结果见`display-coverage-audit.json`。原S批次倒序保存现已定位完，末尾“下一147”不再沿为未读标记。

逐处回代的消费单位是原完整段（必要邻文也锁原记录），不是裸字串：从导航锚取得原段，使用原稿对应批次的文学判定，再以本job最终主选、form/新增表层及本节优先例外替换旧英文候选。只对判为真实命名/明确回指的部分使用Title Case；普通动作、类别、譬喻依下述小写构式。重合段继承同一次实际阅读，不额外虚报为新读；长短称共同指一处事件只发一次英语。此包没有逐机器命中都positive的伪表。

该方式覆盖全量已判用例的共同同义构式和所有已发现例外。属于后继机械保义投影前的文学映射，未分正式REND/ENPR/FORM尾号或预签未来subject；现有134forms编号仅作原输入引用。`discovered-surfaces.tsv`对原阅读实际发现的未进134表层补明英语及边界，不擅新建中文forms或合并owner。未发现不等不存在；不声称超出规范形、现有forms、198查询、第三轮十词及必要邻文的无限穷举。

## 共同句法而非整章试译

1. 全名为术/方法时，`learn/practise/master/use the [name]`依原动词；未学全用`learn part of / a fragment of / a modified version of`，人物仅看似用则`seemed to use / was mistaken for`。断言程度从原句继承，不能因为标题全名出现就说所有步骤完成。
2. 命令式名的叙述可`the art of [gerund clause]`，明确在引用名字也可`the “[verbatim name]” art`。后者适用于长呼令，不强行每次把完整长句作英语动词。声音的停顿不自动成为两门术；低声/低吟不能因感叹号写shouted。拥有方法不写possessed a casting；施用次数为uses/castings/strikes而方法数为arts/methods。
3. 一指、百道指力：`a stroke of the Finger of Quiescent Extinction / a hundred strokes ...`，不`a hundred fingers`使肉身增指。来源明指身体食指、小指时仍`index finger / little finger`，保本书变化；六指魔印确为六指形像则`six fingers`，与施用次数分。
4. 魂、元神、神识不强并：`soul / primal spirit / spiritual consciousness`。法名中的Spirit由原名泛神字和功能判断保留，正文明确元神时用primal spirit，不因主名Spirit-Locking就把全书元神变普通spirit。神识分股可`a strand of spiritual consciousness`，分割、损伤、留下与收回分别用divide/damage/leave/withdraw，不换成Origin power。
5. 元力primal power、灵力spiritual power、仙力immortal power（出现仙气则immortal qi，不能全改power）、本源Origin分开。不同施作载能可改变而不每次另起同一法的新名；少量仙元赠助、仙液补充、古族体力、信念与本源共同条件保。意境取domain，普通意境气氛不自动能力Domain。
6. 妖yao/Ancient Yao，魔devil/Ancient Devil，神Ancient God依明确种族；天魔Heavenly Devil名构件不判现实Mara或古魔族身份证。内心魔用inner devil，仅心理/执念效果，不把召祖魂变召恶魔。修罗asura独立，不devil吞并。构式形容词devilish只描述名根魔，不添加道德判罪。
7. 具现兵器/兽/人像：`form a spear / a saber stroke / a beast-shaped flame / a figure`与真实器物/种类分；主名保显著图景，说明不得伪补永久实体。多真身双施允许`two spears / two seals / two parasols / two suns / two gates`，不是主名改成双某术或新层级。
8. 通常动作：`refine pills / craft artifacts / refine the body / search a soul / take possession of a body / draw out a soul / conceal one's cultivation`。材料/组织/职业共词根可做定语，不能算施术事件。看到`炼魂宗/峰/长老`不再发一个Soul Refinement技能；`炼丹炉`不把炉当施术者。

## 术族与例外的强制消费

**禁制与阵、封命。** restrictions可以阻止/攻击/承载/悬浮/疗护/迷幻/构成船或像，也可由自然力量成；164与362相反向归类、1704阵禁同术的叙述都保，不以英语造排他体系。`a restriction / a chain of restrictions / layers of restrictions / place, trigger, remove, transfer, break restrictions`分操作。未触发穿过≠破解，转移到兽≠销毁，控制一层≠全部领悟。199“禁制入内”、517/596/830/850/1146等禁止句用forbid/prohibit，不能施一个Restriction。1474三封命合护幕：第三句`Formation Seals the Eight Directions!`，第一`Formation Becomes Heaven's Canopy!`，第二`Jin Mo Tian Xian!`保未解语法，不对三句分配9999万层。1649已裁阵法完整长名及1005第三射神车蝶封完整命令由阵法local-final接口治理；本包仙阵收/法转/聚元只当前49碎片阵操作，不覆盖那些完整命令。

**神道与同名来源。** 111原典、霍鸿飞次式、陈冲残摹以及145—149、195—198神道之术称原式的层次共同保；Divine Way共根可让读者认识关联，但只有原句揭示时加original/derived/imperfect。不能把215首锚义强施全书或把2863原典都叫后人驻颜术。机关机械投影若当前215中文范围无承载位置，交根局部挂接，不静默转owner。

**魂幡、血炼、抽魂和夺舍。** 371三法上位与各支法分；活人生魂抽取/死魂收炼有操作差别，不因魂/魄英语都可能soul便抹。定神Spirit-Stilling为抽魄准备，锁神Spirit-Locking操幡且護己，定神术Spirit-Immobilizing为后另一演进线。403炼魂所现魂阵手可以`a hand formed by Soul Refinement`，不每次“refine his enemy's soul”。血祭1714激发兽吞入的幡魂，不任何敌自魂；208炼丹杀祭、820家族杀劫、1966册封血祭、1683祭魂为当地`blood sacrifice/blood rite`，未并同一末式。Soul—Away!/Souls—Away!不把向敌射针改逃离；Disperse保释放部署。blood refinement对象可剑也可2035杀戮雷霆真身，血介不是血被炼。body possession保企图、未完成、暂借、部分控制、宿魂未灭及被逐后再尝试；活体/尸体/胎体各条件不扩全书一般规律。

**空间与固定。** teleportation、Greater Transposition、Shift、Exchange Places、Shrink the Earth to an Inch、Shrink Inches into the Void共享移动语汇但不合机制/传承。引力Drawing也可移自己，飞行不自动瞬移。649器物瞬移为刻印条件，809原地瞬移干扰天地仍`teleport in place`；273/274融天地挪移与普通瞬移区别、478自封挪移累时差与清水挪来攻式来源分别。缩地早融天地、云海星雾干扰、1308自作天地修补、仙罡恢复间隔、1797初不通到1810接口恢复、1832丹海可内移不可出、1831/1877间隔变化均保，不写统一cooldown或绝不能从未亲见之地趋近。1745剑也用缩地、1751撕天可开缝逃行；动作受事不永久限定人的脚步。

定身主Immobilization Art，定!用Hold!；早六术仙法、真假比喻、失败反噬、可只一定瞬息、物/雾/神通/元神/联系皆按原段。魂幡定神另名Spirit-Stilling。1262定身/定神被说截然不同和1500后转定神都保，1627定空是他者辨认声源，不补第三门自学；1747源称定身却冻思绪不改成定神消矛盾，1816定身蓄势定神发令亦保。1924施者能定未能解、不仅因为“自己施”保证可解除；同段元神被拘仍思绪双眼动，不因Immobilization把所有机能停死。仅`as if immobilized / as though caught by the Immobilization Art`的比喻不是技能使用。

**三指、黄泉与吞噬。** 寂灭Finger of Quiescent Extinction、化魔Devil-Transforming Finger、黄泉Yellow Springs Finger各保受事和变化。化魔转力量/自身、赵欣梦仿Violet Devil Hand非同招；978黄泉改良死中生机与王林589道化河不自动同版。Yellow Springs作为死亡誓语/黄泉宗/黄泉冰焰/琴曲不收入指河；术链裸黄泉指指、河、泉魂、第三式力量须依当句回指选择，不全归2271。632噬死三式、124王林圆说Great Devouring Art、872清水授吞生机、1022吞妖气、第三魂/兽吞天道等只按实际关系；不给所有吞噬一个规范名字。873寂灭指实际取生机仍指法线。喝名与具现同时出现只发一次，不因为形式各异制造多技能事件。

**白凡六术、山崩地裂。** 联句可`Call the Wind; Summon the Rain; Scatter Beans into Soldiers; Earth Rending; Mountain Collapse; The Shadowed Moon Finds Clear Skies`，源序保留，不以此重排正式招次。065早裂石与1658白凡地裂分。Mountain Collapse一山两崩等当前能力与1366第九崩圆满分，不每次施满九。841草木皆兵实际兵器，因此Every Plant a Weapon；842撒豆所炼魂兵另法，不因兵字同源并。阴月白凡末式与阴月宗第一起手式的两个体系位置并存，前五术推动、1572模仿地裂、1648伤妃等限制不删。七夕Qixi早宣称九成/三成、七日生命代价、既成又败、1473以后欺诈后知和1476真转生机功用都保；不将术简化成必救活或全假戏。

**自创道术与时间。** Waning Night保残夜核心，海日诗生/升两字都记录；初日初不耗元力、脱态不足、1120冒险无日初、1244进步、1413常时有耗、1869魂铠信术/1871脱铠不是、1928后信念、1940太初虚转实分别是时间进展而非需要修书统一。Flowing Years早攻记忆、后老物添禁岁、借自身五千年生机、终局2077送分身过去是不同已证用法，不用早解释永久排时间回返；晚知识不能在初名泄露。Dreaming the Dao早831悟境另owner，1281后自名术与1413种魔、1414放弃炼化、1579自入、1664融合古梦、2066解心结和终局有争议梦轮回都按声源；不替器灵或王林选唯一全知答案。Cause-and-Effect Seal能抽魂/本源/阵灵但并非karma惩恶术，1604第四/1611第五编号冲突保原不纠源，1618碎灭是本术后命令而非魂幡2938。

**成长与身体/异象。** 速神Spirit-Speed Method早1858封元神构神脉漩涡，1864第一、1908材料进层、1909六道说法和1913/2010第六待开/现五条差异保；1910尚不能法随身动与后身体加速不能删一方。九十八神通与97残影+本体/第98影说法按原计数层，不替别人也算无限倍率。九曲三相为有声征兆（2006明确非术），2007第六地葬音、第七体音、第八五脏声分别resound/arise，不cast；三相/九曲不需每次全现、银目不随意所有相同层。九生血葵取sunflower视觉并保九生未释；不立现实种、更不推九命机制。火焰朱雀九变、九封与朱雀觉醒第几次不能凭第一/第二变裸词全挂922；血脉九玄他系按原P排除。

**祖魂、幻术与未明构形。** 魂引归Art of Soul-Calling Return与魂幻归Soul-Phantasm Return保同继承线/同场回称，不两个互相独立的召祖技能；层楼完整度、残魂沟通、葫芦依附及九祖能来条件保。鬼魂幻人把人引迷失，人的受事不丢；鬼自身takes human form为具现动作，与此前第二次定身及之后道魂/蓝伞攻势不统译第三次定身。局部中文需要详`local-chinese-needs.md`。魂衍道/道衍魂的来历为传闻、推衍/避算重点和国师1976实攻分别；最终对称中心Dao/Soul不是把两术合并或宣称完整作用已知。禁魔天仙、涂罗、斩罗等未解部分分别保音或保字面组成，不由英语顺畅度补无证源流；无须另开中文全书研究。

九曲后段的具体补充优先于早期局部出现数：2023第九是Melody of the Bloodline，九全未三相全；2056先九全缺一相，虚无分身相融合后婴啼为第三相，2057似曲非曲。这一相用an infant's cry而不是多添第十首melody，不把金天、黑地拆成两相。九曲和三相成员是parent用法/子层称形，不由这张规则表自动新增独立active对象、物种、乐器或可施技能；各相显现可与力量运转有因果，也不能把异象本身叫一门cast的spell。

## 排除和相连对象的范围

原稿所有具体排除继续有效：冥冥/冥思/幽冥兽/冥道人名不Ming；蓝梦道尊不Dreaming the Dao；道法门、火焚国、魂幡器物、炼魂组织、雷道子、散灵上人、龙甲族、古神虚影、寂灭宗/界/风、炼仙化魔阵、普通心动/交错/吞噬/山崩地裂/撑天/破虚空、一定神通/深深地裂痕等按完整词界。否定、误认、比较不是词界排除而是有效提名的语用状态，必须留英语名称或比较结构，不能丢作零用例。

原P发现范围外的新见名构式（古神破、一时诀、掌灭三道的分式、分身崩灭术、祖之魂佑/古神庇佑、烨寞心动雷音等）只作为确切跨包接口：保原稿已给中文锚和最低义，不在本包新分owner/正式尾号，也不假称它们已accepted。元神、Moyang、Bai Fan、Counter-Walker、Fengmie/Dao Devil等跨包名根若主任务最终表示与本稿有具体不同，只对相应行/form/实例作定点对接；本P没有等待在途包或替其接受。

## 六测后的整体取舍

没有为445项统一加Art：Nine Melodies为异象，inward dormancy为状态，pill refining为技艺，Three Soul-Banner Methods为体系，命令保动句，术成物保具现。长名（百世血元、吞灵噬体、李族弓道、三封命等）首显可完整，后按明确短称/this method回指；不以无证缩称美化声音。Qixi、Vajra、Ming、Luo、Tuluo及四音封命的读音陌生度是有意识的意义边界代价，不编英语谐音。两数不合、条件变化、误认及相似不同系未被“系统一致”抹平。全部新选择为P文学决策而非机器判定；后继C应读有效合成稿并挑战这些取舍，A另真实任务裁定。
