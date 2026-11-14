from pathlib import Path
import json,hashlib
R=Path('.');S=Path('[historical staging path omitted]');D=R/'data/editorial/m5/local-20261030/v09-1459-1467/local-issues';locks=[('producer/1463-three-local-objects-P.md',19548,'2CF2EEB6FAA91FB431EF400734948FF253751013517213BC113DCE0D926D36A8'),('counter-review/1463-three-local-objects-C.md',11436,'6F64A0A4B563BD3EEBF2244FFD700802EABC7F991C71C1129715F2312680C412'),('producer/1463-three-local-objects-P2.md',8691,'81D03CB9EC4F554A96B900A57EB6B7AD115872B4B32949F6E72372B4680EEEF6'),('counter-review/1463-P46-P2-C.md',4117,'6AA0BBB7285F12F1D9D11064B2FCE47C150E1AAB40E2C5B198DC4893D125B4F3'),('adjudication/1463-P63-P65-A.md',12212,'8CBD59C4CF065C749DDC8E047A5C091B2746A0071D746BE37443017BB48BAC76'),('adjudication/1463-P46-P2-A.md',8649,'7EA68E1990F0E7DC5A5EE157B83187807AEFEEEFCA3FBD54AF26790FC7832170')]
for q,b,h in locks:
 f=D/q;assert len(f.read_bytes())==b and hashlib.sha256(f.read_bytes()).hexdigest().upper()==h
p=(D/locks[0][0]).read_text();p2=(D/locks[2][0]).read_text();j=json.loads((S/'SU1463-gesture-revised-working.json').read_text());old=json.loads((S/'SU1463-working.json').read_text());payload=''
for n in (46,63,65):
 if n==46:
  en=p2.split('Complete replacement en:\n\n',1)[1].split('\n\n',1)[0];nt=p2.split('Entire replacement mandatory segment.notes:\n\n',1)[1].split('\n\n',1)[0]
 else:
  sec=p.split(f'## Object P{n}\n',1)[1].split('\n## ',1)[0];en=sec.split('Complete proposed en:\n\n',1)[1].split('\n\n',1)[0]
  nt=sec.split('Entire mandatory segment.notes:\n\n',1)[1].split('\n\n',1)[0] if n==63 else 'Absent: no segment note.'
 assert j['segments'][n-1]['en']==en
 if n!=65:assert j['segments'][n-1]['notes']==nt
 else:assert 'notes' not in j['segments'][n-1]
 payload+=f'\n### Accepted P{n}\n\n{en}\n\nEntire note / exact absence:\n\n{nt}\n'
assert len(j['segments'])==70 and [i+1 for i,s in enumerate(j['segments']) if 'notes' in s]==[46,63]
for i,(a,b) in enumerate(zip(old['segments'],j['segments'])):
 if i!=45:assert a==b
 else:assert a['en'].replace('swept up his right hand','waved his right hand')==b['en']
(S/'SU1463.json').write_bytes((S/'SU1463-gesture-revised-working.json').read_bytes())
prior=(S/'1463-selfcheck-stop.md').read_text();body='The avatar/true-body'+prior.split('The avatar/true-body',1)[1].split('\n\n2026-10-31 06:29',1)[0];body=body.replace('The hand-direction issue is the thin P, not quietly corrected.','The hand-direction issue was submitted in the thin P, then genuinely returned and corrected through P2/C2/A, not quietly changed.').replace('Two arms shielding remains a transparent new held reading of互助.','Two arms shielding is now the accepted transparent local reading of互助, with its entire mandatory note.').replace('Root sole formal writer; continue1464–1467 only.','Root remains sole formal writer; the assigned scope ends at1467.')
header='''# SU1463 — complete M5 draft after two exact local A scopes

Actual producer `/root/resume_1307_1314_drafts`;2026-10-31 07:02 UTC. Proposed domain `data/editorial/m5/local-20261030/v09-1459-1467/production-SU1463.md`. Root alone places/allocates receipts/installs/commits. This70-paragraph complete draft is ready after this record's exact-domain producer confirmation; no local hold remains in this unit. Status remains draft: these local A scopes do not certify whole-unit/M5-final acceptance, M6 or M7.

## Exact final combination

Final `SU1463.json`,21912 B / `29A3B641BF1E1FD01F2F2987E032B24D18D9F134F1B8C211616F273E0ACA64C8`, is byte-identical to the separate gesture-revised working successor. Relative to preserved original working21847 B / `F09CCB26BFD448F0ACB3AAA03BA3E80E59EB7FBDA1E0BEFD1273ADA2529D82FA`, only P46.en and P46.notes change. The body changes swept up his right hand to waved his right hand, and the whole note is the new P2 note. Other69 paragraphs, P63's full note, P65's no-note state, all anchors and top-level fields remain identical. All70 one-to-one segments are complete; onlyP46/P63 have notes. Formal target `translation/en/units/SU-001463.json` is root-only; top-level notes points to this production record.

Stable SU-001463, actual declared1473 **第1473章 一吼之力！！** / **The Power of a Single Roar!!**,70 paragraphs; critical `C788F28738FBDDF92957060609B5FADC498674F77084FB3BC2FD462D1760EC0A`. Generated Chinese `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`; metadata `data/source/history/source-units-8E0A7047DCB2.jsonl`,1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`. Actual paragraph records in this unit have no patch; this is not generalized from the metadata to other assigned units.

## Completed real author checks and actual successive consumption

All70 Chinese paragraphs read05:54:20; full draft/paired bilingual pass05:56:23; independent continuous-English pass05:57:06; three full local objects/two notes read05:58:43. The Primordial Starfield root restoration in fiveactual paragraphs preceded the continuous-English pass. P1 personally domain-frozen06:29:00. Full C1 read06:50:56, necessary actual sourceP45–51 reread06:51:14; new P46/note locally read06:52:08. P2 personally domain-frozen06:53:44. Full separateP63/P65 A read07:00:13; fullP46P2 A read07:01:20; full actual C2 read07:01:28. Those are actual readings, not another claimed whole70-paragraph pass.

I have compared the full accepted P63/P65 payloads from P1 and P46 payload/note from P2 to the combined working JSON: exact. The two A scopes are complementary, not rival whole-unit A versions; both must remain linked. The P63/P65 A did not prematurely sign P46, and P46's A does not reopen or replace those prior accepted objects.

## Effective real local chain

All paths below are under `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/`:

'''
for q,b,h in locks:header+=f'- `{q}`,{b} B / `{h}`.\n'
header+='''
Actual P/P2 `/root/resume_1307_1314_drafts`; C/C2 `/root/review_1334_source_control`; both A scopes `/root/adjudicate_v09_pending_chains`. Three distinct real task identities. P46's former upward-sweep body/note remain genuinely returned and not accepted. The later explicit raise occurs after intervening action, so it does not determine the first gesture. P2's nondirectional wave preserves the right-hand movement and promptness without introducing another vector or target; in context it is a control gesture, not greeting or necessarily repeated oscillation. The whole new note, not P1's old upward-sweep note, is mandatory. Mention of Draw the Moon from the Well remains a delayed pointed evaluation, not fresh casting, sincere admiration guaranteed, or a completed palm strike.

P63's shielding selects a defensive function from broader written mutual aid, supported by this immediate damaging impact but not a new universal combat-gesture rule. Bracing/cooperative help remains real; arms are not specified as crossed or covering the face, nor guaranteed successful. More-than-half bodily damage and surviving original condition remain. Its entire P1 note is mandatory and unchanged.

P65's Nine Heavens avatar is destroyed, not every embodiment or the surviving true body's original spirit. Fourth of the eight consorts stays distinct from the third woman in white, without new personal name/Qinglin assignment or lawful/consensual marriage inference. Silk's earlier defensive success does not erase earlier finger contact and injury; its subsequent destruction denies invulnerability. The Immortal Venerable of ancient times is newly accepted in the narrator's gifting relation, not speculative gifting, a Seven-Colored identification, a new universal short-title rule or a unique cosmic office. Temporal-title alternatives remain genuine. Its explicit no-note state is accepted because the body leaves identity unresolved, not because capitalization exempts it from review.

## Exact accepted payloads
'''
end='''

## Reception boundary

The three exact joint objects are now closed by their actual A scopes; no further mandatory revision remains. The complete70-paragraph draft retains original author responsibility and source/paragraph/byte verification, while root retains standard pipeline and atomic reception. Frozen originals, genuine C disagreement, replacement-note distinction and title/identity limits stay visible. Other assigned chapters remain separate. No Chinese correction, full-book sweep, English edition, V10, publication, M6 or M7.
'''
(S/'production-SU1463.md').write_text(header+payload+'\n## Completed whole-unit literary checks and actual necessary roots\n\n'+body+end)
for f in (S/'SU1463.json',S/'production-SU1463.md'):print(f.name,len(f.read_bytes()),hashlib.sha256(f.read_bytes()).hexdigest().upper())
