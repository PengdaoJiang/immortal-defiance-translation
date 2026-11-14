from pathlib import Path
import json,hashlib
repo=Path('.');d=Path('[historical staging path omitted]');m=json.loads((d/'shentong-restoration-manifest.json').read_text());domain='data/editorial/m5/local-20261030/v09-1379-1386'
source={}
for l in (repo/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl').open():
 r=json.loads(l)
 if r['source_unit_id'] in [f'SU-{u:06}' for u in range(1379,1387)]:source[r['paragraph_id']]=r['zh_critical']
preamble='''# SU1379–1386 — bounded author restoration of the effective 神通 root

Actual producer `/root/resume_1307_1314_drafts`; M5 only. Proposed domain `data/editorial/m5/local-20261030/v09-1379-1386/shentong-current-root-restoration.md`. Root placement and my exact-byte domain confirmation are required. This is ordinary inheritance of an already effective terminology choice, not a new name, new exception, independent C/A, Chinese patch or whole-book correction.

## Actual cause, reading and limits

The independent 1383 C identified my unsupported `divine ability` variants in two of its seven complete carriers. I read that whole C and personally read current ABILITIES item 1's entire record and complete current item A, then the original selection C L8 and its complete effective A. The root is **supernatural power(s)**, NOM-000014 / TERM-0011 / REND-004358; it denotes the fixed cultivation category of exceptional ability or technique, not every supernatural event, a deity's omniscience or a literal 神 plus 通. The current root supersedes old `Supernormal Power` and rejected `divine powers`; those embedded earlier proposals do not authorize my variants.

Actual evidence:

- `data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.cultural-20261022.producer.reading.json`, binding original producer 1550878 B / SHA256 `2B8F45C8A6AFCBCB0C89209A99EC96185AD746B36D2B661FF44D7B6345480955`, item 1, and corresponding `M3-N2N4-20261011-ABILITIES.cultural-20261022-adjudication/adjudication.json`, 122917 B / `11E33E1183839C29697B297ED07A91F00F7464AA6BB316D93889CA052232BB75`, item 1.
- `data/nomenclature/batches/attempts/M3-abilities-20261007-complete/counter-item-review.md`, SHA256 `73330B1089772B430F86BEB0947B820F7971C6B85E7BEE4F1DFB3D21855D850B`, L8, and its complete `adjudication.md`, SHA256 `EE41A1A0801614C8FC8BD24418438E0DDC6FF74037C39421050DAD884F79C9FD`. Both exact originals read through `read_evidence_selection` at Git `340d9c4e502b9ae3a60f0f9593f50b4d82941674`. Power may describe capacity or an instance; repeated castings are not automatically different kinds.
- Complete frozen local `local-issues/counter-review/1383-local-surfaces-C.md`, 9348 B / `1F1F7C673965E21A86C695C91DBA43779D1227F758AB2ED7DF0254CB0E8B08A8`. Its scope is not expanded or signed by this author. My `local-issues/producer/1383-local-surfaces-P2.md`, 9998 B / `FC3ED47187BB4541237731D7BF447C860D7A341DBDBEC4C5173ADD2640EF710E`, separately contains P19/P38 and is still subject to C2/A; this root-restoration record does not anticipate that A.

I narrowly checked **only my assigned SU1379–1386** against the actual generated source and these drafts, reading each of the 13 complete 神通-bearing paragraphs and its actual English. Source original `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`, 80836528 B / SHA256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`. No new whole-unit self-check or book-wide scan. Current ABILITIES and TITLES exact heads and current item/form/term fields were also checked narrowly for 大神通; no competing whole `大神通修士` head was located in that bounded check. This is not a proof of global absence. Here the four occurrences describe cultivators possessing formidable powers, not a fixed new rank or title.

Thirteen actual anchors: 1380 P2; 1381 P3/P24/P34; 1383 P19/P33/P37/P38/P39; 1385 P12/P36; 1386 P4/P50. None in the source of 1379/1382/1384. **Only ten carriers change in this record.** P19/P38 belong to the separately pending 1383 P2. P39 does not need revision: `this` is ordinary anaphora to the immediately preceding power, while the final `art` renders the explicit 极强之术. It is not a new 神通 lexical variant. No mechanical replacement of every `art`, `divine`, deity name or source substring is made.

The installed 1380 and 1381 originals were personally cmp-verified against my prior final candidates immediately before preparing these successors. Their old formal versions are retained at Git `a7bfc3824dc897ff7bf32446ebf328eb169e07e0`. Their accepted local chains remain unchanged; notably 1381 P20/P46, complete notes and all A limitations are byte-identical. Current changed-span reading does not pretend to be another completed full-chapter check. Root alone can formally replace installed JSON; no original or installed file was edited by this author.

## Local judgments

1380 P2 explicitly says 施展神通. `Used a supernatural power` restores that category without specifying an unknown named art or number of repeated castings. Its seclusion, cave and restriction remain unchanged.

1381 P3 describes whatever strength a cultivator's powers may have; P24 remains Xu Liguo's impression (`seemed`), and P34 remains the conditional explanation of the believed false identity. `Formidable` in the latter two does not confer a new rank. Their existing memory note and searching-art distinction are unchanged.

1383 P33/P37 locate an Ancient God power within the treasure. Restoring the generic root does not identify a new god, name another technique or claim that all Ancient Gods share it. In P37, the initial 保命之术 remains `art for preserving life`; repeated 保命神通 becomes `life-preserving power`, preserving the source's bitter life-preserving / could-not-preserve irony. P39's pronoun already connects accurately to P38 and is left intact.

1385 P12 says no use of a power was seen, not that a power objectively did not exist. `Without any visible use of a supernatural power` preserves that observational limit, the snort and the flung figure. P36's investigators are cultivators with great powers; the geometry remains their studied phenomenon, not newly asserted real-world physics.

1386 P4 says the mist can unravel cultivators' powers, not the cultivators themselves. P50 still includes **only every cultivator with great powers among** the thousand Dragon Armor clanspeople, not necessarily all thousand. Bowing, respect and incipient fear remain unchanged.

## Exact whole-carrier comparison

The following are complete target paragraphs, not replacement fragments. Notes are wholly unchanged and are shown where present. Chinese is the exact generated source. These changes do not affect any of 1385/1386's independently submitted local P carriers.
'''
text=preamble
for c in m['changes']:
 pid=f"SU-{c['unit']:06}-P{c['p']:04}";text+=f"\n### {pid}\n\nChinese:\n\n{source[pid]}\n\nOld complete en:\n\n{c['old']}\n\nNew complete en:\n\n{c['new']}\n\nActual segment.notes (unchanged):\n\n{c['notes'] if c['notes'] is not None else 'No segment.notes.'}\n"
text+='\n## Exact candidate combinations\n\nAll old candidates remain unchanged. For 1380/1381, only the identified en spans and the top-level notes pointer change. All source IDs, target IDs, segment notes, titles and other prose remain byte-equivalent at their JSON values. For 1383/1385/1386, the new working candidates change only the identified en spans; they are **not yet installable** because their separate local chains remain pending. The 1383 root-restored working file deliberately still retains old P19/P38 until its effective A is read and combined.\n\n|Unit|Old file / bytes / SHA256|New file / bytes / SHA256|\n|---|---|---|\n'
for u,r in m['outputs'].items():text+=f"|{u}|{r['old']} / {r['old_bytes']} / `{r['old_sha']}`|{r['new']} / {r['new_bytes']} / `{r['new_sha']}`|\n"
text+='\nThe scratch filenames above identify handed-off candidates, not permanent dependencies. Formal paths are assigned through the existing domain and root reception. After this record is placed and personally frozen, the two installed-unit successors can be received under their own R2 production notes; the other three remain held only for their real local chains. All prior valid self-checks and authentic P/C/A responsibilities are inherited, not retroactively altered. No M6/M7, English edition or source repair.\n'
p=d/'shentong-current-root-restoration.md';p.write_text(text);sha=hashlib.sha256(p.read_bytes()).hexdigest().upper();n=p.stat().st_size
for u in (1380,1381):
 oldnote=d/f'production-SU{u}.md';oldsha=hashlib.sha256(oldnote.read_bytes()).hexdigest().upper();o=m['outputs'][str(u)]
 note=f'''# SU{u} — exact current-root restoration, R2

Actual producer `/root/resume_1307_1314_drafts`; M5 draft only. Proposed formal target `{domain}/production-SU{u}-R2.md`. Root placement and my exact domain confirmation required before replacement. This is not independent literary acceptance or a new terminology decision.

The complete actual author reasoning, source anchors, whole changed carriers, root evidence and old/new candidate comparison are in `{domain}/shentong-current-root-restoration.md`, {n} B / SHA256 `{sha}`. Personally read and authored that record; it restores the effective ABILITIES/1 root, not a new exception. Its scope and limitations apply in full.

Earlier complete production notes `{domain}/production-SU{u}.md`, {oldnote.stat().st_size} B / `{oldsha}`, remain the exact effective record of whole-unit author checks, source version, other nomenclature dependencies and local P/C/A. Readable original retained, not overwritten. All those actual completed valid checks are inherited for unchanged prose; only the stated changed carriers have been locally reread now. No new whole-unit self-check is claimed.

Old installed complete draft: {o['old_bytes']} B / `{o['old_sha']}`, retained at Git `a7bfc3824dc897ff7bf32446ebf328eb169e07e0`, personally cmp-confirmed against the handed-off original before preparing this successor. New complete candidate `{o['new']}`: {o['new_bytes']} B / `{o['new_sha']}`. The new JSON is still `draft`, keeps all segment IDs, title, source SHA and actual notes, changes only the listed root-restoration spans and points its top-level notes here. No local P/C/A object is rewritten or silently replaced.

This producer confirms the new complete combination for root's ordinary formal reception once these production notes and the referenced restoration record have been placed and I have confirmed their exact domain bytes. Root remains sole formal writer. No M6/M7 or other scope expansion.
'''
 (d/f'production-SU{u}-R2.md').write_text(note)
for name in ['shentong-current-root-restoration.md','production-SU1380-R2.md','production-SU1381-R2.md']:
 p=d/name;print(name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest().upper())
