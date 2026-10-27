# 上仙 UI-003／UI-020 局部英语返修 P

生产者：`01a11630-8995-7390-b53d-3277c437afe4`，身份取本 job 首条 `stdout.jsonl` 的 `thread.started.thread_id`。2026-10-07，M3，isolated-context。本件只形成待独立双语 C 和适格 A 审理的新 P；不签 C/A、accepted 或正式收据。

本轮选择两处实际片段：

|用法／原锚及半开字符范围|中文|本轮唯一选择|
|---|---|---|
|UI-003／SU-000779-P0011 `[32,42)`|区区上仙级别的炼气士|**a mere High Immortal-class qi adept**|
|UI-020／SU-000790-P0022 `[18,27)`|上仙现在可是要去？|**Do you wish to go there now, High Immortal?**|

字符范围沿现行 B571 读本，包括段首全角空格，不改中文或缩窄原 span。英语只给受派命名回代片段；不是整段、章节试译。唯一可执行差分为 `exact-delta.json`：UI-003 在直接 P 的 uses.jsonl、uses.md、producer.md 各一处；UI-020 在 uses.jsonl、uses.md 各一处，共五个精确 old/new。直接 P 的 producer.md 只在群列中提到 790P22，没有重复 UI-020 的旧英文，故不凭空制造第六条替换。

## UI-003：完整承接古称，并让轻蔑落在实际称名中

本次独立连续读 584P14—22、772P47—53、779P1—14。584P18明说小说远古没有“修士”一词，P20说明所称之气为元气；这是小说自己的历史说明。772P48／52叙述用“修士”，P53那人的话却是“如今的炼气士”。779P10先是邪气青年轻蔑山河图的拓印，P11又以自己当年借真图研究千年的经历压王林，断言即使有真图也能破去。这里的古称与自恃资历互相支持，不能在含有“炼气士”的整个 span 中换回泛称 cultivator。

已实读所锁 AY/job-07 producer.md 第159行：NOM-003099 选 **qi adept**，练／炼两种书内字形共享英文，明确覆盖772—779的古口气；bs/job-02 counter-review.md 第129行支持其古称、非入门炼气阶的区分。本 P 接续这一接口，但不把旧 C 对词头的支持变成对本次完整短语的预先批准。当前 NAME-000805 和 ZHOR-011542—011544 的中文边界也保留；没有校改“练／炼”，没有将小说古今称谓差异当作现实词源年代。

我选择 **a mere High Immortal-class qi adept**。这里 qi adept 是可数人称中心；**High Immortal-class** 作为前置修饰语直接承“上仙级别”，连字符只标英语修饰关系，不另造 High Immortal 的主根或新阶名。**mere** 位于整个带阶类的称名之前，压低对方凭这一级别所能发挥的力量；在P11的强弱对比中，读为“不过是上仙级别的炼气士”。它既不是中性的阶表说明，也不是说王林勉强达到这一类。High 的大写固定根仍能在蔑称里被听见，qi adept 保小写古称。

声音上，**mere / High Immortal-class / qi adept** 三个部分可清楚分开，结尾仍落在人称 adept；相较尾接 of 介词短语，前置阶类让短促的贬抑称名更直接。class 不带数字，不等于 fourth-/eighth-/ninth-grade 的“品”。原处没有报八品，不能从768或789替他说出。adept 的熟练意味也不与轻蔑矛盾：他贬低的是相对自身的阶类和能力，不是否认对方修炼者身份。

独立比较过 C 的候选 **a qi adept of merely the High Immortal class**：语义可成立，merely 清楚限制阶类，但此处 of merely the 的后置展开较像解释分类，我更偏好上述紧凑称名。**a mere qi adept** 会丢上仙阶类；**a mere High Immortal** 会丢古称；barely 会增加“刚够得上”的门槛意思；带 eighth-grade 则新增本句没有的品数。均不采用。这是本 P 的文学选择，不以改写 C 候选来宣称已获反审。

本片段完整承接“区区／上仙级别／炼气士”。源句外围的“即便”“以你这等”“本君也可破掉”等条件与说者责任仍在原句；本轮没有把 span 内的词义推给未来整译，也没有试译外围整句。就本地声源仍称“邪气青年”，不在英文中补清水本名。

## UI-020：在同次小返修中处理非阻断 N1

独立连续读790P11—24：老者先解释族人畏惧来客的缘故，王林P20有限度地觉得可信，P21主动问鼎在哪里；P22老者先答在本族禁地，随后问现在是否要去；P23王林沉吟后才点头。由此本轮选 **Do you wish to go there now, High Immortal?**。wish to 明确问王林意愿，now 保“现在”，there 接已经答出的地点，末尾零冠词称头保恭敬，仍不添八品。

旧 **Would you go there now, High Immortal?** 可作礼貌询问，并非语法错误；但在这组问答里也可能听成老者请求他立即前往。N1只是可选偏好，本 P 因正在同轮修R1而一并收紧，不另立门槛。新问句没有预设王林已决定，也不写成老者命令或已获准进入；“在我族禁地”在 span 之前，归属和可能的限制均保原文。此句虽与 C 建议相同，采用理由由本次连续阅读独立给出，仍须审实际新字节。

## 继承、覆盖与交接边界

直接 A 为 `data/nomenclature/batches/attempts/M3-upper-immortal-20261007-local-issues/adjudication.md`；直接 P 为 ca/job-01（`01a11603-5209-7941-b50e-ff09f3685064`），handoff `B2AF09C4AB2AA5704F860252CCB830BBF2EE60BB3DBCD38D48FEF0D749644F2F`；直接 C 为 cc/job-04（`01a11617-30ef-7570-a682-3e270185b816`），handoff `7B30A6F93B2F9D8909E5B98CA157010D13DA8AB42E4C70000C51CD20BDD3BBBC`。A退回R1，未接受整包；C支持其余32处及附N1，不等于本轮新稿已受审。

本人全文读直接 P 的 producer、sources、uses.md、duplicate-coverage，及直接 C 的 counter-review、use-review、source-review；核对 uses.jsonl 的对应字段。全部13条 DUP 和10条 retained_or_outside 均读，并回到它们指定的旧稿行。保这13条记录的原字节、去向和既有责任，不增加Upper/High主根的新选择。两处修改之外31处用途、三个品数、796另一受称者、黄龙、元神相关边界不变。source-inventory 及原全量阅读记录按锁继承，不把旧P/C的全书阅读或106／343项工作转署本次。

`source-evidence.md` 提供44个连续中文段的原锚、段哈希及直接来源记录、旧源URL／原日期／接触层级的继承说明。无新外访；qi adept 的英文构件来源只按AY、AH和bs原记录接续，没有宣称专业来源提供整称，也没有恢复旧封神直引或重开M2。未使用既有小说英译或平台目录。

正式读本 B57118A8…、M2快照 D82BBFAF…、中文 projection F0CA8E51… 保原锁。有限只读 QA 检查实际输入哈希、身份、五处 old/new、两个原锚、三份表示的同步、其余31条不变与13条重复记录的保全；投影只核现行快照声明，不声称重跑 PROJECT 或用机械检查替代文学判断。主任务未来只可在适用的独立双语 C 和适格 A 后安装消费差分；不得回写任何旧稿、旧锁或把旧P身份签在本轮词句上。冻结后停止。

subject_sha256: 8AE6E3342F1D00A0C51F334D3C3B45AEC5D2907B04A23E70E4429BF233C74554

此主体哈希绑定本 job 的 production-subject.json，限本次精确差分及证据；不冒充已安装正式M3主体。本文另由交接锁绑定，避免自引用。
