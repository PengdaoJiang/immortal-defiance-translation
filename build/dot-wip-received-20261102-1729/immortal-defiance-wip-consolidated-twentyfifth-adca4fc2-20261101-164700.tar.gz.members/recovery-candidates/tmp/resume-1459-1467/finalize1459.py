from pathlib import Path
import json,hashlib
R=Path('.');S=Path('[historical staging path omitted]');D=R/'data/editorial/m5/local-20261030/v09-1459-1467/local-issues';locks=[('producer/1459-six-local-objects-P.md',24514,'C3B300B5995A772BAF35EE2F8FFBCB2BC1A8B3E3E406F51EBD4195F148DD4D29'),('counter-review/1459-six-local-objects-C.md',25115,'883E71FA2BBB530CCD45D9F935C8562011A7FACC9CEDAB5456D0DFEDE54B60F1'),('producer/1459-six-local-objects-P2.md',9114,'2E43E8E4922C98904C1655627346F019D32E924B3FAB0B2F9ABB7B4BEF5533F1'),('counter-review/1459-six-local-objects-C2.md',8090,'0D1DE6D2129EFD3FA5844473AB8B910E06A77E68AC933EF36608EB779074C9F2'),('adjudication/1459-six-local-objects-A.md',22412,'EC6738B9BA28E5845D971FD57923E2A53A9A137E2AC672300B918B8D3E4354B3')]
for q,b,h in locks:
 f=D/q;assert len(f.read_bytes())==b and hashlib.sha256(f.read_bytes()).hexdigest().upper()==h
A=(D/locks[-1][0]).read_text();j=json.loads((S/'SU1459-immortal-restored-working.json').read_text());old=json.loads((S/'SU1459-working.json').read_text());payload=''
for n in (21,24,27,31,33,53):
 sec=A.split(f'### SU-001459-P{n:04d}\n',1)[1].split('\n### ',1)[0].split('\n## 四',1)[0];en=sec.split('**en**\n\n',1)[1].split('\n\n',1)[0];assert j['segments'][n-1]['en']==en
 if n not in (21,27):nt=sec.split('**mandatory segment.notes — 整条不可脱离**\n\n',1)[1].strip();assert j['segments'][n-1]['notes']==nt
 else:assert 'notes' not in j['segments'][n-1];nt='Absent: no segment note.'
 payload+=f'\n### Accepted P{n}\n\n{en}\n\nEntire note / exact absence:\n\n{nt}\n'
assert len(j['segments'])==57 and [i+1 for i,s in enumerate(j['segments']) if 'notes' in s]==[24,31,33,53]
for i,(a,b) in enumerate(zip(old['segments'],j['segments'])):
 if i==32:assert a['en'].replace('Celestials','immortals')==b['en'] and a['notes']==b['notes']
 else:assert a==b
(S/'SU1459.json').write_bytes((S/'SU1459-immortal-restored-working.json').read_bytes())
prior=(S/'1459-selfcheck-stop.md').read_text();body=prior.split('## Literary pass and actual ordinary repairs\n\n',1)[1].split('\nThe complete source and paired English were personally read',1)[0];body=body.replace('is explicitly held, not made generic to bypass naming','was explicitly submitted and is now accepted here, not made generic to bypass naming').replace('The entire command is still a new local object.','The entire command was a new local object and is now accepted by this exact A.').replace('as a held joint object','as the transparently interpreted joint object now accepted').replace('Daoji remains an explicitly new local proposal.','Daoji was an explicitly new local proposal and is now accepted only in this exact carrier with its entire note.')
header='''# SU1459 — full M5 draft with the accepted five-P1 plus one-P2 combination

Actual producer `/root/resume_1307_1314_drafts`;2026-10-31 06:59 UTC. Proposed domain `data/editorial/m5/local-20261030/v09-1459-1467/production-SU1459.md`. Root alone places/allocates receipts/installs/commits. This complete57-paragraph unit is ready after this record's exact-domain producer confirmation. Status remains draft, not whole-unit or M5-final approval, M6 or M7.

## Exact complete final candidate and source

Final `SU1459.json`,20216 B / SHA `D1BD76A1640A2411C754C5B2245AD431853BEDAFAC9039EAF8741B721AE41775`, is byte-identical to the separate corrected working successor. Relative to original working20217 B / `72B25FBAE2AFDD967958A2535E9424B8C3ABE2D26EC9D1D8474AB47DB7D46B3D`, the only prose change is P33 **Celestials → immortals**. All other56 paragraphs, all four whole notes, source anchors and top-level fields are unchanged. Original working/P1 are preserved. Top-level notes points to this proposed production record. Formal target `translation/en/units/SU-001459.json` is root-only.

Stable SU-001459, true declared1469 **第1469章 传承** / **Inheritance**,57 paragraphs, critical `E1C6EB87FE352F6AB81DB3DE423DA9615AC8D15C9A00943EE55A55E0ACC5F5A8`. Generated Chinese `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`; metadata `data/source/history/source-units-8E0A7047DCB2.jsonl`,1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`. This unit's57 actual paragraph records have no patch, verified locally; that fact must not be generalized to all nine assigned units, several of which have retained global paragraph patches despite empty unit metadata lists.

The actual V09 contract `data/editorial/translation-volume-plan.tsv`,776 B / `120CCFB8E052CCB5846CFAEF8C3690E9F55B2EB89E135E7CE23B0A8BEDEF0944`, ends atSU1467. This assigned1459–67 range comprises9units527paragraphs; genuine repeated titles remain. No1468/V10 has been translated or newly assigned here.

## Actual author checks and transparent error history

All57 Chinese paragraphs read2026-10-30 23:43:50, draft completed23:51:43, complete paired bilingual pass23:51:48, separate continuous-English pass23:52:32. Six full local carriers/four complete notes read2026-10-31 02:53:04. P1 personally domain-frozen05:29:04. These actual author passes were complete but did not catch the unsupported generic Celestial inheritance; the later independent C query did. That lapse is not erased or backdated into an earlier pass.

At05:35 I acknowledged the missing actual-use root and did not edit frozen P1. Complete formal C1 read06:30:31. Actual currentSPEC1 and exact originalL12 were reread06:30:40–50. The unique P2 restores lowercase immortals in the wholeP33, preserving the whole original note and competing possibilities. New complete P33/note locally read against Chinese and in English06:31:55; P2 personally domain-frozen06:33:36. Complete A now read06:58:35 and complete C2 read06:58:41. All six en carriers/four notes/two no-note states in A's exact accepted fields are compared to the final JSON: identical. The unchanged full57-paragraph author checks are inherited, not redundantly repeated.

P1's old Celestials P33 is not accepted and cannot return through an installation shortcut. Neither this correction nor the A permanently bans Celestial elsewhere. The error was the unsupported specific class choice and overbroad inherited-root claim here, not an assertion that only one English cultural route can ever be valid. The history stays in P1/C1/P2/C2/A, not as an unnecessary novel-facing translator-process footnote.

## Complete effective local chain

All following paths are under `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/`:

'''
for q,b,h in locks:header+=f'- `{q}`,{b} B / `{h}`.\n'
header+='''
Actual P/P2 `/root/resume_1307_1314_drafts`; C1/C2 `/root/review_1416_1420_surfaces`; A `/root/adjudicate_1416_1420_surfaces`. Three distinct real roles. A accepts precisely P1P21/P24/P27/P31/P53 plus P2P33, no mandatory new amendment. Four complete notes remain mandatory atP24/P31/P33/P53; P21/P27 remain without notes. No detached-word or mixed-version combination is accepted.

P21 retains the fire-to-smoke-to-mountain sequence without asserting physical beacon towers or changing fire to smoke in the call. Its new full Yao Art call is locally judged, not a headword extrapolation; shorter Yao does not merge it into Demon. P24's hundreds-of-thousands follows the same crowd in adjacent source, while book/write is still the written alternative; seeming irresistibility and the suction direction are preserved. P27 inherits the exact Ancient Demon Dao component but newly judges the full imperative; this scene demonstrates life→death, not already proved reverse resurrection. Both calls' no-note states are affirmative choices, not absent review.

P31's in-life pose reading keeps the aftermath of death with a mandatory disclosure of 身前 and its bodily-front competitor. P33 preserves the abrupt six→nine and total eye12→18 without correcting 成 to 从, inventing a six-star dwell, or declaring permanent nine-star attainment. Lowercase immortals now follows the actual current class form without guaranteeing eternal life or a new fourth named class. The ancient Dao remains voiced and does not become Heavenly Dao, Daogu or an accepted universal law. P53's Daoji is newly accepted solely for written道记 at this anchor, not a global normalization of道忆/道亿, a new rank, genealogy or historical-person identification. Its whole note retains uncertain prefix and stable Li Guang core; the memory voice's half-life/longing belongs to that remembered experience, not an invented Wang autobiography.

## Exact accepted payloads
'''
end='''

## Reception and boundary

No local hold remains in this57-paragraph unit. Full anchor/order/note/byte checks confirm the exact accepted combination; root retains standard pipeline and atomic reception. Local A does not confer independent whole-unit approval, and no acceptance receipt is invented here. Source Chinese, frozen originals, real alternative readings and distinct identities stay intact. Other pending units are neither blocked nor approved by this acceptance. No English edition, platform catalog, global title substitution, V10, publication, M6 or M7.
'''
(S/'production-SU1459.md').write_text(header+payload+'\n## Completed whole-unit literary work and actual component boundaries\n\n'+body+end)
for f in (S/'SU1459.json',S/'production-SU1459.md'):print(f.name,len(f.read_bytes()),hashlib.sha256(f.read_bytes()).hexdigest().upper())
