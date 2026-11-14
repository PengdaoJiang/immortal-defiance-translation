from pathlib import Path
import hashlib,json
p=Path(__file__).resolve().parent; h=lambda s:hashlib.sha256(s.encode()).hexdigest().upper()
f=p/'1566-arrow-surfaces-P2.md';assert not f.exists()
textpath=p/'SU-001566-en.txt';oldbytes=textpath.read_bytes();ens=textpath.read_text().strip().split('\n\n');old=ens[22];oldspan='and sped toward infinity through the starry sky, sending out ripple after ripple.';newspan='and became layer upon layer of ripples racing through the starry sky toward infinity.';assert old.count(oldspan)==1;new=old.replace(oldspan,newspan);assert h(old)=='BC5C45ECC98A556F4B5D375BBC58A9A33B6352BC267181F32E448D291E9CE4C5';assert h(new)=='7F6D1F7A791A08C5136AB83CD1CC45A85C3AC259CC6DE999401BF67617C4B6C0'
ns=json.loads((p/'segment-notes.json').read_text());note=ns['1566']['23'];assert h(note)=='51CD68EFC5AFD25D3E5A48D9C73BD9C572D6479628EBF79FEDD78E16812A2D75';zs=json.loads((p/'SU-001566-source.json').read_text());z=zs[22]
md=f'''# SU1566 P23 — P2: the arrow becomes ripples, not merely their emitter

Actual continuing producer `/root/resume_1331_1338_drafts`, 2026-10-31 17:44–17:46 UTC. Intended formal original `data/editorial/m5/local-20261031/v10-1564-1571/local-issues/producer/1566-arrow-surfaces-P2.md`. Root alone writes the formal domain. This candidate requires placement and my own domain cmp/freeze before C2/A. It is one entire new P23 carrier plus its entire unchanged mandatory note, not an accepted full chapter. The original P/C/A remain byte-for-byte intact.

## Actual complete reading and response to the real disagreement

I have now actually read the complete formal original P (13254 B / `AC069DC42900BA9DC3F1C29182300AC631BBDAF14E17EC0559D1D35C76538C6C`), independent C (23700 B / `AC59911D1EEE77A90129E2491C305F2B5D3110D2929048FABC612089DEC731FE`) and independent A (26625 B / `C415C6E7A634046310E63A10701CC1AC0D2FCA353877A0067FB32E9A392C682B`) at17:44. Formal paths share this batch's `local-issues/`: `producer/1566-arrow-surfaces-P.md`, `counter-review/1566-arrow-surfaces-C.md`, `adjudication/1566-arrow-surfaces-A.md`. Independent C is `/root/review_1416_1420_surfaces`; independent A is `/root/adjudicate_1401_1402_surfaces`. I do not transfer their reading or judgments to my authorship.

**I accept A's substantive narrow return.** My original `sending out ripple after ripple` turns the written becoming/form relation into an emitted-effect relation. The same arrow's continued identity and onward travel do not sufficiently justify losing the image of the arrow or its passage becoming ripples. In particular, later references to an arrow cannot rule out temporary transformation or a wave-like visual form. My original contrast with the artifact permanently ceasing to exist set up too narrow a choice. I withdraw that rationale as a sufficient defense of the actual old clause.

C did not ignore this difference: it explicitly acknowledged the loss and the real alternatives, but accepted the visual expansion. A independently found that support insufficient. This genuine C/A disagreement is preserved; I do not rewrite the old C as having already demanded this successor or claim three-way agreement before its actual review. A did not require permanent material transmutation, a new technique, or a changed eye interpretation. My response is a real change to the English image, not a note attached to the old sending relation.

## Exact source and complete new joint payload

`SU-001566-P0023`, source_line96374, critical/diplomatic SHA256 `{z['critical_sha256']}`, patch_ids=[]; unit critical `12926DE7623E580D0FBDECA27FDC1C22FF555709573D2AFCF687E5F990CA276F`. The generated source remains:

> {z['zh_critical'].strip()}

Entire **new English**, {len(new.encode())} B / `{h(new)}`:

> {new}

Entire **unchanged mandatory note**, {len(note.encode())} B / `{h(note)}`:

> {note}

The retained source originals are `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`, and manifest `data/source/history/source-units-8E0A7047DCB2.jsonl`,1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`. This return uses the already extracted and current-chain-verified same generated records, not another Chinese witness or a new full-corpus claim.

## Exact span and its literary effect

Only the final clause changes. The first three sentences and the fourth sentence through `the Ancient God graveyard, ` are exact old bytes. Old complete English375 B / `{h(old)}` remains in frozen original P. The single replacement is:

- old: `{oldspan}`
- new: `{newspan}`

The subject remains **It**, the same Li Guang arrow that shoots out the eye and carries it beyond the graveyard. **became** now presents a change into the rippling form rather than the generation of ripples beside or behind an unchanged visible projectile. **layer upon layer** gives 层层 a repeated layered form, while **racing through the starry sky toward infinity** keeps the outward, rapid and open-ended movement. The scene is not paused into a static pile of waves. The new phrase does not leave an unnamed separate emitter or say that the eye itself became several ripples.

There are real costs. Became is more explicit than a merely adverbial “rippled onward” about the change in presentation, and an English reader may imagine temporary material transformation rather than a visual motion-image. The Chinese 化作 already gives positive support for becoming, but it does not settle those physical mechanisms. I accept that openness instead of explaining it away. I do not add literally, permanently, dissolved, reverted, solid shaft, portal, or a later restoration event. Continued reference as an arrow in P24–29 remains compatible with the same object's changing appearance or temporary form; the new wording does not promise that it never again looks like an arrow. That compatibility is a limit on overinterpretation, not a claim that later continuity proves a specific mechanism.

The source first places the becoming 在这星空中 and then states 直奔无尽; the English folds the location and direction into the participle racing. It preserves the rippling arrow travelling in the starry sky, but does not separately mark the exact instant or coordinate where the change begins. Layer upon layer foregrounds layering more than the old ripple-after-ripple's succession; it does not assert a counted set or stationary concentric circles. Infinity retains the original paragraph's open cosmic reach and its admitted mathematical association, not a completed traversal of infinite distance or a new destination. The change does not turn the conjectural picture into externally certified history.

## Real competing routes remain

- **Racing onward in layers of ripples / rippled through space** would keep motion and wavelike form with less suggestion of a material transformation. It also weakens the explicit transition conveyed by 化作, and a terse rippled can reduce 层层 to a manner of travel. These are viable literary competitors, not disallowed English.
- **Took the form of layers of ripples** could keep a form relation while avoiding some force of became. It risks sounding more static or repetitive after No Immortals took the form of the body in this same paragraph. That is a stylistic tradeoff, not a claim that the source itself bans repeating 化作, which it actually does.
- **Turned into a succession of ripples** retains transformation strongly but focuses succession rather than layering, and may similarly invite a concrete metamorphosis mechanism. It is not equivalent to saying that the arrow is permanently destroyed.
- **Seemed to become / its trail became ripples** could clarify a visual reading, but adds a local appearance hedge or a separate trail subject that the source does not explicitly supply. The surrounding mental-picture frame already limits knowledge; I do not add a second local qualifier merely to make the physics less strange.
- The old **sending out** is genuine fluent spatial-effect imagery and C independently found its loss tolerable. I now accept A's contrary judgment for this complete object: that advantage does not replace the source's becoming picture. Honest disclosure of 左右 in a different note cannot supply the missing relation.

## Unchanged interfaces, note and bounded local check

P23's left-eye reading and whole310 B note retain their actual positive chain and genuine losses, not automatic acceptance from a bare noun. The immediately preceding left eye, P13's carried left eye, and P26's eye falling from the arrow support the chosen referent. Attendants or the person's left/right surroundings remain possible; no unnamed people are declared nonexistent and no written 左右 is silently patched into 左眼. The note still exposes that choice, its P13/P26 near-forward reference and the attendant/directional loss. It does not explain the new ripples, excuse an unsupported picture or claim Chinese emendation. No extra reader note is proposed for the more source-explicit becoming relation.

The first three sentences retain the memory-picture setting, Yemo's hand motion, No Immortals taking that Daogu body's form, simultaneous slaughter and Li Guang's approaching arrow. The old whole-carrier limits remain: the body is the art's manifestation, not a new clone; the arrow's victim is not Li Guang; Ancient God graveyard is the actual descriptive location rather than an invented renamed proper place; carried out is less explosive than 冲出, and the motion elsewhere carries some of that speed. This P2 does not newly authorize the already stable name roots or remove any existing mandatory note.

At17:44:53 I actually reread the local full source/English sequence P22–29 and P52, with the proposed new P23 in position. P22 assembles mental images; P24 continues this huge arrow, P25 has onward penetration, P26 the uncertain Inner/Outer Realm eye loss, P27–29 its diminished remaining force and eventual lodgment. P52 preserves Wang Lin's uncertainty. No change is needed to those surrounding English paragraphs for the new visual relation, and they are not re-submitted for independent acceptance here. All other56 paragraph strings remain unchanged in the held whole-unit candidate; the original full57 bilingual and distinct continuous-English self-checks remain valid, not repeated.

**P13 is separately already accepted by the actual A:** the209 B whole English `FB20274FE9BB86932EA89D7A492D1E76CC5016FB206E24A56FEE88F56FF28C74` plus431 B whole mandatory note `9E049364FE9C1430BCE01EE4ED83F4D17AF1BCE7C7551B3AB886D1440F0D35A1` stay unchanged. Its comparison/entry/then costs and complete No Immortals name-limit suffix survive. It is not held again by this new clause, but its acceptance does not release the full57-paragraph unit while P23's new joint object awaits actual C2/A.

No Chinese correction, formal project write, old English edition, new external research proposition, helper or M6/M7 work occurs. Root may place this exact candidate; my personal domain cmp/freeze and then the genuine independent narrow successor review are still required. The A's illustrative alternatives are not mistaken for approval of the actual379 B new English above.
'''
f.write_text(md)
backup=p/'SU-001566-en-before-ripple-P2.txt';assert not backup.exists();backup.write_bytes(oldbytes);assert oldbytes.count(oldspan.encode())==1;newbytes=oldbytes.replace(oldspan.encode(),newspan.encode());textpath.write_bytes(newbytes);assert textpath.read_text().strip().split('\n\n')[22]==new
proof={'producer_task_id':'/root/resume_1331_1338_drafts','source_paragraph_id':'SU-001566-P0023','old_carrier_sha256':h(old),'new_carrier_sha256':h(new),'old_span':oldspan,'new_span':newspan,'unchanged_note_sha256':h(note),'other_56_english_paragraphs_unchanged':True,'old_whole_text_sha256':hashlib.sha256(oldbytes).hexdigest().upper(),'new_whole_text_sha256':hashlib.sha256(newbytes).hexdigest().upper(),'state':'held new P2 candidate; not A or full draft delivery'}
assert [v for i,v in enumerate(ens) if i!=22]==[v for i,v in enumerate(newbytes.decode().strip().split('\n\n')) if i!=22];(p/'1566-P2-exact-span.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
for name in [f.name,textpath.name,'1566-P2-exact-span.json']:
 b=(p/name).read_bytes();print(name,len(b),hashlib.sha256(b).hexdigest().upper())
