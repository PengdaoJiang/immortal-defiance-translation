# 既裁命名局部承载准备稿

本稿完成派单的426项表示准备：persons 97、organizations 109（含新增37）、titles 220。另处理指定的三多构式和退休接口。本稿已经冻结交付；不是最终 PROJECT P，不是 counter-review／adjudication，不产生 accepted、收据或正式 owner。表中所有标准ID均留空，局部键仅为 `EY01-OWNER::NOM-……`，由唯一最终出口在后续授权流程中统一分配。

当前 M1 为 D9A4；M2 EO→ES→EU subject 已以 rework-required 关闭，版本后继未接受。本稿只消费现有英语裁定和已有中文解释，未消费 EW 草稿，未研究或挑选新英语。旧3338项表不代表完整当前 M2；新增37项保留既有 NOM-003359—NOM-003395 预留号。

## 可承接值与最终P确认

`owner-carriers.jsonl` 是逐项载荷入口，包含标准表实际字段、局部键、继承英语、字段处分、P/A/源锚回指和实际用法记录号。`entities.preparation.tsv` 的270行与 `terms.preparation.tsv` 的156行严格使用现行标准表头，由 `local-row-map.tsv` 绑定到局部键。两张 TSV 是承载草案，标准ID留空、status 为 provisional；不能直接当正式表安装。category 非空值也是依据本项已裁对象/职衔含义的表示提议，由最终P确认标准表路由，不改变中文kind、称名边界或原身份。

418项 `en_preferred` 逐字等于指定 ex 当前主选；8项因已有链冲突或字段条件保空，原当前选择仍逐字保存。83项 pinyin 来自本项受审P明确的全形音写或明确列出的音写比较，仅作为中文转写，不改英文；当前范围内 NAME 无可直接复用的非空全形拼音。其余343项不猜读音、不从中文自动生成拼音，也不新判姓界。NOM-001598、001913、002050的既有异读空间保留。最终P应确认音写比较作为转写字段的承接，不能将“未选作英文”误写为新英文选词。

所有426项均附当前首锚的完整中文段/题头及散列，字面匹配通过。首见顺序继承既裁定位；本稿没有重新通读全书证明最早出现。新组织的有效中文字段取完整中文A、七项返修A及EU限定范围；落实 NOM-003362 四派联盟→SU-000247-P0038、003381 吕家→SU-000655-P0019、003386 孙家→SU-000645-P0035 三处首锚后继。公孙家196同名线索仍未证同指，不自动合并，也不宣布不同人/组织。四圣相关组织及散灵自命仙族保原适用边界，不能借 C07 未闭合的共用背景扩大；白虎圣宗1633两接口不据同形合一。NOM-003087、003250以EU有效说明与 NAME后继承接，旧 NAME-000804/000832只作历史证据。

## 精确交回的字段

| 对象 | 指定ex当前值 | 同链已有值或字段问题 | 本稿处分 |
|---|---|---|---|
| NOM-001913 | 暂拟Cagu | 当前主选为“暂拟Cagu”，含中文拟定标记；同项有效C及AY后继明确Cagu并保Zhagu/Zagu异读。保两端原字，不把中文标记移进英文词头。 | preferred留空，交最终P核既有采用优先级/承载条件 |
| NOM-002469 | the Regressors | 当前主选仍the Regressors；同项C及人物A明确Counterwalkers覆盖。派单指定当前表优先，本稿不自行改表，交回本项采用优先级。 | preferred留空，交最终P核既有采用优先级/承载条件 |
| NOM-002692 | Celestial Venerable Jiang | 当前主选Celestial Venerable Jiang与同基底BX operation 24的已裁after不一致；只交回本项字段，不重裁Heavenly词族。 | preferred留空，交最终P核既有采用优先级/承载条件 |
| NOM-002869 | 4876 | P只在原明确番号/编号处准No. 4876；当前纯数字主选不含Latin letters。保4876及语法，不自行给所有用法补No.。 | preferred留空，交最终P核既有采用优先级/承载条件 |
| NOM-003029 | Moon-Devouring Clan | 当前主选Moon-Devouring Clan与组织完整A所继承R1后继的Devouring Moon Clan不一致；不自行恢复旧义或覆盖当前表。 | preferred留空，交最终P核既有采用优先级/承载条件 |
| NOM-003034 | Grand Intendant | 当前主选Grand Intendant与同基底BX operation 48及称谓A D03的已裁after不一致；只交回本项采用路径。 | preferred留空，交最终P核既有采用优先级/承载条件 |
| NOM-001996 师父 | master / Master（依构式） | 关系称谓、呼语、为师自称和大小写条件不能折成无条件词头 | preferred留空，完整构式随附 |
| NOM-002732 大帝使者 | the Great Emperor's envoy; envoy of the Great Emperor of Dianluo | 当前字段含两个有条件构式 | preferred留空，不自行选一个 |

以上只交回受影响字段，其余既裁值、声源、锚点和条件继续承接。后三类字段空缺另见 `field-dispositions.tsv`：拼音未定343项；类别接口4项；全部行的最终P表示确认、M2有效版本绑定及标准编号尚未进行。这是本准备稿的明确边界，不是新研究、复审或验收任务的派发。

类别保空的4项为 NOM-000929 蚊兽王、001934 小紫、002134 金子、002989 小黑。后三项不为填枚举擅判 person／manifestation。蚊兽王同项旧 TERM-0503 现为 species，与当前中文kind=title的承载约束不兼容，保留既有表值并交回接口，不自行改旧类别或新建标准ID。

## 现有owner与多构式

只发现并检查到4个同形owner接口，完整旧记录随 `owner-reuse-suggestions.jsonl`：NOM-000929↔TERM-0503先解决kind/category接口；NOM-003336祭祀不复用属于祭祀活动NOM-000511的 TERM-0313；NOM-003337苏道不因同字同音合并既有 NOM-001237／ENT-0579 的人格、阶段与记忆声源；NOM-003380散灵自命仙族不自动复用 ENT-0359。没有提出无条件复用，也没有改写这些旧owner。

`conditional-constructions.jsonl` 完整保存 NOM-000030山门、000322师门、001996师父的既裁P构式与源载荷，不重做已有owner。山门保入口/宗门场域等局部指向，石门须实物条件；师门保 school／lineage 的传承/归属条件，不补血缘；师父保关系称谓、呼语、代词自称及大小写条件。三项均未选无条件唯一词头。

## NOM-000813／ENT-0348退休表示

`retired-ENT-0348.proposal.json` 保存 before、proposed_after、原退休A及当前源窗。最小替代表示仅改两个字段：旧记录的结构化 `first_source_unit` 留空，把原 SU-000899（具体P0039）迁入 notes 作为历史首锚。ID、夜无忧旧形、Ye Wuyou旧拼音/英语、deprecated状态和旧说明原值保留，去向仍为 NOM-000514／ENT-0199、当前首锚 SU-000409-P0044。

899的P0039/40/41/43校前均有夜无忧，D9A4校后为叶无忧；409P0044保当前叶无忧。草案保留这一实际历史，不制造第二人、别名、新同一/不同人判断。现行契约允许空first_source_unit但给warning；本稿不改validator。旧A曾保留结构化历史首锚并采用特定代码调整，此处提出的是适配现行未改validator的最小表示替代，**此替代本身仍须最终P确认，不能冒称旧A已经接受该新表示**。

## P/A及实际用法承接

`evidence/items.jsonl` 逐项携带完整原P条目、指定主选、原 materialization 载荷、当前中文字段、NAME继承/后继、源锚及精确回指。P/C原文和A身份均沿原字节；原载荷中的历史角色标签不是本稿签名。完整有效A可由 `provenance.A` 及输入锁定位，局部后继的P由 `provenance.P_after` 定位。没有用本稿生成者冒充既有文学P/C/A。

纠正两处本地回指：NOM-002626的旧P_locator107行只是他项提及，实际本项条目为同文件249行；NOM-003029的132行亦为他项交叉提及，实际本项为366行。只补精确回指，不改输入字节。

十四项接口A仅采用指明操作，禁止整行安装旧预览。本范围内12个精确操作保存在 `evidence/fourteen-precise-operations.json`。NOM-003178天罚殿殿主的旧预览仍含秦九言，故活动说明直接承接A的完整IF06处分：当前源秦九延、旧预览不授权姓名新值；原连续性、声源和不得添another／reborn／false条件照保。旧预览完整保存在证据中而不作为整行安装权。组织五跨度后继A已经采用，相关完整 after载荷照指定ex承接，不把其旧F01/F02/F04重新列为待审。

`evidence/actual-uses.jsonl` 有674条完整材料记录，实际关联本范围48项；其中673条独立锚/跨度均与D9A4当前段落散列和字面核对一致，另1条为四单元五跨度共用采用容器。其余378项并非本基底没有用法，而是没有单独列入该 materialization 流：它们的完整P构式和既有用法说明仍在逐项及共享载荷中继承，不能声称本稿新做426项逐跨度全书复审。

`evidence/inherited-use-carriers.jsonl` 保3个完整共享容器；容器内连带他项仅属原证据，未扩大本稿owner范围。`evidence/scoped-english-overlays.jsonl` 保114条作用于本范围的现行 after／共用载荷。不得仅据主形表丢弃这些冠词、大小写、数、等级、假设/承诺、亲属称谓、说者评价、后出披露和同指限度。

## 自检与未做的工作

54个实际输入文件散列核对通过；426项集合、标准表头、局部键/TSV行映射、类别兼容、418当前英语原值及8保留字段、83音写来源、426首锚字面、674原载荷等值、673现行用法段落散列与跨度、114局部后继、三构式和退休两字段差分均通过。详细结果见 `verification.json`；这是生成者自检，不是独立检查，不运行或宣称完整正式 pipeline QA。

根派单的9输入/506输出及357差分核验属于上游已完成检查，本稿没有据此宣称重新核遍506文件。没有将当前M2或M3记为accepted，没有写正式表、改源文、分配/重排标准ID、代签收据、等待未来M2、扩至M4/TP5或试译。

## 426项紧凑索引

下表的category均按上文为承载提议；“留空”均有逐项处分。完整文学条件、实际值与P/A回指在同序 `owner-carriers.jsonl`／`evidence/items.jsonl`，本表不替代载荷。所有记录仍待最终P确认及后续独立检查。

| 序 | 对象 | 中文 | 表/类别提议 | 中文转写 | preferred承载 | 当前首锚 | 字段情况 |
|---:|---|---|---|---|---|---|---|
| 1 | NOM-000929 | 蚊兽王 | terms/留空 | 留空 | mosquito-beast king | SU-001090-P0006 | 拼音留空；类别留空 |
| 2 | NOM-001537 | 灵武宗 | entities/organization | 留空 | School of Numinous Might | SU-000105-P0001 | 拼音留空 |
| 3 | NOM-001543 | 邪魔宗 | entities/organization | 留空 | School of Baleful Demons | SU-000111-P0004 | 拼音留空 |
| 4 | NOM-001547 | 天罡宗 | entities/organization | 留空 | Tiangang School | SU-000113-P0031 | 拼音留空 |
| 5 | NOM-001548 | 炼器殿 | terms/institution | 留空 | Artifact-Refining Hall | SU-000114-P0065 | 拼音留空 |
| 6 | NOM-001550 | 炼丹宗 | entities/organization | 留空 | Pill-Refining Branch | SU-000116-P0036 | 拼音留空 |
| 7 | NOM-001552 | 凤栾 | entities/person | Fengluan | Fengluan | SU-000121-P0011 | 实值可承接，表路由待P确认 |
| 8 | NOM-001559 | 双修门 | entities/organization | 留空 | Order of Paired Cultivation | SU-000125-P0058 | 拼音留空 |
| 9 | NOM-001568 | 领悟者 | terms/power-title | 留空 | Comprehender | SU-000167-P0034 | 拼音留空 |
| 10 | NOM-001596 | 西家 | entities/organization | 留空 | Xi clan | SU-000852-P0046 | 拼音留空 |
| 11 | NOM-001598 | 武东禅 | entities/person | 留空 | Wudongchan | SU-000910-P0050 | 拼音留空 |
| 12 | NOM-001599 | 一木子 | entities/person | Yimuzi | Yimuzi | SU-000920-P0036 | 实值可承接，表路由待P确认 |
| 13 | NOM-001607 | 紫霞 | entities/person | Zixia | Zixia | SU-001107-P0032 | 实值可承接，表路由待P确认 |
| 14 | NOM-001616 | 河族圣女 | terms/power-title | 留空 | Sacred Lady of the River Clan | SU-001313-P0005 | 拼音留空 |
| 15 | NOM-001631 | 左旋 | entities/person | Zuoxuan | Zuoxuan | SU-001457-P0047 | 实值可承接，表路由待P确认 |
| 16 | NOM-001634 | 罗天老祖 | entities/title-person | 留空 | Ancestor of Luotian | SU-001469-P0056 | 拼音留空 |
| 17 | NOM-001657 | 六欲魔君 | entities/title-person | 留空 | Demon Lord of the Six Desires | SU-000152-P0049 | 拼音留空 |
| 18 | NOM-001660 | 云仙道侣 | entities/title-person | 留空 | Cloud Immortal Couple | SU-000601-P0034 | 拼音留空 |
| 19 | NOM-001686 | 古妖使者 | terms/power-title | 留空 | emissary of the Ancient Demon | SU-000602-P0055 | 拼音留空 |
| 20 | NOM-001688 | 仙界老祖 | entities/title-person | 留空 | Ancestor of the Immortal Realm | SU-000605-P0027 | 拼音留空 |
| 21 | NOM-001689 | 炼羽派 | entities/organization | 留空 | Lianyu School | SU-000610-P0031 | 拼音留空 |
| 22 | NOM-001694 | 四品上仙 | terms/power-title | 留空 | fourth-grade High Immortal | SU-000780-P0011 | 拼音留空 |
| 23 | NOM-001695 | 九品上仙 | terms/power-title | 留空 | ninth-grade High Immortal | SU-000780-P0019 | 拼音留空 |
| 24 | NOM-001696 | 三品天仙 | terms/power-title | 留空 | third-grade Celestial Immortal | SU-000780-P0025 | 拼音留空 |
| 25 | NOM-001697 | 九品天仙 | terms/power-title | 留空 | ninth-grade Celestial Immortal | SU-000780-P0031 | 拼音留空 |
| 26 | NOM-001698 | 二品仙王 | terms/power-title | 留空 | second-grade Immortal King | SU-000780-P0038 | 拼音留空 |
| 27 | NOM-001699 | 六品仙王 | terms/power-title | 留空 | sixth-grade Immortal King | SU-000780-P0045 | 拼音留空 |
| 28 | NOM-001710 | 剑肖十二子 | terms/power-title | 留空 | Twelve Zodiac Sword Adepts | SU-000501-P0045 | 拼音留空 |
| 29 | NOM-001711 | 天运七子 | terms/power-title | 留空 | the Tianyun Seven | SU-000467-P0007 | 拼音留空 |
| 30 | NOM-001716 | 炼魂三宗 | terms/institution | 留空 | the Three Branches of the Soul-Refining School | SU-000368-P0030 | 拼音留空 |
| 31 | NOM-001717 | 炼魂峰 | terms/institution | 留空 | Soul-Refining Peak | SU-000368-P0046 | 拼音留空 |
| 32 | NOM-001718 | 抽魄峰 | terms/institution | 留空 | Soul-Drawing Peak | SU-000370-P0062 | 拼音留空 |
| 33 | NOM-001719 | 锁神峰 | terms/institution | 留空 | Spirit-Locking Peak | SU-000372-P0038 | 拼音留空 |
| 34 | NOM-001728 | 丹魔道 | entities/organization | 留空 | Way of the Pill Demon | SU-000374-P0023 | 拼音留空 |
| 35 | NOM-001730 | 灰衣天运子 | entities/title-person | 留空 | the gray-robed Tianyunzi | SU-000488-P0045 | 拼音留空 |
| 36 | NOM-001803 | 黄鼠狼 | entities/person | Huangshulang | Weasel | SU-000010-P0029 | 实值可承接，表路由待P确认 |
| 37 | NOM-001806 | 黑心王 | entities/person | 留空 | Blackheart Wang | SU-000030-P0002 | 拼音留空 |
| 38 | NOM-001812 | 柳三 | entities/person | Liusan | Liusan | SU-000058-P0017 | 实值可承接，表路由待P确认 |
| 39 | NOM-001814 | 威武镖局 | entities/organization | 留空 | Martial Might Escort Company | SU-000058-P0017 | 拼音留空 |
| 40 | NOM-001815 | 绿林十盟 | entities/organization | 留空 | Ten Greenwood Leagues | SU-000058-P0019 | 拼音留空 |
| 41 | NOM-001816 | 即墨老人 | entities/title-person | 留空 | Old Man Jimo | SU-000062-P0027 | 拼音留空 |
| 42 | NOM-001819 | 藤家 | entities/organization | 留空 | Teng clan | SU-000064-P0009 | 拼音留空 |
| 43 | NOM-001830 | 夜自在 | entities/person | Yezizai | Yezizai | SU-000079-P0001 | 实值可承接，表路由待P确认 |
| 44 | NOM-001839 | 天地老人 | entities/title-person | 留空 | Old Man of Heaven and Earth | SU-000150-P0013 | 拼音留空 |
| 45 | NOM-001846 | 云妃 | entities/title-person | Yunfei | Yunfei | SU-000185-P0012 | 实值可承接，表路由待P确认 |
| 46 | NOM-001850 | 徐离 | entities/person | Xuli | Xuli | SU-000195-P0022 | 实值可承接，表路由待P确认 |
| 47 | NOM-001851 | 开灵会 | terms/institution | 留空 | Spirit-Opening Fair | SU-000195-P0003 | 拼音留空 |
| 48 | NOM-001852 | 开灵大会 | terms/institution | 留空 | Grand Spirit-Opening Fair | SU-000195-P0004 | 拼音留空 |
| 49 | NOM-001855 | 欧阳子 | entities/person | Ouyangzi | Ouyangzi | SU-000208-P0023 | 实值可承接，表路由待P确认 |
| 50 | NOM-001862 | 天一真人 | entities/title-person | 留空 | Perfected Tianyi | SU-000209-P0095 | 拼音留空 |
| 51 | NOM-001867 | 藤九 | terms/power-title | 留空 | Teng Nine | SU-000223-P0038 | 拼音留空 |
| 52 | NOM-001868 | 藤八 | terms/power-title | 留空 | Teng Eight | SU-000224-P0035 | 拼音留空 |
| 53 | NOM-001869 | 藤一 | terms/power-title | 留空 | Teng One | SU-000224-P0041 | 拼音留空 |
| 54 | NOM-001870 | 藤六 | terms/power-title | 留空 | Teng Six | SU-000224-P0056 | 拼音留空 |
| 55 | NOM-001871 | 藤五 | terms/power-title | 留空 | Teng Five | SU-000224-P0072 | 拼音留空 |
| 56 | NOM-001872 | 藤四 | terms/power-title | 留空 | Teng Four | SU-000224-P0078 | 拼音留空 |
| 57 | NOM-001873 | 藤三 | terms/power-title | 留空 | Teng Three | SU-000225-P0001 | 拼音留空 |
| 58 | NOM-001874 | 大牛 | entities/person | Daniu | Daniu | SU-000238-P0012 | 实值可承接，表路由待P确认 |
| 59 | NOM-001876 | 魅姬 | entities/title-person | Meiji | Meiji | SU-000239-P0035 | 实值可承接，表路由待P确认 |
| 60 | NOM-001888 | 冰雪神殿 | terms/institution | 留空 | Temple of Ice and Snow | SU-000266-P0011 | 拼音留空 |
| 61 | NOM-001890 | 婷儿 | entities/person | Ting'er | Ting'er | SU-000278-P0016 | 实值可承接，表路由待P确认 |
| 62 | NOM-001892 | 叱虎 | entities/person | Chihu | Chihu | SU-000290-P0037 | 实值可承接，表路由待P确认 |
| 63 | NOM-001897 | 五行宗 | entities/organization | 留空 | Five Phases School | SU-000298-P0066 | 拼音留空 |
| 64 | NOM-001901 | 展白 | entities/person | Zhanbai | Zhanbai | SU-000314-P0047 | 实值可承接，表路由待P确认 |
| 65 | NOM-001902 | 铁岩 | entities/person | Tieyan | Tieyan | SU-000317-P0045 | 实值可承接，表路由待P确认 |
| 66 | NOM-001905 | 术咒师 | terms/power-title | 留空 | spell adept | SU-000331-P0011 | 拼音留空 |
| 67 | NOM-001906 | 战咒士 | terms/power-title | 留空 | spell warrior | SU-000331-P0011 | 拼音留空 |
| 68 | NOM-001907 | 卡莫 | entities/person | Kamo | Kamo | SU-000332-P0006 | 实值可承接，表路由待P确认 |
| 69 | NOM-001908 | 默墨 | entities/person | Momo | Momo | SU-000332-P0015 | 实值可承接，表路由待P确认 |
| 70 | NOM-001911 | 齿木 | entities/person | Chimu | Chimu | SU-000335-P0045 | 实值可承接，表路由待P确认 |
| 71 | NOM-001912 | 迪牙 | entities/person | Diya | Diya | SU-000336-P0045 | 实值可承接，表路由待P确认 |
| 72 | NOM-001913 | 囃古 | entities/person | 留空 | 留空 | SU-000336-P0045 | 拼音留空；英语单字段保留 |
| 73 | NOM-001916 | 天玉宗 | entities/organization | 留空 | Heavenly Jade School | SU-000346-P0015 | 拼音留空 |
| 74 | NOM-001917 | 地魄门 | entities/organization | 留空 | Earthspirit Order | SU-000346-P0015 | 拼音留空 |
| 75 | NOM-001918 | 人道仙 | entities/organization | 留空 | Rendaoxian School | SU-000346-P0015 | 拼音留空 |
| 76 | NOM-001922 | 火云寨 | entities/organization | 留空 | Firecloud Stockade | SU-000357-P0048 | 拼音留空 |
| 77 | NOM-001923 | 司马 | entities/person | Sima | Sima | SU-000367-P0050 | 实值可承接，表路由待P确认 |
| 78 | NOM-001932 | 魅姬 | entities/title-person | Meiji | Meiji | SU-000388-P0064 | 实值可承接，表路由待P确认 |
| 79 | NOM-001934 | 小紫 | entities/留空 | Xiaozi | Little Violet | SU-000390-P0009 | 类别留空 |
| 80 | NOM-001935 | 玉儿 | entities/person | Yu'er | Yu'er | SU-000396-P0066 | 实值可承接，表路由待P确认 |
| 81 | NOM-001936 | 王氏一族 | entities/organization | 留空 | Wang clan | SU-000397-P0005 | 拼音留空 |
| 82 | NOM-001948 | 虚祖 | entities/title-person | 留空 | Ancestor Xu | SU-000409-P0009 | 拼音留空 |
| 83 | NOM-001960 | 万夫候 | terms/power-title | 留空 | Lord of Ten Thousand Men | SU-000423-P0021 | 拼音留空 |
| 84 | NOM-001961 | 一字并肩王 | terms/power-title | 留空 | Single-Character Prince, Equal to the Emperor | SU-000424-P0010 | 拼音留空 |
| 85 | NOM-001963 | 蛮荒南明 | entities/title-person | 留空 | Nanming of the Wilds | SU-000428-P0028 | 拼音留空 |
| 86 | NOM-001969 | 金甲大汉 | entities/title-person | 留空 | the burly man in golden armor | SU-000445#heading | 拼音留空 |
| 87 | NOM-001973 | 乾家 | entities/organization | 留空 | Qian clan | SU-000450-P0059 | 拼音留空 |
| 88 | NOM-001979 | 苏举 | terms/power-title | 留空 | Su examination graduate | SU-001585-P0003 | 拼音留空 |
| 89 | NOM-001986 | 丹房 | terms/institution | 留空 | alchemy room | SU-000003-P0042 | 拼音留空 |
| 90 | NOM-001991 | 记名弟子 | terms/institution | 留空 | registered disciple | SU-000003-P0041 | 拼音留空 |
| 91 | NOM-001993 | 交易会 | terms/institution | 留空 | trading gathering | SU-000012-P0035 | 拼音留空 |
| 92 | NOM-001994 | 内门弟子 | terms/institution | 留空 | inner disciple | SU-000011-P0024 | 拼音留空 |
| 93 | NOM-001995 | 三师兄 | entities/title-person | 留空 | Third Senior Brother | SU-000002-P0037 | 拼音留空 |
| 94 | NOM-001996 | 师父 | terms/power-title | 留空 | 留空 | SU-000003-P0042 | 拼音留空；英语单字段保留 |
| 95 | NOM-002003 | 药童 | terms/institution | 留空 | alchemical attendant | SU-000003-P0028 | 拼音留空 |
| 96 | NOM-002004 | 杂务处 | terms/institution | 留空 | Office of General Duties | SU-000004-P0020 | 拼音留空 |
| 97 | NOM-002005 | 掌门 | terms/power-title | 留空 | sect leader | SU-000002-P0038 | 拼音留空 |
| 98 | NOM-002011 | 地帅 | terms/power-title | 留空 | Earth Marshal | SU-000573-P0045 | 拼音留空 |
| 99 | NOM-002015 | 李家 | entities/organization | 留空 | Li clan | SU-000736-P0022 | 拼音留空 |
| 100 | NOM-002047 | 内门弟子比试 | terms/institution | 留空 | Inner Disciples' Tournament | SU-000021-P0006 | 拼音留空 |
| 101 | NOM-002048 | 欧阳老者 | entities/title-person | 留空 | the old man surnamed Ouyang | SU-000040-P0017 | 拼音留空 |
| 102 | NOM-002049 | 欧阳师妹 | entities/title-person | 留空 | Junior Sister Ouyang | SU-000042-P0027 | 拼音留空 |
| 103 | NOM-002050 | 朴南子 | entities/person | 留空 | Punanzi | SU-000051-P0028 | 拼音留空 |
| 104 | NOM-002056 | 宋师叔 | entities/title-person | 留空 | Junior Martial Uncle Song | SU-000040-P0020 | 拼音留空 |
| 105 | NOM-002058 | 无为真人 | entities/title-person | 留空 | Perfected Wuwei | SU-000040-P0025 | 拼音留空 |
| 106 | NOM-002059 | 徐师妹 | entities/title-person | 留空 | Junior Sister Xu | SU-000021-P0001 | 拼音留空 |
| 107 | NOM-002065 | 周师姐 | entities/title-person | 留空 | Senior Sister Zhou | SU-000020-P0024 | 拼音留空 |
| 108 | NOM-002066 | 王先生 | entities/title-person | 留空 | Mr Wang | SU-000059-P0021 | 拼音留空 |
| 109 | NOM-002067 | 刘老五 | entities/person | 留空 | Fifth Liu | SU-000059-P0032 | 拼音留空 |
| 110 | NOM-002069 | 二狗 | entities/person | Ergou | Ergou | SU-000060-P0008 | 实值可承接，表路由待P确认 |
| 111 | NOM-002097 | 天云子 | entities/person | Tianyunzi | Tianyunzi | SU-000211-P0053 | 实值可承接，表路由待P确认 |
| 112 | NOM-002116 | 小桃红 | entities/person | Xiaotaohong | Little Peachblossom | SU-000235-P0041 | 实值可承接，表路由待P确认 |
| 113 | NOM-002117 | 王老五 | entities/person | 留空 | Fifth Wang | SU-000235-P0041 | 拼音留空 |
| 114 | NOM-002118 | 孙老二 | entities/person | 留空 | Second Sun | SU-000234-P0061 | 拼音留空 |
| 115 | NOM-002122 | 周木匠 | entities/title-person | 留空 | Carpenter Zhou | SU-000238-P0031 | 拼音留空 |
| 116 | NOM-002123 | 南王世子 | terms/power-title | 留空 | heir to the Prince of the South | SU-000238-P0041 | 拼音留空 |
| 117 | NOM-002126 | 吕掌柜 | entities/title-person | 留空 | Shopkeeper Lü | SU-000240-P0058 | 拼音留空 |
| 118 | NOM-002127 | 曾大哥 | entities/title-person | 留空 | Brother Zeng | SU-000241-P0044 | 拼音留空 |
| 119 | NOM-002128 | 李掌柜 | entities/title-person | 留空 | Shopkeeper Li | SU-000242-P0040 | 拼音留空 |
| 120 | NOM-002134 | 金子 | entities/留空 | Jinzi | Goldie | SU-000244-P0009 | 类别留空 |
| 121 | NOM-002137 | 周家二儿子 | entities/title-person | 留空 | the Zhou family's second son | SU-000257-P0016 | 拼音留空 |
| 122 | NOM-002142 | 雪域修士 | entities/organization | 留空 | cultivators of the Snowlands | SU-000251#heading | 拼音留空 |
| 123 | NOM-002144 | 咒云 | entities/person | Zhouyun | Zhouyun | SU-000260-P0018 | 实值可承接，表路由待P确认 |
| 124 | NOM-002147 | 青松 | entities/person | Qingsong | Qingsong | SU-000251-P0013 | 实值可承接，表路由待P确认 |
| 125 | NOM-002150 | 红蝶师傅 | entities/title-person | 留空 | Hongdie's master | SU-000262-P0004 | 拼音留空 |
| 126 | NOM-002156 | 灌顶大礼 | terms/institution | 留空 | Great Rite of Empowerment | SU-000265-P0010 | 拼音留空 |
| 127 | NOM-002160 | 传道大礼 | terms/institution | 留空 | Great Rite of Dao Transmission | SU-000267-P0030 | 拼音留空 |
| 128 | NOM-002172 | 天目 | entities/person | Tianmu | Tianmu | SU-000383-P0016 | 实值可承接，表路由待P确认 |
| 129 | NOM-002180 | 星务苑 | terms/institution | 留空 | Stellar Affairs Office | SU-000489-P0056 | 拼音留空 |
| 130 | NOM-002183 | 玄冥 | entities/person | Xuanming | Xuanming | SU-000490-P0046 | 实值可承接，表路由待P确认 |
| 131 | NOM-002185 | 天台老人 | entities/title-person | 留空 | Old Man Tiantai | SU-000492-P0012 | 拼音留空 |
| 132 | NOM-002186 | 千琴 | entities/person | Qianqin | Qianqin | SU-000492-P0056 | 实值可承接，表路由待P确认 |
| 133 | NOM-002201 | 玄一 | entities/person | Xuanyi | Xuanyi | SU-000500-P0052 | 实值可承接，表路由待P确认 |
| 134 | NOM-002206 | 十三 | entities/person | 留空 | Thirteen | SU-000519-P0006 | 拼音留空 |
| 135 | NOM-002209 | 天水部落 | entities/organization | 留空 | Heavenwater tribe | SU-000521-P0045 | 拼音留空 |
| 136 | NOM-002212 | 内职 | terms/institution | 留空 | internal post | SU-000527-P0050 | 拼音留空 |
| 137 | NOM-002213 | 外职 | terms/institution | 留空 | field command | SU-000527-P0052 | 拼音留空 |
| 138 | NOM-002215 | 左翼妖将 | terms/power-title | 留空 | Demon General of the Left Wing | SU-000516-P0021 | 拼音留空 |
| 139 | NOM-002226 | 妖将之战 | terms/institution | 留空 | Contest of the Demon Generals | SU-000554-P0049 | 拼音留空 |
| 140 | NOM-002229 | 妖卫 | terms/power-title | 留空 | demon guard | SU-000551-P0052 | 拼音留空 |
| 141 | NOM-002230 | 天水宫 | entities/organization | 留空 | Heavenwater Palace | SU-000596-P0004 | 拼音留空 |
| 142 | NOM-002238 | 暗星宗 | entities/organization | 留空 | Dark Star School | SU-001089-P0004 | 拼音留空 |
| 143 | NOM-002261 | 张家 | entities/organization | 留空 | Zhang clan | SU-000716-P0018 | 拼音留空 |
| 144 | NOM-002262 | 青灵星老祖 | entities/title-person | 留空 | Ancestor of Planet Qingling | SU-000717-P0027 | 拼音留空 |
| 145 | NOM-002264 | 张家 | entities/organization | 留空 | Zhang clan | SU-000719-P0060 | 拼音留空 |
| 146 | NOM-002280 | 四大传承至仙界的修真家族 | terms/institution | 留空 | the Four Great Cultivation Clans of Immortal-Realm Descent | SU-000760-P0049 | 拼音留空 |
| 147 | NOM-002282 | 罗天西域赵家 | entities/organization | 留空 | Zhao clan of western Luotian | SU-000761-P0043 | 拼音留空 |
| 148 | NOM-002284 | 唐家 | entities/organization | 留空 | Tang clan | SU-000762-P0015 | 拼音留空 |
| 149 | NOM-002287 | 八品上仙 | terms/power-title | 留空 | eighth-grade High Immortal | SU-000768-P0045 | 拼音留空 |
| 150 | NOM-002288 | 远古修真家族 | terms/institution | 留空 | primeval cultivation clan | SU-000768-P0013 | 拼音留空 |
| 151 | NOM-002289 | 逍遥子 | entities/person | Xiaoyaozi | Xiaoyaozi | SU-000769-P0062 | 实值可承接，表路由待P确认 |
| 152 | NOM-002298 | 龙道子 | entities/person | Longdaozi | Longdaozi | SU-000804-P0052 | 实值可承接，表路由待P确认 |
| 153 | NOM-002299 | 一品天仙 | terms/power-title | 留空 | first-grade Celestial Immortal | SU-000805-P0009 | 拼音留空 |
| 154 | NOM-002300 | 六品天仙 | terms/power-title | 留空 | sixth-grade Celestial Immortal | SU-000805-P0010 | 拼音留空 |
| 155 | NOM-002301 | 三品仙王 | terms/power-title | 留空 | third-grade Immortal King | SU-000805-P0016 | 拼音留空 |
| 156 | NOM-002302 | 九品仙王 | terms/power-title | 留空 | ninth-grade Immortal King | SU-000805-P0016 | 拼音留空 |
| 157 | NOM-002304 | 上古修真家族 | terms/institution | 留空 | ancient cultivation clan | SU-000684-P0062 | 拼音留空 |
| 158 | NOM-002308 | 姚族天穹使者 | terms/power-title | 留空 | the Yao clan's Sky-Vault envoy | SU-000807-P0021 | 拼音留空 |
| 159 | NOM-002321 | 太古五尊 | terms/power-title | 留空 | Five Venerables of the Primordial Stars | SU-001213-P0050 | 拼音留空 |
| 160 | NOM-002340 | 晨风 | entities/person | Chenfeng | Chenfeng | SU-000842-P0017 | 实值可承接，表路由待P确认 |
| 161 | NOM-002341 | 柔蝶 | entities/person | Roudie | Roudie | SU-000842-P0018 | 实值可承接，表路由待P确认 |
| 162 | NOM-002342 | 圣天候 | entities/person | Shengtianhou | Shengtianhou | SU-000842-P0019 | 实值可承接，表路由待P确认 |
| 163 | NOM-002343 | 云梦 | entities/person | Yunmeng | Yunmeng | SU-000842-P0020 | 实值可承接，表路由待P确认 |
| 164 | NOM-002345 | 流云 | entities/person | Liuyun | Liuyun | SU-000842-P0025 | 实值可承接，表路由待P确认 |
| 165 | NOM-002348 | 火韩子 | entities/person | Huohanzi | Huohanzi | SU-000842-P0028 | 实值可承接，表路由待P确认 |
| 166 | NOM-002355 | 罗天南域陈家 | entities/organization | 留空 | Chen clan of southern Luotian | SU-000847-P0017 | 拼音留空 |
| 167 | NOM-002356 | 罗天南域赵家 | entities/organization | 留空 | Zhao clan of southern Luotian | SU-000847-P0019 | 拼音留空 |
| 168 | NOM-002357 | 罗天南域李家 | entities/organization | 留空 | Li clan of southern Luotian | SU-000847-P0020 | 拼音留空 |
| 169 | NOM-002358 | 郑家 | entities/organization | 留空 | Zheng clan | SU-000847-P0021 | 拼音留空 |
| 170 | NOM-002359 | 苗家 | entities/organization | 留空 | Miao clan | SU-000847-P0022 | 拼音留空 |
| 171 | NOM-002360 | 地炎星孟家 | entities/organization | 留空 | Meng clan of Diyan | SU-000847-P0026 | 拼音留空 |
| 172 | NOM-002361 | 雷云星百里家 | entities/organization | 留空 | Baili clan of Leiyun | SU-000847-P0027 | 拼音留空 |
| 173 | NOM-002362 | 水冥星司空家族 | entities/organization | 留空 | Sikong clan of Shuiming | SU-000847-P0028 | 拼音留空 |
| 174 | NOM-002363 | 地炎星周家 | entities/organization | 留空 | Zhou clan of Diyan | SU-000847-P0029 | 拼音留空 |
| 175 | NOM-002364 | 天蓝星宁家 | entities/organization | 留空 | Ning clan of Tianlan | SU-000847-P0030 | 拼音留空 |
| 176 | NOM-002369 | 雷仙殿接引使 | terms/power-title | 留空 | receiving envoy of the Hall of the Thunder Immortals | SU-000851-P0022 | 拼音留空 |
| 177 | NOM-002371 | 东临星许家 | entities/organization | 留空 | Xu clan of Donglin | SU-000851-P0026 | 拼音留空 |
| 178 | NOM-002372 | 六指修士 | entities/title-person | 留空 | the six-fingered cultivator | SU-000851-P0042 | 拼音留空 |
| 179 | NOM-002376 | 三关六道一线天 | terms/institution | 留空 | the Three Trials, Six Realms, and Thread of Sky | SU-000852-P0049 | 拼音留空 |
| 180 | NOM-002377 | 天地人三关 | terms/institution | 留空 | the Three Trials of Heaven, Earth, and Humanity | SU-000852-P0049 | 拼音留空 |
| 181 | NOM-002378 | 玄通六道 | terms/institution | 留空 | the Six Realms of Mystic Insight | SU-000852-P0049 | 拼音留空 |
| 182 | NOM-002380 | 人之关 | terms/institution | 留空 | Trial of Humanity | SU-000853-P0009 | 拼音留空 |
| 183 | NOM-002382 | 地之关 | terms/institution | 留空 | Trial of Earth | SU-000856-P0039 | 拼音留空 |
| 184 | NOM-002383 | 雷仙殿内殿使者 | terms/power-title | 留空 | Inner Hall envoy of the Hall of the Thunder Immortals | SU-000856-P0047 | 拼音留空 |
| 185 | NOM-002384 | 天之关 | terms/institution | 留空 | Trial of Heaven | SU-000860-P0004 | 拼音留空 |
| 186 | NOM-002385 | 第一仙 | terms/power-title | 留空 | First Immortal | SU-000862-P0014 | 拼音留空 |
| 187 | NOM-002392 | 副品雷仙 | terms/power-title | 留空 | Fupin Thunder Immortal | SU-000865-P0062 | 拼音留空 |
| 188 | NOM-002393 | 正副雷仙 | terms/power-title | 留空 | the Zhengpin and Fupin Thunder Immortals | SU-000865-P0036 | 拼音留空 |
| 189 | NOM-002394 | 第一先锋 | terms/power-title | 留空 | First Vanguard Commander | SU-000865-P0039 | 拼音留空 |
| 190 | NOM-002395 | 第二先锋 | terms/power-title | 留空 | Second Vanguard Commander | SU-000865-P0062 | 拼音留空 |
| 191 | NOM-002400 | 罗天与联盟之战 | terms/institution | 留空 | the war between Luotian and the Alliance | SU-000852-P0014 | 拼音留空 |
| 192 | NOM-002401 | 东西南北四大修军 | entities/organization | 留空 | the four great cultivator armies of the east, west, south, and north | SU-000869-P0004 | 拼音留空 |
| 193 | NOM-002406 | 赤血老祖 | entities/title-person | 留空 | Crimson Blood Ancestor | SU-000888-P0026 | 拼音留空 |
| 194 | NOM-002408 | 两殿四尊八方界 | terms/institution | 留空 | Two Halls, Four Venerables, and Eight Realms | SU-000889-P0039 | 拼音留空 |
| 195 | NOM-002409 | 魂杀二侍 | terms/power-title | 留空 | the two retainers, Soul and Slaughter | SU-000889-P0041 | 拼音留空 |
| 196 | NOM-002412 | 朱雀一脉 | entities/organization | 留空 | Vermilion Bird lineage | SU-000408-P0018 | 拼音留空 |
| 197 | NOM-002413 | 金叶符士 | terms/power-title | 留空 | gold-leaf talisman adept | SU-000894-P0005 | 拼音留空 |
| 198 | NOM-002414 | 杀侍 | terms/power-title | 留空 | Slaughter Retainer | SU-000894-P0040 | 拼音留空 |
| 199 | NOM-002419 | 刑罚长老 | terms/power-title | 留空 | Disciplinary Elder | SU-000898-P0038 | 拼音留空 |
| 200 | NOM-002420 | 地玄殿 | entities/organization | 留空 | Hall of Earth's Mysteries | SU-000900-P0061 | 拼音留空 |
| 201 | NOM-002421 | 屠罗计划 | terms/institution | 留空 | the Slaughter Luotian plan | SU-000900#heading | 拼音留空 |
| 202 | NOM-002425 | 魂侍 | terms/power-title | 留空 | Soul Retainer | SU-000897-P0023 | 拼音留空 |
| 203 | NOM-002430 | 联盟尊者 | terms/power-title | 留空 | Alliance Venerable | SU-000908-P0024 | 拼音留空 |
| 204 | NOM-002439 | 紫烟 | entities/person | Ziyan | Ziyan | SU-000912-P0040 | 实值可承接，表路由待P确认 |
| 205 | NOM-002441 | 四尊 | terms/institution | 留空 | Four Venerables | SU-000889-P0039 | 拼音留空 |
| 206 | NOM-002442 | 贤尊 | terms/power-title | 留空 | Wise Venerable | SU-000916-P0039 | 拼音留空 |
| 207 | NOM-002452 | 界主 | terms/power-title | 留空 | Realm Lord | SU-000895-P0023 | 拼音留空 |
| 208 | NOM-002453 | 副界主 | terms/power-title | 留空 | Deputy Realm Lord | SU-000936-P0047 | 拼音留空 |
| 209 | NOM-002455 | 凌云子 | entities/person | Lingyunzi | Lingyunzi | SU-000937-P0004 | 实值可承接，表路由待P确认 |
| 210 | NOM-002458 | 宝葫芦仙 | terms/power-title | 留空 | Immortals of the Treasure Gourds | SU-000937-P0032 | 拼音留空 |
| 211 | NOM-002461 | 幻虚子 | entities/person | Huanxuzi | Huanxuzi | SU-000938-P0046 | 实值可承接，表路由待P确认 |
| 212 | NOM-002462 | 神魔子 | entities/person | Shenmozi | Shenmozi | SU-000938-P0013 | 实值可承接，表路由待P确认 |
| 213 | NOM-002467 | 含烟 | entities/person | Hanyan | Hanyan | SU-000939-P0060 | 实值可承接，表路由待P确认 |
| 214 | NOM-002469 | 逆行者 | terms/power-title | 留空 | 留空 | SU-001177-P0028 | 拼音留空；英语单字段保留 |
| 215 | NOM-002471 | 神宗大长老 | terms/power-title | 留空 | Grand Elder of the Divine School | SU-001250-P0027 | 拼音留空 |
| 216 | NOM-002472 | 八阶宗派大比 | terms/institution | 留空 | Tournament of the Eighth-Rank Sects | SU-001214-P0014 | 拼音留空 |
| 217 | NOM-002479 | 奇梦谭 | entities/person | Qimengtan | Qimengtan | SU-000944-P0066 | 实值可承接，表路由待P确认 |
| 218 | NOM-002492 | 道号 | terms/institution | 留空 | Dao name | SU-000407-P0030 | 拼音留空 |
| 219 | NOM-002500 | 人级任务 | terms/institution | 留空 | human-grade task | SU-000960-P0028 | 拼音留空 |
| 220 | NOM-002503 | 虚灵上人 | entities/title-person | 留空 | Venerable Xuling | SU-000960-P0030 | 拼音留空 |
| 221 | NOM-002504 | 九级修真国 | terms/institution | 留空 | ninth-rank cultivation country | SU-000768-P0001 | 拼音留空 |
| 222 | NOM-002511 | 青龙第一序列 | terms/power-title | 留空 | first candidate in the Azure Dragon succession | SU-000968-P0027 | 拼音留空 |
| 223 | NOM-002512 | 符文魂祖 | terms/power-title | 留空 | Soul Ancestor of the Talisman Clan | SU-001008-P0005 | 拼音留空 |
| 224 | NOM-002515 | 残刀 | entities/title-person | Candao | Broken Blade | SU-001009-P0046 | 实值可承接，表路由待P确认 |
| 225 | NOM-002516 | 符族圣祖 | entities/title-person | 留空 | Sacred Ancestor of the Talisman Clan | SU-001011#heading | 拼音留空 |
| 226 | NOM-002519 | 朱雀觉醒者 | terms/power-title | 留空 | awakened Vermilion Bird bearer | SU-001013-P0072 | 拼音留空 |
| 227 | NOM-002522 | 符妃 | entities/title-person | 留空 | Talisman Consort | SU-001015-P0011 | 拼音留空 |
| 228 | NOM-002556 | 四大星域圣女 | terms/power-title | 留空 | Sacred Ladies of the Four Great Star Domains | SU-001066-P0023 | 拼音留空 |
| 229 | NOM-002571 | 天地之火灵 | terms/power-title | 留空 | spirit of the fire of Heaven and Earth | SU-001195-P0032 | 拼音留空 |
| 230 | NOM-002581 | 养花人 | entities/title-person | 留空 | Flower Keeper | SU-001202-P0058 | 拼音留空 |
| 231 | NOM-002583 | 尸阴宗第一王 | terms/power-title | 留空 | First King of the Corpse Yin School | SU-001203-P0007 | 拼音留空 |
| 232 | NOM-002596 | 水道门徒 | entities/organization | 留空 | Shuidaozi's followers | SU-001265-P0048 | 拼音留空 |
| 233 | NOM-002604 | 福田派 | entities/organization | 留空 | Field of Merit School | SU-000098-P0025 | 拼音留空 |
| 234 | NOM-002615 | 黄泉宗 | entities/organization | 留空 | Yellow Springs School | SU-000102-P0018 | 拼音留空 |
| 235 | NOM-002616 | 褫 | entities/person | Chi | Chi | SU-000103-P0003 | 实值可承接，表路由待P确认 |
| 236 | NOM-002620 | 魔纹 | entities/person | Mowen | Mowen | SU-000566-P0055 | 实值可承接，表路由待P确认 |
| 237 | NOM-002621 | 邪莲 | entities/person | Xielian | Xielian | SU-000566-P0056 | 实值可承接，表路由待P确认 |
| 238 | NOM-002622 | 暮云 | entities/person | Muyun | Muyun | SU-000567-P0020 | 实值可承接，表路由待P确认 |
| 239 | NOM-002625 | 天魁上人 | entities/title-person | 留空 | Venerable Tiankui | SU-000567-P0047 | 拼音留空 |
| 240 | NOM-002626 | 巨灵门 | entities/organization | 留空 | Giant Spirit Order | SU-000567-P0047 | 拼音留空 |
| 241 | NOM-002629 | 熬迪 | entities/person | Aodi | Aodi | SU-000568-P0016 | 实值可承接，表路由待P确认 |
| 242 | NOM-002633 | 金总管 | entities/title-person | 留空 | Chief Steward Jin | SU-000569-P0014 | 拼音留空 |
| 243 | NOM-002634 | 玉剑门 | entities/organization | 留空 | Jade Sword Order | SU-000572-P0008 | 拼音留空 |
| 244 | NOM-002635 | 天帅 | terms/power-title | 留空 | Heaven Marshal | SU-000572-P0072 | 拼音留空 |
| 245 | NOM-002639 | 玄帅 | terms/power-title | 留空 | Dark Marshal | SU-000576-P0038 | 拼音留空 |
| 246 | NOM-002640 | 宇帅 | terms/power-title | 留空 | Space Marshal | SU-000576-P0040 | 拼音留空 |
| 247 | NOM-002654 | 葛家 | entities/organization | 留空 | Ge clan | SU-000730-P0012 | 拼音留空 |
| 248 | NOM-002670 | 仙妃 | terms/power-title | 留空 | Immortal Consort | SU-001270-P0028 | 拼音留空 |
| 249 | NOM-002671 | 道仙 | terms/power-title | 留空 | Dao Immortal | SU-001270-P0029 | 拼音留空 |
| 250 | NOM-002687 | 金魔子 | entities/person | Jinmozi | Jinmozi | SU-000474-P0038 | 实值可承接，表路由待P确认 |
| 251 | NOM-002688 | 云罗宗 | entities/organization | 留空 | Yunluo School | SU-000474-P0028 | 拼音留空 |
| 252 | NOM-002692 | 姜天尊 | entities/title-person | 留空 | 留空 | SU-000477-P0008 | 拼音留空；英语单字段保留 |
| 253 | NOM-002693 | 水云门 | entities/organization | 留空 | Watercloud Order | SU-000477-P0008 | 拼音留空 |
| 254 | NOM-002694 | 赤裂 | entities/person | Chilie | Chilie | SU-000477-P0036 | 实值可承接，表路由待P确认 |
| 255 | NOM-002696 | 鲲鹏子 | entities/person | Kunpengzi | Kunpengzi | SU-000479-P0056 | 实值可承接，表路由待P确认 |
| 256 | NOM-002704 | 王家老祖 | entities/title-person | 留空 | Ancestor of the Wang Clan | SU-000879-P0054 | 拼音留空 |
| 257 | NOM-002705 | 朱雀星老祖 | entities/title-person | 留空 | Ancestor of Vermilion Bird Planet | SU-000879-P0034 | 拼音留空 |
| 258 | NOM-002706 | 朱雀星守护者 | entities/title-person | 留空 | Guardian of Vermilion Bird Planet | SU-000880-P0006 | 拼音留空 |
| 259 | NOM-002708 | 七凤 | terms/power-title | 留空 | Seven Phoenixes | SU-000882-P0024 | 拼音留空 |
| 260 | NOM-002712 | 怨殿副殿主 | entities/title-person | 留空 | Deputy Master of the Hall of Resentment | SU-000885-P0010 | 拼音留空 |
| 261 | NOM-002718 | 蓝丝族少宗 | terms/power-title | 留空 | heir to the leadership of the Blue Silk Clan | SU-001305-P0020 | 拼音留空 |
| 262 | NOM-002727 | 散灵宗 | entities/organization | 留空 | Sanling School | SU-001331-P0021 | 拼音留空 |
| 263 | NOM-002732 | 大帝使者 | entities/title-person | 留空 | 留空 | SU-001369-P0049 | 拼音留空；英语单字段保留 |
| 264 | NOM-002733 | 大供奉 | terms/power-title | 留空 | Grand Retainer | SU-001370-P0046 | 拼音留空 |
| 265 | NOM-002734 | 人方之关 | terms/institution | 留空 | Trial of the Human Domain | SU-001395-P0057 | 拼音留空 |
| 266 | NOM-002741 | 太古皇神 | terms/power-title | 留空 | Primordial Sovereign God | SU-001661-P0046 | 拼音留空 |
| 267 | NOM-002747 | 天道之主 | terms/power-title | 留空 | Master of the Way of Heaven | SU-001716-P0012 | 拼音留空 |
| 268 | NOM-002759 | 花妃 | entities/title-person | 留空 | Flower Consort | SU-000996#heading | 拼音留空 |
| 269 | NOM-002765 | 五行水散魔首仆 | terms/power-title | 留空 | chief servant of the Five-Phases Water Sanmo | SU-001002-P0063 | 拼音留空 |
| 270 | NOM-002775 | 万炎之主 | entities/title-person | 留空 | Lord of Myriad Flames | SU-001721-P0043 | 拼音留空 |
| 271 | NOM-002778 | 五仙水将 | entities/title-person | 留空 | Wuxian Water General | SU-001722-P0012 | 拼音留空 |
| 272 | NOM-002787 | 记名弟子跻身大赛 | terms/institution | 留空 | Registered Disciples' Advancement Contest | SU-000030-P0011 | 拼音留空 |
| 273 | NOM-002790 | 新人王 | terms/power-title | 留空 | Newcomers' Champion | SU-000021-P0007 | 拼音留空 |
| 274 | NOM-002799 | 紫大人 | entities/title-person | 留空 | Lord Zi | SU-000081-P0047 | 拼音留空 |
| 275 | NOM-002802 | 三级修真国监察使 | terms/power-title | 留空 | inspector for a third-rank cultivation country | SU-000083-P0032 | 拼音留空 |
| 276 | NOM-002806 | 域外资格赛 | terms/institution | 留空 | Outer-Domain Qualification Contest | SU-000086-P0049 | 拼音留空 |
| 277 | NOM-002812 | 灵巧宗 | entities/organization | 留空 | School of Ingenuity | SU-000090-P0016 | 拼音留空 |
| 278 | NOM-002815 | 域外之战 | terms/institution | 留空 | Outer-Domain War | SU-000064-P0005 | 拼音留空 |
| 279 | NOM-002819 | 内海使者 | terms/power-title | 留空 | envoy from the Inner Sea | SU-000138-P0007 | 拼音留空 |
| 280 | NOM-002831 | 仙界十大上品仙宝 | terms/institution | 留空 | the Immortal Realm's Ten Great High-Grade Immortal Treasures | SU-000705-P0046 | 拼音留空 |
| 281 | NOM-002834 | 依附者 | terms/institution | 留空 | pledged follower | SU-000711#heading | 拼音留空 |
| 282 | NOM-002840 | 梦儿 | entities/person | Meng'er | Meng'er | SU-001213-P0052 | 实值可承接，表路由待P确认 |
| 283 | NOM-002841 | 云梦族 | entities/organization | 留空 | Yunmeng Clan | SU-001213-P0052 | 拼音留空 |
| 284 | NOM-002843 | 天罡宗 | entities/organization | 留空 | Tiangang School | SU-001214-P0022 | 拼音留空 |
| 285 | NOM-002857 | 黑魔法王 | entities/title-person | 留空 | Spell King Black Demon | SU-001321-P0030 | 拼音留空 |
| 286 | NOM-002860 | 浩然 | entities/person | Haoran | Haoran | SU-001324-P0018 | 实值可承接，表路由待P确认 |
| 287 | NOM-002861 | 浩昆子 | entities/person | Haokunzi | Haokunzi | SU-001324-P0029 | 实值可承接，表路由待P确认 |
| 288 | NOM-002869 | 4876 | entities/title-person | 留空 | 留空 | SU-000149-P0009 | 拼音留空；英语单字段保留 |
| 289 | NOM-002870 | 毒王魔宫 | entities/organization | 留空 | Poison King's Demon Palace | SU-000185-P0059 | 拼音留空 |
| 290 | NOM-002883 | 一叶催化野人 | terms/power-title | 留空 | one-leaf transformed wild man | SU-000330-P0055 | 拼音留空 |
| 291 | NOM-002884 | 三叶术咒师 | terms/power-title | 留空 | three-leaf spell adept | SU-000331-P0012 | 拼音留空 |
| 292 | NOM-002885 | 五叶术咒师 | terms/power-title | 留空 | five-leaf spell adept | SU-000331-P0019 | 拼音留空 |
| 293 | NOM-002886 | 六叶术咒师 | terms/power-title | 留空 | six-leaf spell adept | SU-000332-P0006 | 拼音留空 |
| 294 | NOM-002887 | 七叶术咒师 | terms/power-title | 留空 | seven-leaf spell adept | SU-000332-P0010 | 拼音留空 |
| 295 | NOM-002888 | 六叶战咒士 | terms/power-title | 留空 | six-leaf spell warrior | SU-000335-P0045 | 拼音留空 |
| 296 | NOM-002895 | 执行者 | entities/title-person | 留空 | the executor of the plan | SU-000415#heading | 拼音留空 |
| 297 | NOM-002897 | 一祖 | entities/title-person | 留空 | First Ancestor | SU-000415-P0022 | 拼音留空 |
| 298 | NOM-002898 | 十叶术咒师 | terms/power-title | 留空 | ten-leaf spell adept | SU-000412-P0052 | 拼音留空 |
| 299 | NOM-002899 | 十一叶术咒师 | terms/power-title | 留空 | eleven-leaf spell adept | SU-000415-P0018 | 拼音留空 |
| 300 | NOM-002900 | 十叶祖灵 | terms/power-title | 留空 | ten-leaf ancestral spirit | SU-000415-P0019 | 拼音留空 |
| 301 | NOM-002901 | 八叶术咒师 | terms/power-title | 留空 | eight-leaf spell adept | SU-000402-P0055 | 拼音留空 |
| 302 | NOM-002902 | 始师 | entities/title-person | 留空 | Ancestral Master | SU-000417-P0039 | 拼音留空 |
| 303 | NOM-002903 | 五祖 | entities/title-person | 留空 | Fifth Ancestor | SU-000409-P0008 | 拼音留空 |
| 304 | NOM-002904 | 三祖 | entities/title-person | 留空 | Third Ancestor | SU-000417-P0045 | 拼音留空 |
| 305 | NOM-002911 | 血奴 | terms/power-title | 留空 | blood thrall | SU-000693-P0021 | 拼音留空 |
| 306 | NOM-002912 | 血卫 | terms/power-title | 留空 | blood guard | SU-000751-P0029 | 拼音留空 |
| 307 | NOM-002923 | 九叶术咒师 | terms/power-title | 留空 | nine-leaf spell adept | SU-000385-P0057 | 拼音留空 |
| 308 | NOM-002926 | 弥勒宗 | entities/organization | 留空 | Maitreya School | SU-000421-P0022 | 拼音留空 |
| 309 | NOM-002932 | 封号问鼎修士 | terms/power-title | 留空 | titled Tripod-Questioning cultivator | SU-000425-P0021 | 拼音留空 |
| 310 | NOM-002937 | 九星族人 | terms/power-title | 留空 | nine-star member of the race | SU-000451-P0025 | 拼音留空 |
| 311 | NOM-002940 | 朱雀山执事 | entities/title-person | 留空 | steward of Zhuque Mountain | SU-000457-P0025 | 拼音留空 |
| 312 | NOM-002945 | 妖帝鲲虚 | entities/title-person | 留空 | Yao Emperor Kunxu | SU-000510-P0011 | 拼音留空 |
| 313 | NOM-002946 | 八大妖帅 | terms/power-title | 留空 | the Eight Demon Marshals | SU-000510-P0011 | 拼音留空 |
| 314 | NOM-002947 | 妖兵 | terms/power-title | 留空 | demon soldier | SU-000510-P0011 | 拼音留空 |
| 315 | NOM-002956 | 天鬼道 | entities/organization | 留空 | Way of Heavenly Ghosts | SU-000515-P0045 | 拼音留空 |
| 316 | NOM-002957 | 鬼真人 | entities/title-person | Guizhenren | Ghost the Perfected | SU-000515-P0045 | 实值可承接，表路由待P确认 |
| 317 | NOM-002964 | 古魔塔珈 | entities/person | 留空 | the Ancient Demon Tajia | SU-000616-P0032 | 拼音留空 |
| 318 | NOM-002965 | 申猴 | entities/title-person | 留空 | Shen Monkey | SU-000617-P0001 | 拼音留空 |
| 319 | NOM-002967 | 墨门 | entities/organization | 留空 | Ink Order | SU-000618-P0020 | 拼音留空 |
| 320 | NOM-002969 | 浮云派 | entities/organization | 留空 | Drifting Cloud School | SU-000618-P0020 | 拼音留空 |
| 321 | NOM-002984 | 封神四子 | terms/power-title | 留空 | Four God-Sealers | SU-000826-P0004 | 拼音留空 |
| 322 | NOM-002985 | 申公老祖 | entities/title-person | 留空 | Ancestor Shengong | SU-000826-P0005 | 拼音留空 |
| 323 | NOM-002987 | 封仙区 | terms/institution | 留空 | Immortal Investiture Zone | SU-000830-P0009 | 拼音留空 |
| 324 | NOM-002989 | 小黑 | entities/留空 | Xiaohei | Little Black | SU-000832-P0005 | 类别留空 |
| 325 | NOM-002998 | 柳长老 | entities/title-person | 留空 | Elder Liu | SU-001246-P0034 | 拼音留空 |
| 326 | NOM-003008 | 古国三大姓 | entities/organization | 留空 | the Three Great Royal Lineages of the Ancient Realm | SU-001529-P0047 | 拼音留空 |
| 327 | NOM-003009 | 双子仙尊 | entities/title-person | 留空 | Twin Immortal Venerable | SU-001532-P0005 | 拼音留空 |
| 328 | NOM-003014 | 天兆上师 | entities/title-person | 留空 | High Master Tianzhao | SU-001536-P0024 | 拼音留空 |
| 329 | NOM-003015 | 罗天西北战线指挥副使 | entities/title-person | 留空 | deputy commander of Luotian's northwestern front | SU-001537-P0014 | 拼音留空 |
| 330 | NOM-003017 | 七彩部落 | entities/organization | 留空 | Seven-Colored tribe | SU-001537-P0042 | 拼音留空 |
| 331 | NOM-003019 | 香火门徒 | terms/institution | 留空 | incense disciples | SU-001313-P0006 | 拼音留空 |
| 332 | NOM-003029 | 月噬一族 | entities/organization | 留空 | 留空 | SU-000930-P0026 | 拼音留空；英语单字段保留 |
| 333 | NOM-003034 | 大司 | terms/power-title | 留空 | 留空 | SU-001351-P0024 | 拼音留空；英语单字段保留 |
| 334 | NOM-003035 | 云落 | entities/person | Yunluo | Yunluo | SU-001351-P0024 | 实值可承接，表路由待P确认 |
| 335 | NOM-003037 | 飘渺族 | entities/organization | 留空 | Ethereal Clan | SU-001354-P0019 | 拼音留空 |
| 336 | NOM-003044 | 落生会第九长老 | entities/title-person | 留空 | Ninth Elder of the Luosheng Council | SU-001362-P0050 | 拼音留空 |
| 337 | NOM-003048 | 大福 | entities/person | Dafu | Big Fortune | SU-001585-P0009 | 实值可承接，表路由待P确认 |
| 338 | NOM-003049 | 念天 | entities/person | Niantian | Niantian | SU-001587-P0023 | 实值可承接，表路由待P确认 |
| 339 | NOM-003050 | 大儒 | terms/power-title | 留空 | great Confucian scholar | SU-001186-P0007 | 拼音留空 |
| 340 | NOM-003069 | 大魂门长老 | terms/power-title | 留空 | elder of the Great Soul Order | SU-001818-P0024 | 拼音留空 |
| 341 | NOM-003073 | 霞姨 | entities/title-person | 留空 | Auntie Xia | SU-000983-P0026 | 拼音留空 |
| 342 | NOM-003074 | 夕萱 | entities/person | Xixuan | Xixuan | SU-000983-P0026 | 实值可承接，表路由待P确认 |
| 343 | NOM-003076 | 木韵 | entities/person | Muyun | Muyun | SU-000983-P0041 | 实值可承接，表路由待P确认 |
| 344 | NOM-003077 | 蝎金 | entities/person | Xiejin | Xiejin | SU-000983-P0041 | 实值可承接，表路由待P确认 |
| 345 | NOM-003085 | 云妖 | entities/title-person | 留空 | the Cloud Yao | SU-000987-P0051 | 拼音留空 |
| 346 | NOM-003087 | 第二分身 | entities/manifestation | 留空 | second double | SU-000987#heading | 拼音留空 |
| 347 | NOM-003099 | 练气士 | terms/power-title | 留空 | qi adept | SU-000584-P0018 | 拼音留空 |
| 348 | NOM-003100 | 昆仑练气士 | entities/organization | 留空 | qi cultivators of Kunlun | SU-000584-P0019 | 拼音留空 |
| 349 | NOM-003109 | 风吟 | entities/person | Fengyin | Fengyin | SU-000589-P0058 | 实值可承接，表路由待P确认 |
| 350 | NOM-003110 | 地魔 | entities/person | Dimo | Dimo | SU-000589-P0060 | 实值可承接，表路由待P确认 |
| 351 | NOM-003115 | 仙龙道 | entities/organization | 留空 | Way of the Immortal Dragon | SU-001675-P0018 | 拼音留空 |
| 352 | NOM-003120 | 云娜 | entities/ancient-god | Yunna | Yunna | SU-001757-P0054 | 实值可承接，表路由待P确认 |
| 353 | NOM-003127 | 天牛使者 | terms/power-title | 留空 | Heavenly Bull emissary | SU-001867-P0007 | 拼音留空 |
| 354 | NOM-003148 | 天人殿 | entities/organization | 留空 | Tianren Hall | SU-001071-P0031 | 拼音留空 |
| 355 | NOM-003149 | 地邪门 | entities/organization | 留空 | Baleful Earth Order | SU-001071-P0031 | 拼音留空 |
| 356 | NOM-003154 | 出云宗 | entities/organization | 留空 | Chuyun School | SU-001076-P0029 | 拼音留空 |
| 357 | NOM-003160 | 云锋子 | entities/title-person | Yunfengzi | Yunfengzi | SU-001498-P0065 | 实值可承接，表路由待P确认 |
| 358 | NOM-003161 | 南云子 | entities/title-person | Nanyunzi | Nanyunzi | SU-001291-P0024 | 实值可承接，表路由待P确认 |
| 359 | NOM-003162 | 太云族 | entities/organization | 留空 | Taiyun Clan | SU-001506-P0038 | 拼音留空 |
| 360 | NOM-003163 | 龙魔族 | entities/organization | 留空 | Dragon Demon Clan | SU-001506-P0040 | 拼音留空 |
| 361 | NOM-003164 | 东迪子 | entities/title-person | Dongdizi | Dongdizi | SU-001506-P0042 | 实值可承接，表路由待P确认 |
| 362 | NOM-003165 | 神宗宗主 | terms/power-title | 留空 | leader of the Divine School | SU-001279-P0015 | 拼音留空 |
| 363 | NOM-003166 | 长尊会副长 | entities/title-person | 留空 | deputy head of the Changzun Council | SU-001506-P0042 | 拼音留空 |
| 364 | NOM-003170 | 香火之民 | terms/institution | 留空 | incense people | SU-001445-P0020 | 拼音留空 |
| 365 | NOM-003171 | 封灭族三老 | terms/power-title | 留空 | Three Elders of the Seal-Extinguishing Clan | SU-001511-P0046 | 拼音留空 |
| 366 | NOM-003178 | 天罚殿殿主 | terms/power-title | 留空 | Master of the Hall of Heaven's Punishment | SU-001513-P0029 | 拼音留空 |
| 367 | NOM-003197 | 道冶子 | entities/person | Daoyezi | Daoyezi | SU-001158-P0032 | 实值可承接，表路由待P确认 |
| 368 | NOM-003202 | 天门道圣女 | entities/title-person | 留空 | Sacred Lady of the Tianmen Dao | SU-001427-P0045 | 拼音留空 |
| 369 | NOM-003203 | 狐猸子老四 | entities/person | 留空 | Fourth Sister Vixen | SU-001427-P0033 | 拼音留空 |
| 370 | NOM-003206 | 入墓考验 | terms/institution | 留空 | tomb-entry trial | SU-001430-P0048 | 拼音留空 |
| 371 | NOM-003207 | 虚火修士 | terms/power-title | 留空 | cultivator of intangible fire | SU-001397-P0008 | 拼音留空 |
| 372 | NOM-003208 | 封幻族 | entities/organization | 留空 | Fenghuan Clan | SU-001433-P0033 | 拼音留空 |
| 373 | NOM-003216 | 太阿罗 | entities/person | Tai'aluo | Tai'aluo | SU-001498-P0020 | 实值可承接，表路由待P确认 |
| 374 | NOM-003220 | 玄炳 | entities/person | Xuanbing | Xuanbing | SU-001291-P0020 | 实值可承接，表路由待P确认 |
| 375 | NOM-003221 | 战仙子 | entities/title-person | Zhanxianzi | Zhanxianzi | SU-001291-P0024 | 实值可承接，表路由待P确认 |
| 376 | NOM-003250 | 小兰 | entities/person | Xiaolan | Little Lan | SU-001413-P0029 | 实值可承接，表路由待P确认 |
| 377 | NOM-003251 | 马帮 | entities/organization | 留空 | the caravan gang | SU-001414-P0015 | 拼音留空 |
| 378 | NOM-003256 | 谋狐 | entities/person | Mouhu | Scheming Fox | SU-001436-P0001 | 实值可承接，表路由待P确认 |
| 379 | NOM-003259 | 始动魔神 | entities/title-person | 留空 | Demon God Shidong | SU-001437-P0040 | 拼音留空 |
| 380 | NOM-003268 | 香火海民 | terms/institution | 留空 | incense sea folk | SU-001444-P0025 | 拼音留空 |
| 381 | NOM-003282 | 远古真仙 | terms/power-title | 留空 | primeval true immortals | SU-001229-P0005 | 拼音留空 |
| 382 | NOM-003287 | 君师 | terms/power-title | 留空 | Sovereign Teacher | SU-001590-P0026 | 拼音留空 |
| 383 | NOM-003291 | 帝师 | entities/title-person | 留空 | Imperial Tutor | SU-001591-P0036 | 拼音留空 |
| 384 | NOM-003294 | 惊仙大儒 | entities/title-person | 留空 | the Great Scholar Who Awed Immortals | SU-001593-P0026 | 拼音留空 |
| 385 | NOM-003305 | 尸阴宗八王 | terms/power-title | 留空 | Eight Kings of the Corpse Yin School | SU-001116-P0028 | 拼音留空 |
| 386 | NOM-003313 | 伴灵之子 | terms/power-title | 留空 | Spirit Companion | SU-001124-P0025 | 拼音留空 |
| 387 | NOM-003321 | 灵元宗 | entities/organization | 留空 | Lingyuan School | SU-001124-P0015 | 拼音留空 |
| 388 | NOM-003336 | 祭祀 | entities/title-person | 留空 | priest | SU-001882-P0013 | 拼音留空 |
| 389 | NOM-003337 | 苏道 | entities/person | Sudao | Sudao | SU-001770-P0026 | 实值可承接，表路由待P确认 |
| 390 | NOM-003359 | 诛天教 | entities/organization | 留空 | Heaven-Slaying Order | SU-000130-P0097 | 拼音留空 |
| 391 | NOM-003360 | 灭魂门 | entities/organization | 留空 | Soul-Extinguishing Order | SU-000130-P0097 | 拼音留空 |
| 392 | NOM-003361 | 天一道教 | entities/organization | Tianyidaojiao | Tianyidaojiao | SU-000130-P0097 | 实值可承接，表路由待P确认 |
| 393 | NOM-003362 | 四派联盟 | entities/organization | 留空 | Alliance of Four Schools | SU-000247-P0038 | 拼音留空 |
| 394 | NOM-003363 | 青木崖 | entities/organization | 留空 | Greenwood Cliff | SU-000250-P0034 | 拼音留空 |
| 395 | NOM-003364 | 青天门 | entities/organization | 留空 | Azure Sky Order | SU-000313-P0028 | 拼音留空 |
| 396 | NOM-003365 | 天涯门 | entities/organization | 留空 | Horizon's Edge Order | SU-000314-P0018 | 拼音留空 |
| 397 | NOM-003366 | 豸魔道 | entities/organization | Zhimodao | Zhimodao | SU-000314-P0040 | 实值可承接，表路由待P确认 |
| 398 | NOM-003367 | 道法门 | entities/organization | 留空 | Order of Dao Arts | SU-001136-P0053 | 拼音留空 |
| 399 | NOM-003368 | 岳魂宗 | entities/organization | 留空 | Mountain Soul School | SU-001136-P0053 | 拼音留空 |
| 400 | NOM-003369 | 遁行派 | entities/organization | 留空 | School of Hidden Passage | SU-001136-P0053 | 拼音留空 |
| 401 | NOM-003370 | 天门道 | entities/organization | 留空 | Way of Heaven's Gate | SU-001427-P0045 | 拼音留空 |
| 402 | NOM-003371 | 青云宗 | entities/organization | 留空 | Azure Cloud School | SU-001241-P0001 | 拼音留空 |
| 403 | NOM-003372 | 世界宗 | entities/organization | 留空 | World School | SU-001802-P0050 | 拼音留空 |
| 404 | NOM-003373 | 松云道 | entities/organization | 留空 | Way of Pine and Cloud | SU-001802-P0057 | 拼音留空 |
| 405 | NOM-003374 | 休生门 | entities/organization | 留空 | Xiusheng Order | SU-001872-P0036 | 拼音留空 |
| 406 | NOM-003375 | 毒魔宗 | entities/organization | 留空 | Poison Demon School | SU-001833-P0019 | 拼音留空 |
| 407 | NOM-003376 | 禁魔宗 | entities/organization | 留空 | Jinmo School | SU-001850-P0057 | 拼音留空 |
| 408 | NOM-003377 | 火噬族 | entities/organization | 留空 | Huoshi Clan | SU-001506-P0039 | 拼音留空 |
| 409 | NOM-003378 | 五行水族 | entities/organization | 留空 | Water Clan of the Five Elements | SU-001386-P0029 | 拼音留空 |
| 410 | NOM-003379 | 塔族 | entities/organization | 留空 | Tower Clan | SU-000972-P0011 | 拼音留空 |
| 411 | NOM-003380 | 仙族 | entities/organization | 留空 | Immortal Clan | SU-001345-P0019 | 拼音留空 |
| 412 | NOM-003381 | 吕家 | entities/organization | 留空 | Lü clan of Donglin | SU-000655-P0019 | 拼音留空 |
| 413 | NOM-003382 | 刘家 | entities/organization | 留空 | Liu clan of Donglin | SU-001472-P0026 | 拼音留空 |
| 414 | NOM-003383 | 寻灵星李家 | entities/organization | 留空 | Li clan of Xunling | SU-001480-P0044 | 拼音留空 |
| 415 | NOM-003384 | 赵家 | entities/organization | 留空 | Zhao clan of Yundong | SU-001480-P0020 | 拼音留空 |
| 416 | NOM-003385 | 许家 | entities/organization | 留空 | Xu clan of Thousand Illusions Planet | SU-000646-P0018 | 拼音留空 |
| 417 | NOM-003386 | 孙家 | entities/organization | 留空 | Sun clan of Ranyun | SU-000645-P0035 | 拼音留空 |
| 418 | NOM-003387 | 赵家 | entities/organization | 留空 | Zhao clan of Ranyun | SU-000663-P0036 | 拼音留空 |
| 419 | NOM-003388 | 千家 | entities/organization | 留空 | Qian clan of Thousand Illusions Planet | SU-000666-P0046 | 拼音留空 |
| 420 | NOM-003389 | 云家 | entities/organization | 留空 | Yun clan of Cloud Sea Planet | SU-000681-P0008 | 拼音留空 |
| 421 | NOM-003390 | 公孙家 | entities/organization | 留空 | Gongsun clan | SU-000866-P0059 | 拼音留空 |
| 422 | NOM-003391 | 大天尊宋家一脉 | entities/organization | 留空 | Song lineage of the Great Heavenly Venerable | SU-001997-P0008 | 拼音留空 |
| 423 | NOM-003392 | 朱雀圣族 | entities/organization | 留空 | Sacred Vermilion Bird Clan | SU-001391-P0042 | 拼音留空 |
| 424 | NOM-003393 | 玄武一族 | entities/organization | 留空 | Black Tortoise Clan | SU-001391-P0057 | 拼音留空 |
| 425 | NOM-003394 | 白虎族 | entities/organization | 留空 | White Tiger Clan | SU-001392-P0043 | 拼音留空 |
| 426 | NOM-003395 | 青龙族 | entities/organization | 留空 | Azure Dragon Clan | SU-001392-P0043 | 拼音留空 |
