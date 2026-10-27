# M3 核心 A/B 专业英语先例发现包 v1

- 范围：正式 `items.tsv` 当前全部 A40 + B89，共 129 项。
- N2 处置：`attested` 62；`analytical` 30；`no-match` 37。
- 日期：2026-08-26。
- 状态：discovery-only；未写入正式 termbase、sources、receipts、milestone 或 gate。
- 禁源：未咨询或使用任何《仙逆》既有英文版本、平台目录、小说站、fan wiki/glossary、搜索结果摘要、AI 输出或机器翻译。
- 约束：候选不是定译；正式提升必须经过三个不同 canonical Codex task_id 的 producer → counter-reviewer → adjudicator 锁定链。

## 审计口径

`attested` 只表示专业来源直接支持某一英文先例或传统语义；`analytical` 表示来源只支持组件或领域边界；`no-match` 表示本轮合格来源未给出小说义的精确对应，绝不把搜索不到伪装成先例。A 项均至少三个候选且至少两个独立来源域；B 项均至少两个可比较候选。每条 JSONL 绑定正式 M2 owner/锚点/义界，并内嵌精确 URL、locator、适用义、文化假设、strengths 与 risks。

## 关键封边

- `意境`：专业资料的 *artistic conception/artistic realm* 是审美义反证，不是小说修炼机制的定译。
- `涅槃`：专业佛教 nirvāṇa 是脱离轮回，不等于凤凰式重生；小说用法标为跨域改写。
- `天人五衰`：传统 *Five Signs of Decay* 有直接先例，但小说把它系统化为境界，二者不可等同。
- `炉鼎`：历史炉鼎组件证据不证明活人被利用的小说角色；候选必须显出对象化风险。
- `孺慕`、`濡慕`、`襦慕之情` 三项分立；后者受 M1 未决字形约束，N2 无权校改。
- `司南` 不得提前透露与司徒南的关系；人物 `罗睺` 不得与后出同形 species owner 合并。
- 度量衡均保留历史变值警告；`一炷香`、`息` 不被伪造为固定 SI 时长。

## 逐项索引

| item_id | D | 中文 | disposition | 来源域 | 候选 | 封边摘要 |
|---|---:|---|---|---:|---|---|
| NOM-000006 | A | 道 | attested | 3 | Dao / the Way / the governing Way | Treat only the cosmic/normative principle at this owner; do not merge roads, classifiers,… |
| NOM-000008 | A | 修真 | attested | 3 | Cultivation of Reality / cultivating Reality / self-cultivation toward transcendence | Professional precedent concerns Daoist internal alchemy; the novel system may extend it a… |
| NOM-000010 | B | 相忘于江湖 | attested | 2 | forget one another in the rivers and lakes / lose all thought of one another in the lakes and rivers | Preserve mutual forgetting and the Zhuangzi echo; 江湖 is literal waters here, not automati… |
| NOM-000012 | A | 修仙 | attested | 3 | Cultivation of Immortality / immortal cultivation / cultivation toward transcendence | Do not treat 修仙 as identical to becoming biologically deathless; xian traditions include … |
| NOM-000013 | A | 修道 | analytical | 3 | cultivating the Dao / cultivating the Way / practice of the Dao | Sources attest Dao and self-cultivation as components, not a single mandatory English lex… |
| NOM-000014 | B | 神通 | attested | 2 | supernormal powers / divine powers | Buddhist terminology is precedent; the novel's repeatable ability category is broader. |
| NOM-000015 | A | 道 | analytical | 3 | one's Dao / one's Way / cultivated path | Keep distinct from NOM-000006: this owner is the practitioner's followed/realized path, t… |
| NOM-000020 | A | 修心 | analytical | 2 | cultivating the heart-mind / cultivation of the heart / inner cultivation | No source fixes the novel's programmatic 修心 as one term; use heart-mind scholarship as co… |
| NOM-000025 | B | 仙人 | attested | 2 | transcendent / immortal | Xian precedent is culturally broad; the M2 owner is an in-world being category. |
| NOM-000026 | B | 里 | attested | 2 | li / Chinese mile / contextual metric approximation | length; historical value varies; preserve source-world scale and never silently assert on… |
| NOM-000028 | B | 刻 | attested | 2 | quarter-hour / ke / brief measured interval | time; locked anchor is 一刻钟, not the homographic 'instant'; preserve source-world scale an… |
| NOM-000029 | B | 元婴 | no-match | 2 | Nascent Soul stage / Embryonic Spirit stage | No professional source attests the fictional rank; Golden Elixir/embryo and Original Spir… |
| NOM-000033 | B | 仙术 | analytical | 2 | immortal arts / arts of transcendence | No exact professional fixed term; xian/transcendence is component evidence. |
| NOM-000034 | B | 丈 | attested | 2 | zhang / ten chi / contextual metric approximation | length; conversion depends on period/world convention; preserve source-world scale and ne… |
| NOM-000036 | B | 法术 | analytical | 2 | magic arts / ritual techniques | 法 is not automatically Buddhist dharma here; the M2 anchor defines a cultivable ability. |
| NOM-000038 | B | 时辰 | attested | 2 | double-hour / shichen / watch-period | traditional time division; do not force an exact clock value in every figurative use; pre… |
| NOM-000048 | B | 神识 | no-match | 2 | spiritual perception / spirit awareness | No qualified exact correspondence; do not conflate with consciousness, soul, or divine om… |
| NOM-000049 | A | 灵气 | analytical | 3 | spiritual qi / numinous breath / spiritual energy | Sources attest qi/breath and internal-alchemical vital processes; the novel's collectible… |
| NOM-000051 | B | 功法 | no-match | 2 | cultivation method / practice manual | Professional sources attest practices/manuals, not this fictional technique-class label. |
| NOM-000052 | B | 凝气 | no-match | 1 | Qi Condensation / Breath Condensation | Sources attest qi/breath, not the fictional rank boundary. |
| NOM-000054 | B | 筑基 | attested | 2 | Foundation Establishment / Laying the Foundations | The second form is a direct internal-alchemical component precedent; capitalization/rank … |
| NOM-000055 | B | 结丹 | attested | 2 | Elixir Formation / Golden-Elixir Formation | Golden Elixir is attested; the ranked stage and exact achievement are novel-specific. |
| NOM-000059 | B | 化神 | no-match | 2 | Spirit Transformation / Transformation of Spirit | Spirit terminology is attested; no qualified exact correspondence for this fictional rank… |
| NOM-000060 | B | 法宝 | no-match | 2 | magic treasure / ritual treasure | No qualified exact correspondence for the novel artifact class; do not borrow 法器's Buddhi… |
| NOM-000064 | B | 飞剑 | no-match | 2 | flying sword / airborne sword weapon | Literal components are clear, but no examined professional source fixed the novel weapon … |
| NOM-000068 | B | 玉简 | attested | 2 | jade slip / jade tablet | Material form is attested; the novel's information-storage function is an analytical exte… |
| NOM-000074 | B | 禁制 | no-match | 2 | restriction / warding seal | No qualified exact correspondence; select barrier, seal, prohibition or control by local … |
| NOM-000075 | B | 阵法 | no-match | 1 | formation array / ritual formation | No qualified exact correspondence; 'array' risks a mathematical/computing register. |
| NOM-000077 | B | 尺 | attested | 2 | chi / Chinese foot / contextual metric approximation | length; not modern PRC chi unless the fiction establishes it; preserve source-world scale… |
| NOM-000080 | A | 五行 | attested | 3 | Five Phases / Five Agents / Five Elements | Prefer a process-sensitive route when the context invokes correlative transformation; kee… |
| NOM-000090 | B | 炷香 | analytical | 1 | the time an incense stick burns / an incense-time / a short while | duration is culturally variable and never fixed by the source; preserve source-world scal… |
| NOM-000093 | B | 轮回 | attested | 2 | rebirth / the cycle of rebirth | Use samsara only when cyclic existence, not a single reincarnation, is active. |
| NOM-000094 | A | 魂魄 | attested | 3 | hun and po souls / ethereal and corporeal souls / soul-components | Do not collapse 魂魄, 灵魂, 元神, 精魂, and 三魂七魄 into one undifferentiated English owner. |
| NOM-000095 | B | 婴变 | no-match | 2 | Nascent-Soul Transformation / Embryo Transformation | Bounded analytical compound; not an attested historical rank. |
| NOM-000105 | A | 因果 | attested | 3 | karma / cause and consequence / karmic causality | Use karma only where moral/actional causation is active; retain a broader causality route… |
| NOM-000109 | B | 息 | analytical | 1 | a breath / one xi / a breath's span | breath-count interval; not a fixed SI duration; preserve source-world scale and never sil… |
| NOM-000112 | A | 黄泉 | analytical | 3 | the Yellow Springs / the netherworld / the springs below | The sources establish Chinese afterlife plurality, not a single doctrinal geography; avoi… |
| NOM-000116 | B | 寸 | attested | 2 | cun / Chinese inch / contextual metric approximation | length; historical value varies; preserve source-world scale and never silently assert on… |
| NOM-000120 | B | 血光之灾 | no-match | 2 | a blood-red omen of disaster / a calamity marked by blood | No accessible qualified exact precedent; preserve omen/prediction rather than literal col… |
| NOM-000122 | A | 修罗 | attested | 3 | asura / Asura / warring demigod | Keep the Buddhist source category visible but let the M2 anchor decide whether the novel … |
| NOM-000136 | A | 魔道 | no-match | 2 | the demonic path / the heterodox Way / the path of demons | No qualified professional source was found that fixes the fictional compound 魔道; listed s… |
| NOM-000139 | B | 金丹 | attested | 2 | Golden Elixir / golden core | Specialist Golden Elixir is direct precedent; M2 says this is a cultivated internal objec… |
| NOM-000140 | B | 炉鼎 | analytical | 2 | human crucible / cultivation vessel | Historical furnace/crucible components do not attest the novel's exploited living role; o… |
| NOM-000141 | B | 灵魂 | attested | 2 | soul / spiritual self | Linghun is commonly rendered soul, but keep it distinct from hun/po and specialized novel… |
| NOM-000143 | B | 法器 | analytical | 2 | ritual implement / magic implement | Dharma instrument is attested in Buddhist ritual, but that sense does not equal the novel… |
| NOM-000190 | B | 精魂 | no-match | 2 | essence-soul / spirit essence | No qualified exact correspondence for the novel soul-entity/species; avoid merging with 元… |
| NOM-000197 | A | 天道 | attested | 2 | the Way of Heaven / Heaven's Way / the cosmic order | Distinguish 天道 from the separate Dao owners and from a personal deity's will. |
| NOM-000198 | A | 道心 | analytical | 2 | Dao-heart / heart of the Dao / cultivator's resolve | No single professional English equivalent is attested for the novel mechanic; heart-mind … |
| NOM-000203 | B | 魔头 | no-match | 1 | demon / demonic fiend | No qualified fixed equivalent; Christian demonology and generic villain senses are both r… |
| NOM-000210 | A | 本源 | analytical | 3 | origin / source / primordial essence | Treat this as a novel cosmological power only where the locked anchor supports it; profes… |
| NOM-000214 | A | 悟道 | analytical | 2 | awaken to the Dao / comprehend the Way / realize one's Dao | The sources attest Dao and awakening/realization vocabularies separately; the novel combi… |
| NOM-000221 | A | 元神 | attested | 3 | Original Spirit / primordial spirit / origin spirit | Keep 元神 distinct from ordinary 灵魂, hun/po, and the novel's detachable 精魂 entities. |
| NOM-000237 | B | 风云变色 | no-match | 2 | even wind and cloud change color / the heavens darken at it | No qualified exact precedent found; choose literal cosmic reaction or functional awe by s… |
| NOM-000275 | B | 甲子 | attested | 2 | a jiazi / one sexagenary cycle / sixty years | cyclical-calendar unit; sixty years is attested; preserve source-world scale and never si… |
| NOM-000289 | A | 禅 | attested | 3 | Chan / Zen / meditative absorption | Choose school, practice, or meditative-state sense from the anchor; do not use Zen automa… |
| NOM-000296 | B | 怨气 | analytical | 2 | resentful qi / miasma of resentment | Qi is attested, but the novel's emotion-energy is a fictional reification. |
| NOM-000309 | A | 乾坤 | analytical | 3 | Heaven and Earth / the cosmos / Qian and Kun | Do not select a trigram translation unless the local use activates Qian/Kun; many occurre… |
| NOM-000311 | B | 风卷残云 | no-match | 2 | like a gale sweeping away scattered clouds / sweep everything away in a whirlwind | No qualified exact precedent found; retain the violent clearing image or its rapid-total … |
| NOM-000333 | A | 佛 | attested | 3 | Buddha / the Buddha / an awakened one | The locked anchor must decide generic class, title, image, or specific Buddha; capitaliza… |
| NOM-000348 | A | 祭天 | analytical | 2 | sacrifice to Heaven / offer rites to Heaven / Heaven-sacrifice | Sources establish Heaven and ritual cosmology, not the exact fictional rite; do not assum… |
| NOM-000350 | A | 阴阳 | attested | 2 | yin and yang / the yin–yang polarity / dark and light modes | Treat yin and yang as relational modes/processes, not substances, sexes, or good-versus-e… |
| NOM-000351 | B | 血祭 | analytical | 2 | blood sacrifice / blood rite | The phrase is transparent, but ritual mechanics and victim type must come from the anchor. |
| NOM-000355 | B | 问鼎 | no-match | 2 | Ascendant stage / Cauldron-Claiming stage | No qualified exact correspondence; 问鼎's idiom of claiming supremacy conflicts with a lite… |
| NOM-000369 | A | 浩然之气 | attested | 2 | flood-like qi / flooding vital force / vast righteous qi | The Mencian source is moral self-cultivation; the novel may reify the phrase as force, so… |
| NOM-000372 | B | 顿悟 | attested | 2 | sudden awakening / sudden enlightenment | Chan precedent is direct; the novel's cultivation insight need not imply Buddhist liberat… |
| NOM-000381 | B | 两 | attested | 2 | liang / tael / contextual weight | weight; relation to jin varies historically, traditionally often 16 liang per jin; preser… |
| NOM-000382 | A | 意境 | no-match | 3 | domain of insight / realized conception / intent-realm | Professional sources consistently attest the aesthetic sense 'artistic conception/realm';… |
| NOM-000402 | A | 飞升 | attested | 3 | ascension / ascend to Heaven / transcendent ascent | Use a destination-neutral form where the novel treats 飞升 as system transition rather than… |
| NOM-000408 | B | 太极 | attested | 2 | taiji / Supreme Polarity | M2 chiefly records a shape simile; do not promote it to a named technique. |
| NOM-000410 | B | 转世 | attested | 2 | rebirth / reincarnation | Reincarnation can imply a stable soul; Buddhist sources complicate that assumption. |
| NOM-000428 | A | 造化 | analytical | 3 | good fortune / transformative opportunity / creative transformation | The M2 anchor defines opportunity/fortune, not a pill or artifact; select between luck an… |
| NOM-000434 | B | 斤 | attested | 2 | jin / catty / contextual pound-weight | weight; historical value varies; preserve source-world scale and never silently assert on… |
| NOM-000439 | B | 朝生夕死 | attested | 2 | hear the Way at dawn and die at dusk / learn the Way in the morning, die that evening | This abbreviated owner retains the Analects life-for-insight structure. |
| NOM-000440 | B | 闻道者，朝生夕死 | attested | 2 | one who hears the Way at dawn may die at dusk / having learned the Way in the morning, one could die that evening | Treat as a full allusive proposition, not a compositional duplicate of 闻道 alone. |
| NOM-000441 | A | 闻道 | attested | 3 | hear the Way / learn of the Dao / come to know the Way | Keep the classical allusion available; do not flatten 闻 into passive sound perception whe… |
| NOM-000465 | A | 天命 | attested | 2 | Mandate of Heaven / Heaven's mandate / heaven-ordained fate | Use the capitalized political-philosophical term only when legitimacy/order is active; pe… |
| NOM-000482 | A | 孺慕 | analytical | 3 | filial affection / childlike reverence / deep admiring attachment | No fixed qualified English lexical equivalent was found; bind the rendering to the actual… |
| NOM-000485 | A | 香火 | analytical | 3 | incense offerings / incense and worship / line of worship | Select ritual smoke/offerings, worship-community, or continuity sense from the anchor; no… |
| NOM-000491 | A | 道统 | attested | 3 | transmission of the Way / succession of the Way / Dao lineage | Do not assume historical Confucian orthodoxy when the novel uses 道统 as a cultivational li… |
| NOM-000496 | B | 鸠占鹊巢 | attested | 2 | the turtledove takes over the magpie's nest / usurp another's nest | The Classic of Poetry magpie-nest source is attested; the hostile-usurpation idiom is a l… |
| NOM-000500 | B | 道不同 | attested | 2 | our Ways differ / those who follow different Ways cannot plan together | Preserve the Analects echo when disagreement of fundamental paths, not mere opinion, is m… |
| NOM-000511 | A | 祭祀 | analytical | 3 | sacrificial rites / ritual offerings / ancestral worship | Choose by recipient and act; 祭祀 is not automatically ancestor worship and does not necess… |
| NOM-000526 | A | 菩提 | attested | 3 | bodhi / awakening / enlightenment | Anchor must decide doctrinal awakening, tree/name component, or novelized object; do not … |
| NOM-000535 | B | 紫气东来 | no-match | 2 | purple qi comes from the east / an auspicious purple radiance from the east | No qualified exact English precedent found; preserve auspicious/cosmic implication withou… |
| NOM-000537 | B | 天尊 | attested | 2 | Celestial Worthy / Tianzun | This owner is a personal honorific; do not import the later homographic realm. |
| NOM-000540 | B | 道果 | analytical | 2 | fruit of the Dao / Dao-fruition | Use fruition as achieved result; do not render the novel concept as a physical fruit by d… |
| NOM-000553 | B | 濡慕 | no-match | 2 | admiring attachment / reverent affection | Exact 濡慕 has a literary admiration use in M2 evidence, but no qualified fixed English lex… |
| NOM-000573 | B | 扭转乾坤 | no-match | 2 | turn Heaven and Earth around / reverse the whole order of things | No qualified exact precedent found; 乾坤 may be image or total cosmic order. |
| NOM-000578 | A | 八卦 | attested | 3 | Eight Trigrams / bagua / the eight trigrams of the Changes | This owner is the trigrams system; explicitly exclude the ordinary modern sense 'gossip'. |
| NOM-000581 | B | 灯火阑珊 | attested | 2 | where the lantern light is fading / in the dimmest reach of lantern light | Keep linked to 蓦然回首 and Xin Qiji; 阑珊 is waning/scattered, not simply bright lights. |
| NOM-000587 | B | 一鸣惊人 | no-match | 2 | astonish the world with a single cry / make one's mark at one stroke | No qualified exact accessible entry found; literal bird-cry image and functional sudden d… |
| NOM-000589 | B | 言出法随 | no-match | 2 | the law follows his word / his utterance becomes law | No qualified exact correspondence; distinguish literal world-altering speech from an idio… |
| NOM-000590 | B | 道念 | no-match | 2 | thought of the Dao / Dao-intent | No qualified exact correspondence; 念 can be thought, intent, moment of mind or operative … |
| NOM-000592 | B | 尘归尘、土归土 | no-match | 2 | dust returns to dust, earth to earth / let dust be dust and earth be earth | No qualified Chinese-source English precedent found; Biblical resemblance must not be ass… |
| NOM-000593 | A | 天威 | analytical | 2 | Heaven's might / celestial authority / the awe of Heaven | No qualified source fixes the novel's reified force; sources only bound Tian's normative/… |
| NOM-000595 | A | 元气 | attested | 3 | Original Breath / original qi / primordial vitality | Use specialist precedent without assuming the novel reproduces one internal-alchemical ph… |
| NOM-000599 | B | 阴虚 | no-match | 2 | Yin Void / Vacuous Yin | No qualified exact correspondence; avoid importing Chinese-medicine deficiency diagnoses. |
| NOM-000609 | B | 阳实 | no-match | 2 | Yang Substance / Substantial Yang | No qualified exact correspondence; pair consistently with 阴虚 without treating either as a… |
| NOM-000703 | B | 襦慕之情 | no-match | 2 | rumu affection [source-form unresolved] / affection of filial/reverential cast [provisional] | M1 leaves 襦慕 unresolved; English research cannot emend it to 孺慕 or 濡慕. No canonical candi… |
| NOM-000782 | B | 彭祖 | attested | 2 | Pengzu / Ancestor Peng | Use the longevity allusion without turning legendary lifespan into verified biography. |
| NOM-000785 | B | 风声鹤唳草木皆兵 | no-match | 2 | startled by every wind and crane, seeing soldiers in every tree / panic makes every sound and shadow an enemy | Compound allusion joins two fear images; no qualified exact combined precedent found. |
| NOM-000839 | B | 牧童遥指杏花村 | attested | 2 | the cowherd points toward Apricot Blossom Village / a shepherd boy points out Apricot-Blossom Village | Preserve Du Mu's poem and village image; do not genericize it into directions to an inn. |
| NOM-000857 | B | 真阳 | analytical | 2 | true yang / perfect yang | Yang is attested; no qualified exact correspondence for the novel concept was found. |
| NOM-000890 | B | 大漠孤烟 | attested | 2 | a lone column of smoke in the vast desert / over boundless desert, lonely smoke rises straight | Preserve Wang Wei's spare vertical image; do not add battle or camp not present in the ph… |
| NOM-000913 | B | 天人五衰 | attested | 2 | Five Signs of Decay of Devas / Five Decays of Celestials | Traditional phrase is directly attested, but the novel turns it into a realm/system label. |
| NOM-000923 | A | 涅槃 | attested | 3 | nirvana / extinction and release / rebirth through flame | Professional nirvāṇa means release from saṃsāra, not phoenix resurrection; the novel's re… |
| NOM-000965 | B | 每临大事有静气 | no-match | 2 | before great affairs, keep a quiet qi / meet great matters with inner stillness | No qualified exact precedent found; 静气 may be composure rather than a reified energy. |
| NOM-000975 | B | 回眸一笑 | attested | 2 | a backward glance and smile / she turns, smiling over her shoulder | Keep the Bai Juyi echo available; do not automatically import the poem's entire beauty de… |
| NOM-000999 | B | 道经 | analytical | 2 | Daoist scripture / scripture of the Way | M2 identifies a specific in-novel text; professional usage supplies a text-class boundary… |
| NOM-001065 | B | 虽千万人吾往矣 | attested | 2 | though tens of thousands oppose me, I will go on / though I face a multitude, still I advance | Preserve moral courage against overwhelming numbers; avoid a mechanically literal 'ten mi… |
| NOM-001073 | A | 彼岸 | attested | 3 | the other shore / the far shore / the shore beyond | Keep Buddhist liberation imagery available while allowing the novel's character promise/p… |
| NOM-001134 | B | 惊弓之鸟 | no-match | 2 | a bird frightened by the bow / once-bitten quarry, panicked at the mere bow | No qualified exact accessible entry found; image means trauma-induced alarm, not physical… |
| NOM-001154 | B | 浮生若梦 | attested | 2 | floating life is like a dream / our fleeting life resembles a dream | Preserve Li Bai/classical dream ephemerality without forcing a technical Daoist doctrine. |
| NOM-001181 | B | 螳螂捕蝉 | no-match | 2 | the mantis stalks the cicada / a mantis hunting the cicada, blind to what follows | The truncated phrase invokes an unseen third party; candidate two may require restoring o… |
| NOM-001201 | B | 老冉冉其将至兮 | attested | 2 | old age is slowly drawing near / age, creeping on, is about to reach me | Keep the Encountering Sorrow quotation and first-person pressure of approaching age. |
| NOM-001209 | B | 螳臂挡车 | no-match | 2 | a mantis raising its arms against a cart / puny strength trying to stop a chariot | The Zhuangzi image is bounded component evidence; avoid the unrelated English David-and-G… |
| NOM-001255 | A | 红尘 | attested | 3 | the red dust / the mortal world / worldly entanglement | Use the image or its social/attachment sense according to context; do not label it inhere… |
| NOM-001262 | B | 纪元 | attested | 2 | era / epoch | M2 is a long world-order period; 'era' is readable, while 'epoch' stresses scale without … |
| NOM-001274 | B | 道一 | analytical | 2 | Dao Yi / Daoyi | Whole non-surname name/title; spacing is an editorial route, not a surname–given-name claim. |
| NOM-001276 | B | 七魄 | attested | 2 | seven po / seven corporeal souls | The novel literalizes the seven units; retain po if owner separation matters. |
| NOM-001277 | B | 三魂七魄 | attested | 2 | three hun and seven po / three ethereal and seven corporeal souls | Historical models vary; the novel makes the components separable and recoverable. |
| NOM-001297 | B | 隔墙有耳 | no-match | 2 | walls have ears / someone may be listening beyond the wall | The English idiom is independently natural, but no qualified exact Chinese-English source… |
| NOM-001357 | B | 金蝉脱壳 | no-match | 2 | slip away like a cicada shedding its shell / leave an empty shell behind and escape | Preserve decoy/escape mechanics; 'golden cicada' can mislead as literal color or species. |
| NOM-001408 | B | 瞒天过海 | no-match | 2 | deceive Heaven to cross the sea / hide the true design in plain sight | Literal stratagem title and functional idiom differ; no qualified exact precedent fixed t… |
| NOM-001444 | B | 计都 | analytical | 2 | Jidu / Ji Du | Keep as a whole non-Han/uncertain name. Ketu etymology is research context, not license t… |
| NOM-001456 | B | 蓦然回首 | attested | 2 | suddenly, I turn my head / all at once, looking back | Keep paired with 灯火阑珊; this owner is critical-text-only after the approved patch, so dipl… |
| NOM-001457 | B | 冲冠一怒 | no-match | 2 | in a fury that lifts one's cap / a rage that makes the hair stand on end | No qualified exact precedent found; preserve extreme rage without treating the cap litera… |
| NOM-001485 | B | 司南 | analytical | 2 | Sinan / Si Nan | The compass etymology is component evidence only. Never disclose or foreshadow the later … |
| NOM-001499 | B | 罗睺 | analytical | 2 | Luohou / Luo Hou | Whole personal name. Rāhu etymology must not merge this person with the later homographic… |

## 文件关系

- 逐条完整证据：`m3-core-english-precedents-v1.jsonl`。
- 去重来源提案：`m3-core-source-suggestions-v1.tsv`；只供后续正式 sources promotion 使用。
