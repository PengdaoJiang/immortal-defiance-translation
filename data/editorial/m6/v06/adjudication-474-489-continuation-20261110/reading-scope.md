# TR-V06 SU474–489：A实际阅读范围

实际A `/root/continue_m6_translation/adjudicate_v06_continuous_slice`，2026-11-10。起始观察HEAD `c337a0605f0c49ee15365d2bdbd7c02aa9adc691`；选定原件复核时HEAD已到 `f0516d2a9c9ca0ce8ae971c775c74c0c5676a240`，本片选定字节不变。不以别卷HEAD推进重读已读相同字节。

## 两轮正文与标题

第一轮按单元全文亲读critical中文、当前英文、候选完整after及所在上下文，含source header、全部target metadata、题名、来源ID、patch信息与notes状态。第二轮从474开头到489结尾，按完整候选英文独立连续顺读；不是只看25个更改或用双语轮替代顺读。以下各范围两轮均完整。

|单元|全读段范围|段数|接受原P改动|保留其余|标题保留|
|---|---|---:|---:|---:|---|
|474|P1–57|57|0|57|The Birthday Feast|
|475|P1–56|56|2|54|Purple Vapors from the East|
|476|P1–63|63|8|55|Storming the Feast|
|477|P1–56|56|2|54|Ancient Yao|
|478|P1–64|64|0|64|The Nine-Turn Immortal-Refining Method|
|479|P1–63|63|1|62|Elder Sun!|
|480|P1–63|63|1|62|Him!|
|481|P1–64|64|1|63|Lingtianhou Again|
|482|P1–57|57|1|56|Immortal-Guiding Art|
|483|P1–59|59|0|59|Zhao Xinmeng|
|484|P1–61|61|0|61|Sixth of the Purple Branch|
|485|P1–81|81|0|81|Fighting a Tripod-Questioning Cultivator!|
|486|P1–57|57|1|56|The Immortal-Shattering Ground|
|487|P1–65|65|4|61|The Domain Enters the Body|
|488|P1–74|74|0|74|One Too Many|
|489|P1–68|68|4|64|Slaughter Sword Method|

合计1008段，25改、983留，16题无改。25改分12处魔气/火/焰/力、1处Ancestor、1处Elixir Formation、11处original spirit。所有段落仅有target_segment_id、source_paragraph_ids、en三个字段，notes键缺失1008处；null、空串、非空段注均0。两份unit.notes文件全文实际阅读，不以路径字符串代其内容。

接口实际中文/英文阅读：473P48–54共7段，490P1–6共6段，含两单元完整metadata及unit.notes路径值。未另声明接口全单元阅读或第二轮独立接口顺读，未全读490所指production-notes文件。范围外100个接口单元段落没有文学阅读声明，也没有新接受。490P1–2 cultivation state留待下一片。

## 当前P/C及有效继承

P的output-locks、producer-reading、changes和input-locks有意义字段完整阅读；C的output-locks、counter-review、reading-scope及input-locks有意义字段完整阅读。每个差分的全文before/after/中文/理由在第一轮核对，元数据字段另核读并机械校验。大输出有截断时已针对缺口补显示，未把被截部分算作已读。

以下D/H均精确指P输入 `data/editorial/m6/v06/read-474-489-continuation-20261110/input-locks.json` 中 `/domain_inputs/N` 或 `/exact_historical_selected_evidence/N`。原path/commit/blob/bytes/hash保存在该已锁manifest；本A另记实际阅读范围，不复制整条递归历史。

- D0 AGENTS全文。D1 translation-production的M6、本职P/C/A、来源/注释/验收及共通约束必要节，不声明整页旧历史全文。D2 style-guide、D3 taste全文。optimized-translation与combined-adjudication的本职协议读取为交付格式依据，不运行装配。首次冻根前另亲读4e70046fb40af9c00eb4273df0c881abe7a42f1c对optimized-translation追加的完整六行窄C根兼容/当前投影说明，并更新该协议身份；原文学P/C及目标未变，不新增文学重审。
- D4前片安装报告、D5前片最终A、D6其reading-scope全文。D7 v06-474-481/production-notes与D8 v06-482-489/production-notes全文。D9 Ancestor bounded correction全文，三处而非两处。D10卷producer第1–37及110–末行，D11 translation-work-packages仅TR-V06完整条目。旧M5实际接受事实按父交付及有效继承边保留，不以状态旧字串否认。
- D12–18七份本片局部A全文：怨仇否定读法；天牢/出列有效P2；归墟veil有效P2与九九；暖玉；云道子及P49有效后继；陈涛/Black-Ink；战神车/时间两疑。每一A的完整条件、备选与未决同时阅读，不仅结果列。
- D19（461共享A）、D20（499–505共享A）各全文。这里消费虚实/阴阳虚实表达及限制，不重签其他正文；旧into与Tianyun Planet不得越过有效后继。
- D21、22、23、25各sole完整record；D24仅第2行完整九九record，旧第1行不恢复。D26第1、2、4–11完整有效record，旧P49第3行排除；D27 sole完整P49后继；D28三条全文；D29时间与D30战神各sole全文；D31仅第2行虚实完整record；D32仅第1行阴阳虚实完整record，全文通则消费，旧载体字串仍受后继限制。
- D33 reading projection只核身份，未作文学来源。D34文化C `/item_reviews/25,62,114`，D35文化A `/item_adjudications/25,62,114`；D36称谓C `/item_reviews/22`，D37称谓A `/item_adjudications/22`；D38境阶C `/item_reviews/4`，D39境阶A `/item_adjudications/4`，均选中record完整阅读。未声称全包C/A新读。
- D40文化完整有效A全文；D41 BZ producer第12–48行，D42 CU producer第18–40行，D43 BL producer第328–346行。包括整组力/魂比较与所有适用限制，不把原working或跨包范围声明误当当前后继。
- D44 BL use-decisions第5–24及198–205行；D45 BZ use-decisions第5–22、71–89及完整208、379、427行。查询序号与SU号不自动等同；其引用的旧原文全范围未冒记成本A新读。D46 DD item-review完整第36/73行。
- D47境阶remaining/adjudication全文，当前仅取Elixir Formation之过程/境期/实体及来源限制，不恢复它的历史其他旧词头。D48称谓原P第239–243行含完整AY07老祖行241；D49 item-adjudication第277–281行含有效315行280；D50最终A第95–108行含AY07完整条件。

## 精确历史原件与actual-use

以下六原件均以P指定commit `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 原Git对象读取并验证长度、SHA-256和blob；不是凭reading副本或现成英译。完整文件身份不等全文件文学已读。

- H0 CULTURE original producer `/item_records/25,62,114`各完整记录，含现行投影、继承链、全部linked sources、实际用途索引及构形条件。没有只拿english_main。
- H1 TITLES original producer `/item_records/22`完整记录，含NAME状态差别、原P操作、条件及actual-use描述。
- H2 0079 original producer `/item_records/4`除269个source_key_sha256s长索引未作文学阅读外，完整记录与有效链均读；此机械索引不充作269处中文已读。
- H3文化actual-use-current仅完整行70、122、239、276、328。首锚魔气与谨慎类比魔火、完整元神/魔气/魔火policy均读；不宣称该asset的其余行或整包原文全读。
- H4境阶actual-use-current仅完整行4774（SU480P23）和10122（NOM55完整有效文学policy）。268个assignment不是本A新读数量，related-component-only不升级为整名attested。
- H5称谓exact-P-scope-handoffs仅完整第23行NOM315，含完整原P源选择、有效A、当前操作条件与空direct-assignment的限制。空索引不取消AY07适用范围。

外部专业来源只按这些原责任和具体限度继承；没有本A的新网页访问、全书专业文献否定证明或现成小说译本搜索。

## 中文范围与机械核验

外置已认证索引 `../pinned-source-index-v2.json` 539241 bytes，SHA-256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`。critical整体版本 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。使用Snapshot及scoped_source.read读取474–489与两个接口单元的认证范围；工具为整单元范围读取接口，不等整接口单元文学全读。18单元认证读取字节738739，实际正文1008加接口13段。source_line始终为底本原行，非JSONL位置。

核验P/C各根与各三子件；当前51 domain、16 target、2 interface共69个输入原件；六个历史原件。1008段source-target一一对应、源单元critical hash、25处完整source anchors/patch_ids/原行、before/after UTF-8 hash、base文件长度/hash/blob及唯一en指针皆一致。内存中仅叠加25个P after以核非en字段及标题/notes状态不变，未写candidate目标文件。输出截断处已补读，机械校验不能代替逐句理解。

每次Python运行前均在integration父目录运行指定 `reject_legacy_pyc.sh "$PWD/latest-main"`，使用新的外置且事前不存在的pycache_prefix及 `python -B -X pycache_prefix=...`。没有删除缓存，没有cold/full QA或重建；必要协议读取不等替父完成技术兼容或安装。

实际独立终裁支持25原after与983保留，必要源注/文化/声音/披露条件在adjudication.md说明。三份本A子件完整读回后才首次冻结输出根，再核读根文件。本A写域仅当前目录四件；无助手、互投、旧锁改写、正式target/source/status/receipts/Git/native/remote变更，无M7、发布、上传、清退或效率实验。
