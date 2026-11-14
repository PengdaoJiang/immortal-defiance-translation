from pathlib import Path
import json,hashlib,datetime,sys,csv,difflib
sys.dont_write_bytecode=True
s=Path(__file__).resolve().parent
r=Path('.')
h=lambda b:hashlib.sha256(b).hexdigest().upper()
lock=lambda b:f'{len(b)} B / {h(b)}'
oldraw=(s/'SU-001650.working.json').read_bytes();old=json.loads(oldraw)
seg=old['segments'][16];oe=seg['en'];on=seg['notes']
assert h(oe.encode())=='E36D7E6ABF544D96FAB8A84BB63CDB7C66D4AB3524AD017F53B4524239EB8523'
assert h(on.encode())=='381DFB6A463448BC4A202B7C92F074C7F39468DA4E51076064E1D14F4E607A16'
ne=oe.replace('driving the whirling turmoil','driving the wheel');assert ne!=oe and oe.count('driving the whirling turmoil')==1
ctail=on[on.index('Dharma-wheel corresponds'):]
nn='Here the first reference reads 转乱 (zhuanluan), with 乱 (“disorder”), rather than 转轮 (“turning wheel”). “The wheel” is a contextual reading of this unresolved wording, based on the continuing action and later explicit references—not a change to the Chinese. '+ctail
# Exact raw JSON-string replacement only. No reserialization of untouched bytes.
raw=oldraw
for a,b in [(oe,ne),(on,nn)]:
 x=json.dumps(a,ensure_ascii=False).encode();y=json.dumps(b,ensure_ascii=False).encode()
 assert raw.count(x)==1
 raw=raw.replace(x,y,1)
new=json.loads(raw)
changes=[]
def diff(a,b,p=''):
 if type(a)!=type(b):changes.append(p)
 elif isinstance(a,dict):
  assert a.keys()==b.keys()
  for k in a:diff(a[k],b[k],p+'/'+k)
 elif isinstance(a,list):
  assert len(a)==len(b)
  for i,(aa,bb) in enumerate(zip(a,b)):diff(aa,bb,p+'/'+str(i))
 elif a!=b:changes.append(p)
diff(old,new);assert changes==['/segments/16/en','/segments/16/notes']
rev=raw
for a,b in [(ne,oe),(nn,on)]:rev=rev.replace(json.dumps(a,ensure_ascii=False).encode(),json.dumps(b,ensure_ascii=False).encode(),1)
assert rev==oldraw
(s/'SU-001650.P2-working.json').write_bytes(raw)
source=json.loads((s/'SU-001650.source.json').read_text());p=source['paragraphs'][16];zh=p['zh_critical']
assert h(zh.encode())=='D69FBF2A0540962965565DC0AEAE4861EE76B5C5AE0ADEA04C7463AAA2BA68FD'
assert source['unit']['patch_ids']==[] and all(q['patch_ids']==[] for q in source['paragraphs'])
# Separate native QA output preserves the original working QA file.
sys.path.insert(0,str(r))
from scripts.novel_pipeline import Corpus,SourceUnit,Paragraph,validate_translation_units
q=s/'qa'/'SU-001650-P2';q.mkdir(parents=True,exist_ok=True)
(q/'SU-001650.json').write_bytes(raw)
status=q/'status.tsv'
with status.open('w',newline='') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes']);u=source['unit'];w.writerow(['SU-001650',u['volume_id'],str(u['declared_start']),'draft',u['critical_sha256'],datetime.datetime.now(datetime.timezone.utc).isoformat(),'P2 candidate validation only; not formal installation or literary acceptance'])
report=validate_translation_units(Corpus([],[SourceUnit(**source['unit'])],[Paragraph(**p) for p in source['paragraphs']],[],{}),translation_dir=q,status_path=status,pilot_entry_authorized=False,formal_entry_authorized=False,validation_only=True)
assert report['valid'] and not report['errors'] and not report['warnings']
qb=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode();(s/'qa-SU1650-P2.json').write_bytes(qb)
P=r/'data/editorial/m5/local-20261101/v11-1644-1651/local-issues/producer/1650-wheel-interface-P.md'
C=r/'data/editorial/m5/local-20261101/v11-1644-1651/local-issues/counter-review/1650-wheel-interface-C.md'
A=r/'data/editorial/m5/local-20261101/v11-1644-1651/local-issues/adjudication/1650-wheel-interface-A.md'
R=r/'data/research/sources/reading-extracts/20261101-su1650-falun.md'
assert h(P.read_bytes())=='625CB9CDE7B56FEC8099D1202A64BB8CD3D973B78D905F6534BB9DC0AFC3A228'
assert h(C.read_bytes())=='ADEA28A75AF34E611F97482688E36078107BD956E4050C375F78DD07DDE855CC'
assert h(A.read_bytes())=='C762B0C4B4E2923CF4BD9544A4D7D0A829F543788B26852A14D0E960B301FA0D'
assert h(R.read_bytes())=='46CBF895EBAEB0C0AC10B6B1EF20BA6EE53D4512F045AA97A672A9A69940A876'
text=f'''# SU1650 P2 — P17 轮体共指与未决转乱的完整后继

Actual task_id `/root/resume_1307_1314_drafts`; role producer; stage M5. Proposed formal target `data/editorial/m5/local-20261101/v11-1644-1651/local-issues/producer/1650-wheel-interface-P2.md`. This is my independent successor to the actual narrow A return, not a C phrase promoted into acceptance. Root alone writes the formal domain, installs and commits. Candidate pending root placement and my exact domain cmp freeze; no new joint is yet independently accepted.

## 1. Actual reading and effective chain

2026-11-01 UTC: AGENTS reread10:31:16. I read both **complete formal C and complete formal A** by10:31:23, including the different reasons, real competitors, cultural limits, full-joint requirement and inherited-root boundaries. Both complete file identities were independently recomputed in the same read. At10:31:52 I directly read the unchanged native source P9/P11/P13–18 and the complete original P17 English/note together, concentrating on the actual returned interface. The original P's source window P8–18/P23/P26/P28–29/P32/P34–36 remains the retained necessary context; it is not recopied as a new full-chain mirror.

|Input, under `data/editorial/m5/local-20261101/v11-1644-1651/local-issues/` unless specified|Actual identity|Bytes / SHA256|
|---|---|---|
|`producer/1650-wheel-interface-P.md`|`/root/resume_1307_1314_drafts`|{lock(P.read_bytes())}|
|`counter-review/1650-wheel-interface-C.md`|`/root/review_1650_wheel_interface`|{lock(C.read_bytes())}|
|`adjudication/1650-wheel-interface-A.md`|`/root/adjudicate_1650_wheel_interface`|{lock(A.read_bytes())}|
|`data/research/sources/reading-extracts/20261101-su1650-falun.md`|my retained necessary research, not new research|{lock(R.read_bytes())}|

A returns the original **whole joint**, not just an abstract forbidden word. Its limited support for Dharma-wheel/fate and the unaffected action does not pre-approve this P2. I accept the return's substantive reason, with A's explicit distinction from the strongest possible reading of C: the old phrase need not invent a second entity, yet even its strongest same-wheel metonymic reading supplies a definite turmoil-quality to the driven object. I do not rewrite C as unanimous with A on that point or erase my old reasons and their limits.

Source is still SU-001650, actual heading第1660章 决战（四）,38 paragraphs, critical **0C4075F75C7F9A907FED41FDDAF9BB559C8E650B2B421263C839A7D72FA9D6C4**. Unit patch_ids and the actual38 paragraph patch_ids are all empty. No Chinese byte or approved patch is changed. The original full bilingual checks and independent continuous English reading recorded in P remain effective, under my real responsibility; they are not redone or newly claimed here.

## 2. My substantive response: choose the continuing wheel, disclose rather than disguise the choice

I replace **driving the whirling turmoil** with **driving the wheel** in the otherwise unchanged first sentence. This is not because every effect-based metonym is prohibited, because smooth English always wins, or because A allegedly commanded this word. I choose it because the sentence's particular burden is the same ten thousand spirits' exhaustion after one revolution. P14 already places those spirits beneath and driving the huge wheel; P15 counts its first turn; P17 has the same demonstrative/count, inability to drive a second, and explicit later enormous wheel; P18 completes the next revolution. P11's three-into-one and P13's lifetime-unique wheel strengthen that object continuity. They do **not** prove that the written乱 is an error.

The previous combination made disorder the English action's patient even while intending a metonym for this wheel. P9's disturbance of stellar courses supplies a real possible association, but there it is the wheel's effect. The new text keeps the already established patient rather than making the disturbance its presenting quality. I accept that this loses the visible disorder component from the running English. The replacement is consequently an **interpretive contextual reading**, not a literal equivalent of转乱 and not a correction to the Chinese. The actual source form remains printed and unresolved in the mandatory note.

The revised note no longer sets up my earlier wording as 'retaining' the source against all other routes as 'silently replacing' it. Both routes interpret. It now identifies the actual two-character form, distinguishes乱 from轮, explicitly names the contextual reading and its evidence, and states that the Chinese is unchanged. The gloss 'disorder' describes the displayed graph, not a claim that转乱 is a settled lexical compound with that dictionary meaning. I do not assert authorial intention, a proved typo, an alternative textual witness or an approved source amendment.

This strategy has a real loss: a reader of the paragraph alone encounters a resolved wheel-reference, and only a reader of the note sees the unusual written surface. The note also interrupts the battle's pace. Those costs are not erased by declaring the note mandatory; I judge them preferable here to putting a comparatively definite new disorder-image into the narrated action. The complete joint, not the body alone or a detached note, is submitted for independent C2/A2.

### Genuine competing options remain

- **Keep whirling turmoil with a more candid note:** it can refer metonymically to this same wheel/action, not necessarily a second thing. That is the strongest defense of P1. But a better disclaimer would still leave a positive turmoil-quality in the actual patient; for this exhaustion sentence I no longer choose that gain/loss balance.
- **Use a pronoun ('driving it'):** it can preserve continuity without spelling wheel here. Yet the pronoun still selects the same referent, hides the source difficulty from running prose just as much, and makes the detached clause less direct. It is not a neutral way to avoid responsibility for interpretation.
- **Turning chaos / turning disorder:** these keep graph-level components visible but can impose either a cosmic substance or a less intelligible object. Their awkwardness alone does not make them more faithful to the uncertainty.
- **Zhuanluan:** it exposes rather than interprets the unresolved form, at the cost of creating an apparent new technical name in a plain account of exhausted effort. It remains possible in principle, not forbidden by this decision, but I do not choose it here.
- **Wheel with no source note:** it best preserves pace but conceals the unresolved graph. That is not the submitted combination. Conversely, the mere existence of any note would not make any body wording acceptable.

## 3. What stays unchanged, and why that is not a split acceptance

Every English character after the replaced noun phrase is unchanged: the ten-thousand count, completed first turn, inability to perform the second, all Inner Realm cultivators stepping back and sitting, even Mu Bingmei, immediate departure of their original spirits, joining those beneath the enormous wheel, the starry-sky replacement, cooperation and renewed motion. 'Those' retains its actual P14 antecedent; no new roster is invented to harmonize all with the earlier ten thousand, and nobody's spirit is newly declared permanently sacrificed.

The closing **this Dharma-wheel, as though it were fate itself** is unchanged. I inherit the actual A's limited support for this cultural correspondence and comparison, not a fresh whole法轮 name-root or an accepted P2 in advance. Its Dharma specificity, possible stronger Buddhist association than everyday法, alternative Wheel of the Law, the source's additional Daoist background and this scene's non-doctrinal mechanism all remain real. Religious-source imagery need not imply identical institutional affiliation, doctrine or ceremony; no moral justification of the killing, wheel geometry or direct historical author-borrowing is supplied. The note's complete cultural/fate tail is byte-identical. 'Adapted here' continues to describe this literary use, not a proved history of borrowing.

'As though' remains a comparison. The parenthetical can also color the driving as though it were driving fate itself, an actual rhetorical cost already considered by A; it does not establish an independent Fate power or ability to control future events. I do not remove it merely to make the returned first clause easier to pass.

Three different **current** naming layers retain their actual prior limits rather than being homogenized: FORMATIONS item35/NOM1256 and the complete formation A `data/nomenclature/batches/attempts/M3-formations-20261007-complete/adjudication.md` (01CE8576A62D41E95F68BF9F03F5569953EA4D51F8DEA6555709AE644BAC0309) govern the complete union and its Truth and Falsehood wording, not each physical wheel or the new Dharma image; ABILITIES item34/NOM1152/current full item and its actual C line41 govern **intangible Origins** as an abstract-understanding class, with the source's present **three**, not a singular cosmic Void Origin or imported older sixth-Origin prediction; OTHER item93/NOM2598/current full item and complete A (88BE5C33E5D969608D411F2DAE71A19CBFC3ECAA7BCBF1190AE13BF646FA4375) govern **Origin(s) of truth and illusion**, not a forced change to the complete formation name and not old essence reinstated. Exact current item-file locks, necessary original selection and my actual previous reading times are retained in the locked P's 'Existing roots actually consumed' section. I inherit those genuine reads; no new all-table read or reopened old root is claimed.

The approved Emptiness-Mystery, names, places, original spirit and other unchanged chapter interfaces remain as before. P16/P23在没有 are not new cases here. No new external research is necessary for this response; the original actual MOE/Met evidence and its bounded professional correspondence remain the sole cultural attachment, with C/A's independent reading retained under their own identities.

## 4. Unique complete P17 successor joint

Source `SU-001650-P0017`, line101296, {lock(zh.encode())}; patch_ids[]. Full original source, including actual转乱, unchanged:

```text
{zh}
```

**Complete P2 English: {lock(ne.encode())}**. The initial phrase is the sole changed English span; the rest is not independently installable apart from this whole successor.

```text
{ne}
```

**Complete P2 mandatory note: {lock(nn.encode())}**. No truncated note or optional-note substitute is proposed.

```text
{nn}
```

The complete body and complete note must travel together with this P2 and its actual C2/A2. Neither the old A's support for the tail nor native QA settles this new joint.

## 5. Exact replacement and reversible candidate proof

The frozen P1 file, original research, original `SU-001650.working.json`, original whole38 English files and original QA are all preserved. Only a separately named scratch `SU-001650.P2-working.json` is produced. It is a whole-unit candidate for later intake, **not currently installable**, not a new approved full chapter. No new persistent whole-chain mirror is proposed; the complete joint is in this formal-target P2.

|Object|Before|After|
|---|---|---|
|Whole unit JSON|{lock(oldraw)}|{lock(raw)}|
|P17 `/segments/16/en`|{lock(oe.encode())}|{lock(ne.encode())}|
|P17 `/segments/16/notes`|{lock(on.encode())}|{lock(nn.encode())}|

Raw reproducibility: in the original complete JSON bytes, replace **exactly once** the UTF-8 JSON string value `json.dumps(old_en, ensure_ascii=False)` by `json.dumps(new_en, ensure_ascii=False)`, then the full old note string by the full new note string using the same encoding. These old/new full strings are uniquely identified by the hashes above and retained in locked P1/P2. The first operation's actual prose delta is `driving the whirling turmoil` → `driving the wheel`. The note operation replaces the first two old sentences with the first two new sentences; the complete tail beginning `Dharma-wheel corresponds` is byte-identical. Both old string values occur once. Reversing exactly those two complete string replacements reconstructs the original whole JSON **byte for byte** and its original lock.

The recursive JSON diff is exactly `['/segments/16/en', '/segments/16/notes']`. The entire other37 segments, all source/target IDs and anchors, title, status, source hash, source metadata and **unit.notes** remain unchanged; the source corpus is not written. Every other segment's notes key remains absent. This assertion concerns this new P2 candidate only, not an unfounded claim about every historical change in this project.

Separate native `validate_translation_units(..., validation_only=True)` against the same native38 source paragraphs has passed, title translated,38/38 represented, errors[]/warnings[]. Separate scratch QA `qa-SU1650-P2.json`: **{lock(qb)}**. It preserves the original QA file and does not grant literary clearance. The resulting whole-unit bytes are prepared solely for eventual exact combination after independent C2/A2.

## 6. Next real boundary

Root placement of this exact P2 into the proposed producer domain is pending; I must personally cmp it before freezing its domain identity. Actual distinct C2 and A2 then read the complete new paragraph and whole note, this response and the effective locked predecessor chain. The narrow question is whether the new contextual patient plus candid source note sufficiently resolves A-R1, while retaining the actual culture/comparison/action/root limits—not whether any appearance of wheel is automatically approved.

The local hold remains **SU1650 P17 joint** pending that disposition. All original38 full self-checks remain valid and need not be repeated. SU1651 is a separate pending chain, not amended or pre-decided here. M5 only; no formal install, M6/PROJECT acceptance, new scope, helpers or Chinese correction. There is no denied or uncertain tool action; the remaining dependency is the actual independent literary chain and root's sole formal outlet.
'''
(s/'1650-wheel-interface-P2.md').write_text(text)
print('P2',lock(text.encode()))
print('EN',lock(ne.encode()),'NOTE',lock(nn.encode()),'UNIT',lock(raw),'QA',lock(qb))
print('DIFF',changes,'reverse_raw_equal',rev==oldraw)
print('\nNEW COMPLETE EN\n'+ne+'\n\nNEW COMPLETE NOTE\n'+nn)
