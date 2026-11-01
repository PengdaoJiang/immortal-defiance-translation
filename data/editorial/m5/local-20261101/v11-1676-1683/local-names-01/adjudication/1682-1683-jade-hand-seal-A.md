# SU1682P23／1683P42 彩玉七手印：两完整无注joint独立终裁A

真实A：`/root/adjudicate_1682_1683_hand_seal`；真实P：`/root/resume_1315_1322_drafts`；真实C：`/root/review_1682_1683_hand_seal`。三身份互异。日期2026-11-01 UTC。拟正式地址：`data/editorial/m5/local-20261101/v11-1676-1683/local-names-01/adjudication/1682-1683-jade-hand-seal-A.md`。本件是候选终裁原件，须主任务原字节放域、本人cmp确认后接收；我未写正式域、译文、收据或Git。

## 终裁结论

- **采用Seven-Hand Seal of Colored Jade作为本两处同一术的名形及两处空notes取舍。** 单数是有理由的整体构式选择，非中文量词直证；玉的身体美感损失、材料联想与mudra的文化收益均真实存在，不以“透明英语”免审。
- **C02／SU-001683-P0042：接受现锁191-byte完整英文＋0-byte空字符串notes joint。** 接受的是完整苍白、危急、右手动作、招式复现、身前环绕及喷血句，不只名称槽。
- **C01／SU-001682-P0023：当前354-byte完整英文＋0-byte notes joint返原P，不接受其现字节。** 仅须原P把`Li Guang's Bow`改为当前既准的`Li Guang's bow`，以完整英文＋空notes承担后继，再经原C和本A窄确认。下文对其余句意与无注的采用可继承，不预签尚未见到的后继载体。主任务不得静改冻结JSONL并沿用旧锁。
- 采用C对P17“一个”和道人直接根的纠偏。P及研究保留原字节，须连同本C/A消费；不因导航或论据纠偏重开无冲突旧根，也不使已准1681或C02连坐。此A不是两章全稿的文学接受。

## 一、完整有效输入与实际读取

本人全文读取P、C、研究及JSONL两行；以下为本人对指定正式输入逐件计算的字节身份，没有全局搜hash：

| 原件 | bytes | SHA256 |
|---|---:|---|
| `data/editorial/m5/local-20261101/v11-1676-1683/local-names-01/producer/1682-1683-jade-hand-seal-P.md` | 9965 | `598CD7CA31E22058EE53228A464EADE5CEFE705085D00738E36A75C95D276459` |
| 同producer域`carriers.jsonl` | 1207 | `5D04D1C7FE0AE7EA046FF7D5CAAD5BBB2575E23E35F8E48ADF1F1B5762ECF1D1` |
| `data/research/m5/local-20261101/1682-1683-jade-hand-seal-P-sources.md` | 2806 | `A24FC1BFDAC548F22525F4C696CD3754B4BC44C91C55B170BCB949B9EFB32475` |
| 本批`counter-review/1682-1683-jade-hand-seal-C.md` | 17460 | `CA8278DC1C75CB7EB5EFEDA2CFEE1E84413DB9A36CBE5ACA2F2CDC1316A1C0AC` |

两完整英文本体以此JSONL为唯一载体，不在A复制第二份。分项身份本人复算如下：

| joint | zh_critical bytes／SHA256 | en bytes／SHA256 | notes |
|---|---|---|---|
| C01 SU-001682-P0023 | 309／`314137D2CC2FFCDDAA9004996BDA28850F8C18830F88BD2CFBE815CA034CEA09` | 354／`CA2C7A5DCF3723F6337C891C894ECBC06A87BF2B3404E1B6CDA8E2ED57E235C4` | 字符串`""`，0 bytes |
| C02 SU-001683-P0042 | 183／`067B23C42D4EDC8F162B45A53C266DFBFCA5019429EC1FD8A0C802AFA501A22C` | 191／`001AA2B56AFAA305141B96121B9169111CF1B02C40B39D51BDD11B68EAC29911` | 字符串`""`，0 bytes |

两空notes SHA均为`E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855`。native全稿允许无注键缺省的接口不把本joint的空串改成null。

本人通过`from scripts import novel_pipeline as p; _,_,_,_,corpus,_=p._current_corpus_for_assembly()`取当前native，完整读1682P9–24和1683P38–50两个局部，逐目标确认`patch_ids=[]`及源哈希。1682题《当年的约定》，显示1692章，60段，unit critical SHA `D7ED6603868CAC08CFD633F6563635CD22B52972AD37E055C3299AB5214DF590`；1683题《七彩来临》，显示1693章，53段，unit SHA `02E9865D093C9114FE9230AFBCA23D4298E6F6F77E7662E77D941E9886E2BFC4`。相邻1682P11/P13、1683P45按既准patch后的native读，不由unit空patch列表猜目标状态，不改任何中文。本人未读两完整章英稿，不将P的113源段阅读转署给A。

## 二、数、构形与称名的不确定性

P17实为“那七只玉手组成的奇异手印”，没有“一个”。P主稿及研究把“一个”写成直引式论据不成立；采用C纠偏，拒把这种解释当成源中明写量词。但撤掉虚构量词后，整体解读仍站得住：前有一手化七、重叠成圆，各放异色，随后以所组成手印承接；后一场同名再次出现，承血、扩大，接着由七个掌印飞出。中文在复合形态和组成掌面之间换取视角，并没有要求英文在每处永远同数。

我采用单数`Seal`，因为本两处是在认出或再现整套术形，而不是点数每一掌印；`Seven-Hand`已把组成者的七保在术名内，不能解释成七次、七人或第七手。复数`Seven Hand-Seals of Colored Jade`也能成立，尤其对1683P49更直观，但在两次整体称名处会使七个分离的印占据中心，削弱前场七手成圆的组合。这不是为单数消灭复数事实：后文真正述七掌者仍可用复数，不受本次术名限制。

`Colored Jade`与`Seven-Hand`之间的断词是文学设计，非词典已给定的复合名。与邻文七彩照应有帮助，却不能倒称此名只等于“七彩手印”。C01将名称置于犹疑回忆的直接引语内，C02则是叙事复用；同形使读者认得前招，但不抹去首次说名者的记忆不足，也不向读者保证他的自述具有全知权威。

## 三、彩玉与mudra：外证原页核实和真实代价

本人2026-11-01 UTC重新成功打开并阅读下列原页的适用正文，而非只看检索摘要。以下是本轮外证采用范围；它们不是小说复合术名已有固定英译的证据。

1. [教育部《国语辞典简编本》玉手](https://dict.concised.moe.edu.tw/dictView.jsp?ID=44399&la=0&powerMode=0)：支持女性洁白之手这一身体美称。它在1682女性手出现的位置有真实价值，不能把玉径作矿物材料；也不能凭邻文倒定名称唯一应切为玉手。
2. [教育部《国语辞典简编本》玉](https://dict.concised.moe.edu.tw/dictView.jsp?ID=44381)：矿物、玉制、美好、珍贵精美及敬称等义并列，支持需据构式择义，不支持所有内涵一齐搬入。两教育部源的最低背景采用；未访问成功的重编页不补记为已读。
3. [Met，Scroll of Mudras](https://www.metmuseum.org/art/collection/search/45523)：馆方明确把mudras用于宗教手势，并以印／相解释日本insō。采用这一专业英语路线及仪式背景，不采用“本书直借此卷、同一宗派或七种固定印相”的推断。
4. [Met，Bodhisattva (Maitreya) with crossed ankles](https://www.metmuseum.org/art/collection/search/42711)：馆方以abhaya mudra说明中国造像的手位。采用C所用的非日本专属术语例证，不将安抚恐惧、弥勒身份或该像年代搬进本招。
5. [David K. Jordan，Chinese Buddhist Mudrās](https://pages.ucsd.edu/~dkjordan/chin/shoouyinn/MudrasDescribed.html)：本人读开头定义及语用说明；其中印、手印、seals、hand seals、mudrā并置，支持两路的实际重叠。只采用作者自己的术语说明，未采其逐印宗教故事为本书机制，也不因教学例名便给小说补对应谱系。C报告失败的大PDF不是本A证据。

**玉的损失不能用jade这个字掩盖。** `of Colored Jade`比修饰手的jade-like更容易让英语读者先想到有色玉质，且难以自动传达女性肌肤的洁白与纤美。彩玉名内的彩、七手各异色又使纯粹“white hands”不能完整承担此处意象。现选保玉与颜色，但牺牲一部分女性身体美感；我接受这个损失，因为术名允许凝练的物象联想，而载体没有写手由玉造、硬如玉或是七件玉雕。若后来具体句真出现材质或女性手肤对比，须按新用途判断，不能凭此名倒填。

删玉的`Seven-Colored Hand-Seal`在连续动作中更轻，却把玉意象移走并令七更显著修颜色；`Seven Jade-Hand Seals`能保玉手关系，却缺彩且改中心数；`Colored-Jade Seven-Hand Seal`省介词而堆前置修饰，仍未消除材料感；`Sevenfold Jade Mudra`有节奏，却将手数变重数且丢彩；`Caiyu Seven-Hand Seal`隐藏了玉色难题而非解决它。这些不是错误候选名单，现选的保留与损失更符合本两处已有画面和认招功能。

**mudra有真正文化收益，不因非同教义而淘汰。** `Seven-Hand Mudra of Colored Jade`能让印法的宗教手势传统更直接在英语中显现；多手、离体、放光、血与战斗都可以是小说对它的改造，不能据此说mudra只许静态或双手。现选seal也并非净化掉一切宗教意蕴：Jordan的并置恰说明seal可承同一背景。区别在本处句法焦点：施术手动作已由`formed a seal`承担，随后再现、环绕、承血的是合成的可见印形。seal较易让读者从动作过渡到结果，mudra会较强地把焦点留在特定手位。此局部收益值得接受专业词头显性文化感的减少，故本次选seal，但不建立全书手印禁止mudra的通令。

## 四、两个完整无注joint的逐项处置

### C01：文学判断采用，当前载体仍返修

- `I think that was the name`在P22追忆之后自然，保“应该”的不确定；过去时是回忆所知，不宣称现已改名。省略号使名称辨认、遗憾、威胁依次展开，未把犹疑添给他随后的追击把握。
- `gained only the supernatural powers, not all the memories`区分只获得神通这一类别与没有全部记忆，不说毫无记忆，也不增失去一部分法力。`the`在其自述所承来的力量上可指认，不需补原主姓名或夺魂过程。`A pity`保可惜而不添旁白评价。
- `escaping before my eyes is out of the question`稍书面而非直接“You cannot escape”，但符合原文冷静自语的压制感，保在我面前逃走不许；它不证全知追踪或此前绝无逃离。使命完成和`take it back`都是他的判断和收回主张，不替他认证合法所有权。
- 抬头、向前迈步、随即消失的次序保全。分词`vanishing without a trace`使消失紧贴一步；独立“刹那”副词虽未逐词兑现，未产生动作间延迟或另加空间术名，本处不为重复速度赘写。
- **不接受Bow大写。** 这里不是句首大写规则可覆盖的地方，也不是本A偏好小写。有效选择将Li Guang的姓名与普通器头bow组合；把器头标题化属于实际偏离。只改这一字的后继由原P承担，其他采用不变；当前整joint仍为返修，不拆成“名称过了所以句子已准”。

### C02：接受现锁全文及空notes

- `Fanshanlu was pale`承状态而不杜撰突然变白；危险时刻与右手抬起、结诀的顺序均在。`formed a seal`作为动作表达并不让她实体长出七手或添念咒。
- `appeared again`保同术复现。源“立刻”的显式副词变成两句直接承接，速度强调有所减弱，但本段没有插入等待、另一个动作或迟疑；短句接出术名的应急节奏足以承担，不把这一小损失升成必须返修。
- `circling before her`选择了环转的动态，而非静止的圆形排列；“环绕”容许此读，前场成圆的形态又给它可理解的轨迹。这个动静选择并非中文唯一结论。`before her`保身前，不变成围全身旋转；句子也未断言每一手分别绕人公转。
- `spat blood onto it`保从她口中喷出并落在印上，it回整体术形，七个组成掌印没有被抹去。不额外规定吐血自愿、纯受压伤势、血祭体系或寿命代价，也不抢先将后段外来力量写进本句。

### 空notes：两处采用，但不是零代价

两个目标没有源字校改；不需要注释解释一个英文句子被偷偷校过。读者在前场七手、各色及此处再现的画面中能够识别术形。空注会让不了解玉手和mudra传统的读者少获得一层文化提示；这一损失确存，却不阻断剧情或术的辨认。若加玉手美称或宗教沿革注，反易把尚有竞争的词内构形说成确证词源，并切断威胁／救急节奏。当前名称和句法自身可以成立，所以无注接受；不是用编辑说明去暗补正文，亦不宣布以后每次出现都免审。

## 五、明确既准原边的有限核对与继承

本人完整读当前以下**对应item记录**及其对应C/A项，不声称全读数百万字名称包。指定读本的原P身份与读本自身SHA分开；读本中原记录引用不冒充本轮又读了其全部旧P/C。无冲突旧审裁完整继承，不因本次局部名形重做其研究或外证。

1. `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.reading.json`，1963574 bytes／`57409324FBF6714A7DA1548F5FA8D39C159D44F96B3DCB24715D9F7ADCECF683`，原P身份`766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E`；`/item_records/79`为NOM-001188／REND-005096／the Seven-Colored Daoist，86为NOM-001268／REND-002856／Fanshanlu。同attempt的`-counter/counter-review.json` 53763 bytes／`F0EF86B4F3F6FF8AD3B136DB9DCF812134C75D65F1C0AF7C3B2596570C2B242E`与`-adjudication/adjudication.json` 142149 bytes／`6F33D5AFAF8A067939CC9C4C269C37DE7B05FD85B8A9E2E0900120E27E67AFF9`的对应79、86项均读。
2. 所指旧`M3-persons-20261007-complete/adjudication.md` 5883 bytes／`3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1`本人全文读；同域`current-decisions.md`第48、109、123、127行与`inherited-decisions.md`第81行适用内容实读。两文件SHA分别`82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478`与`C2DE3DDC8296CB157CA9E59E9B847524E38FC3D3D1A548D377E371E06578F966`，本人核同。Fanshanlu整体拼写与珊／姗同拼不构成改字或确证Fan姓；道人与完整仙尊、道尊以及魂／整人所指的边界不因本句抹平。
3. 为核P导航错误，本人读`M3-N2N4-20261011-TITLES.cultural-20261022.producer.reading.json`的`/item_records/87`：NOM-001253实为Seven-Colored Immortal Venerable，非本句道人直接边。该读本3134147 bytes／`B28D0887CA7051AA2540551EC95FECE34AE7F3D19FD297337C75EEE37C1EB425`。这里只确认不同完整称号，未对TITLES整包或其外证重裁。
4. `M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023.producer.reading.json`，2081478 bytes／`9110A3F6864E71E3757A9DE2DC5F16CB7ADDCABCA1337873A4D862F7B1A79A66`，原P身份`6F8B859A26F2A3ED8CE789524CB3F9ECE471187A8F3B55925F393FC22B42F7DD`；完整`/item_records/99`的selection、promotion、selected rendering和N4都选NOM-001220／ENT-0568／REND-005123／`Li Guang's bow`。同attempt的C 148307 bytes／`6D2F9B63E9CE82B2419EC48CAA936D4FB58C7B55739A87961CC6C6CF2D06FE50`与A 263566 bytes／`32064F5F3B5EAAD29B1B097C17D9A3A75E537604916615353E016410CE6C2CC6`的99项均读，同subject `AD44EAD89BE7F749E66F10DAE3953B6005FAC9F43889EBC1E4C926D6FB3430B5`接受继承。
5. 所指`M3-artifacts-20261007-complete/adjudication.md` 13681 bytes／`B97E6888523DBF6D60B1280D069FF2EB9371D8CF78C63A47F2FB42FD632A560B`本人全文读，第8项明确小写bow/arrow；当前`data/nomenclature/rendering-candidates.tsv`的REND-005123本人查到小写、approved、RCP-20261023-7645。当前记录中的大写英文precedent为excluded，并非另一个可自由调用的有效选形。由此独立支持C窄返，不依父端“未有大写阳性”的通知代替原证。

以上继承包含原声源、身份区分、实际用法及未决条件，不给本次新句自动签字。神通沿原一般超常能力根，本人有限核`data/termbase/terms.tsv` TERM-0011的supernatural power(s)和`data/nomenclature/items.tsv` NOM-000014的类别义，不将它另立为一种新招或以本次局部A重新批准全词族。

## 六、接续与停止边界

P/C关于数、彩玉、mudra、句法、无注及既准根的结论已逐项处置：支持有界名形及两处无注，接受C02；纠P两项论据／导航错误；维持C01一字返P。没有新增中文补丁、未知术名来源、全史无准或全书排误结论。外证仅为上述可用背景，原件完整保留，失败访问不记成功。

主任务收到本候选并原字节放拟正式域后，由本人cmp冻结；再把C01这一精确范围交原P。只在原P锁定完整后继、原C窄核后，本A再确认其实际全文＋空notes；不得把本A对改法的说明当作未来字节已通过。C02的接受和本次名形判断可先作安全部分接续，整章是否解除held仍依主任务其余既有链与QA。本A不预签整章、批量安装或M5全部完成。
