from pathlib import Path
import json,hashlib,re
R=Path('.');S=Path('[historical staging path omitted]');D=R/'data/editorial/m5/local-20261030/v09-1459-1467';P=D/'local-issues/producer/1460-three-local-objects-P.md';C=D/'local-issues/counter-review/1460-three-local-objects-C.md';A=D/'local-issues/adjudication/1460-three-local-objects-A.md'
for f,b,h in [(P,22871,'63EA346B11ABF1E9F9CA9FD4214E9DB986A6D98415A89DBCC0A22939157613C3'),(C,20771,'C44D20C0D07965E996532D3C67B9A099C7392A3E9CF461402568DA1EEA436ACC'),(A,13370,'F5BA662ED6E408ACDCCF6F76D1F71605677FF90A441707579761C260C5C6141C')]:assert len(f.read_bytes())==b and hashlib.sha256(f.read_bytes()).hexdigest().upper()==h
ptext=P.read_text();j=json.loads((S/'SU1460-working.json').read_text());payload=''
for n in (7,9,43):
 section=ptext.split(f'### SU-001460-P{n:04d}\n',1)[1].split('\n### ',1)[0].split('\n## Actual reasoning',1)[0]
 en=section.split('Complete proposed en:\n\n',1)[1].split('\n\n',1)[0]
 assert j['segments'][n-1]['en']==en
 if n!=9:
  nt=section.split('Entire mandatory segment.notes:\n\n',1)[1].strip();assert j['segments'][n-1]['notes']==nt
 else:assert 'notes' not in j['segments'][n-1];nt='Absent: no segment note.'
 payload+=f'\n### Accepted P{n}\n\n{en}\n\nEntire note / exact absence:\n\n{nt}\n'
assert len(j['segments'])==67 and [i+1 for i,s in enumerate(j['segments']) if 'notes' in s]==[7,43]
(S/'SU1460.json').write_bytes((S/'SU1460-working.json').read_bytes())
body=(S/'1460-selfcheck-stop.md').read_text().split('## Real source/English decisions and repairs\n\n',1)[1].split('\nThe full-unit author checks are complete but not independent acceptance.',1)[0]
body=body.replace('P43\'s pressure direction remains explicitly held:',"P43's pressure direction was originally explicitly held and is now accepted with its entire note:")
header='''# SU1460 — complete M5 draft after three exact local acceptances

Actual producer `/root/resume_1307_1314_drafts`;2026-10-31 06:54 UTC. Proposed production domain `data/editorial/m5/local-20261030/v09-1459-1467/production-SU1460.md`. Root alone formally writes/allocates receipts/installs/commits. This complete67-paragraph draft is ready after this record's exact-domain producer confirmation; the other units' actual holds are independent. Status remains draft; local A is not whole-unit or M5-final approval, and no M6/M7 is undertaken.

## Exact final combination and generated source

Final `SU1460.json`,21338 B / `9280DD20A6ADCDA9258E7EE39C0ABD0868C8E3FE2209F2FA98581989DA3C995E`, is byte-for-byte identical to the completed working JSON. All67 ordered one-to-one source segments, only P7/P43 notes; P9 expressly has no note. Top-level notes points to this proposed production record. Formal target is `translation/en/units/SU-001460.json`, root-only.

Stable SU-001460, actual declared1470 **第1470章 传承** / **Inheritance**, repeated title retained; unit critical `D10335B96C3E319B2B0F5A612FC8F9CD70C748212B36E5CC123AC20BDF3C2E85`. Generated source `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`; metadata `data/source/history/source-units-8E0A7047DCB2.jsonl`,1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`.

**Patch disclosure correction:** the unit metadata's empty patch_ids list did not justify the earlier broad no-patch statement. The generated paragraph record P49 actually carries **PATCH-GLOBAL-0101**, 于此同时→与此同时, critical SHA `F4FAC5D8C274EEB55AC62313FC707C69602AA384CD3C0BC492F4E54577C8C304`. C identified this and A expressly preserved the qualification. I read the actual generated P49 record06:52:37; the original draft and P context already consume 与此同时, so no English or source-byte amendment is required. The three adjudicated P7/P9/P43 anchors themselves have no patch. No new patch is proposed; the old frozen P is not rewritten to erase the overstatement.

## Actual author checks and exact local chain consumption

All67 generated Chinese paragraphs read02:54:34; whole draft completed05:32:09, full paired bilingual pass05:32:15, independent continuous-English pass05:33:09. Three complete objects/two new notes read05:35:04, then P9's one-word current-root restoration locally compared with Chinese and read as complete English05:36:39. P domain personally frozen05:38:49. Those completed whole checks are inherited, not repeated after A. Complete A personally read06:52:22; complete C read06:52:37; exact three en carriers, two entire notes and the one absence were compared from the locked P to working JSON and found identical. The final copy changes no byte.

Under `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/`:

- Actual P `/root/resume_1307_1314_drafts`, `producer/1460-three-local-objects-P.md`,22871 B / `63EA346B11ABF1E9F9CA9FD4214E9DB986A6D98415A89DBCC0A22939157613C3`.
- Actual C `/root/review_1416_1420_surfaces`, `counter-review/1460-three-local-objects-C.md`,20771 B / `C44D20C0D07965E996532D3C67B9A099C7392A3E9CF461402568DA1EEA436ACC`.
- Actual A `/root/adjudicate_1416_1420_surfaces`, `adjudication/1460-three-local-objects-A.md`,13370 B / `F5BA662ED6E408ACDCCF6F76D1F71605677FF90A441707579761C260C5C6141C`.

Three real distinct identities. A accepts all three exact combinations without mandatory amendment. P7's disciples selects a teaching relation rather than a proven family relation; filial/adoptive meaning and intimacy remain real alternatives. The following different person's your sect is not proof of the parasol bearer's discipleship. C/A's independently visited official MOE 子/收 entries establish only lexical possibilities, not a fixed idiom, actual genealogy or formal admission ceremony. Their exact dated URLs/limits remain in the formal C/A; this producer does not falsely claim to have visited those sites. The accepted note is mandatory and no source wording is changed.

P9 keeps the actual current lowercase immortals, the voice within the scene, unnamed speaker and incomprehensible simultaneous change. It neither names a new art nor turns the utterance into a narrator-certified universal rule. The ancient Dao does not become the Heavenly Dao or the Daogu ethnonym. Adjacent four characters remains the Chinese utterance's count. No added note is the specifically accepted state, not an omission or permission for other new short forms. The earlier1459 Celestials error is not retrospectively accepted by this A.

P43 openly selects received pressure despite literal 传自 marking outward source. Earlier pressure from Wang, his awakening and the men's regained courage support that direction; outward or secondary-transmission alternatives remain genuine. Later assistance does not prove a conduit already present at this instant. Pressure is fading, not fully gone; courage only seems regained; Zhou is about to lift his head, not already looking up or escaping. The full note remains attached. No general 自→至 correction is created.

## Exact accepted payloads
'''
end='''

## Reception boundary

No local hold remains in SU1460; source identities, note states and exact final bytes are verified, while root retains standard pipeline reception and atomic-write checks. No detached note, shortened payload or implicit genealogy substitution is permitted. The complete draft remains M5 status draft. No source edit, English-edition/platform consultation, unrelated roots reopened, V10, publication, M6 or M7. This ready67-paragraph unit is offered now, not bundled with pending1459/1462–67.
'''
(S/'production-SU1460.md').write_text(header+payload+'\n## Whole-unit literary decisions and necessary exact roots\n\n'+body+end)
for f in (S/'SU1460.json',S/'production-SU1460.md'):print(f.name,len(f.read_bytes()),hashlib.sha256(f.read_bytes()).hexdigest().upper())
