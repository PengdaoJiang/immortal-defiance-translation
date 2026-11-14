from pathlib import Path
import json,hashlib
R=Path('.');S=Path('[historical staging path omitted]');D=R/'data/editorial/m5/local-20261030/v09-1459-1467/local-issues'
locks=[('producer/1465-softening-P.md',9725,'262BCD059C32F250837D9A248AF2BD9D382F5F561EE0954AA74112DE82F89929'),('counter-review/1465-softening-C.md',9332,'B77A2FB4071BCD5E323CA5FF5B16FAF474E05D21BDCDCDC020B995CD71697EB5'),('adjudication/1465-softening-A.md',12874,'B8CFC1F5F8BBAE823FDA408E9955A9C3E631AD194BDB0DC197D2591C9712F385')]
for f,n,h in locks:
 b=(D/f).read_bytes();assert len(b)==n and hashlib.sha256(b).hexdigest().upper()==h
p=(D/locks[0][0]).read_text();a=(D/locks[2][0]).read_text();j=json.loads((S/'SU1465-working.json').read_text())
en=p.split('Complete proposed en:\n\n',1)[1].split('\n\n',1)[0];nt=p.split('Entire mandatory segment.notes:\n\n',1)[1].split('\n\n',1)[0]
assert a.split('**en**\n\n',1)[1].split('\n\n',1)[0]==en
assert a.split('**mandatory segment.notes — 整条不可脱离**\n\n',1)[1].split('\n\n',1)[0]==nt
assert j['segments'][22]['en']==en and j['segments'][22]['notes']==nt
assert len(j['segments'])==58 and [i+1 for i,x in enumerate(j['segments']) if 'notes' in x]==[23]
assert j['source_unit_id']=='SU-001465' and j['source_critical_sha256']=='EBBD7060E0C46F05BF3B0C0E452CAAC6D9F5346385CCBAECC4DC25CC3A1F5C47'
for i,x in enumerate(j['segments'],1):
 assert x['target_segment_id']==f'SU-001465-T{i:04d}' and x['source_paragraph_ids']==[f'SU-001465-P{i:04d}'] and x['en'].strip()
assert j['notes']=='data/editorial/m5/local-20261030/v09-1459-1467/production-SU1465.md'
b=(S/'SU1465-working.json').read_bytes();assert len(b)==19956 and hashlib.sha256(b).hexdigest().upper()=='6B450241E2B0E5424D744BC98D9334DBDB3F4B731C57987FC429C26432ABFC34'
(S/'SU1465.json').write_bytes(b)
prior=(S/'1465-selfcheck-stop.md').read_text();body='P1 explicitly'+prior.split('P1 explicitly',1)[1].split('\nRoot sole formal writer.',1)[0]
body=body.replace('The no-longer reading of written不在 has the sole held full note.','The no-longer reading of written不在 now has the sole accepted mandatory full note; its previous local hold has closed through the actual C/A.')
header='''# SU1465 — complete M5 draft after exact softening A

Actual producer `/root/resume_1307_1314_drafts`;2026-10-31 07:06 UTC. Proposed domain `data/editorial/m5/local-20261030/v09-1459-1467/production-SU1465.md`. Root alone places formal originals, allocates receipts, installs and commits. Complete58-paragraph draft is ready after this production record's exact-domain author confirmation; no local hold remains in this unit. It remains status draft, not whole-unit/M5-final acceptance, M6 or M7.

## Exact complete final

Final `SU1465.json`,19956 B / `6B450241E2B0E5424D744BC98D9334DBDB3F4B731C57987FC429C26432ABFC34`, is byte-identical to preserved `SU1465-working.json`. No new paragraph or top-level field changes were required: the exact P23 complete en and entire mandatory note accepted by A already occur in that working file. OnlyP23 has a segment note; other57 paragraphs have no segment note. All58 nonempty one-to-one target/source anchors and the exact source critical identity have been checked. Root-only formal target is `translation/en/units/SU-001465.json`; top-level notes points to this production record.

Actual declared chapter1475 **第1475章 宿命第二战！** / **The Second Destined Battle!**, stable SU-001465,58 paragraphs, critical `EBBD7060E0C46F05BF3B0C0E452CAAC6D9F5346385CCBAECC4DC25CC3A1F5C47`. Same English title as the next source unit is retained, not given an invented part number. Generated Chinese `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`; unit metadata `data/source/history/source-units-8E0A7047DCB2.jsonl`,1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`.

Important actual patch qualification: unit metadata patch_ids is empty, and P23 has no patch, but that does not prove all58 paragraph records unpatched. P54 already consumes PATCH-GLOBAL-0001 一摸一样→一模一样, paragraph critical `381B6E317470AF0FE1290FE8BABF85C6B556523D2CEC96A172370EFC113F845B`. This was explicitly corrected in my process disclosure06:54:03/06:54:10; frozen P's broader “No patch” wording stays as historical overstatement, not an altered original. The generated critical and English already honor the existing patch, so no new source edit, prose revision or hold is created. A's accurate P23/unit-metadata statement is not expanded into a chapter-wide no-patch claim.

## Actual completed author work and consumption

All58 Chinese paragraphs read06:05:24; full draft and paired bilingual pass06:08:38; independent continuous-English read06:09:29; complete P23 and new whole note locally read06:10:19. Those valid whole-unit checks are inherited, not repeated after local acceptance. P personally domain-cmp-frozen06:29:00. Full A read07:02:37, complete C read07:05:10–07:05:17. This record consumes the full joint object, not only the disputed no-longer phrase. Exact accepted P/A fields and working JSON compared during final assembly07:06; unchanged other paragraphs and whole author responsibilities retained.

## Effective distinct local chain

All three actual originals under `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/`:

'''
for f,n,h in locks:header+=f'- `{f}`,{n} B / `{h}`.\n'
header+='''
Actual P `/root/resume_1307_1314_drafts`; C `/root/review_1416_1420_surfaces`; A `/root/adjudicate_1416_1420_surfaces`. Three distinct real tasks. C supports the complete object and A independently accepts it without mandatory revision. Neither independently reviewed the whole58-paragraph English chapter, and their work is not recorded as the author's completed full checks.

The joint decision is narrow. no longer chooses a temporal transformation supported by prior petrification and this paragraph's 变, recovery signs and relative softness; a plain present-state negative is fluent, genuinely possible and less temporally explicit. Locative/existence readings need additional unprovided place syntax here but are not universally impossible. This is not a spelling correction, a no-longer rule for all不在, or permission furnished by earlier1419 adjudication. The entire note must remain with the entire paragraph.

Faint recovery and slight comparative softening do not establish resurrection, restored personality/consciousness, an already complete avatar, total disappearance of all hardness or a completed star. The originally withdrawn returning to life is not retrospectively accepted. Entire unfinished star means all of an incomplete star-shaped existence, not a completed star or plural stars. His right eye is Wang's earlier source, whereas the recipient is the corpse; its subsequent right-eye development is separate from Wang's faint eighth Ancient God brow-star seed and from Tuosen's80percent recovery. A few breaths remains unnumbered.

Ancient Demon qi is the accepted energy component for this explicit Ancient Demon context, not a newly widened substitute for generic devil qi. Current CULTURE/62's generic head does not revoke the actual P-CU L34 overlay; A directly rechecked that current entry, while my previously actually read exact L34 and current family dependencies are inherited, not claimed as a new author reading of A's every root. The local short Demon star and corpse have this paragraph's explicit referents and do not license global short forms. P-CU original `data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-CU-producer.md`,12867 B / `C4D09FD0F5D411F001B0F19E45D7F4A5B149F3E74870E6E00C1805C38A25E623`, L34; its effective full `adjudication.md`,13044 B / `0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3`. Actual local P/C/A retain the necessary current-family edges and their exact limits.

## Exact accepted P23 joint object

Complete en:

'''
header+=en+'\n\nEntire mandatory segment.notes:\n\n'+nt+'\n'
end='''

## Reception boundary

Exact P23 carrier and entire note are accepted together; no remaining mandatory revision or local source hold affects this unit. Root alone performs standard pipeline checks and atomic installation; the author does not write the formal repository. The original self-check chronology, frozen P/C/A and process correction remain available; no new Chinese graph, current root, title, demographic identity or global interpretation rule is installed here. Other assigned units remain separate. Assigned scope ends at1467, not1468/V10; no publication, M6 or M7.
'''
(S/'production-SU1465.md').write_text(header+'\n## Completed whole-unit literary checks and actual necessary root readings\n\n'+body+end)
for f in (S/'SU1465.json',S/'production-SU1465.md'):print(f.name,len(f.read_bytes()),hashlib.sha256(f.read_bytes()).hexdigest().upper())
