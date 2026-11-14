from pathlib import Path
import hashlib,json
R=Path('.');S=Path('[historical staging path omitted]');D=R/'data/editorial/m5/local-20261030/v09-1459-1467/local-issues'
locks=[('producer/1464-three-surfaces-P.md',17417,'434D1A400EF30D427AE266375AE359B04279FFA1351F2BEA548CAFDF5ECB23F7'),('counter-review/1464-three-surfaces-C.md',16554,'DB5B227A16F050402AAF64E42E164FDDE8F516BBB48EFB80EEA0EDE09B959B6C'),('producer/1464-three-surfaces-P2.md',7849,'81BBA805AACDECBDE3558B23FC6729878B50C708818E6B96CC2746E69054D9A4'),('counter-review/1464-P6-P2-C.md',5217,'209BC023195596BC100F9811E211FCF55D5CF226F6939B708464E618AA3C0AAA'),('adjudication/1464-three-surfaces-P2-A.md',15022,'DAA37FC41A44F9B2D2F2A3121A28F8AE3623D65EC9CAB3BE10C0D556D8CDFE74')]
for f,n,h in locks:
 b=(D/f).read_bytes();assert len(b)==n and hashlib.sha256(b).hexdigest().upper()==h
p=(D/locks[0][0]).read_text();p2=(D/locks[2][0]).read_text();j=json.loads((S/'SU1464-robe-revised-working.json').read_text());old=json.loads((S/'SU1464-working.json').read_text());payload=''
for n in (6,14,25):
 if n==6:
  en=p2.split('Complete replacement en:\n\n',1)[1].split('\n\n',1)[0];nt=p2.split('Entire replacement mandatory segment.notes:\n\n',1)[1].split('\n\n',1)[0]
 else:
  sec=p.split(f'## Object P{n}\n',1)[1].split('\n## ',1)[0];en=sec.split('Complete proposed en:\n\n',1)[1].split('\n\n',1)[0];nt=sec.split('Entire mandatory segment.notes:\n\n',1)[1].split('\n\n',1)[0]
 assert j['segments'][n-1]['en']==en and j['segments'][n-1]['notes']==nt
 payload+=f'\n### Accepted P{n}\n\n{en}\n\nEntire mandatory segment.notes:\n\n{nt}\n'
assert len(j['segments'])==41 and [i+1 for i,x in enumerate(j['segments']) if 'notes' in x]==[6,14,25]
for i,x in enumerate(j['segments'],1):
 assert x['target_segment_id']==f'SU-001464-T{i:04d}' and x['source_paragraph_ids']==[f'SU-001464-P{i:04d}'] and x['en'].strip()
 if i!=6:assert x==old['segments'][i-1]
 else:assert old['segments'][i-1]['en'].replace('tore away','tore open')==x['en']
assert {k:v for k,v in j.items() if k!='segments'}=={k:v for k,v in old.items() if k!='segments'}
b=(S/'SU1464-robe-revised-working.json').read_bytes();assert len(b)==14731 and hashlib.sha256(b).hexdigest().upper()=='FB2BF920C01017A55AAF392CB9A7BDC0E80158705071885F2CC1963F91061DA4';(S/'SU1464.json').write_bytes(b)
prior=(S/'1464-selfcheck-stop.md').read_text();body='The palm imprint'+prior.split('The palm imprint',1)[1].split('\nAt06:04:19',1)[0]
body=body.replace("P6's compressed whirling relation is the exact held issue;","P6's compressed whirling relation is now an accepted local reading with its new entire note;").replace("P25's dangling 修为 is the held agent/topic issue;","P25's dangling 修为 is now the accepted agent/topic reading with its entire original note;")
header='''# SU1464 — complete M5 draft after actual P2/C2/A closure

Actual producer `/root/resume_1307_1314_drafts`;2026-10-31 07:10 UTC. Proposed domain `data/editorial/m5/local-20261030/v09-1459-1467/production-SU1464.md`. Root alone places formal originals, allocates receipts, installs and commits. Complete41-paragraph draft ready after this production record's exact-domain author confirmation; no remaining local hold in this unit. Status draft is retained, not whole-chapter or M5-final approval, M6 or M7.

## Exact final combination

Final `SU1464.json`,14731 B / `FB2BF920C01017A55AAF392CB9A7BDC0E80158705071885F2CC1963F91061DA4`, is byte-identical to separate `SU1464-robe-revised-working.json`. Relative to preserved original working14643 B / `7688FC127081E00DF3C650CAA349D8C7A9FB927FA0DD359219EA4904667A037C`, only P6.en and P6.notes differ: tore away changes to tore open, and the entire note is the P2 replacement. All other40 segments, including P14/P25 complete original bodies and notes, and all top-level fields are byte-content identical. OnlyP6/P14/P25 carry segment notes. All41 nonempty one-to-one source/target anchors checked. Root-only formal target `translation/en/units/SU-001464.json`; top-level notes points to this production record.

Stable SU-001464; actual declared1474 **第1474章 主动** / **Taking the Initiative**,41 paragraphs, unit critical `F7D10F0AEAF8E1EE8A799880CBBC6143A83871D69DDCA80F02687A96698F1793`. Generated Chinese `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`; metadata `data/source/history/source-units-8E0A7047DCB2.jsonl`,1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`. Actual paragraph records in this unit have no patches, not a conclusion generalized from unit metadata to other chapters. No source/title/number correction is made.

## Actual completed checks and successive consumption

All41 generated Chinese paragraphs read06:00:01; full draft/paired bilingual pass06:01:56; separate continuous-English pass06:02:31; three whole carriers/notes read06:04:03. P1 personally domain-cmp-frozen06:29:00. Full C1 read06:54:03, actual necessary P4–7/P17 source reread06:54:17; unique P2 whole P6/new note locally read06:55:27, domain-cmp-frozen06:56:16. Complete C2 read07:07:05–07:07:13; full A read07:08:55–07:09:02. The valid full41-paragraph checks are inherited, not repeated or attributed to C/A. Final assembly compares all three full accepted payloads and each entire note with the effective P1/P2 and verifies the precise two-field delta from original working.

## Effective real chain

All paths below under `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/`:

'''
for f,n,h in locks:header+=f'- `{f}`,{n} B / `{h}`.\n'
header+='''
Actual P/P2 `/root/resume_1307_1314_drafts`; C/C2 `/root/review_1416_1420_surfaces`; A `/root/adjudicate_v09_pending_chains`. Three distinct real tasks. A independently upholds C1's substantive original P6 return and closes it with P2, while separately accepting original P14/P25. The old P6 body/note are preserved as returned history, not an alternate active payload. No other paragraph is independently accepted by this local A.

## Actual accepted limits and retained competing readings

P6: more-than-half tearing does not determine whether the damaged cloth detached. The prior tore away selected too much separation; tore open fixes the body itself and does not assert the opposite that all cloth remained attached. The new entire note makes that neutral attachment state explicit. The cloth-centered swirl around the retreating body remains one reading of compressed卷中, not a correction of中 into动. Body-centered recoil/whirling has positive support; a tighter wrapping image also remains possible but adds entanglement. The chosen cloth reading is accepted with the full note, not as an all-purpose rough-syntax license. The great Ruling Venerable is a rhetorical contrast with humiliated flight, not a new First-generation succession or Great title; the dog image is abjection, not literal transformation or an invented beating history. Previous Draw the Moon from the Well remains actual named magic, not guaranteed futile or successful. He flees alive, not dead.

P14: the recollected divine sense is identified through repeated earlier contact and her recognition, but written地方 can still carry real locality or place-association without necessarily creating another owner. The accepted carrier omits a separate locative modifier; its entire original note acknowledges that loss and the alternative instead of silently changing Chinese to对方 or inserting unwritten other party's. Angry shame and feeling laid bare do not establish actual undressing, attraction or consent. Seemed preserves uncertain recurrence; the repeated departure beat is not repaired into a return and second exit.

P25: person-subject he had occupied Tusi's body is accepted with disclosed nonrealization of修为. A cultivation/power subject and a cultivation topic are genuine grammatical alternatives in this fictional setting, not meaningless merely because the selected version is smoother. The full original note remains mandatory. The account joins the recovering embodiment to occupancy, without saying cultivation rested on the body or merging Tuosen and Tusi as unrestricted aliases. Since escaping Vermilion Bird Planet gives a temporal relation, not a precise date or completed healing. Eight-star Ancient God of royal blood applies to the stated body, not Wang Lin, and does not create King God or certify the original self currently conscious. Wang's preceding assessment of reduced restored strength remains character speech.

## Exact accepted payloads
'''
end='''

## Reception boundary

The three complete combinations above are the unique accepted local combination: P2 P6/new note plus P1 P14/P25/original notes. No remaining mandatory revision; only root can install after exact production-domain author confirmation and standard atomic checks. Frozen predecessors, real C disagreement and current scope stay readable. No Chinese edits, universal撕开/卷中/地方/修为 rule, new title, identity merger, global nomenclature replacement, whole-unit acceptance, publication, M6/M7 or author task beyond1467.
'''
(S/'production-SU1464.md').write_text(header+payload+'\n## Completed whole-unit literary checks and actual necessary roots\n\n'+body+end)
for f in (S/'SU1464.json',S/'production-SU1464.md'):print(f.name,len(f.read_bytes()),hashlib.sha256(f.read_bytes()).hexdigest().upper())
