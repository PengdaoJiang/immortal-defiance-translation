from pathlib import Path
import hashlib,json
R=Path('.');S=Path('[historical staging path omitted]');D=R/'data/editorial/m5/local-20261030/v09-1459-1467/local-issues'
locks=[('producer/1467-two-local-objects-P.md',20537,'68B73893CE75747ACBB6FEC5A5C255855D4621C6D992B8B2C23F9973BEBEB1EB'),('counter-review/1467-two-local-objects-C.md',14073,'BD7A47FA3CEB723998D4D6EE6B5C539762C6C1B92048BE09ECB0052E684D8078'),('adjudication/1467-two-local-objects-A.md',18690,'80647E3215D85BE5008A019760F0F1A71FD095EA3F1BCAC33F996EAD9E175EBC')]
for f,n,h in locks:
 b=(D/f).read_bytes();assert len(b)==n and hashlib.sha256(b).hexdigest().upper()==h
p=(D/locks[0][0]).read_text();a=(D/locks[2][0]).read_text();j=json.loads((S/'SU1467-working.json').read_text());payload=''
for n in (2,56):
 sec=p.split(f'## P{n} complete',1)[1].split('\n## ',1)[0];en=sec.split('Complete proposed en:\n\n',1)[1].split('\n\n',1)[0]
 assert j['segments'][n-1]['en']==en
 asec=a.split(f'### SU-001467-P{n:04d}\n',1)[1].split('\n## ',1)[0]
 assert asec.split('**en**\n\n',1)[1].split('\n\n',1)[0]==en
 if n==2:
  nt=sec.split('Entire segment.notes:\n\n',1)[1].split('\n\n',1)[0];assert j['segments'][n-1]['notes']==nt
  assert asec.split('**mandatory segment.notes — 必须整条随正文**\n\n',1)[1].split('\n\n',1)[0]==nt
 else:nt='Absent: no segment note.';assert 'notes' not in j['segments'][n-1]
 payload+=f'\n### Accepted P{n}\n\n{en}\n\nEntire note / exact absence:\n\n{nt}\n'
assert len(j['segments'])==56 and [i+1 for i,x in enumerate(j['segments']) if 'notes' in x]==[2]
for i,x in enumerate(j['segments'],1):assert x['target_segment_id']==f'SU-001467-T{i:04d}' and x['source_paragraph_ids']==[f'SU-001467-P{i:04d}'] and x['en'].strip()
b=(S/'SU1467-working.json').read_bytes();assert len(b)==18780 and hashlib.sha256(b).hexdigest().upper()=='A0696433410B1BE93E16C7C1EF8B555832A218B2E5D243D94DE7CE5C7971DCE6';(S/'SU1467.json').write_bytes(b)
header='''# SU1467 — complete M5 draft at the assigned V09 boundary

Actual producer `/root/resume_1307_1314_drafts`;2026-10-31 07:08 UTC. Proposed domain `data/editorial/m5/local-20261030/v09-1459-1467/production-SU1467.md`. Root alone places originals, allocates receipts, installs and commits. Complete56-paragraph draft ready after this production record's exact-domain author confirmation; no local hold remains in this unit. Status remains draft, not whole-unit/M5-final acceptance, M6 or M7. My assignment stops here at SU1467, not1468/V10.

## Exact complete final and real chapter

Final `SU1467.json`,18780 B / `A0696433410B1BE93E16C7C1EF8B555832A218B2E5D243D94DE7CE5C7971DCE6`, is byte-identical to preserved working JSON. A accepts the exact P2 whole English paragraph plus its entire mandatory note, and P56 whole utterance/action paragraph with explicitly no segment note. No final revision of any of the56 paragraphs or top-level fields was necessary. OnlyP2 has a note; all other55 paragraphs have none. All56 nonempty one-to-one source/target anchors checked. Root-only target `translation/en/units/SU-001467.json`; top-level notes points to this production record.

Stable SU-001467; actual declared1477 **第1477章 道古传承！** / **The Daogu Inheritance!**,56 paragraphs; unit critical `74FE7F7A00512011D2F16660C81F6D4089F077184756D377F6DEA4743666EC2F`. Generated Chinese `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`; metadata `data/source/history/source-units-8E0A7047DCB2.jsonl`,1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`. The SU number does not replace the actual source chapter number.

Actual patch boundary: empty unit-level patch_ids and unpatched P2/P56 do not mean every paragraph unpatched. P20 already consumes PATCH-GLOBAL-0001 一摸一样→一模一样, critical `81C3D8C7FE3598EBF5966665CE273AEE0DA6D669951141FB8C3C7AE317FDCE30`. I disclosed the earlier broad no-patch overstatement06:54:03/06:54:10. Originals remain unchanged; English already consumed generated critical, so no new source/prose change or hold follows. A's accurate statement about the two reviewed paragraphs and unit metadata is not broadened to all56 paragraph records.

## Actual author checks and exact consumption

Whole56 Chinese paragraphs read06:20:14; full draft and all paired bilingual paragraphs read06:22:27; independent continuous English read06:23:02. Before the English pass, ordinary P20 heartbeat/P25 heart versus vessels/P35 English smoothness/P44 boundless aura/P56 heart-and-soul changes and the exact current Ancient God's Domain restoration were completed. Two local full carriers and one entire new note read06:25:03. P personally domain-cmp-frozen06:29:00. Full effective C and A read07:07:13–07:07:18, not a replacement for or repeated claim of full56-paragraph author checks. Their complete accepted fields and exact note states were compared against P and the final working bytes during this assembly.

## Effective distinct local chain

All paths below under `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/`:

'''
for f,n,h in locks:header+=f'- `{f}`,{n} B / `{h}`.\n'
header+='''
Actual P `/root/resume_1307_1314_drafts`; C `/root/review_1416_1420_surfaces`; A `/root/adjudicate_1416_1420_surfaces`. Three distinct real task identities. C supports both objects and A independently accepts both unchanged. C/A read complete Chinese context but not the other54 English paragraphs; their local acceptance is not misreported as whole-unit acceptance.

## Accepted scope and preserved real alternatives

P2: peel away retains separation and the unfolding ground, without assigning 来 an additional approach toward a specified observer. Came sweeping out is a genuine fluent alternative and may introduce a narrative viewpoint rather than bodily motion toward a reader. A two-stage approach and dispersal is not logically excluded merely by later movement in all directions. The selected English avoids inventing a target but compresses the written directional possibility; the whole note must remain. It neither corrects Chinese into 剥离开来 nor licenses deleting all来. Seemed keeps the comparison/appearance; each ripple still contains countless vibrations, not one total tremor. Beneath Wang Lin's punch is the immediate fist-driven event, not a new underground container or reverse attack; under the force of his punch remains a more explicit causal competitor.

P56: a Daogu is a newly accepted local countable personal predicate in Wang Lin's own declaration, not an automatically approved derivative of Daogu Clan/lineage or the heading. The indefinite article does have classification force; it is bounded by this acquired-inheritance self-understanding. It does not establish birth membership, royal status, political naturalization, a new species, total completion of all inheritance, or renaming him Yemo. His earlier interruption of the inheritance and his actual body/star state remain intact. No longer qualifies the entire old identity an Ancient God who bears Tusi's inheritance; it is not a freestanding assertion that all Ancient God body/stars vanish.

The strongest alternative I now bear... the Daogu inheritance! has a real accepted construction and source support, but shifts the claim from what he is to what he has and lengthens the delayed revelation. Of the Daogu emphasizes affiliation, bare I am Daogu may sound like renaming, and member of the Daogu Clan would add a more definite communal relation. These alternatives are not false or permanently forbidden. A chooses the current complete speech/action balance here; it gives no rule for every bare道古. Explicitly no note is accepted because the speech and extraction already situate the claim and no graph reinterpretation is hidden; adding a later genealogy or editorial political disclaimer would intrude at the climactic pause.

The right hand remains on the corpse until he lifts it, touches his brow and pulls sharply; the following slow extraction is another phase, not an accidental contradiction to be smoothed away. The extracted object is Tusi's inherited memories obtained long ago in the Ancient God's Domain, not all Wang's life memories, his bodily heart, Tuosen himself, or a newly acquired second copy. Heart and soul remains the interior精神 referent, not substituted original spirit. Extraction is not destruction or erasure. The corpse's emerging stars do not certify its old personality revived. These limits belong to the complete carrier, not just the words a Daogu.

## Exact accepted joint objects
'''
whole='''
## Completed whole-unit literary checks

The fist/finger event is restated rather than turned into an invented extra blow. Borrowed spear power passes into divine sense and breaks through to the actual heart only now; memory onset, heartbeat synchrony and force are sequenced though narration overlaps the instant. The heart cracks; no stopped heartbeat is asserted. Tusi's phantom is destroyed and an enormous head replaces it, not an independently newborn full-bodied Yemo. P32's black blood is marked there, retaining留下 rather than silently changing it to流下. P3's claim that all remaining corpses shatter and the later continued presence of the held corpse are both source assertions, preserved without repairing their inventory.

All the platform breaks, most of the chair breaks, its armrests shatter and part of the back goes; the chair itself finally vanishes only after Wang leaves. The left finger withdraws and the sword slashes, while right-hand contact with the corpse continues untilP56. The spear splits longitudinally through its point, two halves pass to the sides and runes collapse. Tuosen is pierced front to back, knocked hundreds of zhang away and kneels; he is not declared dead. The eighth-star vortex is complete but the actual eighth star remains future. Conditional tens of thousands of years is not elapsed chronology. The corpse gains fifth/sixth Demon stars, not God stars. Wang protects memories of parents, beloved and home and leaves before total blindness and loss of half a life's memories. Slow extraction follows a quick pull; the final self-claim does not rename him Yemo. No later blood-sword name or royal genealogy is imported.

## Actual necessary roots and their inheritance limits

My additional exact root readings06:20:44–06:23:21 are recorded with original paths/locks and actual selections in the frozen P: ART64 blood-sword current revised owner, selected design/item A and original L89/93/97/116; ORG107/115 full meaning/selection/design/item A, original P L25/L46 and complete G06; PERSONS75 Yemo and original L46/L78; PLACES28 the Ancient God's Domain full current meaning/selection/design/item A. An intermediate broad print was truncated and not counted as full reading; the necessary narrow originals were actually reselected. Those valid reads are inherited, not represented as re-reading every additional root cited by A.

In particular `data/nomenclature/batches/attempts/M3-organizations-20261007-complete/producer-inherited.md`,103143 B / `9B3C3579AD8AE3705EFC3557B4469D5EFD66ABB9398F3FEAD26BDBAE4A239E23`, L46 explicitly supports he carries the Daogu inheritance and thus the heading's inheritance construction. Its L25 and complete G06 keep lineage, clan/people, bodily cultivation, polity and royalty apart. Those retained originals are consumed at the precise pinned Git340d9c4e502b9ae3a60f0f9593f50b4d82941674 as recorded in P and the new C/A, not at a resurrected build mirror. They do not themselves preapprove a Daogu, which now has this exact distinct local chain.

The current PLACES28 form is the Ancient God's Domain, not the rejected working Land of the Ancient God; it refers to the established space leading to Tusi's remains, not any generic Ancient God dwelling. Tusi remains a whole proper name distinct from Tuosen. Daogu Yemo is a known composite name, but no identification of Wang with that person is added. First Impairment, Divine Tremor, God-Destroying Spear and the Ancient Demon Dao component inherit actually used valid originals. The ordinary blood sword does not acquire its later proper name. The complete1466 invocation is a different actual local case and is not accepted by1467's two-object A.

## Boundary and reception

All nine assigned units1459–1467,527 paragraphs, have completed whole prose and both real author checks; that author-production fact is not a claim that every remaining independent local chain is closed or that all units have been formally installed. This unit's two local objects are closed, other units remain separately tracked by root. V09 contract `data/editorial/translation-volume-plan.tsv`,776 B / `120CCFB8E052CCB5846CFAEF8C3690E9F55B2EB89E135E7CE23B0A8BEDEF0944`, ends at SU1467. I do not independently begin SU1468 or extend intoV10. Root retains standard pipeline validation and atomic reception; no Chinese edits, new global nomenclature rule, formal write by the author, publication, M6 or M7.
'''
(S/'production-SU1467.md').write_text(header+payload+whole)
for f in (S/'SU1467.json',S/'production-SU1467.md'):print(f.name,len(f.read_bytes()),hashlib.sha256(f.read_bytes()).hexdigest().upper())
