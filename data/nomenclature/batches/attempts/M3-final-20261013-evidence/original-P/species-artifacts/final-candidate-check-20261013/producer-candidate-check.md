# 四包 partial 字段核对：待修正，不是最终 P 确认

2026-10-13。实际 P：`/root/m3_p_species_artifacts`。

核对输入为 `candidate-v2-culture-species/composed-output-final/`，输出锁 **E56B1D733DE9950AB2EE10BA929390CF499A7577C26AB60CCE30737CF9AD1125**。本件只处理该真实 partial 已保存字段。四包 0079／ABILITIES／ARTIFACTS／SPECIES 分别 94／171／316／106 项，共 687 唯一 item、686 唯一 owner。所有字段建议仍须进入唯一组合出口，再交同一 P 核准确完整共同稿及独立 C/A；不签未来 subject、不建立中间接受层。

## 已准确装入

- 687 主选、selected REND 英文均与前次 FS 加本 P 已冻结后继相符；六项新主名和此前3125的 the Green Demon's roar 正确。
- 548 条策略补充逐项一致。另见下文：此前已有非空策略不全部代表较新有效文学链，故不能只以“无空栏”宣告687策略正确。
- 原准备27字段、新补充28主字段均准确；399 owner 指针、category、pinyin 与原确认一致，2131与3310的主检索读音及两项异读限度仍在准确说明中。
- 七条定义／说明后继及14 notes字段与本 P 冻结 after 一致；2700、2728、3262不退回旧中文说明，3193继续 essence beast，无“精华凝兽形”或误并技术本源。
- 四个新增条件载体1655／2980／2982／822逐字段完全一致。822主选refined corpse不动，FORM359只在指定形式／锚采用Five-Element golden corpse及题名大小写；FORM360／361不改。FN02三条2021／2578／3004的完整条件载体也已核读并保留。
- 21 ENPR已一对一对应现行ENPR-002741—002761，除既有标准ID外全部字段与原P载荷相同；12对象、16构件／母名正面和5 kalpa负控均准确。FGS整行与原after一致，只变source_kind，tier、authority、原访问日、PDF文本与截图失败边界未改变。

四包items.jsonl中的item／selection／selected_rendering／owner字段与当前candidate-root准确一致；上述不是仅看投影摘要。长定义、旧说明与未变P/A采用按精确相等继承，不声称重新对每段进行文学研究。

## 具体遗漏及可操作建议

### 1. owner 英文没有完整承接已裁主选

208项的当前主选与owner.en_preferred不等，不能通刷处理。已逐项核对canonical中文及真实指针：

- **053保留**：TERM-0005中文主头为凝气，owner保持Qi Condensation；NOM53／TERMVAR-0001为凝气期表面，主选Qi Condensation Stage不能回灌到共同主头。NOM52仍同主头。
- **138单独继承**：ENT-0042中文canonical为炸丹，绿丹只是当前item面；owner应从Burst Core继承为**explosive core**，不是green core。AY artifact-naming:50、BR forms-review:26／review:58及器物完整A第11条已明确green core／explosive core两面。FORM154与SU68P25–29确证司徒南说明“又叫炸丹”；不把它并成任意爆炸药丸、普通金丹或新增实体。
- **其余206项**：canonical中文与当前item相同，无另一共同主头例外。逐项采用其有效锁链的当前英文作en_preferred，包括实际普通类称大小写、冠词、复数和连字符。它们不是新文学选词；例如元婴Nascent Soul旧值应承Primordial Infant，仙人transcendent旧值应承immortal。只改每条明确owner，不做全局词根替换或identity合并。

`owner-field-recommendations.jsonl`给出上述207个en_preferred准确before/after、item／REND／owner键及既有效P/A来源；主名表不变。另给两条已裁名称与旧禁用词的冲突：

- 025／TERM-0027：en_forbidden由 `immortal; Xianren` 改为 `Xianren`。族类P12、C10、最终P仙人段及完整A支持immortal的实际称呼／族属；不把transcendent专业比较列为禁用。
- 170／TERM-0124：由 `soul jade slip; Hunpoyujian` 改为 `Hunpoyujian`。W:130、BR:17、器物完整A第2条支持soul jade slip；不恢复一简一魂或持有者必为魂主的旧限制。

合计209条owner字段建议，已有标准ID均不另分。

### 2. 0079九条旧精确行的后继没有落实

完整有效BA `field-rationale.md` 明确：九条旧精确REND保历史，旧receipt、自动数字评语不能成为当前接受证；当前应承其明确新P后继。BF完整C由0079余部A明确采用，DV的九条row_action仍是new-proposal-preserve-old。

当前八个策略仍旧：052、110应为hybrid；054、055、056、059、067、097应为semantic-calque。A明确94策略总组为53 semantic-calque、22 hybrid、13 descriptive-compound、6 literary-neologism；当前却为47／20／13／12并含2 established-term，正是这八处遗漏。不是本 P 另研八个名称。

第九1473／Heaven-Treading Realm虽然strategy仍同值literary-neologism，当前也仍选旧REND-003302及旧receipt，不能因此豁免显式后继要求。`selected-rendering-successor-requirements.json`列九项，`strategy-recommendations.jsonl`前八条列准确策略后继。当前旧REND只是定位before，**不授权覆盖历史旧行**。唯一出口须按已有保留段／后继安排提供实际当前行及选择，不能把旧review_receipt_id冒成新链；本任务未分配新ID。

### 3. 六个旧typed标签与有效保音设计不符

这是本轮明确的新P字段分类，名称、中文和身份均不变；不同于前述八条直接继承已裁typed策略：

- 934 Jiqiong、985 Chiyun、1464 Luohou：semantic-calque→pinyin。原P分别E-PINYIN／中文化拼音，C41／43／49明确保整名、不拆意象；族类A亦保未知名字拼音限度。
- 586 Yao Drum、1494 Dao Fruit：semantic-calque→hybrid；保音／借词族根与器头或实果英语结合，不把Yao意译为Demon，也不把抽象道果吞入该实物。
- 1140 Fujing Sword：pinyin→hybrid；Fujing未释根保音，Sword翻译器头；AY118／163的九十九剑、单复数与不泄能力的条件保留。

六项准确现行REND、before/after及理由在同一策略文件后六条；最终独立C/A须实际审这一分类，不记成旧A已逐字裁过新标签。原548补充和锁不改。

### 4. 3125条件未成为当前载体

当前主名已正确，原冻结P的听者比较／声源限制仍在完整evidence内，但 `materialization/conditional-forms-and-local-limits.jsonl` 无3125记录。`missing-current-condition.jsonl`给准确item键、before=null、名片段及SU1866P37条件。复用我此前冻结的选择，不新增Scorpion或Roar术号、不合当场天牛和记忆中的绿魔声源；须进入最终实际采用视图，而非只有历史附件。

## 状态、notes与尚不能确认的完整稿

按主任务本次明确澄清，427个新owner的approved是**拟最终字段**，供稍后P/C/A审同一subject；不是已获得接受。原28条retain-provisional记录其准备阶段，不要求在此partial反复回退／再升级。没有发现这28项另有未解决的文学实体问题，故本件不给status回退差分。原notes中“待审／候选／保持provisional”等准备时说明也不因此全量清洗；真实限度、旧史和实际阶段分别读，不把helper状态话语当成永久文学条件。

仍有主任务已定位的两个完成条件，不能用目前小计代替：

1. 分包actual-use-records只导出补关联池，未含约67MB原完整载荷中直接item／associated键记录；当前头词及条件需在最终采用视图真正物化，raw历史保持不变。本次只记录四包partial行数1768／10／11／3及条件载体0／4／3／0，**不称这些是完整实际用法量，更不把缺失记为零用法**。
2. 四个input_manifest均null，当前仍不是标准P dossier。完整标准P字节、版本前检及上述字段后继完成后，由同一我再核并确认准确完整共同稿；本次无final P签名、receipt或接受声明。

## 阅读边界与交付

687当前主名／策略／owner紧凑字段已逐项核读；所有要求的字段按既有P/A和准确操作比对。新回原文仅SU68P23–30，用于canonical炸丹例外；0079完整余部A、BA94策略及完整字段理由，族类完整A／最终P及必要P/C行，器物相关既裁段落已按输入锁标注实读／继承范围。未全书重研、未全量清洗notes、未外访或使用既有英译版。无正式表、旧P/C/A、原准备或原补充锁写入。

交付文件包含687项检查索引、209个owner建议、14条策略建议（8继承＋6新P）、九条明确后继要求、一条缺失条件载体、21 ENPR精确对应检查和输入／输出锁。它们是一次局部字段核对及P差分，**不是另建一层接受流程**。

