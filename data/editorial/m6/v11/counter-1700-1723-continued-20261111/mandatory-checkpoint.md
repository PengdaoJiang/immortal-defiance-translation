# SU1700–1723 独立 C：两处称呼 mandatory 稳定检查点

## 身份、受审版本与停止边界

- Counter reviewer：/root/continue_m6_correction/review_v11_1700_1723。
- 原 producer：/root/continue_m6_correction/produce_v11_1700_1723。
- 当前受审 P 根锁：data/editorial/m6/v11/read-1700-1723-continued-20261111/output-locks.json；4853 B；SHA256 8c32cccffed707e7a9fe02f1ac5bec01c578b762411c614d4baf05be9e35df21。
- 原 changes.json：42953 B；SHA256 e4f67f7a4af03f2ec9791bf0c94562699008aeebb69e40ba2ab2b9a4b401ef2b；以下20项依此确定顺序和完整 before/after，不是待凑的数额。
- 固定当前读取 commit：3ee0ac70e726aa48cf7d35d6867be61f9e8f35c9；历史实物按 7fa44955fff99e6dc106b08023c8f5db838b3a83:明示路径读取。没有借缺失旧机地址冒充原件。
- 本 C 已独立完整读取1323段中文 critical＋当前候选英语、24双语标题、全部完整 unit.notes、28非空段注及1295缺键状态；另轮完整1323段最终候选英语亦已读完。必要接口为1699P51–63及1724P1–12，共25段，并读两端标题、完整unit.notes。不是抽样、差分或P阅读声明的代签。
- 本检查点是供原 P 窄后继绑定的稳定意见，不是全片终裁、正式正文安装或最终 C 四件。它记录当前20变更可接受及现留文两处必须处置；最终C首冻等待原P后继。冻结后本 C 不再改写本件。

## 必须处置 M01：SU1703P34

实际源锚 SU-001703-P0034，source_line 104445，critical SHA256 31772ED8772866306022C56072D1830246D3D13B3E03A863CF388A60478D312E，patch_ids=[]。目标 translation/en/units/SU-001703.json /segments/33/en；段注实际缺键，不补null。

完整中文：
除了他之外，还有那战老鬼，此人也在寻找第三魂，只是不知晓其方法与心思……不过这二人不能小看，他们引发了界内界外大战，就为了寻找第三魂，眼下战争已然结束，说不定他们也正以这战争换来的方法，寻找第三魂……

当前完整候选：
“Besides him, there is Old Devil Zhan. He too is searching for the Third Soul, though I do not know his method or his thoughts... Neither of them can be underestimated. They brought about the war between the Inner and Outer Realms just to find the Third Soul. Now that the war is over, perhaps they are searching by a method they gained through it...

建议原P自行审定的最小处置：同一完整句中 Old Devil Zhan → Old Ghost Zhan，其余字节及无注状态不动。这里是王林思虑中除七彩道人之外的另一个寻魂人物，不是新魔族、泛称老鬼或另一战字人物。保 He 的人物回指、未知方法/心思、二人共引战争与 perhaps 的推测；不能将称呼协调升级为叙述者已揭全部目的或身份。当前段开引号、未闭引号属于连续独白，不在本返修中重新标点。

## 必须处置 M02：SU1706P50

实际源锚 SU-001706-P0050，source_line 104641，critical SHA256 995941309F253E7AACC5024D6875C37775692486FA8EABE120E450E375B1BDAE，patch_ids=[]。目标 translation/en/units/SU-001706.json /segments/49/en；段注实际缺键，不补null。

完整中文：
除了四大战将为首的远古仙人外，战老鬼似没有任何举动，只是神识遥遥的锁定四大战将，看着他们寻找。

当前完整候选：
Apart from those ancient immortals led by the four battle generals, Old Devil Zhan seemed to be taking no action. He merely kept his spiritual consciousness locked on the four from afar, watching them search.

建议原P自行审定的最小处置：Old Devil Zhan → Old Ghost Zhan，其余字节及无注状态不动。相同寻魂、四大战将行动链中的同一人物，不是来源不明新称。保 seemed 的表象限定：他看似不行动，却以神识锁定观察；不能删 seemed 写成绝对无行动，不能改成由四大战将监视他，也不添加寻魂方法已揭。

## 两项的原件依据与非机械理由

本 C 已实际读取：
1. data/editorial/m5/local-20261101/v11-1644-1651/local-issues/producer/1649-two-interfaces-P.md：16170 B，SHA256 a9a93c964281f0ff8e0a0c233708a8dcc28e5a1dee79c5982921d42aaa4771ad；L11–25、38–47、74–109、126–128，含所需完整P54–55英语/注及命名取舍。
2. 同级 counter-review/1649-two-interfaces-C.md：20938 B，SHA256 1bfb20a875deb8920124528ae5bb746a471f1f88b0ddfae2d93f139bb21f4fab；L5–16、74–127、164–171，含战字贴/战魂真实反证对P理由的限制。旧1190/1635源材料是本 C 所读原C/A中的引文与分析，不冒称本轮另独立读取这些旧整章。
3. 同级 adjudication/1649-two-interfaces-A.md：21309 B，SHA256 78fec2eb134663232e3878ac6a38d79f070baf1a3e0f96d0ab0e16cfaf17dde5；L7–18、95–150。§5.2标题明言“本 A 独立选择 Old Ghost Zhan”，L111说明Old Devil有真实惯用性优势且未必亲昵，仍选Ghost保鬼的幽异形象；§7.2接受原P54全称，明确不把Ghost宣成普遍等价、不把Devil宣成普遍错误。
4. data/research/sources/reading-extracts/20261101-su1649-rakshasa-oldghost.md：4721 B，SHA256 2e96301140cd8e4cf5136d1537bce998228a4f13efc2f0e096c1c7c26b1f1487；全文。它记录词典中old devil的构件对应与语用边界，不证明小说完整称号已经选Devil。本 C 没有另声称本次访问这些网页。
5. data/editorial/m5/local-20261101/v11-1700-1707/local-issues/producer/1703-three-surfaces-P.md L271，及同组 production-SU1706.md L96，均明确把上述1649 A误述为选择Old Devil。这是后续说明的实质误引，不能以它们取代真实A。已窄查同组1703/1706局部文件相关称呼说明，未见另一个明确改选Devil的后继裁决；这不是全库阴性证明。

两项属于同一战老鬼在当前连续叙事中的称呼摇摆；1716–1723的Old Ghost Zhan与1649实际选形一致。恢复前两处可保人物辨认和原先的鬼意象，不须改后片为Devil。本 C 不是仅因一个词不同就无条件套用旧名：已完整读本片实际场景，二处没有改名、换人、新属类或不同说话者再造另一绰号的语境根据。

Ghost仍有把人误认幽灵、称谓＋姓误读的成本；Zhan仍损失已有战字意象关联。Old Devil更自然、可阴险而非必亲昵，这些真实优势不抹掉。正因如此，mandatory的最低要求是由原P承担真实窄后继并纠正错误继承；若坚持Devil，须提出当前语境中的实质新取舍与后继审查，不能声称原A已经批准。当前最小建议是两处恢复Old Ghost，既不认证战为姓，也不披露另一完整身份，不扩到279同称或其它魔/鬼字。

## 原20项逐项结论：可接受，条件随完整载体保留

以下编号为 changes 数组0基序号。完整候选和before/after均已逐条读过，不能只凭本表词语在其它锚自动替换。

0. 1701P35：接受Ancient God及Yao/Demon星点协调。眉心八颗与双目两类星的部位、紫色和隐约程度保持；不是说三类星全在眉心，也未凭此段加写每类八颗。
1. 1702P22：接受三族全力的Ancient God/Yao/Demon根。八星和全部力量仍归当前人物；不把爆发强度当真正九星晋阶。
2. 1702P30：接受Luotian Ancient Yao的当地身份回指；并非新生另一妖族或所有Luotian名物的通用替换。
3. 1702P34：接受同场Luotian Ancient Yao，保施受与封灭动作。并不恢复旧将Ancient Yao译Demon的撤案。
4. 1703P26：接受古神/古妖/古魔并列及八星现态；与六本源/第七本源阶段分开，不从星数推出本源圆满。
5. 1704P33：接受三族肉身力量根；此处bodies/身体力量不能被统一成一般spiritual cultivation或实际三人。
6. 1704P34：接受同场三族肉身承接；保上下动作、力量来源与对方反应，不把所有devilish aura改成族类专名。
7. 1710P15：接受cause and effect，不采用karma作为本源全名；仍为当地力量关系，不新增宗教报偿机制或确定因果结局。
8. 1715P21：接受cause and effect，与life and death、truth and illusion按本源列举理解；不拆成三个新术号或三个不同持有人。
9. 1718P16：接受late Emptiness-Mystery。空玄不是空灵/空劫；对手自述与轻视王林的语气仍是他的话，不据此认证伤势已全复、该境无人可伤或王林实际已升阶。
10. 1718P41：接受the soul of the Seven-Colored Immortal Venerable。定冠词联系战老鬼体内当前那一魂；魂涌动并夺取其身体控制，不能把战老鬼本人、当前七彩道人或完整仙尊合成一个“Seven Colors”。
11. 1718P45：接受that of the soul of the Seven-Colored Immortal Venerable。发声不是原战老鬼而是其内之魂，与P41控制过程相接；不误成仙尊全体已经重新合魂归来。
12. 1718P48：接受a soul of the Seven-Colored Immortal Venerable。a保分出一魂的局部范围，不能为了称呼一致改the或抹成完整仙尊。
13. 1719P56：接受完整仙尊所属关系。敌方只把那一魂视作可重视之力的评价，仍是其自负判断；不混同七彩道人，不增全魂聚齐。
14. 1720P10：接受minor cultivator at the Primordial Infant Stage。这里“元婴”借修为称人，不是一个婴体；老者回忆中的渺小/境阶差保持，和1712同根相合，不把人物主语改成脱体元婴。
15. 1720P37：接受Third Step大写协调。让步/即使结构仍是条件，不把设想中的威力改成叙述者确认王林晋阶。
16. 1721P6：接受Third Step，仍是漫长将来可能形成的结果，不变眼前事实或保证能成；元素灵体也不等已集齐所有五行本源。
17. 1722P39：接受Third Step，保持旁观众人的判断声源；下一处会拆解这判断，不能据称呼大写提前认证。
18. 1722P48：接受Third Step，明言王林实际未达、威势借甲而来；不把衣甲力量登记成他自身永久修为。
19. 1723P2：接受Third Step，持续保借来力量、当下身体/神识控制与强弱差；不将当下可战的表现等同已拥有全部仙术或自有境界。

上列20项没有本C要求改动的候选英语或注；24标题和全部段注/单元注亦无因这20项必须另改的内容。两处新增mandatory不因20项通过而消失。Lanmang/蓝芒与Lanmeng/蓝梦按真实中文名根保持区别；本片未发现九宗十三门实际落点，未为跨片集合争议加hold。1696原A的有效窄澄清只按实际第七本源关联消费，形成不等于圆满；不冒复原丢失旧澄清，不重审原30项。

## 后继要求

原P须独立阅读本件和两完整场景，自行形成窄后继，不改冻结原四件。若新增两处称呼恢复，则累计22个en替换、标题/注零改的候选须给完整after与锁；本C再读两处完整场景、后继英语和说明，并核精确累计身份后形成最终四件。既有两轮完整1323阅读继续有效，不因记录元数据变化再复制全章或进行重度校验。本件不改正文、源文、M3、旧P/C/A、正式收据或Git。

冻结承诺：本C亲自全文读回本件后交付bytes/SHA；从交付起此文件不再更改，任何后续判断另作明确后继记录。
