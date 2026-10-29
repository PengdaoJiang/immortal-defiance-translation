# SU611／616／617：五称面及差字完整载体独立 C

C：`/root/review_heavenly_prison`；P：`/root/complete_su220_draft`。本件只审所交五个完整载体及必注，非整章批准，非 A。正式目标：`data/editorial/m5/local-20261029/v06-610-617/local-issues-02/counter-review/counter-review.md`。

## 结论

**五件均支持，无正文／必注实质必修。** 617P2 的末／未必注、617P10 的候／猴必注是有效方案组成部分，不得安装时丢掉。支持 Immortal-Washing Pool、Chou Ox、Wu Horse、Mo Sheep，以及 P10 有说明的当地共指 Shen Monkey；不因此合并池、人物、剑、剑气或兽魂。

有两点不继承 P 的排除理由：`Shen Hou` 不必然制造第二个人；“候爵／Marquis”混入了另字“侯”，不是本源“候”的正常词义证据。下文以实际语境重新论证选择，无需为未改变的载体再开一次 P 签字。旧 MATERIALS notes 的“修补”也不能替代本句“制作”。

## 1. 锁定输入与实际阅读

完整读 `data/editorial/m5/local-20261029/v06-610-617/local-issues-02/producer/proposals.jsonl`：**14252 B**，SHA256 `A8D780E4ABE9582B7C8B9C74B78844F2D23BE2A020E722648AB366CCDAB8C7C2`，五条记录、五完整英文、两条完整 `mandatory_segment_note`，连同各判断及引用均已读。

实际读生成源 **611P1–12、616P45–55、617P1–13**。源为 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`，SHA `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。五条 `source_zh` 均与生成源逐字相同（含开头缩进），所报段 SHA／`patch_ids` 匹配；五段均无补丁。

| 段 | 生成源 critical_sha256 |
|---|---|
| SU-000611-P0003 | `5DB48DE19E4EBACE56B02CB05473C4B25DF9885D33618BFAB86D56603D2465A3` |
| SU-000616-P0052 | `1CA2B186BA1A91BAF0095CC0593D36C1BD63DE5D62AA2BA188CEB2E198359B9B` |
| SU-000617-P0001 | `5917AC03B9063879B7B0A541CFCD0EE410E934D554344BBCE3839FA6E2E22A60` |
| SU-000617-P0002 | `077B93127C2FE58ADA1F662219F57AEC4D4951242AC3DE5187F305C322E043C3` |
| SU-000617-P0010 | `510F0C020208F09704BE505C9E57D320631904947B4A17009B67E48380D241F6` |

### 必要准根：只读所需实际边，不重裁整包

以下 `N/` 明确指仓库相对目录 `data/nomenclature/batches/attempts/`。当前 reader 均为表列 stem 后接 `.producer.reading.json`，当前 A 为同 stem 后接 `-adjudication/adjudication.json`；实际读所列 item／selection／A 条目。P SHA 标识 reader 所声明的准确原件，不冒称本次逐字重读整件原 P。

| `N/M3-N2N4-20261011-` 后的 stem 与索引 | 原 P SHA | A SHA |
|---|---|---|
| `MATERIALS.cultural-20261022` /71 | `21382EF533CFEF30D4B27F6162E8309AC0BBF56484D29CB28BDB9391EB590BCE` | `779350E85D8269C1F452E2DA4B6EDFF9D587E41FC9DCF11BF99D1999624D9247` |
| `ARTIFACTS.m5-eight-source-20261023` /136、138、141 | `6F8B859A26F2A3ED8CE789524CB3F9ECE471187A8F3B55925F393FC22B42F7DD` | `32064F5F3B5EAAD29B1B097C17D9A3A75E537604916615353E016410CE6C2CC6` |
| `PERSONS.cultural-20261022` /22、24、177 | `766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E` | `6F33D5AFAF8A067939CC9C4C269C37DE7B05FD85B8A9E2E0900120E27E67AFF9` |
| `TITLES.cultural-20261022` /138 | `8D258916231180A046F56A01C8894987694F81857F4C2F45EF88212FDA34845D` | `3D8D169E8DA9B892C0D419852AD672191B70D2A13220A31CBE04AD12C67D306C` |

ART138 的 item 原件实际沿 reader 解到 `N/M3-N2N4-20261011-ARTIFACTS.final-20261013.producer.json`，SHA `E17D2F151A291AC4D15029E323C40CEB5ADC2771521BAE037C4D56F9312952B8`；TITLES138 同理解到 `N/M3-N2N4-20261011-TITLES.final-20261013.producer.json`，SHA `EA11D49C3AF4732309F9CA08A7BF593F8EEBC8542FA8E52E09C437D4B5752C0C`，只读所需 item，不把指针当已读内容。

下列准确保留原文的所列完整条目也实际读过：

- `N/M3-materials-20261007-complete/producer-choices.md` **L80**，SHA `0BDF1AE60E0C0CAECA41F0435E40F66470E7C5AFADFDA6B56FC24A1A86692579`：Shuoxian Metal；朔不改塑，金不强指 Gold，洗仙池材料炼鞘。
- `N/m3-artifact-naming-20261007/resumed-natural-producers/artifact-naming.md` **L126、127、130**，SHA `5340299ABAFFC96D408DBE7A81149DBD263840F7388CC7208210BC7E0FEC53F6`：Spirit-Offering Sheath、雨剑单复数、Mo-Sheep Sword 及 700 当地未羊的器物短呼边。后者不能充作本次人物新头的旧批准。
- `N/M3-places-20261007-local-issues/original-evidence/01a1146c-1b1a-74d2-b4c8-9b0d8c312534/use-review.md` **L268、353**，SHA `C4F6AFC44A94F82CDCBAD9AC9F37DE137ABEC9AFE9FC8DB787684464444F8A9B`：洗仙池须独立保设施称名；洗灵池不因字近而无证合名。
- `N/M3-persons-20261007-complete/inherited-decisions.md` **L17、111**，SHA `C2DE3DDC8296CB157CA9E59E9B847524E38FC3D3D1A548D377E371E06578F966`，及同目录 `current-decisions.md` **L28**，SHA `82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478`：Hai Pig、Shen Monkey、Chen Dragon 是生肖式个人代号，不按姓氏拆分，与剑／兽魂分层。
- `N/M3-titles-20261007-local-issues/original-evidence/01a1154b-065c-7313-91c7-d8c2073b81ee/producer.md` **L109**，SHA `A41EF6D7F488A4DDC883A6AE8C4C5193604C4DA62756666D61FA647CFD7AB405`：Twelve Zodiac Sword Adepts 指人，不是十二柄剑；末羊不以地支表暗校未羊。current A138 继承该有效称号。

### 外证的实际核读及限制

2026-10-29 独立打开并读完 P 所引 [Kenyon：Heavenly Stems and Earthly Branches](https://www2.kenyon.edu/Depts/Religion/Fac/Adler/Reln270/Stems-branches.htm) 全表。表明 **丑 chǒu—Ox、午 wǔ—Horse、未 wèi—Sheep、申 shēn—Monkey**，与同时出现的辰、亥配对可比。这支持构件对应，不是小说人物本名、血统、动物性别、出生年、时辰、方位、生肖神力或直接借用的证明；表中是“未”，没有把“末”变成地支的许可证。

## 2. 五完整载体的独立处分

### 611P3 — Immortal-Washing Pool：支持

池是玉简作者制作第三宝的材料来源。Immortal-Washing Pool 保洗、仙、池的表层关系；它可以作为带功能意象的名称，而不认证谁被洗、怎样洗、是否净罪。**Immortal-Cleansing Pool** 是真正可用的文化／语义竞争，不因小说未说明现实仪式而被禁；其 cleansing 较突出净化色彩，眼前没有必要压过较直接的 Washing。**Xixian Pool** 可保声音及不透明性，但会隐藏洗仙意象；此处语义路线较有益。Pool 不另证明天然水塘、建筑浴池或尺寸。现有有限定位未取准确旧全名不等于全史无许可，本选择靠正面源义而非空表成立。

完整段仍是父亲在玉简中对收礼者说话，`your` 不偷换为王林本来拥有；`I made it` 保为父制作，不提前点出青霖，611P12 的推认仍留在那里。第三件配合单柄雨剑、祀灵鞘作为独立器物、剑收入鞘中可壮大剑灵均保；`Placing ... inside` 在此未把“融入其内”写成彻底熔毁剑体，亦不增具体熔炼步骤。`can strengthen` 不改为必然无上限提升。材料保 Shuoxian Metal，朔／金不静校。611P11 明说鞘尚未找到，本文不增“王林已取得”。MATERIALS71 notes 中的“修补”不用于本句解释，源为“制作”，原 choices L80 也为炼鞘；这是本处消费限制，不改旧原件或旧名称。不合洗灵池／升仙别池，也不认证该池现在仍存在、运作。

### 616P52 — Chou Ox：支持

语境为剑肖席号，不是丑貌之牛；地支表为 Chou＋Ox 的正面支持。Chouniu 保音、Chou-Ox 连写法都能竞争，不是语义错误。选两词形与实际已准三个人称协调，牛类标识直接可见；Chou 仍是保音代码，普通英语读者不会仅凭它自然读懂地支第二位。Ox 的英语动物用法不据此给人增加阉割史或本体兽性。更不强改另链已准 Zi-Rat 的正字法。

整段主语为辰龙；此前贪狼看他，故 `even Greedy Wolf` 把“连他”准确指明，而非把隐藏修为归到贪狼。爱徒、深沉心机、仔细数看才看出、表面婴变后期／实际问鼎初期全部在。丑牛也隐藏修为、实际问鼎中期，却仍敬重辰龙，方向没有倒置；没有因为大师兄地位硬升辰龙修为，也没有增写丑牛为十二人中最强者。`great respect` 保“极为恭敬”，未改成畏惧或受强制效忠。

### 617P1 — Wu Horse：支持

午的席号关系优先于午时日常义，Wu Horse 保代码与动物层；**Noon Horse** 可作为主动激活午时意象的文学改造，但本句和既准同组构式并未把时刻写成命名重点，故不优选，而非断言该路线在一切虚构语境都错误。Wuma／Wu-Horse 均可用竞争，本次两词形更能承接现有同组称名。

申猴肉身已被那些妖兽吞噬、连元神未能逃脱，是午马低声所报；`Even ... failed to escape` 保递进，不缩成“受伤”或补复活结论。午马在辰龙旁边，低声和悲落神态未丢。源作“陌落”，P 明示并未获得中文校改；`downcast` 是结合死亡报告和下一段苦涩作出的当地可读推义，不冒称源已校成“落寞”。本 C 支持这一透明处理，不由它制造全书陌／落通假规则。

### 617P2 — Mo Sheep＋末／未完整必注：支持

先报九人随贪狼进入，再列已死末羊和留外子鼠、亥猪，仍准确呈现十二人中的排除及九人数目，没有补一个第十三人，也不把申猴后死减成只八人曾入。`had followed` 为入地往事；`was dead / had remained outside` 与原回顾状态相容。人物名单不是九把剑或九个动物魂。

Mo 保末的读音，但单靠罗马字不能展示汉字差别，故必注确有工作：明确本处为末羊，不是通常的未羊，不宣布末必讹或源已修。Sheep 继承已准羊剑构件，帮助识别同组标识，不推公母或羊魂即死者灵魂。Moyang／Mo Yang 的紧凑保音方案有效，代价是羊意象不直接可见；Last Sheep 使末的意义可见，但会把未经说明的序末关系推到前台。本次偏保声音而不显译“末”的语义，收益是少立排序。Wei Sheep 在常规表中有据，却不能无说明替换眼前末字；以后确写未的实例仍按其真实当地表面和关系判断。既准 Mo-Sheep Sword 只提供可比构件，不自动批准新人物头或全局替换其它旧英文。

### 617P10 — 申候当地共指 Shen Monkey＋完整必注：支持

P1 明称申猴之死；P2–9 连续交代同组进谷、分路、被困、出外遭围；P10 无另人引入，回述一名师弟在强攻中死亡。这个连续关系足以支持**当地同一死者**推读，较凭声近或地支表猜字更强。仍保源字“候”及未决注，不由英文把中文改成猴，亦不批“申候”为自由全局 alias。

`Shen Hou` 可以配说明维持同指，绝非必然造第二人；只是会暂时遮掉已经建立的 Monkey 称面，读者还要再次跨名连接。本次以沿同一英语＋明确差字注更好。“候爵”所需是另一字“侯”，P 的 Marquis 排除例不作为证据；等待一义亦没有本句称号／命名背景支持，不凭字典义造 Waiting Monkey。只译 junior brother 会省掉具体称名，因此不优选。

完整英文把“一次强行攻击”放在已被包围、无法外出的语境中作 `an attempt to fight his way through`，不凭空增加另一个进攻目标或成功逃出。临死施展的是**师尊的**剑气，不是他自己已拥有师尊境界；先杀一些兽、但外面实在太多，保原让步失败关系。`Junior Brother` 为同门位次，不改血亲。旁白追叙可用过去完成时，不把午马的前段话当作直接引号续写。身体、元神、师尊剑气和围攻妖兽互不合并。

## 3. 交付边

本人完整处置五条实际英语，不只看称名字面；两条必注须随对应段消费。其它旧准根、后卷剑短呼、其它末／未或猴／候记录、池的全史关系均未重新裁定。没有使用旧英译、没有助手、没有正式写入或 Git 操作。候选内容、必要引用及上述正式目标由本人冻结，准确字节／SHA 随回执交 root；root 核合落域即可交不同 A，无额外复制 cmp 等待，不冒称本人已读尚未复制的正式 C 地址。
