from pathlib import Path
import json,hashlib
r=Path('.')
base='data/editorial/m5/local-20261031/v10-1508-1515/local-surfaces-03/'
cs=[json.loads(x) for x in (r/base/'producer/carriers.jsonl').read_text().splitlines()]
t='''# SU1513 P19／P28：两源面的独立文学 C

实际 C：`/root/review_1470_1475_surfaces`；实际 P：`/root/resume_1315_1322_drafts`。仅审 SU-001513-P0019、P0028 各自完整正文与完整必注。C 未生产这两载体，不任其 A；root 只负责准字节放域及版本接口，不代文学裁定。拟正式域 `data/editorial/m5/local-20261031/v10-1508-1515/local-surfaces-03/counter-review/1513-P19-P28-C.md`；原字节放置后由本 C 本人 cmp 确认冻结。

## 一、先列两个独立处分

- **S01／P19：支持原完整正文＋不可拆整注，交独立 A。** Cloud Sea cultivators 是依据本段前后反复布阵的同一人群作的当地施者恢复，不是修饰这个词的普通释义；修饰的装饰、润饰义仍是真竞争。既不宣作者原本一定写修士，也不改 critical。注不能移除或改成“obvious typo”。
- **S02／P28：支持原完整正文＋不可拆整注，交独立 A。** 完全支配战斗与短时行动范围受限可以并存。上方的物理高位读法没有被证伪；优势解释是在本窗口的动作及评价结构中更强，不是因上风是熟悉搭配便准静校。

两处分各自成立，不捆成一个任选其一的结论。未发现要求原 P 另交文字后继的实质错误；没有提供供 root 自改混入的新英语。P32“长殆”不在此次载体范围，本 C 不为它签新意见，也不把它变成 P28 必须大败的反证。

## 二、输入实读、源验证与边界

本 C 已连续读 P 全文、两个完整载体及各自整注、全部竞争理由，并读当前生成源 P14–P34 的必要连续场景。未重复 P 所完成的全章双核，不从 P 的自报完成推导本人读完全章。P 内未冻前的状态叙述保其原字节；本次采用 root 确认原 P 已亲自域 cmp 冻结的下列两件，不据旧状态句否认真实冻结。

- `data/editorial/m5/local-20261031/v10-1508-1515/local-surfaces-03/producer/1513-P19-P28-P.md`：8682 B，SHA256 `5DA4220EDDBE1F841F4D1CB3A350997EDCC7946EF0A0A9E9F47E2CA78AEDDB47`。
- 同域 `carriers.jsonl`：1984 B，SHA256 `5AEEAAA606B08E59258AF383F004027A2237D17DEF7C1BC33AEB14E1B76F2902`。
- 源原件 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`：80836528 B，`BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`；`data/source/history/source-units-8E0A7047DCB2.jsonl`：1370066 B，`8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`。仅实读所述窗口，不冒称全文件文学阅读。
- 本人另用现装 `scripts.novel_pipeline._current_corpus_for_assembly()` 只读生成，直接从 corpus 的两段对象逐字核载体 `zh_critical` 及段 SHA；当前全体 critical 为 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`，两段均 `patch_ids=[]`。实际没有“修士”或“上风”的已生成校文可供本案偷换。
- SU-001513 显示“第1523章 溃败”，66 段，单元 critical SHA `CC89F900DD24E25EFCAB4DDAE55EC702E36FBF91FB6381D209DFD8EC3E7F1945`。源号不等显示章号，标题“溃败”也不是替代句内强弱、时态和施者的钥匙。

## 三、S01／P19 完整对象与反审

段 SHA256 `954D1A33F693CC41FBAE6C7BADF502C522BED561DBA2B62277C241789EECF1C0`。

**完整中文（展示去段首空格，不校字）**

ZH19

**完整英语（原字节文字）**

EN19

**完整必注（原字节文字）**

NOTE19

### 3.1 正面施者证据不是同音猜字

P14–15 的疲惫、伤势及不退是王林自己的处境；P16 明文转到“受到了鼓舞的云海修士”，他们虽伤亡惨重仍反击，战前所受红杉子阵法牢存心神。P17 剩余近三万修士齐布阵；P18 每次刚要布成便遭界外来敌冲杀阻止。P19 的一次、两次、三至六次是在累积这组反复失败，不是另起一个装饰工程。后文 P25 再明言“云海之修”始终无法布出一个阵法杀敌，P26 继续敌军阻断阵法萌芽。前后两个无争议的人群表达和中间连续动作，为英文 cultivators 提供独立于修饰／修士音近的证据。

P20–24 将失败机制逐层显明：敌人不断涌入，叙述聚焦云落，她推衍并指挥军队分四路进攻。它不是说云海修士已经忘了阵法或技术不足；现稿 `could never complete` 是这轮反复受阻中的不能，并非为全书立下他们永不能布阵的能力规则。`However many died or were wounded` 保付出伤亡仍不成的让步，不暗示牺牲人数一够便必能成功，也不说近三万人已全死。

### 3.2 修饰本义是真候选，不以“不顺”宣布无意义

修饰可指装饰、润饰；若严格保持其正常词义，`云海修饰的阵法` 也可尝试解成被云海装点的阵法，或云海一方经过修饰的阵法。这比仅给一个孤立 adornment 单词更强：它能形成修饰性的完整名词关系，并不因语法略异于预期便绝对不可能。我的反对理由不是字面义非法，而是此窗没有云雾装点、纹样、形制修整或阵法外观的具体动作；清楚出现的主体和目的都是修士布阵杀敌及来敌阻阵。若正文完成为 adorned/embellished formations，读者将多得到一个装饰事实，却未必接得上前后的同一群反复尝试者。

P 所举 `Cloud Sea's adorned formations` 是可比较的英文化方案，但其所有关系也有解释；把云海直接当普通云景的修饰者同样要改变当地专名读法。当前批局部上下文支持星域人群，不支持凭修饰的词典义改造云海所指。反过来，既有 Cloud Sea 名根只准该地名及当地短用，绝不独自证明当前“修饰”应当等于人群。本 C 的施者判断必须由上述 P16–18／P25–26 提供，不能由词表补上。

### 3.3 与更低承诺方案的比较

只写 `the formations of Cloud Sea` 确可减少英语对施者的显式确认，而且保住主要失败信息；它不是错误或必须退回的方案。但它仍未翻出修饰，也会把源外层“他们反复试、伤亡再多仍不能成”的焦点更多交给无生命阵法。当前主动句随后再用 formations 作主语，让群体付出与阵法不成分别落下，在这里有叙事收益。两者都需注，不能把换成无人的主语称为零解释。

把 `Cloud Sea adornment...` 留成正文裂片更显源面，却容易使读者认作一个军事功能或装饰程序；正文不得借保字之名让不确定结构成为新事实。直接把中文改修士则超出本案，且 current 没有该 patch。当前方案选择了可证的当地参与者，并在注里标明与实存词面之差，这是透明的意义恢复，不是假装译了一个毫无问题的词。

### 3.4 完整句势与整注处分

`Once might have been coincidence. Twice, too.` 将第一、第二次作回顾式暂容解释，略弱于孤立读“一次是巧合”的断定，但符合整段由暂可解释到绝非偶然的递进，不把它写成已算出概率的科学结论。第三、第四、第五、第六次均在，没有减成笼统 many times 或加第七次。短句与后面长递增句保了累积的压迫感。`could no longer be coincidence` 对应这时已绝非巧合，不误成未来可能仍是。

两次 cannot-form 的复述分别落在 complete 与 take shape，保始终不成的强调，不把重复当赘语删去；plural formations 由一套套、反复布置上下文支撑。完整英语没有新引云落、神谕或战败终局，仍留后面揭示原因的节奏。

整注先公开真实修饰及普通义，再解释当地施者选择，最后不把它提升为中文校字。这个顺序有效；它不是以最后一句“does not establish a correction”否认正文做了判断，而是把翻译层解释与源层校订区分。整注必须跟随该段；只保“这不算校字”而去掉真实词面，或只说原文疑误，都不足承载现有支持条件。

## 四、S02／P28 完整对象与反审

段 SHA256 `D5F052182B3E91A3EEE6FCFBC4D8AACF310E5177ECFFA79F997CE7344E7B7C57`。

**完整中文（展示去段首空格，不校字）**

ZH28

**完整英语（原字节文字）**

EN28

**完整必注（原字节文字）**

NOTE28

### 4.1 先保上方的真实空间读法

上方明有上面、较高位置的常义，战场在星空不等于没有相对上下。红杉子可以处在五名对手之上，同时被他们限制活动范围；“但虽说如此”也可以由地利转入行动受限，并不唯有优势解释才通。没有明确垂直坐标不是反证，不能说物理上空已经被源否认。`the upper position` 或直接 overhead 因此都是真竞争，不得用“显然是上风误字”把它们先排除。

本 C 也不支持同时写优势和上空来假装保存两义：那将两个互为候选的解释一起断成事实。正文删掉该分句同样不可取，因为源确肯定了红杉子面对五人的一项位置／战况强势，接着才说受限。即使最终 A 不采优势解释，也应正面处理这项肯定，不能只留下受限。

### 4.2 本窗口为何使优势解释较强

本段先明空玄中期、距后期半步，再以“面对五个大能—完全占据—但受限”形成强弱评价；这个次序本身倾向解释为虽具优势仍被五人牵住。修为高不是战胜的自动证明，故不能仅以境界表判此句。更具体的后文是 P29 一人拖住除被玉佩困住者之外所有大能，P30 说明因此他们不能干扰王林或阻止南云子修阵；P31 五人在他身边“苦苦交战”，红云还卷着他们，他迈步向云落而去；P33 再以“竟拉着”五人破空前行。牵制众人未必处处等于压倒众人，但“苦苦”及被卷、被拖的施受差，把 P28 优势读法建立在实际战斗关系上，而不只是熟悉的占据上风搭配。

这些后文也不倒消 P28 的暂时受限。P28 是当时的局面，P31／P33 展示他后来带着对手移动；能移动不等此前未受牵制，也不等已甩脱或杀死五人。P34 云落护卫惊动而她自身不慌，还保后续抵抗的余地；本 C 不把 dominates 读成整场战争结局已定。章题、整体战败或 P32 的危险警告都不能一笔撤销局部优势。

### 4.3 dominated 与限制行动范围的具体成本

`He completely dominated the five powerhouses` 是强表达，较 `had an advantage` 更有全面压制感；源有“完全”，后续五人苦战及被拖着走承得住这个力度。英语 dominate 可以描述某阶段交锋占绝对优势，不必等于已经获胜或完全没有任何牵制；紧接 `Even so` 和 `temporarily restricted` 明确给出限制。因此整段不会把五人写成已败退、毫无行动能力，也没有添 effortlessly、unharmed 或 defeated。

“限制了范围”本身未明说 movement；可以考虑是限制活动区域、出手及援助别处的范围。当前 `range of movement` 选择身体行动的空间限度，较单写 scope 更具体，但由这场一人被五人缠住、随后带他们移战场的动作直接支撑；它没有把限制编成某个术的射程或某种封禁法宝。也不能反过来用这个 movement 证明上方必是空间位置：行动受限与战斗优势是不同判断轴。主体被动句改成 `they had ... restricted his ...`，五人是当地交锋者，未改成云落本人围堵红杉子。

### 4.4 整段其他内容及整注

首句 Hongshanzi 一边与五人交战一边望向 Yunluo，英语 relative clause 保交战状态；`at the same time` 回接紧邻 P27 王林看向云落的动作。此句未再显写 Wang Lin，但在这个实际承接位置，时间比较者不是未明新人物，也不是只说与五人互看。这个省复依赖 P27 的凝视上下文，不是给孤立摘录另造无前件的同时。

中期已达、离同境后期尚差半步分别保留；`His cultivation had already reached` 没把半步说成已经晋后期或迈入新境。Emptiness-Mystery Realm 不改空劫，half a step 是境内距离比拟，不产生另一个“Half-Step”正式阶。`five powerhouses` 对五名强修的指称自然，不是五个国家、发电设施或第三步之外另造阶级，也未把所有“大能”一律补 Third-Step。前后五人仍同一组。

整注如实报上方及 upper position／above 的字面方向，明言本译取 superiority 而非认证 overhead，且保 movement restriction 作同时条件。末句不改上风，不能单独看作拒绝任何解释，而是说明源字仍保。它未宣称空间读法不可能，也未用“作者意图”背书。支持整注与本正文一起使用，不支持将注改为“上方应为上风”，更不准把原中文字段改掉。

## 五、实际名根读取与应用，不由索引冒文学许可

按现行 `data/nomenclature/dossiers.tsv` 的 accepted M3 item/package 与 `data/governance/task-receipts.tsv` 的实际 output_path 精确导航；原 P 已退休者用其 `.producer.reading.json` 的 original、source_git_commit，经 `read_evidence_selection` 解引用到指定 item。技术 hash 列表不冒作逐例文学阅读；完整当前条目中的设计、选择、条件、旧链及对应当前 C/A 处分已读。没有扫描全历史、恢复退休别名或改旧签名。

### 5.1 当前包原锁／reader 锁

下列共同目录 `data/nomenclature/batches/attempts/`；四个 wrapper 的 `source_git_commit` 均为 `340d9c4e502b9ae3a60f0f9593f50b4d82941674`。original 是被签原 P 身份，reader 是当前阅读容器，不能互冒。

CURRENT_TABLE

- PLACES /120＝NOM-000930：完整 current P/C/A 与原 W 的完整 L569 已读。the Cloud Sea Star Domain 及当地 the Cloud Sea 有准，独立星域不混普通云雾海；本处 `Cloud Sea cultivators` 在已有星域人群语境中作地名修饰。该准边不提供“修饰就是修士”的许可。
- TITLES /82＝NOM-001218：当前完整 P/C/A、原 AY L145、原 BS 对应完整行和 AY05、最终称号 A 的 AY05 已读。Hongshanzi 是红杉子／后红衫子的受控保音，不是姓 Hong 名 Shanzi；Blood-Robed Boy 是同人另号，既揭露同人也不使每个红杉子必须替换旧号，不编现实树种。
- TITLES /316＝NOM-003034 与 PERSONS /180＝NOM-003035：各 current 完整 P/C/A、PERSONS current-decisions L63，以及称号 BX C03、CB C03、最终称号 A AY06 已读。Grand Diviner Yunluo 是具名＋职衔的获准整形；Yunluo 不拆姓，不自动加 Council，不把 divination 变成神谕、神授或必准。原 `dasi-use-bindings.json` 的 **SU1513P28** 实际记录也已读：`[10,14)`“云落大司”，段 SHA 与本案同值，`new=Grand Diviner Yunluo`，要求完整句、声源、推断、顺序及战事条件不删。这个准确绑定准称名，不准本案“上方”的新整句解释。
- 0079 /52＝NOM-001056：current 完整 P/C/A 及 emptiness-family 原 P 的完整说明、C/A 的对应词形与境内阶段／说话者限度已读。Mystery 保玄及第三境，与 Spirit／Ordeal 分立，早中晚按本句，不借英语同形造现实宗教身份。0079 /87＝NOM-002974 本次只定点读其现行设计、选择、构式及 C/A：已裁 Third-Step powerhouse 形态不强制把本段裸大能添成一个源未写的全称。本 C 不宣称新读了该项全部旧 817 键或完整第三步历史。

### 5.2 上述必要原判断的准确域身份

以下均只按所述条目／章节读域消费，不冒全包重审；后继 priority 优先于旧候选名。

OLD_TABLE

- `data/nomenclature/batches/attempts/M3-cultural-transfer-20261022-evidence/P-self/emptiness-family/producer.md`：10758 B / `75892C2C8484C72BACCFF8A6667F6E76123A963FFBF0F3DD9DD9CB1AB9D2B262`；同证据根 `C/emptiness-family/counter-review.md`：12508 B / `62904EC5D7C7F87A97DB5224DEA4470CEC36FAB8DC196B433A4882E7DEA563B6`；`A/emptiness-family/adjudication.md`：14178 B / `3250DC641D1BB44F2FC35C41626E4CCEFB1291C9F980AED42A2869FBAF5559B1`。本次读 P 全说明及 C/A 的共同构形、1056 具体处分和相关境界阶段条件，不将其它十二项全量用例冒成本次新审。

P 指向的 `data/editorial/m5/local-20261031/v10-1508-1515/production-SU-001510.md`（17323 B / `9C5CD70CC3C15439E1901C9D4E788DDAF6A99B194FE9C87498058A437DC25F39`）本次作为它所列准根导航已读；它不是此两段的 A，也不能替代以上原判断。未把本职普通修饰、上方的释义论证扩大为新的文化史结论。现有 Emptiness／Diviner 的已准文化构件按原证据限度继承，本 C 没有新访来源或宣作者借用，不为无新增文化主张泛查外书，也未接触英语小说版本。

## 六、交付限度

请求不同真实 A 分别处分 S01 与 S02 的完整正文＋整注，并保留本 C 指出的两个解释成本：S01 对真实修饰词面采取有证施者恢复，S02 在真实空间上方竞争中选择当地优势。支持并不等于中文校订或认定另解不可能。root 若放原字节，我本人 cmp 后冻结；在 A 之前，仍只是独立 C 支持，不是全章 accepted、安装批准或后继字节的预签。
'''
for i,c in zip([19,28],cs):
 t=t.replace(f'ZH{i}',c['zh_critical'].strip()).replace(f'EN{i}',c['en']).replace(f'NOTE{i}',c['notes'])
locks=json.loads(Path('[historical staging path omitted]').read_text());by={x['path']:x for x in locks}
rows=['| 当前包及读域 | original P（bytes／SHA256） | reader（bytes／SHA256） | C／A（bytes／SHA256） |','|---|---|---|---|']
for pack,scope in [('PLACES.m5-three-existing-20261022','/120'),('TITLES.cultural-20261022','/82、/316'),('PERSONS.cultural-20261022','/180'),('0079.cultural-20261022','/52；/87定点')]:
 pre='data/nomenclature/batches/attempts/M3-N2N4-20261011-'+pack
 w=json.loads((r/(pre+'.producer.reading.json')).read_text());o=w['original'];reader=by[pre+'.producer.reading.json'];c=by[pre+'-counter/counter-review.json'];a=by[pre+'-adjudication/adjudication.json']
 rows.append(f"| `M3-N2N4-20261011-{pack}` {scope} | `.producer.json` {o['bytes']} / `{o['sha256']}` | `.producer.reading.json` {reader['bytes']} / `{reader['sha256']}` | `-counter/counter-review.json` {c['bytes']} / `{c['sha256']}`；`-adjudication/adjudication.json` {a['bytes']} / `{a['sha256']}` |")
t=t.replace('CURRENT_TABLE','\n'.join(rows))
old=[]
for x in locks[:9]:old.append(f"- `{x['path']}`：{x['bytes']} B / `{x['sha256']}`。")
t=t.replace('OLD_TABLE','\n'.join(old))
p=Path('[historical staging path omitted]');p.write_text(t)
for c in cs:assert c['en'] in t and c['notes'] in t
b=p.read_bytes();print(p,len(b),hashlib.sha256(b).hexdigest().upper())
