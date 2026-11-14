from pathlib import Path
import json,hashlib,datetime
s=Path(__file__).parent;d=json.loads((s/'SU-001675.working.json').read_text());src=json.loads((s/'SU-001675.source.json').read_text());fence=chr(96)*3
def H(b):return hashlib.sha256(b).hexdigest().upper()
research=s/'20261101-su1675-song-oath.md'
body=f"""# SU1675 — song address/oath and three actual source surfaces

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope: P6/P14 linked song-address and oath; P12, P18, P25 separate source-surface joints; five complete English carriers, four entire mandatory notes, one absent-note state
formal_target: data/editorial/m5/local-20261101/v11-1668-1675/local-issues/producer/1675-four-interfaces-P.md
prepared_at_utc: {datetime.datetime.now(datetime.timezone.utc).isoformat()}
status: unfrozen candidate awaiting root domain placement and my cmp-freeze, then distinct C/A

## Decisions requested

1. P6 and P14: propose **Mount Flying Snow**, **Erlong** as a whole song-address, and **Erlong's granny!** in the startled oath. P6 has no note; P14's complete note preserves the alternative grouping and does not certify actual kinship. These two whole carriers form one linked name/voice decision.
2. P12: the song breaks off in the complete paragraph; a mandatory note discloses actual 至, the stopping choice, and literal-arrival competition. No 至→止 Chinese correction.
3. P18: weaker cultivators are cowed into membership; a mandatory note discloses actual 地方 and the personal-object choice. No 地→对 Chinese correction, no reopening the already accepted organization.
4. P25: the pot of pills just invoked is the reference; a mandatory note discloses actual 哪 and a possible question, without pretending the source says 那.

These four decisions can be independently returned, except that the P6/P14 name echo must stay coherent. The other42 complete paragraphs retain their actual full production/self-check work. This is not a whole-chapter A, no new general ordinal-office rule, and no review of every comic or nonstandard expression in the chapter.

## Exact generated source

SU-001675 / V11; actual 第1685章 一条蛇！, not chapter1675.47 paragraphs/3073 Chinese characters; lines102770–102817. Unit critical **DE23A886FE18C99479D9EF7A12B1782430728479B6AF73F282672F39E8B585D4**, anchor **F7D4B0C887F1CCEAAE4F8F00994A2DAE09A15280FCF6197E4E13BE4127D619CC**. Native extraction11:11:21.155883Z / global critical **B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0**. Unit.patch_ids and every actual paragraph patch list are separately empty. The Chinese is unchanged.

## Complete actual carrier payloads
"""
for n in [6,14,12,18,25]:
 p=src['paragraphs'][n-1];x=d['segments'][n-1]
 body+=f"\n### P{n} — line{p['source_line']}, diplomatic/critical {p['critical_sha256']}, paragraph.patch_ids=[]\n\n{fence}text\n{p['zh_critical']}\n{fence}\n\nComplete EN **{len(x['en'].encode())} B / {H(x['en'].encode())}**:\n\n{fence}text\n{x['en']}\n{fence}\n"
 if 'notes'in x:body+=f"\nComplete mandatory note **{len(x['notes'].encode())} B / {H(x['notes'].encode())}**:\n\n{fence}text\n{x['notes']}\n{fence}\n"
 else:body+="\n**notes key absent.** No empty-string or separate hidden reader-note substitute is proposed.\n"
body+="""
## Necessary continuous Chinese neighborhood

The following actual current source records, together with the five objects above, provide the localized reference and action chain. They are not an invitation to replace the already completed full47-paragraph producer checks with this selection.
"""
for n in [5,7,9,11,13,15,16,17,19,20,21,22,23,24,26,27,35,36,38,41,47]:
 p=src['paragraphs'][n-1];body+=f"\nP{n} / line{p['source_line']} / {p['critical_sha256']}:\n{fence}text\n{p['zh_critical']}\n{fence}\n"
body+=f"""
## 1. Song address and oath: new bounded English, not an invented biography

### Actual structure and owner

P5 says the dragon is reminded of music from home. That makes the following words a remembered or evoked song, not proof of a historical folk song outside the novel. P6 addresses 二龙小妞 with 你 and praises whiskers, body and eyes. The most economical local reading is one female dragon addressee with a recognizable address 二龙. It is not enough to establish a Chinese surname Er and given name Long, a real registered person outside the song, a relationship consummated, or a specific second birth order.

P14 repeats the same two characters in a panicked expression. I keep that audible Erlong echo. I do not conclude that the dragon is literally speaking to an elderly relative, that the girl has a documented grandmother, or that a separate named Granny Erlong has appeared. The accompanying note explicitly leaves the grouping open.

### Proposed Mount Flying Snow

飞雪山 functions as a place in the lyric: the girl is beneath it. **Mount Flying Snow** renders the scenic movement and the mountain head, with a short English stress pattern that can sit inside a sung address. It keeps the actual name-image rather than simply “back home,” and does not add a precise geographical location in Xiangang, the cavern, or the real world. A song's named mountain need not be a place the present narrator has independently verified.

**Feixue Mountain / Mount Feixue** is a genuine competing proper-name route, not wrong because it is pinyin. It would preserve the unresolved name as sound but reduce the visible flying-snow image in a lyric that is already sensuous and scenic. **Snowy Mountain** loses 飞's movement and makes a more generic location; **Mount Drifting Snow** is gentler and possible but changes the active flying image; **Mount Snowfall** suggests falling rather than flying snow. I prefer the chosen semantic shape, without declaring literal or professional scenic transfer impermissible elsewhere. No classical mountain identity or external song provenance is asserted.

### Proposed Erlong / dragon girl

**Erlong** preserves 二龙 as a whole address. The body and whiskers permit dragon girl as a local contextual gloss of 小妞, not proof of a new biological species. “My” in the initial unsubmitted English was removed before the continuous read to avoid unnecessarily making the girl possessed or already in a relationship. The final is direct address, longing, not a factual romantic history. “Soul-stealing eyes” is the conventional force of the song's 勾魂 compliment, not a new supernatural eye technique; sinuous body takes the flattering bodily imagery without fixing a literal gait.

**Second Dragon / Second Dragon Girl** retains the numeral more overtly and may be a nickname-like solution, but makes a ranking/birth-order interpretation easier to hear. That remains possible; the source does not settle it. **Two Dragons** preserves the literal count but makes a single vocative girl harder to parse; it is not ruled out by an absolute claim that 你 can never be addressed to more than one person. **Twin Dragon** adds an unexpressed twin relation. **Er Long** invites a surname/given-name split without evidence. The selected whole form does not claim its literal meaning is absent; the loss is that an English reader cannot hear “two/second” directly. This cost is weighed against imposing a count/order now.

I do not add a P6 reader note because the address and named landscape can function within the song without resolving her identity. Adding a mini-biography or an unresolved-number excursus would give the cameo a weight the text does not yet give it. The P14 note is different: there the English has made an explicit syntactic grouping in a peculiar oath, so the grouping deserves disclosure.

### Proposed oath and its real alternatives

The opening broken 这…这, followed by 该死的 and a frightened complaint, makes the phrase function as a startled exclamation. **Erlong's granny!** preserves the comic recurrence and a kinship-word surface without adding a curse of damnation, sex or divine intervention. It is less conventionally forceful English profanity than a fully naturalized swearword; that unusual domestic absurdity is deliberate but costs smoothness. The following Damn them carries the explicit 该死的, not an attempt to make the unusual oath itself mean nothing.

The possessive can make readers imagine a grandmother of Erlong. In an oath that does not certify that relation, but it is a real suggested grouping, hence the note. **Granny Erlong! / Lady Erlong!** is a serious alternative: 奶奶 can be respectful address rather than a literal grandmother, and the Chinese concatenation does not mark the English possessive. **By Erlong's granny!** would add an invocative oath construction; it could work, but makes a swear-by relation more explicit. **Damn Erlong's granny!** would more directly curse an object; **Damn it!** is fluent but loses the name echo and domestic word. I do not claim that any of the former routes is globally forbidden; the proposed joint chooses one visible grouping and states the competitor.

P14's note does not cancel the English or pretend perfect neutrality. It says exactly what is selected, why the echo matters, and what remains unestablished. It is longer than the brief speech's disputed phrase and temporarily shifts from comic panic to editorial explanation. That is a genuine cost. It is not waived because the main line is funny; independent C/A must judge the complete speech and complete note together.

### Necessary external evidence and bounded negative result

Formal proposed research: **data/research/sources/reading-extracts/20261101-su1675-song-oath.md**, **{len(research.read_bytes())} B / {H(research.read_bytes())}**. Root must place it before my formal freeze. At12:48:14Z I searched exact Chinese 二龙小妞/飞雪山 and a 奶奶 dictionary query. No independently opened source for the complete song was obtained; this is not a proof of no antecedent, no rights issue or novel originality.

The [Taiwan MOE revised dictionary 奶奶 entry](https://dict.revised.moe.edu.tw/dictView.jsp?ID=56326&la=0&powerMode=0) was actually opened and its complete relevant definitions read12:49:23Z. It records grandmother, respectful address for a household woman, and a particular mother usage. It does not document this exact oath, select a referent, or authenticate the song. The respectful-address sense is why Granny/Lady Erlong remains a substantive competitor. I do not force a Manchu dialect, archaic historical scene or any of the dictionary's illustrative novels onto this dragon.

Current items/forms were queried only for these actual song strings, the known flame dragon and applicable surfaces. No exact named 飞雪山/二龙 root was located in that bounded lookup; no all-history negative certification follows. I did not use this novel's English editions, platform catalogs or another translated song.

## 2. P12: stopping is a contextual choice, not the current final character

The complete source first continues crunching and the proud song, then gives a shudder, silenced crunching and 歌声立刻嘎然而至. **至** is genuinely present. Merely translating “broke off” without acknowledging that character would make the scene smoother while concealing the producer's decision. The proposed note therefore points to the exact word and explicitly preserves arrival as a literal alternative.

The immediate paired noises and transition into bewilderment/horror favor the two noises stopping together. P13 follows with blinking and shock; P15–16 then give a whimpering roar and a new command. These make a broken song a coherent transition, but not proof that 至 is a typographical error. Sound might arrive abruptly to a listener, or a new harsh sound might replace the song. The current clause itself does not name an arriving listener or a new sound; its subject is the already continuing song. That is why I prefer cessation without claiming only cessation is conceivable.

**The song abruptly arrived / came** keeps 至 more literally but is difficult after the narration has already been hearing the song; it creates an arrival point without specifying whose perception changes. **The song suddenly became a croak** uses the sound of 嘎 but adds a transformed sound not actually stated. **The song suddenly changed** is vaguer and hides the same problem. Omitting the final song clause would discard its separate beat. A bracketed sic does not explain the actual stopping choice. The current complete English+note is my responsible compromise.

The note does not silently normalize 嘎 to 戛, import a second witness, or declare an idiom misspelled. Its contrast is only the actual 至 and the possible stopping alternative 止. The final source remains as generated. In English the abrupt final clause shortens the earlier flowing sentence and produces the comic cutoff; the explanatory note interrupts that timing when read. That cost must be accepted or returned on its merits, not dismissed as necessary boilerplate.

## 3. P18: actual 地方, personal intimidation and forced membership

P16–17 establish careful predation on the weak, concealment and the avoidance of stronger opponents. P18 begins with weaker cultivators, then writes 将地方镇吓在那里, and ends with becoming members of the self-founded Way of the Immortal Dragon. The present object is literally 地方, not 对方. A region can be described metonymically as frightened, and intimidation can affect an entire locality; that is a real competing interpretation, not logically impossible English or Chinese.

I select the weaker cultivators as the actual affected object because they are the stated encounter and the people who can meekly join the organization. The English does not introduce an unmentioned town, entire inhabited province or sentient piece of land. It retains the threatening spectacle, immediate local effect and coerced recruitment. Immortal majesty is the dragon's display, not a narrator's certification that it has attained the human immortal status or true divinity.

**Cow the whole place / terrorize the locality** would preserve 地方's surface and allow metonymy, but introduces a wider affected scope than the encountered cultivators and leaves the membership subject to be supplied afterward. It is not excluded merely because place cannot literally feel fear. **Cow the other party** follows the plausible 对方 slip more directly but makes the emendation look invisible and may flatten multiple cultivators into an adversarial label. **Cow them** is the contextual object choice and is disclosed, rather than presented as a literal rendering of 地方.

The note names the loss and selection: the place surface has not remained in the fictional action as a separately intimidated geographical object. It offers 对方 as a conjecture, not an installed Chinese correction or an entitlement to global repair. Until in the English links intimidation to their meek joining, without an invented prolonged ordeal or willing religious conversion. The current accepted organization head is inherited; the new decision is the object and full carrier, not whether a school exists.

## 4. P25: reference to a pot, without pretending 哪 is 那

The dragon has just invoked one pot of pills at P21 as its excuse to retreat. It threatens to swallow slow followers at P24 and then hastily adds P25. **哪** is the present character. “That pot of pills of mine is extremely precious…” makes a direct return to the excuse, which fits the frightened attempt to save face. It does not assert the pot actually exists or pills are truly being refined; the words remain the dragon's claim.

**Which pot of pills of mine is extremely precious…?** is a literal interrogative possibility. It could be a muddled question from a panicked speaker, and P26–27 give real support for nervous self-control. The source, however, has no explicit new question completion, and the speech follows the remembered-pot excuse rather than a search among several pots. I prefer the reference reading but do not dismiss the question simply because the dragon is trying to sound composed. **Whichever pot...** adds an indefinite choice and needs a clause structure absent here. **My pills are extremely precious** removes both the vessel and the unresolved deictic; **that pot** without a note silently hides the character choice.

The note acknowledges 哪 versus 那 and contrasts an earlier reference with a new question. It does not assert a typo, borrow a corrected witness, or certify that the character should be changed. Its length substantially exceeds the short punchline. The interruption is especially costly in comic dialogue, but without disclosure the translation would decide a genuine written surface invisibly. I propose the full note rather than a cryptic sic or a silent repair; C/A may weigh that specific cost.

## Applicable current roots and unchanged work

- SPECIES58/NOM1978 complete current original read12:46:57Z, flame dragon; actual original decisions-inherited.md L74 and producer.md L101 read12:46:45/12:49:36Z. Full species A already actually read in this batch11:28:39Z, **0C09020A68CF94B37A2DEC0A3A88CA942721D7AD18521A7DC11C8790A0322163**. That exact use condition explicitly covers1675–76's old individual, foolish dragon, old/humble dragon, Dragon Immortal self-title, and the frightened snake lie. It does not classify the creature as an actual snake or establish human immortal status. Narrative it is used consistently; no automatic he from king/dragon anatomy.
- ORGANIZATIONS202/NOM3115 complete actual current root and original P50/use-review43 already read12:29:31Z and pertinent original lines again12:46:57Z. **Way of the Immortal Dragon** remains the organization; **Immortal Dragon School** applies to the later religious-administrative 宗 surface, not an automatic replacement for this 道. Self-praise, slogan and organizational membership are distinct actual functions. Existing complete A **FF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16** inherited.
- Current ALLUSIONS150/NOM3114 complete selected record read12:46:57Z; actual formal group-adjudication.md G17, usage-adjudication.md U049/U110 fully read12:47:31/43Z under data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/. U110 explicitly covers1674 heading/P60/P61 and1675P4/P8/P32/P33; its line identity **7B10FC45776F17EA246B1587AE3E763A2F021D834A1E3DE330E8FD7D06AE0388**; U049 **A6E6AB9E669FCA233FDCC1BAB0735CF2DD3DA438AC5215CF1DB1A6C7F3C4D4B3**. Full A **3A75912A1AB36DCAE529406F4B02A1772487B5520D5C8DDDD3ABB82AFEF7D8E9** was previously completely read. Only the actual fragments are repeated; P32 does not acquire1674's 归墟 threat and P33 does not acquire its eternal-life tail.
- PLACES138/NOM1121 complete actual current record, including the original full P198, read12:49:54Z: **the Dianluo Region**, not old Dianluo Lands, Land of the Fallen or a physical falling ground. The whole places A remains **4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93**. Graveyard of the Ancients retains its already-read current bound.
- Ruling Venerable, Immortal Venerable, Vermilion Bird, spiritual consciousness, spiritual qi, spirit stone and supernatural power use their current actual functions, not older Palm Venerable or spirit sense. The second-generation personal Vermilion Bird here is not a second awakening, a new rank, or the beast of a different group. My prior1419 local ordinal A is not claimed to preapprove these paragraphs; the known individual and plain source succession are expressed compositionally within the existing title context. The earlier misplaced0079/87–88 navigation was actually checked and rejected as authority for generations: those records concern Third Step and Fourth Awakening, not this office. It did not generate a new hold or a false title license.

## Whole47-paragraph work and nativeQA

All47 generated Chinese paragraphs were actually read12:46:31Z. The original full English draft was written12:51:48Z. Actual paired checks: P1–24 at12:52:06Z, P25–47 at12:52:35Z. Refinements before the continuous read: nearly→roughly for 差不多, removed possessive my from the sung girl, removed an unnecessary no-time motive, changed a potential reaction rather than certain action, and made the clasped-claw bow explicit. All47 revised English paragraphs were independently read continuously12:53:09Z. The final P28 mass-noun/plural adjustment was then directly reread12:53:57Z; it adds no new event. All five full disputed carriers and all four complete notes were also directly read together at that time.

The narrative it remains stable through arrogance, near-flight, face-saving, internal terror, relief, renewed panic, flattery, attack and renewed snake lie. The dragon knows only its own safety calculus; the narrator's later identification of Wang Lin is not moved into the earlier probing consciousness. “Seems,” the watchers' loss of interest, its self-assurances and its remembered estimate of weak Wang Lin retain their source perspective. Draining blood does not mean the dragon was killed; a gift it escaped does not become completed physical delivery. The thousand-odd total, several hundred carriers, enormous stone, ten-plus journeys, tens of thousands of zhang and planned ten-year withdrawal remain distinct quantities.

Whole working candidate **{len((s/'SU-001675.working.json').read_bytes())} B / {H((s/'SU-001675.working.json').read_bytes())}**; only P12/P14/P18/P25 contain notes keys, P6 and other42 do not. Scoped nativeQA12:53:57Z:47/47 nonempty complete coverage, A Snake! title, errors[]/warnings[]; report **546 B / E8415CAC46CA631B3847B98BECEDB763C47C9A773E29A157E39C34CC0E0058A3**. validation_only=true and false formal-entry flags do not signify formal installation.

No Chinese source, canonical root or formal translation file was modified. Root alone places the P and necessary research original at their declared domain paths, then I personally cmp-freeze before different C/A. No helper, English edition, platform catalog, M6/M7, publication or new next scope. The full original draft remains draft while these actual local joints await independent decisions.
"""
p=s/'1675-four-interfaces-P.md';p.write_text(body);print('P',len(p.read_bytes()),H(p.read_bytes()));print('research',len(research.read_bytes()),H(research.read_bytes()))
for n in [6,14,12,18,25]:
 x=d['segments'][n-1];print(n,[(k,len(x[k].encode()),H(x[k].encode()))for k in ['en','notes']if k in x])
