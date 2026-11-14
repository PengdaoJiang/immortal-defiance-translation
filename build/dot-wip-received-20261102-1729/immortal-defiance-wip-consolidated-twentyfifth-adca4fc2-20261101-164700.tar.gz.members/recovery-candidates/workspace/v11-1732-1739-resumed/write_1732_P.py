import json,hashlib,datetime
from pathlib import Path
b=Path(__file__).parent;r=Path('.')
s=json.loads((b/'SU-001732.source.json').read_text());d=json.loads((b/'SU-001732.working.json').read_text());p=s['paragraphs'][12];t=d['segments'][12]
def lock(data):
 if isinstance(data,str):data=data.encode()
 return f'{len(data)} B / {hashlib.sha256(data).hexdigest().upper()}'
old='data/editorial/m5/local-20261101/v11-1700-1707/local-issues/'
text=f'''# SU1732 P13 — praise or a vehicle: one new complete local joint

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope: SU-001732 P13; full English paragraph and mandatory full note
formal_target: data/editorial/m5/local-20261101/v11-1732-1739/local-issues/producer/1732-pride-surface-P.md
status: candidate awaiting root placement and my personal domain cmp; not frozen in scratch, not accepted

## Result and genuine local boundary

I propose “the pride of the School of Return to the One” for actual 归一宗的轿子, with a mandatory note exposing the unretained conveyance sense and conjectural 骄子. This is a new judgment for this narrator's characterization of Yun Yifeng, not automatic reuse of the different 1700 P10 speaker and “favored child” carrier. The shared dictionary evidence and earlier independent reasons remain useful, but that old A did not sign this sentence. I do not correct Chinese or claim a universally approved 轿→骄 substitution.

All36 paragraphs have my complete original draft, actual full bilingual self-check and a separate continuous-English read. Only this complete joint needs new local C/A. The checks do not make the chapter accepted, and they do not transfer to the seven not-yet-written chapters. The other35 paragraphs keep absent notes keys; they are not objects for this narrow C/A.

## Exact source

Native extraction 2026-11-01T16:41:08.939820Z from the current generated critical corpus. Unit SU-001732, actual heading 第1741章 玄罗大天尊！！; declared occurrence1; V11;36paragraphs/1982Chinese characters; lines106126–106162. Unit anchor {s['unit']['source_anchor_sha256']}; critical {s['unit']['critical_sha256']}. Unit.patch_ids and each actual paragraph's patch_ids were separately inspected: all empty. This does not infer paragraph patch absence from the unit field. Title proposed “Great Heavenly Venerable Xuanluo!!”, preserving the two source exclamation marks and real chapter1741 rather than deriving a number from SU1732.

P13 source line{p['source_line']}; diplomatic and critical both {p['critical_sha256']}; paragraph patches[].

> {p['zh_critical'].strip()}

## Complete proposed English and apparatus

```text
{t['en']}
```

EN, UTF-8 without terminal newline: **{lock(t['en'])}**.

Mandatory note, not optional and not a path-only substitute:

```text
{t['notes']}
```

Notes, UTF-8 without terminal newline: **{lock(t['notes'])}**.

The narrative and complete note are a single proposal. There is no unannotated praise-only fallback. The note's honest uncertainty is necessary but not sufficient justification for the chosen narrative; the actual contextual weights below must survive independent scrutiny.

## Actual necessary neighboring source

The full1732source was read16:41:09Z, including the following window; it was read against English in the36-pair self-check. The separate1729P42–46 native window was actually read16:46:30.900074Z, not inferred from a name-table synopsis. Only this necessary earlier window is claimed; I have not read or accepted the other producer's whole translated chapter.

'''
for q in s['paragraphs'][10:18]:
 if q['ordinal']==13:continue
 text+=f"P{q['ordinal']}, line{q['source_line']}, critical {q['critical_sha256']}, patches{q['patch_ids']}:\n\n> {q['zh_critical'].strip()}\n\n"
w=json.loads((b/'1732-needed-1729-window.json').read_text());print(type(w),w.keys() if isinstance(w,dict) else len(w))
# Read back the extracted representation without changing its source bytes.
paras=w['paragraphs'] if isinstance(w,dict) and 'paragraphs'in w else w
if isinstance(paras,dict):paras=list(paras.values())
for q in paras:
 if isinstance(q,dict) and q.get('ordinal') in (44,45):
  text+=f"SU1729 P{q['ordinal']}, critical {q['critical_sha256']}, patches{q['patch_ids']}:\n\n> {q['zh_critical'].strip()}\n\n"
text+='''### Weighing the personal and vehicle readings

P13 apposes the disputed phrase directly to a named person, then places him standing beside Ma, looking upward and silent. P14 leaves the addressee unspecified, but only Yun Yifeng answers, in reflective, measured speech. P15–18 give that answer intellectual substance while expressly limiting it to conjecture. This supports an esteemed pupil, not an independently confirmed authority who knows everything about the Heavenly Dao or Wang Lin's intentions.

The earlier1729P44 narrator calls him a renowned core disciple ranked third. P45 says that, after the present experience and if he returns to Xiangang, he will be like a 天之骄子 and can contend for the first disciple's title. The latter is future/conditional; I do not promote him now to number one, give Wang Lin the narrator's earlier knowledge, or certify that his conjectures are correct. Existing standing and distinction support present “pride,” while the future statement strengthens the personal-praise association without collapsing its chronology.

Actual 轿子 is a carried conveyance. “Yun Yifeng, the School's palanquin” could retain a deliberately strange metaphor: perhaps the pupil carries the institution or its ambitions. A person standing does not logically refute such a metaphor. A literal vehicle named Yun Yifeng is much less congruent with his ensuing speech and established personal profile, but context alone cannot establish what character the author intended. “Vessel of the School” smooths the vehicle into a spiritual/institutional metaphor and imports a relation that is no more explicit. I do not claim that the word is grammatically impossible or that a typo has been proved.

“Pride” chooses institutional esteem and loses the physical vehicle from the narration. It can describe a distinguished third-ranked pupil; it need not mean the uniquely highest achiever, though its definite apposition can sound emphatic. “One of the School's prides” would sound ungainly and add an explicit distribution absent here. “A prized pupil” is a viable less idiomatic option, but makes the learner relation central rather than the evaluative apposition. “Favored son” risks familial metaphor or adoption; “prodigy” emphasizes extraordinary innate talent more strongly. “Favorite” could suggest Ma's personal favoritism. My choice keeps the institutional referent and the narrator's compact transition while accepting its laudatory force and the note's interruption.

The note distinguishes actual 轿子 from proposed 骄子. It gives the vehicle sense, identifies my interpretive move, admits both literal and figurative vehicle routes, and says the intended wording remains uncertain. It does not call the spellings homophones: jiào and jiāo differ in tone. Nor does it imply the dictionary defines 骄子 only as genius; “outstanding or favored person” records my local evaluative interpretation, with the lexical favored-person sense and the independently evidenced distinction kept apart. No new Chinese witness, patch, or authorial diagnosis is proposed. The long note on a short transition is a real rhythm cost; it cannot be excused by calling apparatus invisible.

## Retained external evidence and earlier independent boundary

The same lexical facts were already researched and independently considered in1700. I reuse the retained original, not a new search or a full copied chain:

* data/research/sources/reading-extracts/20261101-su1700-three-surfaces.md —5042 B /3C531FE2A302A7F55682AD0A10BCEFB129AE66D1C68829CCD0946418A22CA529. Its sections1–2 contain the actual2026-11-01 read of MOE 轎子 and 驕子 entries: https://dict.revised.moe.edu.tw/dictView.jsp?ID=91925&la=0&powerMode=0 and https://dict.revised.moe.edu.tw/dictView.jsp?ID=91251&la=0&powerMode=0. The research distinguishes jiào zi from jiāo zǐ and a conveyance from a specially favored person. Those lexical facts, not a dictionary correction of the novel, apply here. The retained evidence was actually reread16:51:48Z; I do not relabel the original web access as a fresh fetch.
* data/editorial/m5/local-20261101/v11-1700-1707/local-issues/producer/1700-three-interfaces-P.md —20222 B /7EAD44FF0A923C17F4AF02964AFEAFCA01FDFDB2619312CBFB6C0C5348DB2C5E.
* Same scope counter-review/1700-three-interfaces-C.md —24886 B /558E3371D29ADC4A1DF9E04F716AE61A90F1333F3D2F6228D3C376A8302F9AD1.
* Same scope adjudication/1700-three-interfaces-A.md —26115 B /4DF678DBE2DE70667902CF42B39567B300937EED17731172A7E0C218CB7C45A3. My actual complete consumption of that C/A was14:15:22/30Z. Its P10 accepts a different crowd speaker's “favored child” plus its own mandatory note, not this narrator's “pride.” Its other Yedao/office-word objects and added office research have no scope here.

No existing English edition, platform catalogue, full-history scan or unapproved corrected witness was used. This limited inheritance supplies actual cultural/lexical evidence, not a claim that every new wording is automatically approved.

## Necessary inherited name and organization conditions

Current reader wrappers explicitly select originals at Git340d9c4e502b9ae3a60f0f9593f50b4d82941674 through scripts.editorial_delta.read_evidence_selection. Complete relevant item/selection/chain fields, not just exported heads, were read in the16:42–16:45window. Unchanged valid complete adjudications remain inherited with their real prior roles; I do not claim fresh whole-package counter-review.

1. ORGANIZATIONS.cultural-20261022 /item_records/112 NOM1265, original2899365 B /52ECD26D18CC5DBA02764FC1B231CA454CB8F5E7BB9C75D1D11024B83E94EE16. Actual original data/nomenclature/batches/attempts/M3-organizations-20261007-complete/producer-inherited.md L32 was read16:42:47Z. It selects School of Return to the One, not Return to the One School; the return-to-one direction is not Return to Source, a proof of monotheism, or an imported historical school. item-opinions.tsv L114/G01 and the complete relevant group-opinions.md G01 were read16:43:08Z. Item-C SHA91308E59E2C2DBB07FB2BE035ED378B487B4E11E7B717466242DE0F3DC30AAD6. Actual whole effective A, data/nomenclature/batches/attempts/M3-organizations-20261007-complete/adjudication.md SHAFF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16, was already fully consumed15:37:10Z. Its cross-world branch/School grammar and unambiguous short “the School” apply; the English name does not assert this is all of the institution physically present on the planet.

2. 0080.next-locals-20261025 /item_records/99 NOM1298, original9160934 B /D72F27F656EFB435A9371730016CECBD140B9347A391718214B20D3D5803F692. Complete current item/selection/name-analysis/operations were read16:43:08Z and the initially truncated remaining operation tail actually supplied16:45:14Z. Yun is the surname, Yifeng the intact given name: Yun Yifeng, not Yunyifeng or Yun Yi Feng. The current surname–given-name successor, not the superseded whole-name analysis, governs. Later 云某 evidence supports structure without importing later acts or relationships into this narrator's present sentence. The retained exact original selection is the0080 candidate packages/item-decisions.jsonl line97 exposed by the current reader; current usage binds the person first introduced as 云逸封 in1729. Effective remaining representation A SHA F011570CA49C31B70A3C48F67B9738D6704ACCA7A8C534A963A7D90312BF0211 was actually fully consumed15:37:10Z and remains inherited. None of that fixes the separate 轿子 source issue.

These existing roots are not new name proposals. Their source owner, surname division and word order constrain this complete local carrier. A genuine conflict would need a responsible local response, not a lowercase escape.

## Real completed chapter work; scope of this handoff

The36-paragraph first draft was physically written16:47:57.795915Z and all36 source/English pairs were actually read. In the still-unfrozen working draft, the self-check changed P6 “passed through” to “undergone” several Profound Ordeals, avoiding a gratuitous successful-passage assertion; P21 “everyone of” to idiomatic “everyone in”; P32 made the paper comparison a fragility image rather than paper shattering; P33 restored “just now” and the forceful question; P35's broken “Great” now carries the stammer instead of only its article. The old before-selfcheck JSON remains unchanged. No frozen literary object was overwritten.

Separate continuous-English reading of the complete36 paragraphs, title and note was completed16:51:32.772681Z. Wang Lin's resource calculation, the elders' uncertainty, Yun Yifeng's explicitly qualified analysis, the intrusive calm voice, terror and late bodily identification remain sequenced. The third-to-first future aspiration is not inserted intoP13. Xuanluo appears by full name only at the final spoken recognition, apart from the actual titled heading. The three less powerful men spit blood and are thrown back; the described power to destroy vitality is not made an assertion that all have died. The armor destroyed is the existing Dual-Phase Armor, not Ma's first-level black armor. The ordinary bow, nether beast, Third Soul and Abode World follow their respective actual-owner roots, not a shared capitalized fantasy vocabulary.

Native validate_translation_units at16:51:39Z returned valid;36/36source paragraphs,36nonemptyEnglishsegments,titlepresent,noerrors/no warnings; validation_only=true, entry_authorized=false, production_authorized=false. Structure is not literary acceptance. The37th chapter paragraph is not invented, and the actual source order/IDs are retained.

'''
text+=f"Current whole working JSON: **{lock((b/'SU-001732.working.json').read_bytes())}**. Native candidate QA: **{lock((b/'qa-SU1732.json').read_bytes())}**. These are completed-work locks, not a request to install before independent local closure. Root alone places this P; I then personally compare the formal bytes before freeze. Final whole-unit production evidence follows actual C/A disposition.\n"
f=b/'1732-pride-surface-P.md';f.write_text(text);print(f,lock(f.read_bytes()))
