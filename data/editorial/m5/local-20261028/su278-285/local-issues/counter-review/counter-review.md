# SU278—285当地称形及WANER-033错归：独立C

counter_reviewer_task_id: `/root/review_m5_local_names`  
producer_task_id: `/root/complete_su219_221_drafts`  
role: independent bilingual counter-review  
结论：**支持八称形的当地文学选择，支持仅撤279P48的李慕婉确定归属；十三载体中十段可保，三段须作窄修：279P48补自语声源，280P35／P38去无据男性代词。** 不重开旧包，不源修、不并实体，不代不同A终裁。

## 一、精确输入与真实读域

完整读有效P两件，核字节与SHA-256：

| 正式相对地址 | 字节数 | SHA-256 |
|---|---:|---|
| `data/editorial/m5/local-20261028/su278-285/local-issues/producer/producer.md` | 8677 | `68D67CE37307DBCCFEFE05D4ED914C390C25B3ADEC6E896E442B7A9175F0CDCA` |
| `data/editorial/m5/local-20261028/su278-285/local-issues/producer/proposals.jsonl` | 31891 | `4028A127C0EFD2D3EE8AC9CF8360D437B028BBE4C1B130E11ED45F9B5D7992CE` |

完整实读7记录／13英语载体及其中93个不同中文段：278P16—18、P55—60；279P14—18、P33—50；280P25—43；283P23—29、P48—54；285P19—33、P37—49。首次输出截断的rain_king_tianhua记录已另完整重取补读，未以被截显示冒全读。

93段逐一核对`data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`的zh_critical，均完全相等；13个carrier的critical SHA也逐项相等。该源原件已核SHA为`BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`。279P38消费既存`PATCH-GLOBAL-0102`，其余选段无补丁；本C不重裁补丁或声称读全433段。

仅为相关旧边／构件读取以下准确原件；哈希均实际核得，邻行读到不等于重新接受邻项：

| 原件相对地址 | 实际读取 | 字节／SHA-256 |
|---|---|---|
| `data/nomenclature/batches/attempts/M3-N2N4-0080-20261006/original-evidence/01a10ff2-8a88-7fb3-bd88-e192940262c2/supplemental-local-form-occurrences.jsonl` | 第33行WANER-033完整记录 | 283820／`90C02DBE373355F383E36F02781D83B5C1A2F27411011CB75C44B3B77B8611FD` |
| `data/nomenclature/batches/attempts/M3-persons-20261007-complete/inherited-decisions.md` | 159—164行，相关162 | 39430／`C2DE3DDC8296CB157CA9E59E9B847524E38FC3D3D1A548D377E371E06578F966` |
| `data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BZ-producer.md` | 58—64行，相关61 | 33245／`16596B0CB965E5DC203183CBB178064FB729C4FE20CE4A480D69A80D00E2AAD9` |
| `data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md` | 30—34、39—43行 | 13044／`0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3` |
| `data/nomenclature/batches/attempts/M3-titles-20261007-local-issues/original-evidence/01a1148f-9ada-7e61-858b-cb220212e74a/producer.md` | 65—90行，相关67、75、86—89 | 117586／`4511FF606C1F70447404C362745BE24123BAC49F63520D3991898E769EA39134` |
| `data/nomenclature/batches/attempts/M3-places-20261007-local-issues/original-evidence/01a1146c-1b1a-74d2-b4c8-9b0d8c312534/producer.md` | 219—224、338—342行，相关222／340 | 114646／`B2512546D88AE5277E11EB1612C416BE17F8DEF43E0B1C15362B9D296455C6EE` |
| `data/nomenclature/batches/attempts/M3-species-20261007-complete/decisions-inherited.md` | 本次检索完整28行仙麒兽条目；不重审其余条目 | 42619／`51B40B013E0ADB7330A8D54D8421CFC72ACD8DA14CC26B8BE75898F049CEC984` |

CULTURE现存A中相关阴阳界限在41行，而非把P所称“A32”当作本C已读的准确行号；35等旧包的其他完成状态不在此重审。项目AGENTS先前完整读，使用其有效姓名称形、声源、披露与真实独立身份规则。未查既有英文小说、平台目录、外部整名先例；未全书搜空结果、未自派辅助、未直接与P互投论证。

## 二、逐项文学判断

### 1. 279P48 婉儿／Wan'er及错归：支持称形与局部撤归，载体须补自语

旧WANER-033的source_anchor和source_critical_sha256与当前279P48完全吻合，确实写有`related_item_id: NOM-000226`、Li-Muwan分组及确定Li Muwan的referent判断。**Wan'er拼写正确并不能挽救这些身份字段。** 当前源的发话者是喝闷酒中年男子；278P16的中年人自语婷儿、欲保存其肉身，278P58—60与279P17继续以葫芦／闷酒串起该同行者。279P48没有给李慕婉全名、没有王林呼其亲称的动作，也没有足以把被念女子定为李慕婉的关系链。

支持仅在WANER-033／279P48这一个锚及其下游实际消费中撤掉李慕婉的确定归属、分组与相应解释；旧原件保留，不改其原字节，不由此重做其余婉儿用例。Wan'er保婉与儿的完整声面和亲昵尾，撇号可辨元音起始的儿音节。不能凭现形把婉儿静校成婷儿，也不能凭异字就断定两个女人，或把已知Ting'er／尸体／残魂／青霜诸层全并。

**必修C1：**原target只写饮酒中年人gave a soft sigh，随后直接引语，漏源明说的“喃喃自语”。这是此错归修复的核心声源条件，不能只在说明里保留、正文里消失。建议在`gave a soft sigh`之后补`and murmured to himself`并相应连接引语；也可用同义的低声自语表达。不要改成向在场Wan'er说话、心灵传讯或纯未出声思想。`this isn't the man from back then`仍保不具名旧人，不补其生死／旧主人身份。

### 2. 阴阳法轮／法轮之术 → yin-yang wheel／wheel technique：支持

279P38先由双手变化显出轮形，P39推回雷球而本人吐血倒退，P40王林评价这手术法。小写轮形与后续technique能共同承法术属性；不是把法删成一只普通车轮或已有手持器物。yin-yang继承准确复合构件，不添双鱼、善恶对立或佛教图像。首现a、复指the、术的省称均可读，未造正式独一招号。

P39的缩小大半与顶回是一次实际结果，不是所有攻击皆被反弹；P40仍是王林的惊叹／判断。P的Dharma Wheel比较须限于**此句选择何种语域与显形描写**，不接受“未显示相同宗教身份，所以文化对应一定不能用”的一般禁令。法轮可有文化对应，并不因小说改造成攻击而自动排除；本次wheel的可取理由是轮形和technique的结合已传本处必要意义，而非证明一切Dharma路线错误。无需为本名强添佛教身份，也不造另一个宗教研究项目。

### 3. 雨之第五仙王 → the Fifth Immortal King of Rain：支持

第五是序数，不是五品；沿Immortal King组件而不从后期second-/third-grade表强配等级，正合已准品／序区别。of Rain保雨的域属，不证第五任年表、国王总数、王国疆域或皇冠制度。碑铭残句、其后大意与王林推想三层仍应分别承担事实强度。

**但King在此已准为修炼位称／称号构件，不自动提供人物男性证据。** 本包所给碑文与邻段未给第五仙王的性别；原P35`with his powers`增加无必要性别。**必修C2：**改为`with supernatural powers`或同义不标性别表达，保神通造宫和赏赐关系。不要求扩查此人全史来维持可轻易避免的代词；若P已持有真正当前有效直接性别边，应准确提出供A处置，而非由英语King回推。

### 4. 天华仙士／仙士 → Immortal Adept Tianhua／an immortal adept：支持

Tianhua保当前未释名根，不凭天字猜姓；Adept能传修炼者身份，并与Immortal King形成不同称谓而不擅立学者职位。P36明说王林不知道仙士的地位，只知显然不及仙王，故名称不能外推品阶、进阶路径或与其它仙界制度的等号。

P38仍应保王林问天华为何在此建宫、碑为何藏内的推想，不因P35说仙王赐建就替源统一施工者。**必修C3：**本包同样没有天华男性证据，`his palaces`应改为`the palace complex`等不标性别且仍指这批宫殿的表达。归天华受赐／拥有宫殿的关系有依据，须去的是性别，不是受赐者；毋须把名字或Adept退回模糊代号。

### 5. 玄风仙剑 → Mystic Wind Immortal Sword：支持

Mystic Wind保玄／风的名象，Immortal Sword保源仙人至宝性质；不据Mystic定一门神秘主义教派，也不以Wind添所有风系能力。283P24的坠落划空间与P25碎灭成暴风是当地实际叙述，不能因剑名或后来蓝剑幻相提前认证其主人、三鞘来源或仍完好存在。

完整载体的无山而似沙漠、昔日山水、劫难后坠剑、裂空间成缝均在。mountains and waters略书面，却可作山水景物表达，不强添具体河流数量。prized treasure保至宝，不以“被打落”补袭击者身份。整段可原字节保留。

### 6. 弥寻诀 → Pervasive Search Method：支持

弥的广布与寻的探察由Pervasive Search承，Method传可持续运转之诀；不是寻人专术，也不把后句实际避裂缝径直命名成Rift Detection。keep…running在持续运功的命令中可读，不会单因英语习惯就变成机械程序。

P21的师兄警告与P23“好似可以提前察觉”各有声源／推测强度；名字本身不保证全知、无死角或所有裂缝必能避过。两人都背宝剑、出阵即警告、第一次来、危险与时刻运转均完整。无需将Pervasive改成绝对everywhere范围，不添口诀、等级或代价。

### 7. 天盾星 → Heavenshield Planet：支持，保未决而不校星

直接旧PLACES边已经保留早天盾与后天运大罗居处的张力；340行对Daluo Planet的确切区分没有解决早天盾疑点。因此此处应译当前天盾而不是根据后书私校为天运；同样不能从保两字推导永远不同星球、宗门迁移史或新合并实体。

Heavenshield将天／盾以紧凑地名词干保留，Planet落实星体类别；不证明星有真实盾罩。原段是三师兄向六师弟夸述始祖功绩、鼓励寻灵，英语保持全段引语。首个beast spirits承前仙兽之灵，可作当地省称，不改普通野兽；始祖所得明确the spirit of a xianqi beast，准确沿旧426而非擅补qilin。she有P26“她老人家”的直接支持，与上述280两处无据his的情况不同。统一星球、赢得宗派威名仍属三师兄叙述，未加旁白鉴真。

### 8. 洗灵葫 → Spirit-Cleansing Gourd：支持

Spirit-Cleansing传名字的洗灵意象而不把灵预窄为亡魂，Gourd传现物形制。三件可用复数，首处the指当场所见器物，不是证明宇宙唯一葫芦。P45must…?可承“想必……了吧”的询问式推定，P46由师兄肯定，声源顺序成立。

作用从P42—47具体推得：收仙气并省自行凝练的工夫，不从Cleansing编净魂、治病或去罪。足凝两晶并非此刻已倒出两粒晶体；目标没有把可能／后续产量改现货。丹药由师兄服下，未被错当葫中药材；炼制者、三件数量与效率承其自夸，并非所有葫芦常规设定。

## 三、十三完整载体的明确处置

| carrier | 结论与局部理由 |
|---|---|
| 279P48 | **必修C1。** 加低声自语，余称形、旧人未知与失意可保；仅撤本锚李慕婉归属。 |
| 279P38 | **支持。** 雷蛙鼓腹、雷球疾射、对手退而变手势、轮成形撞球，动作与因果完整。 |
| 279P39 | **支持。** 对手吐血疾退与轮推球同时成立；缩小大半再返、雷蛙吞球后警惕，未写全胜或不受伤。 |
| 279P40 | **支持。** every…had powers of their own承王林所知，wheel technique仍是该人当场法术。most…power解释雷球化去大半而不另造永久灭雷能力；略重的even语序不构成意义必修。 |
| 280P34 | **支持。** 碑铭断句改被动而不添所赐宾语，赐者／受赐者清楚；Fifth不混grade，省略保留。 |
| 280P35 | **必修C2。** his powers去无据性别；余碑文大意、立功受赏、神通造宫、阵法布局、十万li与事半功倍可保，后者为原成语而非新增精密效率定律。 |
| 280P36 | **支持。** 保王林未知确切地位、推知低于仙王、惊于宫殿规模的认识层，不替他得出全制度。 |
| 280P38 | **必修C3。** his palaces去无据性别；原有建宫者疑问与碑供外人却在内部的别扭照源，不替作者调和成“仙王必移了碑”。 |
| 283P24 | **支持。** 时间、山水到沙漠、仙人至宝落地裂空间均完整；无未来剑鞘来源前泄。 |
| 285P21 | **支持。** 两剑客初现与师兄持续运诀警告齐全；Method不保证后续毫发无伤。 |
| 285P30 | **支持。** if any／must保持师兄对残灵存活及虚弱的条件推断；始祖女、兽灵、天盾及宗派功绩各不串位。 |
| 285P45 | **支持。** 指物询问及名称识别程度吻合，无须改成旁白确认。 |
| 285P46 | **支持。** 服药、晃葫得意陈述、亲制／三件／免凝练费力、尽快收气均保；不添晶体现货或洗魂效用。 |

## 四、源病、责任与冻结

邻域279P17“在哪个平台”、P33“气焰所有降低”、P45“添了添嘴唇”、285P29句末“把”等源面不由本C暗修；它们不是本次三处英语修正的借口。尤其278婷儿／279婉儿原字差必须保留，不借旧map错归把它假装为已准中文校改。

本C提出的三处都是既定13载体内的小修，不要求重译八章或重做上游。八称形可以保，三个待修carrier不可原字节直接视为通过；由真实P出准确后继，再供本C窄核及不同A独立处置。A可以有理由采纳或驳回C，但必须显式处理声源、性别依据及局部错归，不能只看英文名未变就跳过。

本人确认本C为完成独立意见，**授权root以此次交付精确字节／SHA原样落正式域并冻结，不再等待重复cmp**；仅实际修改或版本冲突才需重新确认。未改正式库、原中文、旧WANER原件、台账或Git；无辅助、无模拟角色。273另一小包不受本件处置连坐。
