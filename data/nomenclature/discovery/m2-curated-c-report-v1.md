# M2 发现层 C 区（V10–V13）策展报告 v1

## 结论

本区已逐题头、逐全文锚审理 **616** 个 scope，并对 first_scope 落在本区的 **9,947** 条 raw 逐条给出唯一处置。形成 **336** 个中文内部 provisional item；其中反向阅读补回而无 raw 直接承载的项目仍保留真实语义首锚，不把正则无命中当作“无新项”。

处置计数：accept **279**，merge **13**，split **2990**，reject **6665**。所有频次字段仅用于描述复现，不参与裁决。

## 边界治理

- 成项入口是一份经全文语境审理的封闭词形表；代码只把已审边界投射回 raw，并验证覆盖。任何后缀、频次或正则规则都不能自动新增 item。
- 明确阻断“数量/指示/动作/方位/领属/长修饰壳＋宗、门、族、界、天尊、本源、力、气、剑、印”等吞句。过长 raw 只有在完整句支持内部名物时才 `split`；壳本身不进入 `zh_form`。
- 人物本体、分身/真身、化名、外部称号分别记录；`戮默`是命名真身，`黑发王林`是先行叙述标签，`刑罚`是后授道号。
- 类名与单件、境界与半步状态/过程、等级与人物称号分别建项。`天尊`阶位不吞并`虚神天尊`等专属尊号；`踏天境`不吞并`半步踏天境`或`踏天一步`。

拒绝原因前十：

- `syntactic-shell-plus-suffix`：1960
- `ordinary-force-state-or-syntax`：1521
- `organization-suffix-overcapture`：1103
- `place-suffix-overcapture`：648
- `heading-rhetoric-not-nomenclature`：408
- `ordinary-object-description`：405
- `relational-title-window`：395
- `quantity-shell-not-term`：184
- `ordinary-institutional-wording`：22
- `name-regex-crossed-syntax`：8

## 13 个本区 seed 的纠偏

- **封尊**（`SU-001498-P0041`）：制度性尊号；首见只由信物证明尊号制度存在，后文才把王林与尊号相联。 不得从SU-001498-P0041倒写王林已经受封；须以其后明确称呼锚建立有效期。
- **召河星域**（`SU-001498-P0058`）：界内四大星域之一的专名 发现层尚未完成逐源N1；正式项须复核同形普通义、近概念和身份有效期。
- **仙罡大陆**（`SU-001530-P0056`）：洞府界之外的主世界大陆，含仙族与古族两大地域 发现层尚未完成逐源N1；正式项须复核同形普通义、近概念和身份有效期。
- **洞府界**（`SU-001625-P0006`）：被七彩仙尊等营造、与仙罡大陆相对的世界/界域。 按地理—宇宙空间处理，不转写为修为层次。
- **大天尊**（`SU-001630-P0014`）：仙罡九阳对应的至高阶位。 阶位与道一/玄罗/武封等专属称号双层建项。
- **大魂门**（`SU-001682-P0054`）：仙罡东部九宗十三门之一，以魂术和幻术见长 发现层尚未完成逐源N1；正式项须复核同形普通义、近概念和身份有效期。
- **玄罗**（`SU-001684-P0037`）：道古一脉人物的整体名号。 首见仅记录与道一并列的大天尊身份；师徒关系按后文生效。
- **道魔宗**（`SU-001833-P0036`）：绿魔洲宗门，修行魔道法门 发现层尚未完成逐源N1；正式项须复核同形普通义、近概念和身份有效期。
- **金尊**（`SU-001900-P0003`）：空劫后期最巅峰、未达到圆满者的仙罡阶位。 以SU-001900-P0003的作者内定义为边界。
- **跃天尊**（`SU-001900-P0009`）：天尊与大天尊间的模糊层次。 SU-001900-P0009为定义锚。
- **戮默**（`SU-001973-P0002`）：黑发王林自我命名的杀戮—默灭真身/第二真身。 SU-001973-P0002自称时才建立名字；后期来源解释不得倒写此前叙述视角。
- **踏天境**（`SU-002041-P0020`）：踏天修炼体系的境界本体。 首个表层命中嵌在‘半步踏天境’中，不能据此断言已完整踏入。
- **定界罗盘**（`SU-002071-P0042`）：逆尘量界所属、被要求归还的定界器物。 首见只有归还请求与所属关系，不虚构既往取得过程。

## M1 未决接口（六个 scope）

- `SU-001473`《此事，无碍！》：ISSUE-M1-FOR-U014B。目录只继承critical，不借名词判断补字；scope记录保留完整挑战说明。
- `SU-001876`《那句话！》：ISSUE-M1-FOR-W0043。目录只继承critical，不借名词判断补字；scope记录保留完整挑战说明。
- `SU-001882`《借雷抹神》：ISSUE-M1-FOR-F082。目录只继承critical，不借名词判断补字；scope记录保留完整挑战说明。
- `SU-001924`《转变！！》：ISSUE-M1-CAND-0024。目录只继承critical，不借名词判断补字；scope记录保留完整挑战说明。
- `SU-001975`《走来！》：ISSUE-M1-FOR-F082。目录只继承critical，不借名词判断补字；scope记录保留完整挑战说明。
- `SU-001994`《道古使团》：ISSUE-M1-FOR-PABAI。目录只继承critical，不借名词判断补字；scope记录保留完整挑战说明。

## 中文溯源路由

所有项目只写中文内部N1检索路线：整词、历史异形、构词组件、小说同族词与反例。对道/佛/儒、称谓、星曜、制度、古典成语分别路由到相应权威中文语料；发现层不写英文候选，也不把“未命中”夸大成“作者首创”。

## 每 kind 固定种子抽样

抽样用于核查已作出的边界裁决，不参与成项。

- `allusion` / `M2C-ITEM-0154` / **隔墙有耳** / `SU-001729#heading`：边界为“整体词形‘隔墙有耳’”；已核对数量、动作、方位与领属壳未吞入。
- `allusion` / `M2C-ITEM-0020` / **灯火阑珊** / `SU-000556-P0003`：边界为“整体词形‘灯火阑珊’”；已核对数量、动作、方位与领属壳未吞入。
- `artifact` / `M2C-ITEM-0226` / **雷帝珠** / `SU-001882-P0042`：边界为“雷帝＋珠”；已核对数量、动作、方位与领属壳未吞入。
- `artifact` / `M2C-ITEM-0013` / **开天斧** / `SU-000300-P0026`：边界为“开天＋斧”；已核对数量、动作、方位与领属壳未吞入。
- `artifact-concept` / `M2C-ITEM-0016` / **道果** / `SU-000360-P0042`：边界为“整体词形‘道果’”；已核对数量、动作、方位与领属壳未吞入。
- `artifact-manifestation` / `M2C-ITEM-0216` / **魂铠** / `SU-001861#heading`：边界为“魂＋铠”；已核对数量、动作、方位与领属壳未吞入。
- `artifact-material` / `M2C-ITEM-0206` / **丹海仙丹** / `SU-001840#heading`：边界为“整体词形‘丹海仙丹’”；已核对数量、动作、方位与领属壳未吞入。
- `artifact-place` / `M2C-ITEM-0053` / **封灭族祭坛** / `SU-001450-P0040`：边界为“整体词形‘封灭族祭坛’”；已核对数量、动作、方位与领属壳未吞入。
- `artifact-technique` / `M2C-ITEM-0153` / **九转心轮** / `SU-001726#heading`：边界为“整体词形‘九转心轮’”；已核对数量、动作、方位与领属壳未吞入。
- `artifact-threshold` / `M2C-ITEM-0030` / **天逆大门** / `SU-000963-P0041`：边界为“天逆大＋门”；已核对数量、动作、方位与领属壳未吞入。
- `body-technique` / `M2C-ITEM-0084` / **仙族不灭体** / `SU-001527#heading`：边界为“整体词形‘仙族不灭体’”；已核对数量、动作、方位与领属壳未吞入。
- `cosmic-law` / `M2C-ITEM-0167` / **仙罡法则** / `SU-001778-P0027`：边界为“整体词形‘仙罡法则’”；已核对数量、动作、方位与领属壳未吞入。
- `cosmological-domain` / `M2C-ITEM-0332` / **逆尘量界** / `SU-002071-P0042`：边界为“逆尘量＋界”；已核对数量、动作、方位与领属壳未吞入。
- `cosmological-place` / `M2C-ITEM-0157` / **三百残原界** / `SU-001744-P0012`：边界为“三百残原＋界”；已核对数量、动作、方位与领属壳未吞入。
- `cosmological-place` / `M2C-ITEM-0024` / **远古仙域** / `SU-000642-P0012`：边界为“整体词形‘远古仙域’”；已核对数量、动作、方位与领属壳未吞入。
- `cosmological-world` / `M2C-ITEM-0334` / **逆尘界** / `SU-002076-P0033`：边界为“逆尘＋界”；已核对数量、动作、方位与领属壳未吞入。
- `cosmological-world` / `M2C-ITEM-0108` / **洞府界** / `SU-001625-P0006`：边界为“洞府＋界”；已核对数量、动作、方位与领属壳未吞入。
- `cultivation-path` / `M2C-ITEM-0047` / **空灭道** / `SU-001348-P0015`：边界为“空灭＋道”；已核对数量、动作、方位与领属壳未吞入。
- `cultivation-path` / `M2C-ITEM-0316` / **踏天路** / `SU-002038#heading`：边界为“踏天＋路”；已核对数量、动作、方位与领属壳未吞入。
- `cultivation-process` / `M2C-ITEM-0324` / **踏天一步** / `SU-002055#heading`：边界为“整体词形‘踏天一步’”；已核对数量、动作、方位与领属壳未吞入。
- `cultivation-rank` / `M2C-ITEM-0103` / **大尊** / `SU-001611-P0054`：边界为“零限定＋大尊”；已核对数量、动作、方位与领属壳未吞入。
- `cultivation-rank` / `M2C-ITEM-0237` / **跃天尊** / `SU-001900-P0009`：边界为“零限定＋跃天尊”；已核对数量、动作、方位与领属壳未吞入。
- `cultivation-realm` / `M2C-ITEM-0046` / **空灭** / `SU-001348-P0015`：边界为“整体词形‘空灭’”；已核对数量、动作、方位与领属壳未吞入。
- `cultivation-realm` / `M2C-ITEM-0319` / **踏天境** / `SU-002041-P0020`：边界为“踏天＋境”；已核对数量、动作、方位与领属壳未吞入。
- `cultivation-stage` / `M2C-ITEM-0036` / **二劫** / `SU-001145-P0012`：边界为“二＋劫”；已核对数量、动作、方位与领属壳未吞入。
- `cultivation-stage-system` / `M2C-ITEM-0012` / **三损** / `SU-000270-P0033`：边界为“整体词形‘三损’”；已核对数量、动作、方位与领属壳未吞入。
- `cultivation-state` / `M2C-ITEM-0318` / **半步踏天境** / `SU-002041-P0020`：边界为“半步踏天＋境”；已核对数量、动作、方位与领属壳未吞入。
- `cultivation-threshold` / `M2C-ITEM-0048` / **空门** / `SU-001357-P0004`：边界为“空＋门”；已核对数量、动作、方位与领属壳未吞入。
- `cultivation-threshold` / `M2C-ITEM-0015` / **天门** / `SU-000313-P0028`：边界为“天＋门”；已核对数量、动作、方位与领属壳未吞入。
- `cultural-concept` / `M2C-ITEM-0115` / **红尘** / `SU-001637-P0040`：边界为“整体词形‘红尘’”；已核对数量、动作、方位与领属壳未吞入。
- `cultural-concept` / `M2C-ITEM-0042` / **师尊如父** / `SU-001255-P0036`：边界为“整体词形‘师尊如父’”；已核对数量、动作、方位与领属壳未吞入。
- `energy` / `M2C-ITEM-0057` / **道古气** / `SU-001474-P0018`：边界为“整体词形‘道古气’”；已核对数量、动作、方位与领属壳未吞入。
- `energy` / `M2C-ITEM-0079` / **涅力** / `SU-001510-P0015`：边界为“整体词形‘涅力’”；已核对数量、动作、方位与领属壳未吞入。
- `energy-geography` / `M2C-ITEM-0177` / **地火主脉** / `SU-001796-P0010`：边界为“整体词形‘地火主脉’”；已核对数量、动作、方位与领属壳未吞入。
- `formation` / `M2C-ITEM-0119` / **转轮阵法** / `SU-001650-P0009`：边界为“转轮＋阵法”；已核对数量、动作、方位与领属壳未吞入。
- `formation` / `M2C-ITEM-0118` / **生死大阵** / `SU-001642-P0050`：边界为“生死＋大阵”；已核对数量、动作、方位与领属壳未吞入。
- `formation-class` / `M2C-ITEM-0054` / **星阵** / `SU-001469-P0001`：边界为“星＋阵”；已核对数量、动作、方位与领属壳未吞入。
- `formation-system` / `M2C-ITEM-0151` / **五行阵** / `SU-001719-P0042`：边界为“五行＋阵”；已核对数量、动作、方位与领属壳未吞入。
- `formation-technique` / `M2C-ITEM-0158` / **七伏杀** / `SU-001752#heading`：边界为“整体词形‘七伏杀’”；已核对数量、动作、方位与领属壳未吞入。
- `institution` / `M2C-ITEM-0292` / **道古使团** / `SU-001994#heading`：边界为“整体词形‘道古使团’”；已核对数量、动作、方位与领属壳未吞入。
- `institution-system` / `M2C-ITEM-0125` / **九宗十三门** / `SU-001682-P0054`：边界为“九宗十三＋门”；已核对数量、动作、方位与领属壳未吞入。
- `institutional-artifact` / `M2C-ITEM-0207` / **魂一令** / `SU-001842#heading`：边界为“整体词形‘魂一令’”；已核对数量、动作、方位与领属壳未吞入。
- `institutional-mark` / `M2C-ITEM-0041` / **战印** / `SU-001236-P0047`：边界为“战＋印”；已核对数量、动作、方位与领属壳未吞入。
- `institutional-ritual` / `M2C-ITEM-0277` / **册封大典** / `SU-001964-P0055`：边界为“整体词形‘册封大典’”；已核对数量、动作、方位与领属壳未吞入。
- `institutional-text` / `M2C-ITEM-0023` / **圣旨** / `SU-000625-P0020`：边界为“整体词形‘圣旨’”；已核对数量、动作、方位与领属壳未吞入。
- `lineage-name` / `M2C-ITEM-0037` / **封灭** / `SU-001198#heading`：边界为“整体词形‘封灭’”；已核对数量、动作、方位与领属壳未吞入。
- `lineage-organization` / `M2C-ITEM-0296` / **道古皇族** / `SU-001994-P0064`：边界为“道古皇＋族”；已核对数量、动作、方位与领属壳未吞入。
- `lineage-organization` / `M2C-ITEM-0076` / **侍剑一族** / `SU-001507-P0010`：边界为“侍剑一＋族”；已核对数量、动作、方位与领属壳未吞入。
- `lineage-system` / `M2C-ITEM-0033` / **古之三族** / `SU-001051#heading`：边界为“古之三＋族”；已核对数量、动作、方位与领属壳未吞入。
- `manifestation` / `M2C-ITEM-0166` / **本源真身** / `SU-001775-P0028`：边界为“整体词形‘本源真身’”；已核对数量、动作、方位与领属壳未吞入。
- `manifestation` / `M2C-ITEM-0150` / **天运本尊** / `SU-001711-P0043`：边界为“整体词形‘天运本尊’”；已核对数量、动作、方位与领属壳未吞入。
- `manifestation-state` / `M2C-ITEM-0281` / **黑发王林** / `SU-001972#heading`：边界为“整体词形‘黑发王林’”；已核对数量、动作、方位与领属壳未吞入。
- `material` / `M2C-ITEM-0199` / **空间石** / `SU-001829-P0012`：边界为“整体词形‘空间石’”；已核对数量、动作、方位与领属壳未吞入。
- `material` / `M2C-ITEM-0182` / **解魂** / `SU-001811-P0058`：边界为“整体词形‘解魂’”；已核对数量、动作、方位与领属壳未吞入。
- `nickname` / `M2C-ITEM-0259` / **金大仙** / `SU-001930#heading`：边界为“整体词形‘金大仙’”；已核对数量、动作、方位与领属壳未吞入。
- `office-title` / `M2C-ITEM-0308` / **道古国师** / `SU-002024-P0042`：边界为“道古＋国师”；已核对数量、动作、方位与领属壳未吞入。
- `office-title` / `M2C-ITEM-0225` / **道魔宗主** / `SU-001880#heading`：边界为“道魔＋宗主”；已核对数量、动作、方位与领属壳未吞入。
- `organization` / `M2C-ITEM-0264` / **死宗** / `SU-001935-P0052`：边界为“死＋宗”；已核对数量、动作、方位与领属壳未吞入。
- `organization` / `M2C-ITEM-0276` / **仙道殿** / `SU-001964-P0055`：边界为“仙道＋殿”；已核对数量、动作、方位与领属壳未吞入。
- `person-name` / `M2C-ITEM-0329` / **司南** / `SU-002060-P0047`：边界为“整体词形‘司南’”；已核对数量、动作、方位与领属壳未吞入。
- `person-name` / `M2C-ITEM-0164` / **秦梅** / `SU-001773-P0013`：边界为“整体词形‘秦梅’”；已核对数量、动作、方位与领属壳未吞入。
- `place` / `M2C-ITEM-0008` / **五行星** / `SU-000233-P0046`：边界为“整体词形‘五行星’”；已核对数量、动作、方位与领属壳未吞入。
- `place` / `M2C-ITEM-0181` / **赤红山** / `SU-001811-P0021`：边界为“赤红＋山”；已核对数量、动作、方位与领属壳未吞入。
- `place-organization` / `M2C-ITEM-0284` / **禁宫** / `SU-001979-P0020`：边界为“整体词形‘禁宫’”；已核对数量、动作、方位与领属壳未吞入。
- `place-organization` / `M2C-ITEM-0278` / **仙族皇宫** / `SU-001965-P0001`：边界为“整体词形‘仙族皇宫’”；已核对数量、动作、方位与领属壳未吞入。
- `place-system` / `M2C-ITEM-0258` / **古族三十六郡** / `SU-001929-P0042`：边界为“古族三十六＋郡”；已核对数量、动作、方位与领属壳未吞入。
- `poetic-compound` / `M2C-ITEM-0289` / **曲终人散空愁暮** / `SU-001990#heading`：边界为“整体词形‘曲终人散空愁暮’”；已核对数量、动作、方位与领属壳未吞入。
- `poetic-compound` / `M2C-ITEM-0313` / **刑罚戮默** / `SU-002037#heading`：边界为“整体词形‘刑罚戮默’”；已核对数量、动作、方位与领属壳未吞入。
- `rank-alias` / `M2C-ITEM-0236` / **虚天尊** / `SU-001900-P0009`：边界为“虚＋天尊”；已核对数量、动作、方位与领属壳未吞入。
- `rank-manifestation` / `M2C-ITEM-0288` / **大天尊之阳** / `SU-001988#heading`：边界为“整体词形‘大天尊之阳’”；已核对数量、动作、方位与领属壳未吞入。
- `rank-prophecy` / `M2C-ITEM-0306` / **十阳** / `SU-002012-P0024`：边界为“整体词形‘十阳’”；已核对数量、动作、方位与领属壳未吞入。
- `rank-system` / `M2C-ITEM-0128` / **九阳尊** / `SU-001684-P0037`：边界为“整体词形‘九阳尊’”；已核对数量、动作、方位与领属壳未吞入。
- `scripture-technique` / `M2C-ITEM-0322` / **无量劫经** / `SU-002051-P0036`：边界为“整体词形‘无量劫经’”；已核对数量、动作、方位与领属壳未吞入。
- `seal-technique` / `M2C-ITEM-0280` / **禁锢封印** / `SU-001969-P0025`：边界为“禁锢封＋印”；已核对数量、动作、方位与领属壳未吞入。
- `seal-technique` / `M2C-ITEM-0222` / **六指魔印** / `SU-001874-P0032`：边界为“六指魔＋印”；已核对数量、动作、方位与领属壳未吞入。
- `soul-entity` / `M2C-ITEM-0189` / **天牛死魂** / `SU-001820#heading`：边界为“整体词形‘天牛死魂’”；已核对数量、动作、方位与领属壳未吞入。
- `soul-entity` / `M2C-ITEM-0179` / **地火子脉龙魂** / `SU-001802-P0006`：边界为“整体词形‘地火子脉龙魂’”；已核对数量、动作、方位与领属壳未吞入。
- `soul-manifestation` / `M2C-ITEM-0014` / **第三魂** / `SU-000301-P0040`：边界为“整体词形‘第三魂’”；已核对数量、动作、方位与领属壳未吞入。
- `soul-manifestation` / `M2C-ITEM-0134` / **第二魂** / `SU-001685-P0012`：边界为“整体词形‘第二魂’”；已核对数量、动作、方位与领属壳未吞入。
- `soul-system` / `M2C-ITEM-0132` / **七魄** / `SU-001685#heading`：边界为“整体词形‘七魄’”；已核对数量、动作、方位与领属壳未吞入。
- `soul-system` / `M2C-ITEM-0133` / **三魂七魄** / `SU-001685#heading`：边界为“整体词形‘三魂七魄’”；已核对数量、动作、方位与领属壳未吞入。
- `source-principle` / `M2C-ITEM-0043` / **因果本源** / `SU-001267-P0004`：边界为“因果＋本源”；已核对数量、动作、方位与领属壳未吞入。
- `source-principle` / `M2C-ITEM-0101` / **雷本源** / `SU-001606-P0014`：边界为“雷＋本源”；已核对数量、动作、方位与领属壳未吞入。
- `source-system` / `M2C-ITEM-0152` / **五行本源** / `SU-001721-P0008`：边界为“五行＋本源”；已核对数量、动作、方位与领属壳未吞入。
- `species` / `M2C-ITEM-0279` / **天狮兽** / `SU-001966-P0037`：边界为“整体词形‘天狮兽’”；已核对数量、动作、方位与领属壳未吞入。
- `species-class` / `M2C-ITEM-0009` / **远古凶兽** / `SU-000240-P0015`：边界为“整体词形‘远古凶兽’”；已核对数量、动作、方位与领属壳未吞入。
- `species-entity` / `M2C-ITEM-0040` / **仙龙** / `SU-001211-P0015`：边界为“整体词形‘仙龙’”；已核对数量、动作、方位与领属壳未吞入。
- `species-manifestation` / `M2C-ITEM-0283` / **龙鬼** / `SU-001975-P0048`：边界为“整体词形‘龙鬼’”；已核对数量、动作、方位与领属壳未吞入。
- `species-manifestation` / `M2C-ITEM-0323` / **九头雾兽** / `SU-002054-P0015`：边界为“整体词形‘九头雾兽’”；已核对数量、动作、方位与领属壳未吞入。
- `species-relation` / `M2C-ITEM-0063` / **本命之兽** / `SU-001489-P0048`：边界为“整体词形‘本命之兽’”；已核对数量、动作、方位与领属壳未吞入。
- `spirit-collective` / `M2C-ITEM-0317` / **一百零八灵** / `SU-002039#heading`：边界为“整体词形‘一百零八灵’”；已核对数量、动作、方位与领属壳未吞入。
- `spirit-entity` / `M2C-ITEM-0021` / **灵神** / `SU-000571-P0043`：边界为“整体词形‘灵神’”；已核对数量、动作、方位与领属壳未吞入。
- `substance` / `M2C-ITEM-0140` / **古祖魂血** / `SU-001699-P0055`：边界为“整体词形‘古祖魂血’”；已核对数量、动作、方位与领属壳未吞入。
- `technique` / `M2C-ITEM-0078` / **破魂一剑** / `SU-001507-P0012`：边界为“破魂一＋剑”；已核对数量、动作、方位与领属壳未吞入。
- `technique` / `M2C-ITEM-0219` / **残夜变** / `SU-001868#heading`：边界为“整体词形‘残夜变’”；已核对数量、动作、方位与领属壳未吞入。
- `technique-alias` / `M2C-ITEM-0052` / **三命** / `SU-001426-P0007`：边界为“整体词形‘三命’”；已核对数量、动作、方位与领属壳未吞入。
- `technique-manifestation` / `M2C-ITEM-0138` / **古道三分神** / `SU-001696-P0043`：边界为“整体词形‘古道三分神’”；已核对数量、动作、方位与领属壳未吞入。
- `technique-manifestation` / `M2C-ITEM-0194` / **魂衍道雷** / `SU-001822#heading`：边界为“整体词形‘魂衍道雷’”；已核对数量、动作、方位与领属壳未吞入。
- `technique-structure` / `M2C-ITEM-0135` / **幻中幻** / `SU-001689#heading`：边界为“整体词形‘幻中幻’”；已核对数量、动作、方位与领属壳未吞入。
- `technique-system` / `M2C-ITEM-0287` / **诅术** / `SU-001985#heading`：边界为“诅＋术”；已核对数量、动作、方位与领属壳未吞入。
- `technique-system` / `M2C-ITEM-0173` / **多重幻术** / `SU-001792-P0009`：边界为“多重幻＋术”；已核对数量、动作、方位与领属壳未吞入。
- `time-concept` / `M2C-ITEM-0120` / **纪元** / `SU-001654#heading`：边界为“整体词形‘纪元’”；已核对数量、动作、方位与领属壳未吞入。
- `title` / `M2C-ITEM-0095` / **虚神天尊** / `SU-001573-P0056`：边界为“虚神＋天尊”；已核对数量、动作、方位与领属壳未吞入。
- `title` / `M2C-ITEM-0295` / **计都皇子** / `SU-001994-P0061`：边界为“计都＋皇子”；已核对数量、动作、方位与领属壳未吞入。
- `title-group` / `M2C-ITEM-0031` / **八妃** / `SU-000996-P0034`：边界为“整体词形‘八妃’”；已核对数量、动作、方位与领属壳未吞入。
- `trial-system` / `M2C-ITEM-0244` / **天尊涅** / `SU-001912#heading`：边界为“整体词形‘天尊涅’”；已核对数量、动作、方位与领属壳未吞入。
- `tribulation` / `M2C-ITEM-0104` / **我意劫** / `SU-001617#heading`：边界为“我意＋劫”；已核对数量、动作、方位与领属壳未吞入。
- `tribulation` / `M2C-ITEM-0105` / **幻真劫** / `SU-001618#heading`：边界为“幻真＋劫”；已核对数量、动作、方位与领属壳未吞入。
- `tribulation-system` / `M2C-ITEM-0230` / **魂三劫** / `SU-001896#heading`：边界为“魂三＋劫”；已核对数量、动作、方位与领属壳未吞入。
- `will-manifestation` / `M2C-ITEM-0186` / **烛火意志** / `SU-001815#heading`：边界为“整体词形‘烛火意志’”；已核对数量、动作、方位与领属壳未吞入。

## 机械自检

- item：336 行；词形唯一 336；kind 分布 `{"allusion": 10, "artifact": 18, "artifact-concept": 1, "artifact-manifestation": 1, "artifact-material": 1, "artifact-place": 1, "artifact-technique": 1, "artifact-threshold": 1, "body-technique": 1, "cosmic-law": 1, "cosmological-domain": 1, "cosmological-place": 4, "cosmological-world": 3, "cultivation-path": 2, "cultivation-process": 1, "cultivation-rank": 5, "cultivation-realm": 2, "cultivation-stage": 1, "cultivation-stage-system": 1, "cultivation-state": 1, "cultivation-threshold": 3, "cultural-concept": 5, "energy": 3, "energy-geography": 1, "formation": 6, "formation-class": 1, "formation-system": 1, "formation-technique": 1, "institution": 1, "institution-system": 1, "institutional-artifact": 1, "institutional-mark": 1, "institutional-ritual": 1, "institutional-text": 1, "lineage-name": 1, "lineage-organization": 17, "lineage-system": 1, "manifestation": 3, "manifestation-state": 1, "material": 3, "nickname": 1, "office-title": 5, "organization": 20, "person-name": 31, "place": 39, "place-organization": 4, "place-system": 1, "poetic-compound": 5, "rank-alias": 1, "rank-manifestation": 1, "rank-prophecy": 1, "rank-system": 1, "scripture-technique": 1, "seal-technique": 4, "soul-entity": 7, "soul-manifestation": 2, "soul-system": 2, "source-principle": 10, "source-system": 1, "species": 1, "species-class": 1, "species-entity": 1, "species-manifestation": 2, "species-relation": 1, "spirit-collective": 1, "spirit-entity": 1, "substance": 1, "technique": 27, "technique-alias": 1, "technique-manifestation": 2, "technique-structure": 1, "technique-system": 7, "time-concept": 1, "title": 32, "title-group": 1, "trial-system": 1, "tribulation": 5, "tribulation-system": 1, "will-manifestation": 1}`。
- raw disposition：9,947 行、raw_id 唯一且与C区全集完全相等；每项 recommendation 仅为 accept/reject/merge/split。
- scope review：616 行，V10–V13全集完全覆盖；每个no-new scope均有题头、正文锚数和反向挑战，不由机器空召回代替。
- 所有item首锚和早/中/晚代表锚均在critical SQLite中存在；十三个seed全部存在且应用语义纠偏。
- UTF-8无BOM写出；未出现替换字符U+FFFD；未含拼音、英文候选、平台或既有英译证据。
