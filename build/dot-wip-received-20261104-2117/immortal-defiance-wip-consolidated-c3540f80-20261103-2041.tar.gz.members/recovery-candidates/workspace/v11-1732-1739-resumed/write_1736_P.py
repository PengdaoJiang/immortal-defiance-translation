from pathlib import Path
import json,hashlib,datetime
b=Path(__file__).parent;s=json.loads((b/'SU-001736.source.json').read_text());d=json.loads((b/'SU-001736.working.json').read_text())
def lk(v):
 if isinstance(v,str):v=v.encode()
 return f'{len(v)} B / {hashlib.sha256(v).hexdigest().upper()}'
r='''# SU1736 — breathing, surroundings, and a bounded botanical word check

task_id: /root/resume_1307_1314_drafts
role: producer; necessary lexical research
stage: M5
formal_target: data/research/sources/reading-extracts/20261102-su1736-two-surfaces.md

## Two source-surface entries actually read

[MOE Dictionary of Chinese Character Variants, 喘](https://dict.variants.moe.edu.tw/dictView.jsp?ID=6392&la=1), opened2026-11-02 about04:54Z, returned284lines. I actually read the complete displayed head/pronunciation and all three definitions, lines16–33. It gives breathing rapidly, breathing/deep breathing, and breath as a noun; its short usage example includes “喘不過氣”. The other image/witness links were not opened. This confirms that breathing is already present in喘 and that the familiar construction contains氣, not that the novel's起 must be a mistake. I use no clinical interpretation or historical borrowing claim.

[MOE Revised Mandarin Dictionary, 環境](https://dict.revised.moe.edu.tw/dictView.jsp?ID=85666&la=0&powerMode=0), opened2026-11-02 about04:54Z, returned63lines. Complete entry lines21–36 read: it gives the aggregate surroundings/resources affecting life, and the conditions of surrounding places. Synonyms include circumstances and situation. This supports an ordinary surroundings/setting sense rather than a dictionary equivalence to幻境. It does not prove that every fictional environment is non-illusory, settle the source's syntax, or exclude an intended幻境. The historical examples were read as examples, not proposed as this novel's sources.

Application remains local. P2 explicitly locates pressure in the chest and likens the whole body to one pinned under a rock. The proposed English takes breathlessness from this combination and喘, leaving起's precise grammatical or lexical role unresolved. P38's written環境 can denote surroundings even inside an illusion; the novel's adjacent explicit幻境 makes illusion a serious contextual alternative. A reference dictionary supplies neither a new source witness nor permission to rewrite either graph.

## Ordinary botanical reference, not a new cultural identity

For P29's actual槐树, I made a finite lexical check on2026-11-01 around17:49–17:50Z. No exact槐/槐树 nomenclature head was found in the current items/forms navigation; that limited result is not a historical absence proof or an automatic naming hold.

[Chinese Academy of Sciences Institute of Botany, iPlant Sophora japonica f. japonica](https://www.iplant.cn/info/Sophora%20japonica%20f.%20japonica), actually opened; lines35–36 explicitly connect the older name to槐(原变种), Styphnolobium japonicum var. japonicum. The page is mainly an interface; unfilled descriptive panels were not claimed read. [Stanford, Trees of Stanford & Environs](https://trees.stanford.edu/ENCYC/SOPHjap.htm), complete19-line page actually opened17:50:39Z, titles Styphnolobium japonicum as pagoda tree and lists Sophora japonica as synonym. Its ordinary English label supports pagoda tree for the ordinary tree here; no temple, actual pagoda, Japanese origin, species-level identification of a fantasy specimen or cultural mechanism is thereby added to the novel.

The Stanford page also contains a memorial-tree historical claim. I **do not adopt that claim** as an explanation of Qingshui's glance, grief or the tree's survival, and do not make it a novel allusion. The text itself supplies old age, withering, survival and his fading urge to kill. No memorial dedication or supernatural identity is inserted. Scholar tree and Chinese pagoda tree are viable ordinary alternatives; Japanese is omitted because the Chinese source supplies no such geographical modifier. Locust could ambiguously call up a different tree, while a bare tree would drop the explicit槐. The chosen ordinary common name is not capitalized as an artifact or newly named sacred species.

Access limits: an iPlant FRPS single-page PDF092.PDF returned no extractable lines. A screenshot request returned only a reference in this tool interface, no displayed image; I do not claim to have read that scan. Kew's two URL forms returned403; its search snippet was seen but no Kew full-page reading is claimed. Those failed accesses were not needed after the two accessible institutional records above. Unrelated web results, encyclopedias, social posts and modern cultivar reports were not adopted. No English translation or platform catalogue of this novel was queried.

These narrow lexical records are retained because they informed actual choices. They do not adjudicate the two new complete literary joints. The source is unchanged, and the ordinary botanical choice does not create a separate mythology, character or source-repair case.
'''
rp=b/'20261102-su1736-two-surfaces.md';assert not rp.exists();rp.write_text(r)
t=f'''# SU1736 — two complete source-surface proposals

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope: SU-001736 P2/P38; two complete English paragraphs and two complete mandatory notes
formal_target: data/editorial/m5/local-20261101/v11-1732-1739/local-issues/producer/1736-two-surfaces-P.md
prepared_at_utc: {datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00','Z')}
status: unfrozen candidate awaiting root domain placement and my personal cmp; not independent acceptance

## Result and actual boundary

Two local joints need independent literary review: **P2 breathlessness from喘不过起来**, with the unresolved起 disclosed; **P38 surroundings for written环境**, with the explicit neighboringillusion reading left in competition. Neither request edits Chinese. The first is an interpretive loss of a possible rising/inchoative dimension; the second retains the written environmental sense at the cost of awkwardness and an unresolved relation to the already described illusion. Their notes are part of the complete proposals, not substitutes for positive local reasons.

All57 paragraphs have already been drafted, fully paired against the actual source and separately read as continuous English, with nativeQA valid. Only these actual two joints await distinct C/A; other chapters are not held. No new general name, technique, soul-system doctrine or graph replacement is requested.

## Exact source

Actual **第1745章 七魄所属！**, proposed title **The Identities of the Seven Po Souls!**. SU-001736/V11, occurrence1,57paragraphs/3015Chinesecharacters, lines106343–106400. Whole critical **{s['unit']['critical_sha256']}**; anchor **{s['unit']['source_anchor_sha256']}**. Source extracted through the native corpus2026-11-01T16:41:08.939820Z, complete57 actually read17:43:01Z; its display at17:50:10Z supported the first-draft preparation, not a new claim of completed English self-check then.

Unit.patch_ids=[] but **P38 actually has PATCH-GLOBAL-0001**, changing一摸一样 to一模一样. **环境 remains环境.** No patch supplies幻境, and no patch affectsP2. Allother56 paragraph patch lists separately checked empty. This distinction is part of the proposal, not a broad claim that the chapter is patch-free.

'''
for n in [2,38]:
 p=s['paragraphs'][n-1];x=d['segments'][n-1];t+=f'''## Object P{n}

{p['paragraph_id']}, line{p['source_line']}, critical **{p['critical_sha256']}**, paragraph patch_ids={p['patch_ids']}.

> {p['zh_critical'].strip()}

Complete proposed English:

```text
{x['en']}
```

EN UTF-8 without terminal newline **{lk(x['en'])}**.

Complete **mandatory** segment note:

```text
{x['notes']}
```

Note UTF-8 without terminal newline **{lk(x['notes'])}**. The actual workingJSON contains this full segment.notes value; no absent-note alternative is requested.

'''
t+='''## Necessary source context actually read

'''
for n in [1,3,29,35,36,37,39,40,41]:
 p=s['paragraphs'][n-1];t+=f"P{n}, line{p['source_line']}, critical{p['critical_sha256']}:\n\n> {p['zh_critical'].strip()}\n\n"
t+='''## P2: local sensory pressure, not a certified correction

The sentence moves from the red sky and brown ground to the bloody smell, a tentative explanation of the response, then the pressure in Wang Lin's chest. It likens his whole person to someone pinned by a great stone. 喘 already supplies breathing; the negative construction and chest pressure favor an inability to get air rather than ordinary rapid breathing. **Unable to draw breath** carries that effect in English without adding a separate attempt to stand up. The source does not show him fallen to the ground or trying to rise; his subsequent approach begins later. This is a comparative reason, not a proof that起cannot mean rising in this sentence.

A serious competitor would retain a rising element: the pressure could make someone unable to get up while gasping, or a compressed construction could mean that breathing cannot get started. The latter uses起来 as an inchoative/resultative element, not an independent bodily ascent. I do not pretend every occurrence of起means a discrete rising action or that this alternative is nonsense. Yet **unable to rise, gasping** would affirm an extra posture/action division not stated here; **unable to begin breathing** would specify a beginning or resumption of breath that the sentence has not narrated. **Could not catch his breath** is a strong idiomatic breathing alternative with a slightly less absolute effect, but can suggest prior exertion or recovery; the chosen inability is immediate under the felt weight. No inability is extended into permanent respiratory failure.

The other genuine route is to retain the rough source construction more visibly, such as **could not get his breath to rise**. That is readable as a bodily metaphor, especially in a cultivation novel, but brings an upward flow of breath into focus. The passage does not mention circulating qi, meridians or a cultivation obstruction, and no current名根 licenses converting this discomfort into a qi technique. A merely neutral **felt oppressed** would avoid the awkwardness by dropping喘 altogether. I prefer the breathlessness already supported by the chest and breathing verb, while acknowledging that the graph起has no independent lexical equivalent in the body.

The full note says what was written and identifies the usual breath construction as a comparison. It neither changes起to气nor calls the graphs variants or exact homophones. **Without a separate rising action** states what this English does not add; it is not a universal analysis of起来. The final unresolved clause remains mandatory. The note's technical interruption of an otherwise visceral entrance is a real cost. It does not compensate for every lost possibility or automatically make the interpretation acceptable.

The complete321B body also preserves the tentative perhaps before the smell explanation, the immediate onset on arrival, brown rather than red earth, and the as-though relation of blood-soaking. A sharp, bloody stench is not a medical toxin; no suffocation mechanism or disease is invented. **Pinned him down** belongs to the stone simile, not a newly factual stone or collapse. Settled in his chest slightly smooths徘徊, but keeps an oppressive internal presence rather than an external blow. The sensory progression is divided into readable sentences without reversing cause and uncertainty.

## P38: keep written surroundings without claiming that they were non-illusory

The actual sentence compares a present scene with what he saw around the Seven-Colored Daoist in the Cloud Sea rift. Its unusual环境 sits between several explicit幻境 references: P1recalls illusion within illusion; P35describes extraction and travel into antiquity as a seeming experience; P41contrasts his own active performance with the previousDaoistillusion. These make **illusion** a compelling contextual reading, not a candidate rejected simply because one graph differs.

I nevertheless propose **surroundings** because环境itself can describe the setting of an illusory experience. It does not have to mean a real physical outside world opposed to illusion. Preserving it therefore need not contradict either neighbor or invent a second visit. The cost is that **the Daoist's surroundings** can sound like a circumstantial physical space or an externally observed scene rather than the prior visionary construction. The full note explicitly presents that unresolved interface; it does not assert that literal surroundings are the intended reading or that the illusion interpretation has been disproved.

The strongest alternative is **in the Seven-Colored Daoist's illusion in the Cloud Sea rift**. It joins the neighboring scene descriptions smoothly and avoids the possessive strangeness, but replaces the written environmental sense with an explicitly illusion-bearing noun. The fact that this scene is already in an illusion does not independently prove the character幻was intended at this precise anchor. **Setting** is also a reasonable ordinary环境choice, but can suggest staged scenery or a narrative setting from the translator rather than what he perceived; **environment** has a more technical or ecological modern feel. **Around the Daoist** would foreground physical proximity and could place the man bodily inside a scene where the source has not specified that role. **What he had seen before in the Cloud Sea rift** would be smooth but omit both the owner relation and the difficult环境. None is declared categorically impossible.

The existing source patch changes only一摸一样. It authorizes no movement from环to幻, nor does its presence imply that all other unusual words are secretly corrected. **Exactly** consumes the current一模一样 without making the reconstruction infallible: it is the narrative comparison at this moment. The later clearerseeming view inP41 and subsequent soul identities retain their own disclosure limits. A new全知 certification that this vision cannot be manipulated is not in this sentence or proposed note.

The complete105B sentence keeps scene, prior seeing, the Seven-Colored Daoist relation, the Cloud Sea rift and exact likeness. Repetition of location phrases and the long possessive are consciously less fluid than the illusion route; that cost is accepted provisionally in favor of not silently exchanging the source graph. The260B note is more than twice the body length and interrupts a rapid revelation. Its length is not evidence of quality; it is necessary only if this explicit retained difficulty is the route adopted. A shorter or absent note would be a different proposal, not an automatic concession because the sentence itself contains a literal word.

## Research and effective names at the actual interfaces

'''+f"Required retained lexical record **data/research/sources/reading-extracts/20261102-su1736-two-surfaces.md**, **{lk(rp.read_bytes())}**. It records the complete actual MOE definitions read2026-11-02, the ordinary botanical comparison actually read2026-11-01, and the failed/unread primary-page limits. No dictionary entry establishes a corrected source or predetermines this literary choice.\n\n"+'''P38's Seven-Colored Daoist retains the actual PERSONS/79NOM1188 name, distinct from the full historical Seven-Colored Immortal Venerable and from generic colors. Full current P and originalP48/oldC86 were actually read2026-11-01 17:34:24–35Z; exactcurrentC/A item17:39:37Z. Current PERSONS original3574418B/766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E is selected by the existing reading wrapper at explicitGit340d9c4e502b9ae3a60f0f9593f50b4d82941674. CurrentC53763B/F0EF86B4F3F6FF8AD3B136DB9DCF812134C75D65F1C0AF7C3B2596570C2B242E andA142149B/6F33D5AFAF8A067939CC9C4C269C37DE7B05FD85B8A9E2E0900120E27E67AFF9 preserve the complete oldchain, including actualowner/voice limits. The full old PERSONS A3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1 was already actually read in my valid earlier responsibility and is inherited, not newly claimed here.

P38CloudSea follows complete PLACES/120NOM930 read17:35:35Z from current5497456B/D0792B0B36D25608C3D5231BCB552126C6B3408459702C967A22EC16CCF32948. Its originalP569 retains the Cloud Sea Star Domain and clearlocaltheCloudSea, notCloudsea. Rift is the ordinary present noun, not a newly registered entireplace or an inventedbarrier. Full effective PLACES A4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93 remains actually-readvalidinheritance. Neither root preapproves the new wholeP38English; they only determine its unchanged component identities and forms.

The ghost-faced sail is the already consumed ART190NOM2253 lower-case descriptivename, exactoldP L348 inthree-natural-packages/artifact-naming.md225104B/E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7, actual17:15:27Z. Its illusory operation here follows the actual source; theword帆is not replaced with幡or an unmentionedmain-soul vessel. Qingshui retains PERSONS30/NOM744's current whole-name spelling, notQingShui. P2doesnot introduce a different speaker or character.

## Other chapter production and current-root responsibilities, not extra local objects

Full57firstEnglish physically written2026-11-02T04:48:56.313487Z. On resumption I first verified no earlierSU1736Englishfile existed; the previousblocked/pausedwork had onlysource, so no uncertain write was blindly repeated. Paired complete source/English/title/two-note check **04:52:03.554346Z**, narrow changes reread04:53:46.812335Z, independent continuouscompleteEnglishandnotes read **04:54:14.124437Z**, nativeQA **04:55:00Z** valid. My own reads are not an independent reviewer signature.

Preservedfirstdraft/before-selfcheckbytes show the real unfrozen refinements: P4terror **whilealive**, notterroroflife; P15ordinaryordealofslaughter in the curse, notnewnamedtechnique; P25gentleallright ratherthanpotentiallyimpatientwillyou; P40ordinarysouls before explicitthreehun/sevenpo ratherthanprematurelyseparateuncountedgroups; P56relative moreoften ratherthan an addedmajority threshold. Most importantly P36's initially mistaken **Immortal Astral Continent** was removed before freezing: actualcurrentPLACES146/NOM1226 is **Xiangang Continent**, and actualFORM243contextualshort **Xiangang** is inherited. The unchanged fullcurrentitem was actually reread2026-11-02 04:53:04Z. The already personally read exactconditioncarrier atGit340d9c4…,complete-package-condition-carriers.jsonl1197306B/2C062CE52B3124463D58100FDAAA1F9384238F5CE76E7325AFD548F19C4C18CF,record4/current_content_utf8 L334, actual2026-11-01 11:54:54Z, supplies the controlledshort, documented in my formalproduction-SU1671.md. This is a correction of my unfrozen draft, not a new name or a formalreplacement; a narrow check of1732–35 found no such wrongstring. No oldfreeze is overwritten.

Necessary new actualperson reads: PERSONS18NOM512GreedyWolf,21NOM571Qinglin,80NOM1227Liandaofei completecurrentitems2026-11-01 around17:44Z. Original current-decisions.md L24/L26,33733B/82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478, andinherited-decisions.mdL150,39430B/C2DE3DDC8296CB157CA9E59E9B847524E38FC3D3D1A548D377E371E06578F966, plusoldC25/28/87 andmatchingcurrentC/A were actually read2026-11-02 around04:54Z. GreedyWolf is a humanmeaning-name, not a certifiedstar deity orwolf species;Qinglin has noinventedQingsurname orblue-rainetymology;Liandaofei preserves the currentunresolvedwhole-name structure. OldCexplicitly clarifies that the1939directsurnamebearer isLianYunjue, notproof splittingthisperson.

SituNanwas not missing fromtheproject: the firstlimitedPERSONS/0080/0079headsearchdidnotincludecompound-surnamepackage0078. Actualcurrent **M3-N2N4-20261011-0078.final-m2-20261015.producer.json**,512793B/40F771FC8945E16F997A1D27CB0EEEC772D1552B77771F20106C69B24C04E666, completeitem0/NOM101/NAME987was read2026-11-01 17:48:53Z. **Situ|Nan** is a compound-surname/given-name form;notSitunan,SiTuNanorofficialMinisteroftheMasses. NecessaryfullcurrentC/A item0 were read17:49:33Z: C50339B/4E500DC8FAAEFC65FA465757778F1DBF078EC7AC26069F11F31742FE514C608F;A51453B/1E4EC7984E46F836EDFC44AB53C3B2E48F3CB1BA5AF927B0D6B7B64ABB53B67F. OriginalrepresentationP13399B/6035F159596D2435E4D098EA8D00E894191294AE43A31926AD0EB096F5E7D0A0 necessarycompoundstructure/row21 andC17473B/ADB5533327B5634ADEB8170532C05FF9C6EBFA75C4641E6D385AF99DFAD601DC row24 were actually displayed/readwithouttruncation17:49:48Z. ThecompleteeffectiveA4035B/272D209D7EB0E7A988254B266C8DBE71E141F87A5D2E0456018D7809C20D6501 was fullyread17:49:10Z. A largerprioroutputwastruncated; itisnotclaimedaswholeP/Creading. These exactnecessaryfields pluscompleteAandcurrentbindings suffice for thisliteralactualname; no new name case is requested.

ExtremeRealm current0079culturalitem18/NOM151 was read17:48:35Z after aninitialhistoricalfinalwrapper was recognized as older. Current2480558B/A8FB247C0A65C171992640A70AF2271A1B2372702AF3D19B1AFFDF54E43A088B retains the same root. FullP-nitemchoicesline19,215454B/71385459C112CF883708F83C6C5E6683AED6961B753DCEB72BE1A851C96A4563, oldC115/176 andfullA16976B/66A59021EB6C4E111836AAA862177DC67C7C3CA134B1F9F61E593E7A1E698CBC were actually read17:49:10–48Z. This recognition ofredlightningdoesnotturntheExtremeRealmintoeveryone'shigheststageoritsdistinctlaterExtremeOrdealThunderform. OldA'ssupersededVoid/Nierootsarenotrestored; actualEmptiness-Ordealcurrent50/NOM1054andcompletedemptiness-familyP/C/Aremainvalidinheritance.

The stateofQingshui follows completePLACES11/NOM174 withoriginalP55fullyembeddedinthecurrentoperation,read17:48:18Z: a historicalstate, notwater,school,orautomaticpersonidentityinallcontexts. Here itsrelationtoQingshui'srecollectioncomesfromtheactualsource. The RainRealm'sImmortalEmperor is theactualrelationaltitleinP53, notanewcross-realmname orpermissiontochangeQinglin. RulingVenerable andSeven-ColoredImmortalVenerable preservecurrentfullTITLES65/87andactualownerconditions alreadyreadinthisbatch/priorresponsibility.

OTHER36/37NOM1277/1278 completecurrent,oldliterary173/95andusage51/92were actuallyread2026-11-01 17:34:54–17:35:16Z;currentC/A17:39:37Z. FulloldA88BE5C33E5D969608D411F2DAE71A19CBFC3ECAA7BCBF1190AE13BF646FA4375validlyinherited. The sevenpoare notthetraditionalnamedsevenemotionsorastandardanatomicalmapping. Here only the firstfouridentitiesappearinsequence; the thirdpo conscience is not the ThirdSoul. NoXieQingorlateridentityisimported. Seemed/blurred/familiarrecognition andWangLin'sspeechremainwherewritten. Clearerthanbeforedoesnotcertifyaninfalliblevision.

Blue-greenfor青keeps itdistinctfromadjacent绿and蓝without inventing aspectralwavelength,printingcyanmechanismorindigowhere noneiswritten. Red/scarletvariationfollows赤/赤红inthisparagraph;thesoulsareindividualcolors,notsevencolorseach. Thefirstredpoabsorbsthewrongeddeadbytheexplicitnarrative,eventnotgeneraldoctrineofreincarnation. LoftyrighteousnessinP51doesnotprint凛然backintoactual凌然; thelocalemphasis isunbendingmoralcommitment,notanewnamedqitechnique. P55**Andyellow** preserveswritten和asaconnectiveratherthansilentlychangingitto这; thefortunateperson'sinevitabilityandP56almost/comparativemoreoftenremainseparateassertions. Thoseareordinaryproductionjudgments,nottwo-objectApre-signatures.

The emotionalarcfromcarnagetoQingshui'stearsandthetreeisnotanobjectiveapprovalofhisrevenge. Sharedslaughterexplainsfriendshipintheactualnarrative; itdoesnotmakeeveryvictimdeserving. SeniorBrotherandthehandsonthe shouldersretainlocalcarewithoutnewbiologicalkinship. Thevisionthenchangesregistertoidentityrevelationwithout erasingitsconstructedframe. TheHeavenlyDao,spiritualconsciousness,originalspirit,andAbodeWorldfollowtheiractuallyreadcurrentroots; ordinaryheaven/sky/ghostlyfaceremainordinarywhereappropriate.

## Working locks and handoff

'''
t+=f"WholeworkingJSON **SU-001736.working.json: {lk((b/'SU-001736.working.json').read_bytes())}**; nativeQA **qa-SU1736.json: {lk((b/'qa-SU1736.json').read_bytes())}**. Both are candidatework, notformalacceptance. OnlyP2/P38 noteskeysarepresent,other55absent. NativeQAvalid57/57andtitle/errors[]/warnings[] doesnotadjudicatethecontent.\n\n"
t+='''Root must first place this P and necessary research in the stated existing subject domains, after which I personally cmp-freeze the exact originals for independent C/A. I do not freeze a scratch address as a permanent dependency, write formal units, allocate receipts, edit Chinese, make Git/Drive changes, dispatch helpers or start M6/M7. Unchanged valid earlier chains and original responsibilities remain intact; after a true C/A result I will consume its complete dispositions and combine only the precise accepted joints without repeating the completed full57 self-checks.
'''
p=b/'1736-two-surfaces-P.md';assert not p.exists();p.write_text(t)
for q in [p,rp]:print(q.name,lk(q.read_bytes()))
