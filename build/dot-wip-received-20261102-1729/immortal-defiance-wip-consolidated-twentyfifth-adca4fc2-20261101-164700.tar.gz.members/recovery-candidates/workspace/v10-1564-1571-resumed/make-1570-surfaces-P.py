from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parent;h=lambda s:hashlib.sha256(s).hexdigest().upper();ss=json.loads((b/'SU-001570-source.json').read_text());en=(b/'SU-001570-en.txt').read_text().strip().split('\n\n');ns={3:'The source has zai qi shouzhong (再起手中), an irregular phrase that includes “again” and “rise.” The translation follows the raised-hand action into the bottle’s appearance in that hand; it does not establish 在其手中 as a corrected reading or assert a second appearance.',39:'The source writes zai (再, “again”). The translation takes this as continuation of the throw just described, rather than a distinct second throw; a repeated action remains a possible reading. No correction of the Chinese to 在 is established.'}
s='''# SU1570 P3/P39 — two source-surface choices, original P

Actual producer `/root/resume_1331_1338_drafts`, 2026-10-31 17:16 UTC. Intended original domain `data/editorial/m5/local-20261031/v10-1564-1571/local-issues/producer/1570-two-source-surfaces-P.md`. Root alone places this candidate before my personal byte confirmation/freeze. Different C and A must examine the full joint carrier/note for each object. The separate frozenP5 Zero Burial name is not decided here.

Source unit critical SHA256 `A08893ED315C46E5E2C438C92CC5494116BFA0F95B9CECAD1BBAD7032EB2B08D`, actual heading第1580章 激战. All57 source paragraphs were actually read, and the complete candidate had a full bilingual check17:15:21 followed by an independent continuous English reading17:15:42. This does not turn the source choices into accepted readings. OnlyP38 has an inherited source patch (duplicated纷纷 removal); the two objects below are unpatched. Their notes disclose loss but cannot excuse it automatically.
'''
for i in [3,39]:
 p=ss[i-1];e=en[i-1];n=ns[i];s+=f'''\n## Object {i}: {p['paragraph_id']}

Generated source_line {p['source_line']}; critical/diplomatic SHA256 `{p['critical_sha256']}`; patch_ids=[].

> {p['zh_critical'].strip()}

Complete English ({len(e.encode())} B / `{h(e.encode())}`):

> {e}

Complete **mandatory** segment note ({len(n.encode())} B / `{h(n.encode())}`):

> {n}
'''
s+='''
## P3 — actual syntax, repetition competitor and admitted loss

The source's first half explicitly raises the old man's right hand and sweeps it forward. P4 then refers to the bottle, describes it full of earth, and has him crush it. These are positive local supports for the bottle's appearance **in his hand**, not merely an absence of some other action. The written末部再起手中 does not form the ordinary locative在其手中, but that phonetic/graphic proximity alone is not proof of a correction, and I do not alter the Chinese. 起 is also linked to the explicitly raised hand; the carrier retains that actual raising without claiming the disputed末部 literally reads其.

The choice drops the repeated-event force of再 in the last clause. A fully literal continuation, “a round bottle appeared again in his raised hand,” is a real competitor: an unmentioned earlier appearance could exist, and the paragraph's immediate first presentation does not prove it impossible. Another reading could connect再起 to another lifting motion before the appearance; that preserves written rise/again but imposes an additional gesture not otherwise specified. Sound-preserving `zai qi` in the English body would preserve an undecided phrase but leave an action-and-location hole in a fast combat sentence. It is not an automatic fidelity advantage.

My selected carrier follows the explicit raised-hand/then-bottle/crushed-bottle sequence and makes a single present appearance. This is a local interpretive simplification, not a certified recovery of the author's text, and it genuinely loses potential repetition/additional rising. The bottle's round shape is retained; the new source choice does not decide glass, jade, neck shape or manufacture. The note records both anomalous words and the specific proposed locative reading without telling readers that a patch was accepted. A reviewer can still prefer the repeated appearance or a more visibly unresolved presentation; truthful disclosure alone cannot make the selected loss acceptable.

## P39 — one throw in progress versus another throw

Necessary preceding whole source P38 (after the actual duplicate-word patch):

> 那三人纷纷面色一变，喷出鲜血中身子在这大力下纷纷退后，在他们的目中，那巨大的古神身子急速消散，先是双腿，而后是身体，在瞬息间，便只剩下了其右手，这古神右手一把抓住王林，向着下方水面，直接抛去。

Necessary following whole source P40:

> 王林眼中露出悲哀，他嘴角留下鲜血，其身体外弥漫了古神气息，砰的一声落在了下方的水面上，整个人沉入进了水底。

P38 expressly has the sole surviving right hand grasp and throw Wang Lin downward. P39 ends that hand; P40 follows Wang Lin to impact/submersion. This supplies positive event continuity for “As it threw him,” with the disappearance **during**, not before or after, the throwing. The English's it/him resolves the same explicit hand/Wang Lin agents; it does not move the vanishing to Wang Lin.

Yet source再 normally permits “again.” “As it threw him again, the right hand vanished” is a real viable rival at the sentence surface, potentially a repeated throwing impulse or a second movement. A prior throw and a continued/renewed force need not require a narratively described re-grasp; I cannot rule it out by physical intuition. “In a further throw” would preserve that repeat but also make an additional event more salient. The accepted choice sought here does **not** preserve an overtagain and must be judged with that cost. It favors a recap of the previously described throw, supported by the immediate action chain, rather than inventing the geometry or duration of another throw. This is not a Chinese在/再 correction and does not assert the author could only have intended在.

The mandatory note keeps the written再 and the surviving repeated-action interpretation visible. The earlier P38 source patch handles only duplicate纷纷; it grants no permission to repair P39, and neither the old hand-motion case1540 nor the arrow case1566 is a preauthorization for this different local event.

## Scope and independent judgment sought

Accept, reject or narrow each complete English/whole-note pair separately. No unnamed connective-only token can be deemed accepted without its full carrier. Other whole-unit choices, the frozenP5 name, commands P13–15, and later1571 are not signed by this dossier. No new external historical/cultural conclusion is necessary for these local Chinese action clauses; no external edition or silently reconstructed Chinese witness was used. No source patch, formal translation, status, ID or Git write has been made by this P. Full57-paragraph self-checks remain valid for unaffected prose while these two exact choices await actual independent C/A.
'''
f=b/'1570-two-source-surfaces-P.md';assert not f.exists();f.write_text(s);p=b/'segment-notes.json';d=json.loads(p.read_text());d.setdefault('1570',{}).update({str(k):v for k,v in ns.items()});p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print(f.name,len(f.read_bytes()),h(f.read_bytes()))
