from pathlib import Path
import json,hashlib
R=Path('.');S=Path('[historical staging path omitted]');old=S/'SU1464-working.json';d=json.loads(old.read_text());assert d['segments'][5]['en'].startswith('More than half his black robe tore away,');d['segments'][5]['en']=d['segments'][5]['en'].replace('tore away,','tore open,',1);d['segments'][5]['notes']='The source has the compressed phrase 卷中其身子 (“whirl/roll,” “in,” “his body”) after the robe tears. The English presents the torn robe swirling around the retreating body. A reading that places the whirling primarily on his body, rather than the cloth, remains possible. The extent of the tearing does not specify whether the damaged cloth remained attached; the source wording is not corrected.'
new=S/'SU1464-robe-revised-working.json';new.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');original=json.loads(old.read_text());assert {k:v for k,v in d.items() if k!='segments'}=={k:v for k,v in original.items() if k!='segments'}
for i,(a,b) in enumerate(zip(original['segments'],d['segments'])):
 if i!=5:assert a==b
 else:assert {k:v for k,v in a.items() if k not in ('en','notes')}=={k:v for k,v in b.items() if k not in ('en','notes')}
z={}
for l in (R/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl').open():
 x=json.loads(l)
 if x['source_unit_id']=='SU-001464' and x['ordinal'] in (4,5,6,7,17):z[x['ordinal']]=x
out='''# SU1464 P6 — unique original-producer P2, tearing without added detachment

Actual original producer `/root/resume_1307_1314_drafts`,2026-10-31 06:55 UTC. Proposed formal path `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/producer/1464-three-surfaces-P2.md`. Root alone places exact bytes; this producer personally confirms/freezes before real C2/A. Only P6 complete en/entire note is superseded. Original P1 and working remain unchanged. P14/P25 complete bodies and full notes remain exact P1 objects, with C support but no assumed A acceptance.

## Actual complete C consumed and responsible response

Complete domain C personally read06:54:03: `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/counter-review/1464-three-surfaces-C.md`,16554 B / `DB5B227A16F050402AAF64E42E164FDDE8F516BBB48EFB80EEA0EDE09B959B6C`, actual C `/root/review_1416_1420_surfaces`. Its real disagreement is retained. Frozen P1 is `local-issues/producer/1464-three-surfaces-P.md` under the same batch,17417 B / `434D1A400EF30D427AE266375AE359B04279FFA1351F2BEA548CAFDF5ECB23F7`.

I agree with C's distinction between the robe's extent of damage and detachment of that cloth. My **tore away** gave the first clause's more-than-half robe a result of tearing free, and the following swirling could reinforce that separate flying-cloth picture. The source **撕开大半** establishes a large amount ripped open, not that the greater part has necessarily torn away from his body or the remaining robe. Such detachment is possible under this violent blow, but a robe still hanging and swirling around him is equally coherent. The preceding injury does not determine which. P1's note explained 卷中 but did not justify this additional result; disclosure of one interpretation cannot cover every nearby addition.

I choose **tore open**. It keeps the actual damage and extent without selecting whether the torn cloth remains attached or comes free. This is a positive fidelity repair, not a new claim that none of the robe could have detached. **Was torn over much of its surface** would be broader but loses the explicit more-than-half extent and the opening force of 开. **More than half was torn off** would retain the unsupported stronger result. **His robe was badly torn** is fluent but suppresses the source's scale. The chosen same-length predicate lets the combat remain swift while preserving the distinction C identified.

The complete revised note still owns the actual 卷中 interpretation: cloth swirls around the retreating body, while the body itself whirling remains a real alternative. It now additionally states that the extent of tearing does not decide whether the cloth stayed attached. This does not ask the note to authorize tore away; that commitment has been removed from the body. Nor does it select a new wrapping-tight or entanglement mechanism. C's support for the cloth-centered reading, the Ruling Venerable's rhetorical 一代, the source's humiliating dog image, and the rest of the paragraph remains inherited for A's actual judgment.

## Exact complete successor

Anchor SU-001464-P0006, critical SHA `98828A473BDBDA4DA668F8869542BD0EB07A892C8A495B1855366A286BC907D0`. Generated source `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`. Actual chapter1474,主动 / Taking the Initiative,41 paragraphs; unit critical `F7D10F0AEAF8E1EE8A799880CBBC6143A83871D69DDCA80F02687A96698F1793`. No source or patch changed.

Complete Chinese:

'''+z[6]['zh_critical'].strip()+'\n\nComplete replacement en:\n\n'+d['segments'][5]['en']+'\n\nEntire replacement mandatory segment.notes:\n\n'+d['segments'][5]['notes']+'''

The note's old cloth/body competition is substantive, not cosmetic. The body's shaking, retreat and damaged legs give the bodily-whirl reading real contextual possibility; I do not call it biologically impossible. The selected clause instead carries the robe subject through the compressed phrase. The new tearing predicate leaves both attached and detached damaged-cloth possibilities open; neither result is falsely established as the only literal meaning. The large extent remains more than half, not an invented percentage or a total loss of clothing. The man is still fleeing alive, not disintegrated or killed.

## Necessary complete local Chinese, reread06:54:17
'''
for n in (4,5,7,17):out+=f'\nSU-001464-P{n:04d}: {z[n]["zh_critical"].strip()}\n'
out+='''
## Preserved complete scope and exact differential

The actual existing name roots remain unchanged: Ruling Venerable, the Primordial Starfield, Draw the Moon from the Well. Their precise current originals and applicable actual constructions remain those already actually read and recorded in P1/C; this revision does not claim a new whole-package reading. The adjective great is the source's rhetorical contrast, not First Ruling Venerable or a new registered title. The narration identifies the prior caster without becoming Wang's direct spoken insult; stray dog does not turn the man into an animal or invent a beating by an owner. No other clause is rewritten for stylistic preference.

Only P6.en **tore away → tore open** and the complete P6 note change in the separate proposed working successor. All other40 paragraphs, their note states, all source anchors and top-level fields are mechanically identical. In particular P14's omission of a separate 地方 modifier and P25's explicit omission of dangling 修为 keep their already submitted full notes and actual losses; no opportunistic repair or acceptance claim is made for them. The whole41-paragraph author checks remain inherited. The new complete P6 and whole note are locally read against source and in English after assembly, not described as a new whole-chapter pass.

Original P1/C and this response retain the real return. Root placement and producer confirmation precede real C2; distinct A must decide the full effective combination. No global 撕开 rule, Chinese correction, English edition, formal unit installation, V10 or M6/M7.
'''
out+=f'\nOriginal working14643 B / `7688FC127081E00DF3C650CAA349D8C7A9FB927FA0DD359219EA4904667A037C` is preserved. Separate proposed `{new.name}`:{len(new.read_bytes())} B / `{hashlib.sha256(new.read_bytes()).hexdigest().upper()}`. The accepted final combination will be locked in the actual production record after A.\n'
q=S/'1464-three-surfaces-P2.md';q.write_text(out)
print(z[6]['zh_critical']);print(d['segments'][5]['en']);print(d['segments'][5]['notes'])
for f in (q,new):print(f.name,len(f.read_bytes()),hashlib.sha256(f.read_bytes()).hexdigest().upper())
