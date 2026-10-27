import json,csv
from pathlib import Path
J=Path(__file__).resolve().parent
R=Path(r'.')
inp=json.loads((R/'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03/artifact-inputs.json').read_text(encoding='utf-8-sig'))
# 以下为C逐表层文学意见，代码只与锁定登记表连接，不据规则推导判断。
opinions='''
3|God-Felling Chariot用于战车题名扩形合理；不得由战增造第二车或证明射必杀死。
4|开天可省为Heaven-Opening并接当地axe回指；独立呼名与法术开天动作须按句分。
7|Immortal-Shattering Seal保碎与封的表面差异，不把竞争称形私修成Sealing。
8|crystal coffin是未揭名外观；不能早写Heaven-Evading，棺与避天棺同物不等全程同知。
19|Seven-Colored Nail省去Shenkong，仍一钉而非七枚；省称不再补未知词义。
25|Heaven-Burying Wood Spirit保葬天表面及灵；与Wood Spirit of Ages的关系受P连续链约束，不译木材料本身。
49|Humanward Incense承人方之香，介词之不必造所有者；具体一炷用stick。
50|Earthward/Cang两根按地方苍香表面消费，不误地方为local，不另立第四方香。
51|Sealing Venerable's jade pendant保持封尊省称；属格是习称关系，不能每次反推仍由封尊持有。
115|blood sword的法宝扩称可解释as a magical treasure，不重复生产Blood Sword Treasure双名。
116|seven crimson swords保数量与颜色；不以七把另定新共同宝名，不与单一血剑并件。
123|immortal brush作为仙笔省称可用，先前未说锁神时不得提前补Spirit-Locking。
124|Spirit-Locking Brush保锁神功能命名与Immortal-Touch Brush同物用法；神非外加神祇所有者。
135|immortal-guard puppet保明确傀儡器化；普通guard回指不消除残存人格与控制关系。
136|下品仙卫的品阶修immortal guard，非完整仙宝等级；性能描述须保原限定。
137|中品仙卫用middle与守卫中心语连接；不将上品/中品说明当本场已有三具卫。
138|上品仙卫保类别知识与实物实例区别，英语可与下中平行，不擅套九品道灵。
139|Seven Demon Needles与随后“印”命令拆开；逗号不是器名成分，三寸不写inches。
141|Rain Sword为Immortal Swords of Rain的当地省称，单复依被指几剑，不能凭雨剑一串硬单数。
154|explosive core保体内green core的别称及爆用；炸不是所有丹都爆，也非另一粒造好炸药。
158|Scroll of Life, Death, and Rebirth承画轴扩形；不因轮回词的外部宗教词例许复活保证。
159|生死画轴省轮回，沿life/death/scroll构件，不能为统一全名把Rebirth补回每处。
180|Thunderclap Bomb承夸号短称，爆掷物不用pill；前长号滑稽节奏不因短称而被删除。
183|Return为鼎上/裸名回；须已入鼎语境，普通回来不路由此物，更不改成回旋机关。
184|incomplete star compass保缺材、未炼全、无攻击的当地“次”义，不立secondary固定品阶，不解next star为目的星。
198|Death Warrant承诛杀令省称，真实追杀行动不是另一张器物令；名的效力仍受声源限制。
199|百里保持hundred li的当前源面，与Hundred-Day不默合字；不新增一个经证独立器类。
200|Hundred-Day Death Warrant省万魔，可保；跨时回忆/类比不是本场同一实体又出现。
209|ancestral spirit从Ancestral-Spirit Token省器头可为局部转指，须看灵出牌或在牌，不统一写token。
211|Snow-Immortal ice blank保胚的待炼状态，不能先译已完工sculpture或生物embryo。
216|golden soul banner保金色当地外观；golden不认证材质，仍不可用颜色断同一幡。
217|hundred-thousand-soul banner保名中等量，不据十万名号证明当场实魂恰十万。
218|Exalted Soul Banner承尊魂幡省亿，不每句补Billion；残幡、留十三部分和修复需同看。
222|Far-Reaching为悠远剑名表面，不译远处动作，也不据此另造一剑；庄重两拍可用。
232|bronze figurine比bronze figure缩指小人偶，允许器形尺度；不是新增青铜色人物。
242|God-Felling为射神题铭/省称可用；若原是发射动作则不硬专名化，三车仍各实例。
262|Vermilion Bird statue省圣时不强回填Sacred；圣像/鸟/角色不以同根合一。
268|Heaven-Defiance Bead承珠子扩形，不添第二珠；早揭名声源仍为未知苍老声音。
287|yao slip保“差不多”试认和妖类用法，不能全部玉简从此改名，读取力并非统一。
294|Demon Armor of the Divine Sect保旁观者叫名；宗属识别不写成全知制造历史。
295|armor of the dispersed demon/demon armor按P限用；791是与塔山甲比较的旧物，1163/1173才补同神魔甲链，不能将二甲并一。
299|Whip of Cause and Effect沿P因果根与鞭形，因果变化有先后；不默等同原枪或任意天道之鞭。
308|Four Primordial Sacred Artifacts保太古和四件；不是一器四阶段，不从古代文化替它们定制式。
312|Seven-Colored Nail的钉子口语扩形不另增器件，省Shenkong可在既明关系内使用。
337|Battle-Character Scroll保战字书帖层，the character可解释，不能用战斗画面取代字面。
342|Battle-Character Scroll可承战字图同物表面，但在角色误识前不先讲释完整六帖力量。
355|ancient god's cauldron按属类/所制关系，不能由古神之鼎另造新鼎；与挪移称形的同物链有限。
356|crystal of immortal essence保仙元之晶揭材而与immortal bean同物；不要以bean真译植物种子。
357|扩名含十八层地狱及Immortal-Sealing Seal，器与所封空间分；十八层不是第十八层，唯1062明确序数时按序数。
358|Luofu blood sphere保血球显形而不新造Luofu血统；与十八罗浮相连仍按实际个数。
359|Five-Phase golden corpse保五行与金尸类别；不以标题将全部炼尸默改五行金尸。
360|silver corpse作为炼尸类别/阶段可用，silver不自动材质银铸，后金尸变化不反写早形。
361|golden corpse保持阶段，金非金属份量或神圣道德；不将金尸与仙兵归同一实体。
362|immortal guards of Rain保雨之属性，不能把卫当雨剑，所属仙界地点接口不在本C另裁。
363|gold-armored immortal guard描写甲，不作一切仙卫永久金身；数量照当地。
364|十八地狱扩称沿同封仙印根，不凭略层一字合成独立地狱体系；源序数与总层数区分。
366|royal artifact of the ancient gods保古神王族限定；法器头可由局部文化语境artifact承，不套人间王朝实制。
377|ancestral rune on the brow明确位置，眉心不是符种族属或额外一符；显现/隐藏照场景。
386|escape-type Ku Talisman保遁类子类，Ku未释不能英译Withered后再宣称枯朽机制。
387|ancestral Sacred Talisman保祖先修饰与Rune Clan当前关系；祖先圣符不等祖符一ID。
396|Primordial Sacred Artifact(s)依当段数，不能一见太古圣器就凭规范四圣器固定补four。
402|armor of the Vermilion Bird与Vermilion Bird Armor同形可用；R2只纠正无源圣甲标签，不补Holy。
407|Vermilion Bird Armor承铠简称，材料/火色变不造新套；面甲有无影响识人不能删。
437|mysterious bead保揭名前无知，不提前补Heaven-Defiance或司徒南身份。
445|Hundred-Day追杀/诛杀表面不同，追逐与死令效力分；沿P受限异形而不偷偷中文归一。
466|God-Felling Chariot与“开”命令分读，open/release在动作句；不造含逗号的车名。
469|iron immortal guard保铁仙卫表面，不能从“铁”推全体内部材料或否定人身残余。
475|Luofu可作局部集合/省名，十八数不每次回填；不误作人姓罗浮或现实山说明。
476|six Battle-Character scrolls保六帖数量及战字，不能用单数Battle Scroll吞去六件/六部分判断。
484|Blood-Bane Sword保后来的血煞名，前血剑小写首识不提前揭；碎片/损毁/再形须带条件。
490|Immortal-Mansion Token是当前重复登记表层，可同名不重复产物；准入功能不证明通用钥匙机制。
491|key to the immortal mansion保用途称形，钥匙未必金属钥匙；不因token/key两词造两件。
492|cavern-residence key按洞府当地指物，不全局把仙府译cave，也不偷合每个洞府钥匙。
493|jade slip of the immortal mansion保实际玉简表面；与令牌同物有限链，不据先token改写玉简。
494|xuanjin immortal soldier保未释材料根，士兵为可行动器形，不先译black gold元素配方。
499|ghost-faced blood sail保鬼脸/血的竞争扩形和船帆；与旧帆/新帆和供血、幻境不同层分。
501|Rain-Realm Immortal Crystal与Immortal Crystal of Rain接明示雨界，不能以同晶合所有仙晶。
502|Vermilion Bird Fire Armor保火形明称，不据火字把以后蓝甲等另立实体；不借此捏造圣字。
510|eighth-grade Soul-Parting Pill保局部八阶，不能把每粒离魂丹自动判八阶；层级不是一次吞八颗。
519|third-tier tomb platform保进阶，二阶主项不是每处常驻二阶；人数阈值只按实见。
521|fourth-tier tomb platform与三阶有过程，五阶至九阶亦在P已补，不让表内两form限制实际用法。
538|blood pool只限1702第三份祭坛剥外后的八角池；不是把三血阁或其它血池合一。
548|black stone statue保黑色/石材外观，不能因无“色”断必某特殊黑石材；不早写祖先身份。
549|ancestor's statue按祖先识别时点与声源，祖先身份不等石像是活体本人，仍有附身/显形层。
550|black-stone statue保表面复合、同一局部指物链；英语连字符仅消歧，不替中文改“黑石石像”。
'''
d={f'FORM-{int(n):06}':s for line in opinions.strip().splitlines() for n,s in [line.split('|',1)]}
assert len(d)==85 and set(d)=={x['form_id'] for x in inp['forms']}
batch={r['item_id']:r['batch'] for r in csv.DictReader((J/'coverage.tsv').open(encoding='utf-8'),delimiter='\t')}
out=['# 85登记称形的逐条C意见','','这是独立C对锁定P有效构式的审查，不是另造一份译名生产表。表中英语根/构式用于说明审查对象，完整选择仍依P最终稿；无登记form的实际省称另见review.md各批。每条均已读登记原notes及P相关判断。R2涉及三条朱雀甲表面所属母项的错误条头，但这些表面本身有据。FORM199等保未修源字，不伪称中文已改。','','| form | 母项／批 | 中文表层 | 锚点 | 独立C意见 |','|---|---|---|---|---|']
for r in inp['forms']:
    out.append(f"| {r['form_id']} | {r['item_id']}／{batch[r['item_id']]} | {r['zh_form']} | {r['context_anchor']} | {d[r['form_id']]} |")
(J/'forms-review.md').write_text('\n'.join(out)+'\n',encoding='utf-8')
print('forms reviewed',len(d))
