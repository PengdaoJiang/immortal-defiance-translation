# job-02：既裁载荷局部差分与对应说明

状态：机械准备，未安装、未接受；不构成文学生产、复核或裁定。

## 基底与范围

- 冻结基底：FB build/cli-construction/m3-owner-preparation-single-combination-20261011-fb/job-01/build/candidate-combination，output-locks.json SHA256 4AB385BBCB54784765B29C4C00BE39F5D84D14A5943E124630372B3DCA6175CB。
- FD独立报告SHA256 C46F3BACA4570845DE66ECC2C6C19CD71F66ED5C6EF793D0B17B8BA4FDBCB747复用：其核验覆盖676项输入、549个外层、544个候选；本 job 不重做全树检查。
- 给定组合基底的计数为3355主选、3348个REND链接、7个多构式；固定REND 4349–6969、TERM 789–1309、ENT 1012–1557沿用。43,723是聚合记录，不是唯一用法数。本 job不更动或重排这些ID。
- 派单入口记载M1 D9A4后继已安装、M2快照stale且版本后继待独立接受。本稿只绑定冻结基底，不据此推断期间正式M2状态，也不读取变化中的正式表。
- 本稿范围为24项owner英文hold、7项P单字段hold、20对象/10组共享P行；重叠去重后共39个唯一对象。30个对象有局部after差分，另9个为共享P行中实值不变的对照项，均在关联表明确保留；每条差分给出before、after实值、条件及source key。
- 只使用已有候选键作carrier定位；不新分配/重排任何REND/TERM/ENT/FORM，不回填owner en_preferred，不改FB、正式表、P/C/A、输入或宿主文件。多构式after主字段留空，实际形式按条件列出，不拼接斜线或分号主选。
- 这份准备不形成安装、接受、生产者冻结、独立复核、裁定或收据。

## 24项 owner 英文 hold

| item | before | after / 条件 |
| --- | --- | --- |
| NOM-000909 | the sacred grounds of Kunxu | **the Realm of Kunxu**；Kunxu只在已明确指称时短称；FORM487的sacred grounds保留给圣地，不与Kunxu Star Domain合并。 |
| NOM-001674 | Luotian's Northern Region | **Luotian's Southern Region**；South Luotian仅作上下文清楚时的短式；NOM-001673仍为Northern。 |
| NOM-001765 | fragments of Tu Si's consciousness | **fragments of Tusi's consciousness**；保留意识片段，不改soul。 |
| NOM-001913 | 暂拟Cagu | **Cagu**；删暂拟，Zhagu/Zagu仅字典异读，不宣称作者定音。 |
| NOM-001996 | master / Master | 主字段空；关系述说master，直接呼语Master；为师依上下文用I/your master；家师my master；先师仅在已知状态时my late master。保留“Beware of Master”。 |
| NOM-002021 | Shift Forms | **Shift**；呼语Shift!；动作句按具体位移对象；2330 Exchange Places及组合“Shift, Exchange Places!”按各自条件。 |
| NOM-002469 | the Regressors | **the Counterwalkers**；a Counterwalker、the arts of the Counterwalkers及“Summon the Counterwalkers!”按当地语法和召语；不把每次召语认作真实召人。 |
| NOM-002566 | the Metal Trial | **the Earth Trial**；NOM-002565仍为Metal Trial，保五行分支。 |
| NOM-002578 | fire of anger（力量） | **fire of anger**；具名能力按句法用the fire of anger；普通怒意仍用anger/fury等，删中文用途标签。 |
| NOM-002662 | spirit of the Profound Yin Cauldron | **spirit of the Mystic Yin Cauldron**；the cauldron spirit仅在指称已知时短用；女形不证亡女。 |
| NOM-002692 | Celestial Venerable Jiang | **Heavenly Venerable Jiang**；Jiang为姓，不补given name，不以后期境级改早期称呼。 |
| NOM-002732 | the Great Emperor's envoy; envoy of the Great Emperor of Dianluo | 主字段空；所指已明且不需实名时用前式；Dianluo已披露且需明确身份时用后式。无固定正式头衔/钦差权限/外交品级。 |
| NOM-002792 | the Rear Mountain | **the Hengyue Sect's Rear Mountain**；the Rear Mountain仅在本地对象明确时短用；与NOM-002036分开。 |
| NOM-002869 | 4876 | **4876**不变；No. 4876仅原文明确编号时；自报/追责裸写4876；four-eight-seven-six仅明示读数字时。不加逗号或格式No.。 |
| NOM-003004 | Defier's bead | **Counterwalker bead**；a/the及复数按句法；必要解释beads with the arts of the Counterwalkers sealed inside。较新局部A覆盖旧值；不回退Defier's bead，不自由使用Counterwalker's bead。 |
| NOM-003029 | Moon-Devouring Clan | **Devouring Moon Clan**；不说吞食实体月；与NOM-000873、NOM-001011分开，不推每个成员都能吞神。 |
| NOM-003034 | Grand Intendant | **Grand Diviner**；用Grand Diviner Yunluo / the Grand Diviner of the Changzun Council；保推衍、筹谋、军事指挥，不增神官或预言必准。 |
| NOM-003078 | Wind Yao Commandery | **Wood Yao Commandery**；NOM-000883保Wind。 |
| NOM-003081 | the fifth immortal abode | **the fourth immortal abode**；NOM-003079保第五。 |
| NOM-003084 | Cloud Yao Commandery | **Cloud Yao Tower**；NOM-003083保郡名。 |
| NOM-003289 | Mount Su | **Mount Su Temple**；NOM-003290保Mount Su，不加僧团/宗教身份。 |
| NOM-003296 | 空主字段；raw Wu / the state of Wu | 主字段继续空；Wu为国别已明的短式，the state of Wu用于需显政治体时；不因皇帝改Kingdom/Empire。 |
| NOM-003297 | 空主字段；raw错接Wu / the state of Wu | 主字段继续空；修正为Sun（国别已明短式）/the state of Sun（首名或需明类）；不作sun、Grandson或Gongsun。 |
| NOM-003314 | Binggu Forest | **Bingu Forest**；bin+gu拼作Bingu；Forest和原地域限制保留。 |

## 7项单字段P hold

与上表重合3项（1996、3296、3297），按item只输出一份after。无单一主选的地方仍留空、不建rendering ID。

| item | 构式与条件 |
| --- | --- |
| NOM-000030 | sect entrance用于实际入口/进出；sect grounds用于广域、借用入口或无实体门；the sect's seat用于整星；six seats of the sect用于六个星上驻所；joined no sect用于否定加入。石门、寨门是别项。 |
| NOM-000322 | one's school表归属共同体；one's lineage表传承/师承来源，不作血缘或唯一宗门。 |
| NOM-001996 | master为关系述语，Master为直接呼语；为师/家师/先师依上表的已裁语境处理。 |
| NOM-000175 | a sea of blood / the sea of blood依新提及/已知所指选冠词；仅源文支持时为临时超自然空间；小写，不并尸山血海成语。 |
| NOM-001327 | Flamevein Peak对应炎脉峰，Mount Flamevein对应FORM483炎脉山；同一山根，按表层类词。 |
| NOM-003296 | Wu在国别已知时短用；the state of Wu需明示政治体时用。 |
| NOM-003297 | Sun在国别已知时短用；the state of Sun用于首名/需明类，避英语太阳和Grandson/Gongsun。 |

## 20对象关联屏：10组共享P行

| P行 | 第一对象及实值 | 第二对象及实值/条件 |
| --- | --- | --- |
| AY:39 | NOM-000883 风妖郡 → Wind Yao Commandery（保留） | NOM-003078 木妖郡 → **Wood Yao Commandery**（纠正错接） |
| AY:41 | NOM-003079 第五座仙府 → the fifth immortal abode（保留） | NOM-003081 第四座仙府 → **the fourth immortal abode**（纠正错接） |
| AY:52 | NOM-003083 云妖郡 → Cloud Yao Commandery（保留） | NOM-003084 云妖塔 → **Cloud Yao Tower**（纠正错接） |
| AY:91 | NOM-002565 金关 → the Metal Trial（保留） | NOM-002566 土关 → **the Earth Trial**（纠正错接） |
| AY:299 | NOM-003290 苏山 → Mount Su（保留） | NOM-003289 苏山寺 → **Mount Su Temple**（纠正错接） |
| AY:300/304 | NOM-003296 吴国 → Wu / the state of Wu（分条件，无主选） | NOM-003297 孙国 → Sun / the state of Sun（改正错接的raw，分条件，无主选） |
| W:31 | NOM-002036 后山 → the Rear Mountain（保留） | NOM-002792 恒岳派后山 → **the Hengyue Sect's Rear Mountain**；对象清楚时短作the Rear Mountain |
| W:437 | NOM-001673 罗天北域 → Luotian's Northern Region（保留） | NOM-001674 罗天南域 → **Luotian's Southern Region**（纠正错接） |
| W:438 | NOM-000689 帝山 → Dishan（保留） | NOM-000690 帝山国 → **the Dishan Empire**；Dishan只在政治指称明确时短用 |
| W:451 | NOM-000713 横云峰 → Cloudspan Peak（保留） | NOM-000716 横云山 → **Mount Cloudspan**；峰式及已建立指称的on Cloudspan按当地语境使用 |

六个明确实值错接为3078、3081、3084、2566、3289、1674。3297另有错接条件载荷而主字段仍空。690、716、2792保留各自已裁的长短式条件。共享行以中文对象定位，未用字符串命中推定关联，未合并对象。

## 明确保留

- NOM-003126 当前全名已是 **the Temple of the Green Demon Scorpion**，保留the；the Green Demon Temple仅在已确认是该庙时短用，不替换普通generic temple。此项no-op。
- NOM-001389 的357字段修复保留；FD已核三个消费者携带修复，本 job 未碰字段。
- FG三读音已有独立草案，本 job不采用不改音。
- NOM-000929、NOM-001934、NOM-002134、NOM-002989四个类别未定载体继续category空、无标准ID；不为兽类昵称/称号方便强归“人”，不改现有暂拟英语。
- M2版本后继仍待独立接受；本稿不预填正式接收或读取/绑定变化中的正式表。

## 锁定来源

每条机器记录以source key指向输入锁中的路径、SHA256及locator。P/A主要来源：AY P hash 0B7B4B91…；W P hash B2512546…；AH title P hash 4511FF60…；places A hash 4FA65140…；titles A hash 7BA062F7…；persons A hash 3415B2C2…；abilities local A hash AEEAB83D…；other local A hash 7CDD4CB9…；Counterwalker bead local A hash CB757758…；organizations local A hash EFB813C4…；title after-A payload hash 7860B14B…；对应完整路径、locator和SHA见localized-after-delta.jsonl及input-output-locks.json。
NOM-003004采用较新的Counterwalker bead局部P/C/A裁定；旧artifact值只作before证据。

## 输出

- localized-after-delta.jsonl：30条候选载体局部after差分。
- correspondence.md：39个唯一对象/字段的实值、条件与保留边界。
- input-output-locks.json：本次输入与前两份输出的精确哈希；自身哈希另行报告，不自引用。
