import json,hashlib
from pathlib import Path
s=Path('[historical staging path omitted]');w=s/'SU1461-working.json';a=json.loads(w.read_text());note='The source uses 做 (“do/make”) three times in this challenge about the chair, rather than 坐 (“sit”). The English takes occupying the seat as the intended action, following the struggle to remain seated and the preceding comparison with Tuosen sitting there. A broader “do it” or chair-making reading remains possible at 做; no Chinese graph is corrected.';a['segments'][46]['notes']=note;w.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n');rs={int(o['paragraph_id'][-4:]):o for l in Path('data/source/history/paragraphs-BFB1F7BD9B4C.jsonl').open() if (o:=json.loads(l))['source_unit_id']=='SU-001461'};z=rs[47]
t=f'''# SU1461 P47 — complete chair challenge and source 做, producer P

Actual producer `/root/resume_1307_1314_drafts`; 2026-10-31 05:43 UTC. Proposed formal path `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/producer/1461-chair-surface-P.md`. Root places original bytes, then this producer confirms formal-domain exact bytes before C/A. This is one complete en carrier and one entire mandatory note, not a new Daogu Yemo name or a Chinese emendation. All60 paragraphs and both full author checks are already completed; only this actual local source interpretation awaits independent C/A. No other chapter is held.

## Exact inputs and scope

Generated Chinese `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`; all SU1461 P1–60 personally read05:38:19. Complete draft05:41:18, complete paired bilingual pass05:41:50, independent continuous-English pass05:42:56; this whole carrier/note locally read after adding the note. Metadata `data/source/history/source-units-8E0A7047DCB2.jsonl`,1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`: actual chapter1471, repeated title传承 / Inheritance,60 paragraphs, unit critical `4A11195485B370D91FBAB7214400F4EB8B81F36D45BFE2F7DDCE1AE8751C3B3A6` placeholder checked below. No patch. The exact live generated metadata critical value below, not this scratch placeholder, is the source binding.

Existing actual PERSONS cultural-20261022 /75 NOM-001166 is Yemo, a whole Ancient name rather than a Han surname/given split. Full current M2, selection/design and item A were read in1459 and remain inherited: P3574418 B / `766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E`; A142149 B / `6F33D5AFAF8A067939CC9C4C269C37DE7B05FD85B8A9E2E0900120E27E67AFF9`; exact readers `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.reading.json` and matching `-adjudication/adjudication.json`.

Necessary retained original `data/nomenclature/batches/attempts/M3-persons-20261007-complete/current-decisions.md`, SHA `82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478`, personally read at explicit Git340d9c4e502b9ae3a60f0f9593f50b4d82941674, L46/L78 expressly gives **Daogu Yemo** for FORM-000098 and keeps lineage qualification outside the indivisible personal name. The source here actually writes that complete form. It does not become Yemo of the Daogu, a God-name substitute, the son of Yemo or a new name for Wang. This existing name is not being reselected. Nothing in it decides 做/坐.

## Exact complete joint object

SU-001461-P0047; paragraph critical SHA256 `{z['critical_sha256']}`.

Complete Chinese:

{z['zh_critical'].strip()}

Complete proposed en:

{a['segments'][46]['en']}

Entire mandatory segment.notes:

{note}

## Actual decision and real competitors

The topic is this particular chair, and Wang is physically trying to remain in it against its violent expulsion. P42 leaves only his upper body on the chair; P45 explicitly imagines Tuosen **坐在这里**, sitting here, and being killed by the force. P46 then places Wang under that same recoil, and P47 defies Daogu Yemo's exclusive occupancy. This makes sitting/occupying the chair a strong positive action reading, not merely choosing a more familiar graph that sounds like 做.

The source nevertheless writes **做**, not 坐, in all three places. **You could do it; why can’t I? I will do it!** is a real, fluent competitor. It preserves the broad doing and could let the scene supply remaining seated, claiming the inheritance, or resisting the chair. It does not necessarily lose the referent or become meaningless. Its cost here is less explicit repetition of the seat-action that the paragraph's opening chair-topic and preceding 坐 foreground; its gain is broader agency. My choice therefore narrows the action rather than pretending to retain every potential sense of 做.

**You could make this chair; why can’t I make it?** is another literal route, especially if 做 is linked to the chair as an object of manufacture. This fantasy could contain the creation of such a seat; I do not reject manufacture as impossible. But this immediate scene supplies no present attempt to construct, copy or finish one, while it repeatedly supplies continued sitting under expulsion. That is the local affirmative reason to prefer sit, not a global belief that 做 always means 坐 in unusual text.

The three English clauses are slightly varied rather than mechanically repeating sit three times: could sit in this chair, why can’t I (ellipsis of the same action), I will sit here. The ellipsis preserves Wang's self-name and contrast while keeping the challenge natural. I will expresses determination to persist despite already occupying the seat, not a new future arrival or an assertion that he has left it. Let me see how you stop me preserves the confrontational demand, not an already demonstrated inability of Yemo to stop him. Yemo's prior ability is not proof he is now dead, and Wang's rhetoric is not narrator-certified equal cultivation.

The entire note openly states the repeated 做 and the alternative sit character, then the local evidence and both broader-doing/manufacture possibilities. It is not a source patch or an annotation license for arbitrary substitution. I prefer the physically specific seat-defiance with that transparent cost. If C/A chooses otherwise, it must judge a complete replacement carrier/note, not leave a detached word option for root to assemble.

## Necessary complete local Chinese

'''
for n in [5,9,17,20,21,22,24,25,26,42,43,44,45,46,48,49,50,51,52,54]:t+=f"SU-001461-P{n:04d}: {rs[n]['zh_critical'].strip()}\n\n"
u=next(json.loads(l) for l in Path('data/source/history/source-units-8E0A7047DCB2.jsonl').open() if json.loads(l)['source_unit_id']=='SU-001461')
t=t.replace('`4A11195485B370D91FBAB7214400F4EB8B81F36D45BFE2F7DDCE1AE8751C3B3A6` placeholder checked below. No patch. The exact live generated metadata critical value below, not this scratch placeholder, is the source binding.',f"`{u['critical_sha256']}`. No patch; SU ordinal1461 is not the declared chapter number.")
t+='''## Stop boundary

Only P47 entire en plus its whole note are new local objects. The two written seventeenth-breath announcements and the source's both-hands action after Lingdong's left hand shattered remain in the ordinary prose unchanged; no new chronology, regrowth event or repaired numeral is invented. They are not used as pretexts to rewrite Chinese or delay unrelated chapters. No new external research, professional-origin claim, English edition, M6 or M7. Different real C and A must judge this single proposed interpretation after this same producer confirms root's exact domain placement.
'''
p=s/'1461-chair-surface-P.md';assert not p.exists();p.write_text(t)
for q in [w,p]:b=q.read_bytes();print(q.name,len(b),hashlib.sha256(b).hexdigest().upper())
print('LOCAL',a['segments'][46]['en']);print('NOTE',note)
