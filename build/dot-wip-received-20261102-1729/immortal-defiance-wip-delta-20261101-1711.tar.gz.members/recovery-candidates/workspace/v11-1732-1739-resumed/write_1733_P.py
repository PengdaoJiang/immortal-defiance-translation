from pathlib import Path
import json,hashlib
b=Path(__file__).parent;r=Path('.');s=json.loads((b/'SU-001733.source.json').read_text());d=json.loads((b/'SU-001733.working.json').read_text())
def lock(x):
 if isinstance(x,str):x=x.encode()
 return f'{len(x)} B / {hashlib.sha256(x).hexdigest().upper()}'
t='''# SU1733 — teeth, praise, and grief: three complete source-surface joints

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope: SU-001733 P8, P24, P36; three complete English paragraphs and three mandatory complete notes
formal_target: data/editorial/m5/local-20261101/v11-1732-1739/local-issues/producer/1733-three-surfaces-P.md
status: candidate awaiting root placement and my personal domain cmp; not frozen in scratch or accepted

## Actual proposal and limits

P8 interprets actual 紧要牙关 as a teeth-clenching gesture while exposing 要/咬 and the live necessity/importance senses. P24 gives personal esteem for actual 轿子, but is a new full carrier distinct from both1700P10 and the currently pending1732P13. P36 chooses an appearance construction for actual 仿古, exposing the unretained archaizing/backward-looking possibility. Each full paragraph plus its whole note is one local object; none is proposed as an unannotated replacement or a Chinese correction. These are my current literary choices for independent C/A, not prescribed accepted variants.

The complete54-paragraph chapter has undergone actual first drafting, full source/English paired self-check, separate continuous-English reading and nativeQA. The only new local objects submitted here are these three joints. Unchanged valid root decisions are inherited with actual ownership and use limits. A nearby ambiguity is not automatically a separate naming case, nor does an honest note by itself justify the adopted interpretation. No other chapter waits on these three judgments.

## Native source identity

Actual heading 第1742章 特殊的日子; SU-001733, V11, occurrence1,54paragraphs/3018Chinese characters, lines106165–106219. Native source extraction2026-11-01T16:41:08.939820Z; whole54source actually read16:54:35.314570Z. Title proposed “A Special Day,” not a retrospectively identified anniversary or another source number.

'''+f"Unit anchor {s['unit']['source_anchor_sha256']}; critical {s['unit']['critical_sha256']}. The unit patch list and every actual paragraph patch list were separately checked: all empty. No source patch, alternate Chinese witness or corrected chapter is introduced.\n\n"
for n in (8,24,36):
 p=s['paragraphs'][n-1];e=d['segments'][n-1]
 t+=f"## Object P{n}: complete joint\n\nSource line{p['source_line']}; diplomatic and critical {p['critical_sha256']}; patches[].\n\n> {p['zh_critical'].strip()}\n\n```text\n{e['en']}\n```\n\nExact EN UTF-8 without terminal newline: **{lock(e['en'])}**.\n\nComplete mandatory note:\n\n```text\n{e['notes']}\n```\n\nExact notes UTF-8 without terminal newline: **{lock(e['notes'])}**.\n\n"
t+='''## Necessary source windows, actually read

These are from the actual complete54source reading, not reconstructed plot summaries. Their patch lists are all empty. They supply scope and voice, not acceptance of other English paragraphs.

'''
for n in (7,9,12,13,23,25,26,29,30,35,37,38,54):
 p=s['paragraphs'][n-1]
 t+=f"P{n}, line{p['source_line']}, critical {p['critical_sha256']}:\n\n> {p['zh_critical'].strip()}\n\n"
t+='''The separate1729P42–46 window was read16:46:30.900074Z for1732 and remains unchanged. P44 (critical972BDAA7BB2745CCD5E5A3E4C59510117EB1525DFF8AEF8D69FF6268BB5ECE96,patches[]) calls Yun Yifeng a renowned core disciple ranked third. P45 (critical6A1DB355F0334E64635D2A62343F56C36AD5360FC6E66C946F6FBAF2AF7E1FBC,patches[]) says he will be like a 天之骄子 on returning to Xiangang and can contend for first disciple. That future statement is not his present rank. The exact two source paragraphs are already reproduced in the independently pending1732 P13 original; its physical formal lock is16504 B /9291C8F708A588954472F5D22AD5E97E9444C315BF51B45751D310556CDD8ED1. I do not borrow a nonexistent1732A or transfer my reading to another role.

## Reasons, rejected routes, and actual costs

### P8 — a bodily gesture under pressure, not a proven typo

The prior sweep of Xuanluo's gaze leaves only Ma and Yun standing. P8 states Ma's effort to stay upright and his trembling limit; P9–12 then distinguish Yun's proud resistance and collapse, before Ma also kneels inP13. “Gritted his teeth” gives the strained bodily gesture suggested by 牙关 and that sequence. It does not make him fearless, permanently resistant, or already kneeling atP8. The entire carrier preserves his effort, leg tremor and exhausted capacity. In self-check I avoided “the shaking showed,” which would add a spectator's inference: the narration now directly states the limit.

Actual 紧要 is urgent/important; 要 can also express necessity. Neither explicitly supplies 咬. A highly compressed “urgently needing his jaw” or an emphasis on how essential the clenched jaw is might be constructed, but the latter already imports clenching and is no more literal than the chosen gesture. An English “his jaw was urgent” would preserve surface oddity while creating a stronger anthropomorphic assertion and interrupting the pressure scene. “He steeled himself” would preserve endurance but discard the teeth altogether. My reading prefers physical endurance without claiming the source has an ordinary intact biting expression.

The dictionary attests 咬紧牙关, not the exact written 紧要牙关 and not a separately certified 紧咬 head. The proposed adverb+verb is a contextual alternative, with different tones yào/yǎo. I neither call it exact homophony nor deduce a scribal mechanism. The mandatory note states the unchanged wording and the interpretive action; it does not repair the source. Its length relative to the short body sentence slows this violent scene and foregrounds textual uncertainty. That loss is real and must be weighed against leaving the silent character substitution undisclosed.

### P24 — a new evaluated pupil carrier, not an inherited verdict on every 轿子

The first sentence is Yun's continuation of his own inference inP23. The remainder is narrator evaluation: core-disciple standing, the disputed praise, even Xuanluo's admiration, and intelligence very nearly equal to Wang Lin's. I do not let the characters' conjectural account become an omniscient statement that every detail is correct. P25 does say eight or nine tenths of the truth were inferred; that is preserved as its own amount rather than all the truth. Xuanluo's later tentative comparison inP30 is another voice and not retroactive proof that Yun must rank above Wang Lin.

“Prized disciples” is the local plural-class syntax chosen for 轿子之辈. The first1732carrier used singular “pride”; the expression here remains personal esteem but does not mechanically force an awkward plural “prides” into English. “Naturally” belongs to this narrator's evaluation; it does not imply a universal rule that school rank proves intelligence. I removed “scarcely inferior” in self-check because almost no difference does not itself rank Yun below Wang Lin. Very nearly equal is a close comparison, not a precise score. No claim that he is the School's first disciple, Ma's son or adopted son is inserted.

A palanquin/vehicle metaphor remains genuinely possible: the institution could be imagined as carried by its exceptional disciple. His human actions do not logically disprove figurative vehicle language. “One of its palanquins” would retain that image but give an unexplained institutional conveyance class; “one of its pillars” would replace it with a different conventional support metaphor. “Prodigy” implies stronger innate giftedness; “favorite” risks preferential patronage. I choose esteem in the disciple class, accepting the loss of the conveyance and the extra explicit relation to pupilhood already present in the same sentence.

The mandatory note states actual 轿子, the proposed 骄子 reading and the unresolved vehicle alternative, then bounds the English rank implication with the earlier third position. That last sentence is already disclosed information, not a future spoiler. Nonetheless it is editorial interruption and does not turn a conjecture into an original fact. The old1700P10 “favored child” A and the new1732pendingP are not signatures for this new paragraph or this revised plural-class English.

### P36 — perceived grief versus an archaizing image

Wang Lin puts the beast away, stands silent for a long time beyond the Silver River, and is illuminated yet appears lonely and desolate. The next clause reads 仿古，他的魂，在悲. A seeming construction connects that outward impression to inner grief naturally; it preserves soul, grief and appearance rather than making an external observer know a soul's exact metaphysical condition. The later special-day remark and closing annual effort to forget strengthen the emotional reading but do not identify the date or its person here. I do not insert a wife's death, an ancient lifetime, or a named lost person.

Actual 仿古 has an imitating-antiquity sense. A deliberate archaizing mood or a backward-looking image could suit a grief-laden figure, and the unusual pauses could heighten such a line. The dictionary's examples are not a rule excluding poetic extension. “His grief imitated antiquity” would make the soul/figure consciously imitative; “an ancient grief” supplies age as a property; “as in days of old” invents an earlier matching scene. Those are real routes with their own additions, not alternatives defeated merely because they sound unfamiliar. “His soul was grieving” simply drops 仿古 and removes the appearance qualification; it is not neutral fidelity.

My complete sentence chooses the perceived-grief route, and the whole note identifies the actual archaizing word and the conjectural 仿佛 reading. 古/佛 are not declared equivalent variants or homophones. The whole novel source remains unchanged. The note interrupts a deliberate hush, and its analytical register competes with the short Chinese cadence. I prefer that visible cost to an invisible meaning change, while leaving the archaizing competitor unresolved for distinct review.

## Necessary research and existing roots

'''
f=b/'20261101-su1733-three-surfaces.md'
t+=f"New lexical original proposed at data/research/sources/reading-extracts/20261101-su1733-three-surfaces.md: **{lock(f.read_bytes())}**. Its actual2026-11-01window is16:56:24–17:02:16UTC; direct MOE entries distinguish 紧要/要 from the teeth idiom and 仿古 from the appearance construction. It gives each precise URL, actual access limit and no source-correction claim. Root placement and my personal domain cmp of both artifacts precede independent reading.\n\n"
t+='''Existing lexical evidence for轿/骄 remains data/research/sources/reading-extracts/20261101-su1700-three-surfaces.md,5042 B /3C531FE2A302A7F55682AD0A10BCEFB129AE66D1C68829CCD0946418A22CA529. Its sections1–2 were actually reread16:51:48Z; no new web visit is claimed. Existing1700three-interfaces P/C/A remain separately scoped (P7EAD44FF0A923C17F4AF02964AFEAFCA01FDFDB2619312CBFB6C0C5348DB2C5E; C558E3371D29ADC4A1DF9E04F716AE61A90F1333F3D2F6228D3C376A8302F9AD1; A4DF678DBE2DE70667902CF42B39567B300937EED17731172A7E0C218CB7C45A3). My prior full C/A reading remains14:15:22/30Z. They bound a predecessor meaning choice, not future acceptance.

School of Return to the One and Yun Yifeng inP24 follow the complete actual current ORG112/NOM1265 and0080/99/NOM1298 conditions consumed16:42–16:45Z and documented in1732P. ORG currentoriginal2899365/52ECD26D18CC5DBA02764FC1B231CA454CB8F5E7BB9C75D1D11024B83E94EE16; P producer-inherited.md L32, C item-opinions.tsv L114 plus fullG01, wholeeffectiveA FF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16. The School is not automatically every branch physically present here. Yun is surname, Yifeng intact given name, current0080 original9160934/D72F27F656EFB435A9371730016CECBD140B9347A391718214B20D3D5803F692. Old whole-name predecessor is not revived; later self-surname evidence supports segmentation, not early disclosure. The known prior name root and full valid representation A F011570CA49C31B70A3C48F67B9738D6704ACCA7A8C534A963A7D90312BF0211 remain inherited. The ordinary affectionate 封儿 elsewhere is Feng'er, not a different person or a proof of Ma's paternity.

P36's Silver River is the actual transported Lightning Realm river now surrounding the New Immortal Realm, not an arbitrary new galaxy or a direct claim about the Milky Way. Its complete PLACES current condition carrier was already actually read12:14:40/12:18:07Z for1673, retained complete-package-condition-carriers.jsonl1197306/2C062CE52B3124463D58100FDAAA1F9384238F5CE76E7325AFD548F19C4C18CF at selectedGit340d9c4e502b9ae3a60f0f9593f50b4d82941674,record4/current_content_utf8 L340–353. L346 governs the New Immortal Realm; L347 FORM498 the Silver River of the Lightning Realm and clear local Silver River/river; L351 separates an earlier silver river of light simile. Current PLACES original5497456/D0792B0B36D25608C3D5231BCB552126C6B3408459702C967A22EC16CCF32948 /150 NOM1266 binds the constructed realm. FullvalidplacesA4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93 was actually read and remains inherited. The ordinary formation/restrictions syntax here does not invent a new independently named Silver River Formation or merge every galaxy into this river.

## Other completed chapter judgments, not new objects for this C/A

The full source/English self-check retained the pressure's distinction from a spell; the Nine Suns are the actual holder collective under TITLES89/NOM1272 and FORM39, not a new species or nine astronomical suns. Yun's wish to be the tenth sun is a vow, not an already granted rank. The source allows even peers to be hidden from one another when wished; the draft does not make that inability unconditional. Ma and Yun initially stay standing, then each kneels in the actual order. Xuanluo kills the unarmored elder outright; the separate black first-level armor is confiscated, not resurrected Dual-Phase Armor.

P17's actual 五行之力 was not silently changed to 无形. I actually read CULTURE current/8 NOM80, original2525413/F450433C557DE1A7D47F39BB46CC0E270A04DEF9629B33D91BDBC809432CD851 and complete P-CU index L10, plus P-BZ-use-decisions.md L204–243 at16:57:30Z. Crucially L231 expressly addresses this exact1733P17 and selects “as though an elemental force seized it,” retaining 五行 rather than correcting to invisible. The draft follows that actual-use boundary. My earlier informal Five Phases guess was withdrawn before prose creation; no frozen or formal prose ever used it. The current mother is the five elements; validfullCULTUREA0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3 and actual current chain are inherited, not reopened.

P49 Five-Element Formation and Nine-Turn Mindwheel follow actual FORMATIONS /38 NOM1294 /39 NOM1296, currentoriginal1382977/4B966005B42AFFB5C3AA978A81526D11F53FECA07288B95F30979192F8F0602B read16:56:04Z; exactcurrentC/A item bindings read16:57:30Z. Oldproducer-handoff L59/L61 and corresponding complete item-C rows were read16:57:05Z. WholeoldA01CE8576A62D41E95F68BF9F03F5569953EA4D51F8DEA6555709AE644BAC0309 and completefinal20261013 A94858D6F9CA871E53FB0D7289BF7687304F960C5794926E8E70DEE7BE81EA1CA were read; the currentElementsC's necessary full five-element section was supplied16:57:12Z after combinedoutput truncation, not claimed from missing text. C0449B12F0224BDCC0FFCA3E98B9C96A4184794A6AE13DF4618B5CD11AD1CC4B2 preserves Phases as a real scholarly competitor but not current parallel head. FORM107 is positively Five-Element Formation. Nine-Turn Mindwheel is cognition/emotion, not physiology; nine turns/process, nine breaths, later self-proposed name and copied strength remain distinct. P49 retrospectively evaluates these actual events; it does not rename an earlier unknown entity or add the later self-proposed name.

AtP30 I keep the comparison grammar in 相比 rather than silently replacing it with 想必: “Comparing them, I suppose...” remains a tentative character judgment, immediately tested by the following scene. AtP31 I segment 一切均值 compositionally as everything/all + worth it, rather than force the statistical compound “mean value” or emend Chinese to 值得. The evaluation contrasts injuries and gain already narrated in1732P5; it is not an assertion that every wound has numerically equal value. No separate new cultural doctrine or text correction is proposed there. P28's raised hand is the ordinary recovered instrument of rubbing between the brows, not a new specified head-raising event or source patch.

The fake challenge is not converted into actual detection: P39 initially keeps Xuanluo's apparent direct gaze experience; P45 explicitly reveals Wang Lin had not detected him and was trying to bluff a potential follower. The seven Origins remain seven, not elemental phases or named seven arts. Xuanluo's explanation of the eye ability is his inference; the narration only confirms his momentary surprise. The last scene preserves unidentified annual grief. Lanmeng notices the return but no other character is made aware; the immersive realm's qi is a simile inP51, not a translator-certified substance test. Grand Elder, Great Heavenly Venerable, Dao Venerable Lanmeng, Yemo, the three Ancient Clans, Abode World and other already valid roots retain actual referent and voiced limitations.

## Actual self-check and current candidate locks

First54English physically written2026-11-01T16:59:31.108588Z, followed by actual reading of every source/English pair and all three notes. Still-unfrozen refinements preserved against before-selfcheck: P5 now explicitly disperses the blood/flesh; P8 states the actual capacity limit instead of a spectator's “showed”; P10 dull thuds no longer imply broken bones via “cracks”; P24 avoids awkward plural “prides” and an unwarranted inferiority ranking; P25 restores eight-or-nine-tenths; P34 retains the emphatic question; P54 uses habitual “usually” rather than choosing a quantified set of years. The three proposed joints above are the final post-check versions, not the discarded first-draft strings.

Separate continuous-English reading of all54paragraphs, title and allthree notes completed17:00:44.699146Z. It moves from terror and proud resistance to deduction, amused counter-observation and finally grief. The different speakers' confidence levels remain audible. P8's note was then narrowly clarified from “need” to “express necessity” against the actual MOE 要 entry17:02:16Z; that complete note was reread as changed, without falsely claiming another full-chapter pass. Native validation at17:02:40Z is valid54/54,54nonemptyEnglishsegments,titlepresent,0errors/0warnings, validation_only=true, entry_authorized=false, production_authorized=false. It verifies structure and coverage, not C/A literary acceptance.

'''
t+=f"Working wholeJSON: **{lock((b/'SU-001733.working.json').read_bytes())}**. NativeQA: **{lock((b/'qa-SU1733.json').read_bytes())}**. These preserve actual completed work while the three local joints await independent disposition. Root alone places the P and research originals; I personally cmp the exact formal copies before freeze. Final whole-unit production note/JSON follows actual C/A, not this candidate lock.\n"
f=b/'1733-three-surfaces-P.md';f.write_text(t);print(f,lock(f.read_bytes()));print('RESEARCH',lock((b/'20261101-su1733-three-surfaces.md').read_bytes()))
