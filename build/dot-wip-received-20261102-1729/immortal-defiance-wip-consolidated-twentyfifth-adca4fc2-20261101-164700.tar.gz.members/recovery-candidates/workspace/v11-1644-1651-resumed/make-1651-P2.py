from pathlib import Path
import json,hashlib,datetime,sys,csv
sys.dont_write_bytecode=True
s=Path(__file__).resolve().parent;r=Path('.')
h=lambda b:hashlib.sha256(b).hexdigest().upper();lock=lambda b:f'{len(b)} B / {h(b)}'
oldraw=(s/'SU-001651.working.json').read_bytes();old=json.loads(oldraw);raw=oldraw
indices=[5,49];oldpairs=[(old['segments'][i]['en'],old['segments'][i]['notes']) for i in indices]
ne6=oldpairs[0][0].replace('of whose life he knew nothing—not even her rank','whose name he did not know—not even where she ranked among the consorts')
nn6='The source writes 性命 (xìng mìng, “life”), not 姓名 (xìng míng, “name”); their final tones differ. “Name” is a contextual reading, paired with her unknown place in the consorts\' ranking, rather than a claim that Wang Lin knows nothing of her life. No Chinese character has been changed, and no name or numbered rank is supplied.'
ne50=oldpairs[1][0].replace('that great realm-sealing battle which cut off the Inner and Outer Realms from one another','the Great Realm-Sealing Formation that kept the Inner and Outer Realms cut off from one another')
nn50='The source writes 封界大战 (“great realm-sealing battle”) at this point, not 封界大阵 (“Great Realm-Sealing Formation”). Here the English follows the formation-reading: the breach is in that structure, and its failing condition explains why the breach cannot be repaired. The second 大战 still refers to the war. This is a local interpretation, not a change to the Chinese or a claim about the formation\'s creator.'
newpairs=[(ne6,nn6),(ne50,nn50)]
for olds,news in zip(oldpairs,newpairs):
 for a,b in zip(olds,news):
  assert a!=b
  x=json.dumps(a,ensure_ascii=False).encode();y=json.dumps(b,ensure_ascii=False).encode();assert raw.count(x)==1;raw=raw.replace(x,y,1)
new=json.loads(raw);changes=[]
def diff(a,b,p=''):
 assert type(a)==type(b)
 if isinstance(a,dict):
  assert a.keys()==b.keys()
  for k in a:diff(a[k],b[k],p+'/'+k)
 elif isinstance(a,list):
  assert len(a)==len(b)
  for i,(aa,bb) in enumerate(zip(a,b)):diff(aa,bb,p+'/'+str(i))
 elif a!=b:changes.append(p)
diff(old,new);assert changes==['/segments/5/en','/segments/5/notes','/segments/49/en','/segments/49/notes']
rev=raw
for olds,news in zip(oldpairs,newpairs):
 for a,b in zip(news,olds):rev=rev.replace(json.dumps(a,ensure_ascii=False).encode(),json.dumps(b,ensure_ascii=False).encode(),1)
assert rev==oldraw
(s/'SU-001651.P2-working.json').write_bytes(raw)
src=json.loads((s/'SU-001651.source.json').read_text());assert src['unit']['patch_ids']==[] and all(p['patch_ids']==[] for p in src['paragraphs'])
sys.path.insert(0,str(r));from scripts.novel_pipeline import Corpus,SourceUnit,Paragraph,validate_translation_units
q=s/'qa'/'SU-001651-P2';q.mkdir(parents=True,exist_ok=True);(q/'SU-001651.json').write_bytes(raw);status=q/'status.tsv'
with status.open('w',newline='') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes']);u=src['unit'];w.writerow(['SU-001651',u['volume_id'],str(u['declared_start']),'draft',u['critical_sha256'],datetime.datetime.now(datetime.timezone.utc).isoformat(),'P2 candidate validation only; not formal installation or literary acceptance'])
report=validate_translation_units(Corpus([],[SourceUnit(**src['unit'])],[Paragraph(**p) for p in src['paragraphs']],[],{}),translation_dir=q,status_path=status,pilot_entry_authorized=False,formal_entry_authorized=False,validation_only=True);assert report['valid'] and not report['errors'] and not report['warnings'];qb=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode();(s/'qa-SU1651-P2.json').write_bytes(qb)
b=r/'data/editorial/m5/local-20261101/v11-1644-1651/local-issues';P=b/'producer/1651-two-surfaces-P.md';C=b/'counter-review/1651-two-surfaces-C.md';A=b/'adjudication/1651-two-surfaces-A.md';R=r/'data/research/sources/reading-extracts/20261101-su1651-xingming.md'
for f,expected in [(P,'997F36F5A15A92D5A9BB999DCC06457A59F5C15A043A7C34197FD4407E91860B'),(C,'44364245B6E73151A6926701144DD708DA71597CB1AB3D315ADB450BC75371A5'),(A,'BBB358E4D9CC1984E9D36BB3265CD59ACE08377B8679755E0184FAA01C4084F7'),(R,'A9C014280C12B7C79AECCAA6B04F678931EF3F008F5704A7D81CF1C7725028B5')]:assert h(f.read_bytes())==expected
text=f'''# SU1651 P2 — 两个实际退回 joint 的唯一完整后继

Actual task_id `/root/resume_1307_1314_drafts`; role producer; stage M5. Proposed formal target `data/editorial/m5/local-20261101/v11-1644-1651/local-issues/producer/1651-two-surfaces-P2.md`. Candidate pending root placement and my own exact domain cmp; not accepted, not installable yet. Root remains the only formal writer, installer and committer. The two new joints are my actual independent choices in response to C/A, not unproduced suggestions treated as ready text.

## 1. Actual new consumption and unchanged responsibility

On2026-11-01 UTC10:35:48 I read the formal C/A and the complete new dictionary research. The combined display truncated a middle interval; I **did not count that interval as read**. At10:35:57 I supplied and read the entire missing C end and A beginning, so the complete effective C/A were actually consumed, including their real differences and both complete-joint boundaries. All three full file locks were recomputed. At10:36:38 I actually read the unchanged current native source paragraphs1648P12/P33/P34,1649P7–10/P44–48,1651P5–8/P42–43/P49–53 and both complete old English/note pairs. This is bounded new attention to the returned interfaces, not a claim to repeat54 English paragraphs or to reread biographies and all prior roots.

|Effective input|Actual responsible task|Bytes / SHA256|
|---|---|---|
|`data/editorial/m5/local-20261101/v11-1644-1651/local-issues/producer/1651-two-surfaces-P.md`|`/root/resume_1307_1314_drafts`|{lock(P.read_bytes())}|
|same batch `counter-review/1651-two-surfaces-C.md`|`/root/review_1651_two_surfaces`|{lock(C.read_bytes())}|
|same batch `adjudication/1651-two-surfaces-A.md`|`/root/adjudicate_1651_two_surfaces`|{lock(A.read_bytes())}|
|`data/research/sources/reading-extracts/20261101-su1651-xingming.md`|new bounded research by the actual C above, not by me|{lock(R.read_bytes())}|

The C's official-MOE reading and A's independent reopening remain **their** web access. I actually consume their complete retained dictionary record and its evidence/limits; I do not falsely claim a new personal visit to those pages. No further source research is necessary to correct my old unsupported homophony statement. That error remains visible in the original frozen P and original note, not silently removed from history.

Source remains SU-001651, actual heading第1661章 休整,54 paragraphs, critical **6BA8DEC43475372C0449486550803A2A6D84541AB1B5A699279EEAFA43B835F0**. Unit patch_ids and every actual paragraph patch_ids remain empty. The complete original draft, full source-English checks and separate continuous-English reading recorded in P remain valid under my actual identity; this P2 makes no new whole-chapter rereading claim. No source character or metadata is edited.

## 2. P6: acknowledge the fact error, then change the actual knowledge object

### The old note's error is mine, not a disagreement to preserve as a possible fact

The old phrase **the homophonous 姓名** was incorrect as an unqualified claim. The retained official dictionary record gives **性命 xìng mìng**, ordinary life, and **姓名 xìng míng**, surname/name; the second syllable's tone differs. Untoned xingming in both cases does not make the pronunciations identical. I correct that in the whole new note, using both toned forms and saying their final tones differ. This is not an investigation of dialect mergers, authorial input methods, homophonic wordplay or a hypothetical typo's cause. The dictionary's philosophical sense does not supply this consort with a cultivation mechanism, and its examples are not evidence of a literary allusion here.

Merely repairing that factual annotation would leave the actual life/body problem unresolved. I therefore change the complete relative-clause meaning rather than reissue the same body with one label removed.

### My new body choice and its own cost

I choose **whose name he did not know—not even where she ranked among the consorts**. The first item becomes the missing name; the second preserves the source's heightened ignorance of her numbered place within the consort group, rather than a cultivation rank or an unnamed person's entire biography. 'Where she ranked' expresses the unknown position without supplying a number or her identity. The opening, grievous injuries, Ancient-God concession and distinct killing/suppression causes remain exactly as in the old body.

My reason is the actual pairing **不知……甚至排行第几**, not just smoother English or obedience to A's suggested route. Name and position are two limited pieces of identifying information; the sentence need not deny the existing encounter or remembered injury.1648P12 directly gives Wang Lin's recognition of the former qin-playing consort and memory of his own suffering.1649P7–10 establishes her death and the injury that he sustained while killing her. That local evidence makes ignorance of whether she exists or has died particularly unsuitable here.

I explicitly retain A's narrowing of C:1648P33's narrative description of the actual body/earlier phantom and Xiangang origin is **not automatically all Wang Lin's conscious knowledge**. Recognizing an assailant also does not mean knowing her private life. Thus I do not defend the new text by falsely declaring the old text logically proved Wang Lin had never met her or contradicted every known fact. The decisive weakness is that **of whose life he knew nothing** selects a biographical/private-life object not warranted by the ordinary生命 word in this clause; limiting it to private life would be another interpretation, not a source-neutral escape.

The new name-reading has its own explicit cost: the fixed source says **性命**, not姓名, and ordinary性命 is not 'name'. The body is an interpretive resolution of an abnormal source construction. I choose that limited information-reading because of the syntactic pairing and remembered adversary, and the mandatory note makes both source and chosen interpretation visible. It does not assert a recovered alternate witness, an authorial error, a corrected Chinese text, or a name found in later narrative. The reader of the body alone no longer sees life; the note is therefore a necessary part of this submitted joint, not an optional apology after an invisible correction.

### Genuine competing directions and disposition

- **Life with a narrower private-life understanding:** it can coexist with recognizing an old foe, so I do not ban it as logical contradiction. But it still turns ordinary生命 into an unexpressed category of private biography. The source does not supply that category; a more candid note would not by itself make that body choice preferable.
- **Life or death / very existence:** the former invents an explicit binary and the latter denies too much. Neither suits this already completed death and known encounter.
- **Whom he knew nothing about:** it hides the abnormal graph but broadens ignorance even further. It is not a narrower compromise.
- **Xingming or editorial quotation of 'life':** these can expose the text's surface rather than resolve it, but would import a foreign/edited register into this retrospective battle aftermath and risk a technical noun. They are not forbidden in principle, just not the present choice. Untoned xingming would also hide the factual tone distinction unless separately explained.
- **Name without any source note:** the running prose is economical, but the loss of actual性命 would then be silent. That is expressly not my submission.

The full body still distinguishes the dead consort from **another Immortal Consort** imprisoned with the black-robed elder. The Heavenly Sovereign Furnace belongs to that suppression, not to a claim it has already refined both prisoners.1649P44–48 still says refinement is difficult. Injury from these acts does not exclude1651P7's greater burden of forming and driving the wheel. No number of consorts, personal name, creator or extra life fact is imported.

## 3. P50: restore the physical cause without pretending the war graph disappeared

### My actual selection

I replace the clause's causal subject **that great realm-sealing battle which cut off the Inner and Outer Realms from one another** with **the Great Realm-Sealing Formation that kept the Inner and Outer Realms cut off from one another**. 'Kept ... cut off' describes the barrier's separating function at this narrated time, not a prior war that once produced a separation and not a new institutional effort maintaining it. The subject is the known physical formation in which this breach exists.

This is independently supported by the paragraph's **because** relation. P42 identifies the Cloud Sea breach as the sealing formation's breach and P43 states it must be closed; P49 reveals that same thousand-zhang gap. P50 places the wound in the exposed formation, recounts failed attempts at repair, then explains the rift's unrepairability by the encompassing thing's impending collapse. P51 continues the same formation's accumulated damage and dying comparison; P52 locates its weakening artifact spirits on that formation. The relevant evidence is not merely that an adjacent line happens to contain阵. It is the persistent wound, its enclosing barrier and a direct causal explanation.

The P1 battle-reading faithfully displayed the actual战 graph, and an event or campaign can indeed collapse in English. I do not accept a blanket rule that battle can never be compared to a failing structure. But in this particular causal slot the event-reading needs an additional link explaining how a separate war/ongoing undertaking makes the actual fracture irreparable. That link is not supplied. It replaces a strongly indicated physical whole with an event category and asks the reader to rebuild the bridge. Lowercase and a note denying a separate historical battle do not withdraw battle's meaning from the body.

I therefore prefer a candid local formation-reading. It has an unavoidable loss: **the first大战 is no longer displayed as battle in running English**. The new whole note identifies the actual first封界大战, the usual封界大阵, the particular breach/cause evidence and the local interpretive status. It expressly distinguishes the **second大战**, which still refers to the ongoing war and remains **this war's blows** in English. Chinese is unchanged; no all-use战→阵 permission, alleged proved typo, newly recovered history or named creator results.

### Existing root supplies a name after, not instead of, this referent judgment

The current **NOM897 Great Realm-Sealing Formation** remains inherited from the complete current FORMATIONS item27 already actually read10:07:55 and the actual current local-rule file read10:11:11. That exact current producer is1382977 B /4B966005B42AFFB5C3AA978A81526D11F53FECA07288B95F30979192F8F0602B, selected through `data/nomenclature/batches/attempts/M3-N2N4-20261011-FORMATIONS.cultural-20261022.producer.reading.json` and its explicit Git pin340d9c4e502b9ae3a60f0f9593f50b4d82941674. The complete effective formation A `data/nomenclature/batches/attempts/M3-formations-20261007-complete/adjudication.md`,4391 B /01CE8576A62D41E95F68BF9F03F5569953EA4D51F8DEA6555709AE644BAC0309, was actually read earlier09:31:41 and remains unchanged.

`data/nomenclature/batches/attempts/M3-N2N4-20261011-FORMATIONS.final-20261013/formation-local-current-rules.jsonl`,15606 B /083871CCD786A52C0ACB2E32C75F12356A5C5EA11AA618E2173223A4B7B8FA7F, preserves **R1-kept-1502** as that1502P51 web/formation-specific atypical reading. **R1-war/R1-formation at1508P8** preserve a real war distinct from the formation mentioned nearby. Neither old case licenses or forbids this1651 paragraph by string identity. C/A independently reread those necessary originals and source contrasts under their real identities; I consume their exact stated application/limits, not appropriate their new native extraction as my own. No unchanged root is recertified and no local rule is edited.

The decision that this1651 causal subject is the formation is a **new P2 literary proposal** for actual C2/A2. Only after that referent decision does the already approved proper name govern its English spelling. I do not use its capitalization to evade the new source-interface review. Nor do I replace the second war with the formation just because the first is interpreted that way.

### Competition, unaffected clauses and disclosure

The original **battle** is a genuine documentary competitor, not a nonsensical string; its cost here is the additional event/cause relationship. **Struggle/undertaking** would supply a wider continuing project, still not directly the material carrier. **Structure** would return to a physical type but erase battle just as much while withholding the specifically stated formation; it is not a zero-cost neutral compromise. **War to seal the realms** would strengthen a new purpose/history not furnished by the source. A formation-reading without a note would conceal the very graph that makes this a real local issue.

The initial scar/savage wound, nearly a century, repeated individual failed repair attempts, rift no longer repairable and the war's blows are unchanged. The formation is **on the verge of collapse**, not already replaced by an engineering verdict 'dead'. P51's narrative dying simile and P53's Wang Lin internal judgment remain separately timed and voiced; their English is not touched. Its creator stays unknown. No claim of physical realism excludes a fantastical war-metaphor in general; this selection is justified by this actual continuous causal chain.

## 4. The two complete successor joints

Each complete body and entire note is mandatory as a pair. They are independent local objects: a later disposition may close one without automatically closing the other. Neither is installed by this P2 or by native QA.
'''
for idx,(en,note) in zip(indices,newpairs):
 p=src['paragraphs'][idx];zh=p['zh_critical'];joint=(en+'\n\n'+note).encode()
 text+=f'''\n### P{idx+1}: `{p['paragraph_id']}`, line{p['source_line']}\n\nUnchanged complete Chinese: **{lock(zh.encode())}**; actual patch_ids[].\n\n```text\n{zh}\n```\n\nComplete P2 English: **{lock(en.encode())}**.\n\n```text\n{en}\n```\n\nComplete P2 mandatory note: **{lock(note.encode())}**.\n\n```text\n{note}\n```\n\nComplete joint lock, English UTF-8 + two LF + note UTF-8, no terminal LF: **{lock(joint)}**. This simply identifies the two existing fields together, not an extra text or gate.\n'''
text+='''\n## 5. Exact candidate differences and reversible raw proof\n\nThe frozen P1, original working JSON, original English drafts and original QA are retained byte-for-byte. A separately named `SU-001651.P2-working.json` is the complete54-segment candidate; the only changed fields are the two EN/notes pairs below. The durable proposed literary original is this P2 in the exact subject-domain path above, not a new mirrored chain. Whole-unit candidate delivery remains conditional on independent literary acceptance.\n\n|Field/object|Original|P2|\n|---|---|---|\n'''
text+=f'|Complete unit JSON|{lock(oldraw)}|{lock(raw)}|\n'
for idx,olds,news in zip(indices,oldpairs,newpairs):
 for label,a,z in zip(['en','notes'],olds,news):text+=f'|`/segments/{idx}/{label}`|{lock(a.encode())}|{lock(z.encode())}|\n'
text+=f'''
The construction is exactly four raw UTF-8 **JSON string value** replacements, each occurring once: `json.dumps(old_value, ensure_ascii=False)` → `json.dumps(new_value, ensure_ascii=False)` in the original complete JSON byte buffer, for P6 EN/note then P50 EN/note. The full old strings are retained in locked P1, and the unique full new strings above provide the successor identity; no whole JSON reserialization is used. P6's sole EN span changes from `of whose life he knew nothing—not even her rank` to `whose name he did not know—not even where she ranked among the consorts`. P50's sole EN span is the causal-subject phrase quoted in section3. Both whole notes are replaced, not patched by truncation.

I reversed the four full-string replacements and obtained byte-identical original whole JSON and its original hash. Recursive JSON diff is exactly **{changes}**. All other52 complete segments, absent-note-key states, source/target IDs, title, status, source critical hash, all other top-level fields and **unit.notes** are unchanged. Paragraph notes are not falsely described as unchanged: the two named ones are completely replaced. No source file is written.

Separate native `validate_translation_units(..., validation_only=True)` on the unchanged native54 paragraphs passes54/54 with title translated, errors[] and warnings[]. Separate scratch QA `qa-SU1651-P2.json`: **{lock(qb)}**. The original QA file remains unmodified. This deterministic result verifies structure/coverage, not the new source interpretations or literary approval. A later final whole-unit handoff will rebind the actual effective P2/C2/A2 in production notes without retrospectively erasing this return history.

## 6. Actual handoff boundary

This candidate needs root's original-byte placement in the proposed formal producer path and my personal exact cmp freeze before real C2/A2 consume it. They must decide whether these new **complete joints** resolve the actual reasons returned, including the phonetic fact correction, bounded knowledge/ordinal object, physical breach causality, two separate war occurrences and the honest cost of both interpretive resolutions. Saying 'A suggested name/Formation' is not evidence of approval of this new text.

The other52 paragraphs and the already completed whole54 bilingual/continuous-English checks are inherited, not re-performed. Xi Zifeng/0080, Yunluo, the Furnace, Primordial Starfield, current cultivation/CULTURE choices and the other previously recorded chapter work are unchanged; this does not create a whole name re-review or全书性命/大战replace permission. Source and frozen history remain untouched. M5 only; no formal install, acceptance, helpers, new scope, M6/M7 or existing English translation consultation. No tool denial or uncertain operation is pending; the outstanding work is root domain placement and the actual independent C2/A2 literary chain.
'''
(s/'1651-two-surfaces-P2.md').write_text(text)
print('P2',lock(text.encode()),'UNIT',lock(raw),'QA',lock(qb));print('DIFF',changes,'RAW_REVERSE',rev==oldraw)
for idx,(en,note) in zip(indices,newpairs): print('\nFULL NEW P'+str(idx+1)+' EN '+lock(en.encode())+'\n'+en+'\n\nFULL NEW NOTE '+lock(note.encode())+'\n'+note)
