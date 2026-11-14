import json,hashlib
from pathlib import Path
s=Path('[historical staging path omitted]');p=s/'SU1465-working.json';d=json.loads(p.read_text());g=d['segments'][22];g['notes']='The source writes 不在 (“not at/in”), rather than 不再 (“no longer”). The English takes the change from stone-hardness to slight softness as a transition, following 变 (“change”) and the described signs of recovery. A simple negative-state reading remains possible; no Chinese graph is corrected, and the softening does not establish full revival.'
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
zh={r['paragraph_id']:r for l in open('data/source/history/paragraphs-BFB1F7BD9B4C.jsonl') if (r:=json.loads(l))['source_unit_id']=='SU-001465'}
r=zh['SU-001465-P0023'];lines=['''# SU1465 P23 — complete softening paragraph and 不在, producer P

Actual producer `/root/resume_1307_1314_drafts`,2026-10-31 06:10 UTC. Proposed formal path `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/producer/1465-softening-P.md`. Root places exact original bytes and this producer verifies them before distinct C/A. One entire en carrier plus its entire mandatory note only; all58 paragraphs and both whole author checks are complete. No new root, global在/再 rule or Chinese patch.

Generated source `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528 B / SHA256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`, all58 personally read06:05:24. Metadata `data/source/history/source-units-8E0A7047DCB2.jsonl`,1370066 B / `8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`: declared chapter1475,宿命第二战！ / The Second Destined Battle!,58paragraphs; unit critical `EBBD7060E0C46F05BF3B0C0E452CAAC6D9F5346385CCBAECC4DC25CC3A1F5C47`. No patch or inferred part-number. Full draft/paired bilingual pass06:08:38; separate continuous-English pass06:09:29. Between those passes, this paragraph's returning to life was narrowed to recovery; its finite no-longer clause was retained for the present explicit local adjudication. The new note and full carrier are locally read after assembly, not a new claimed whole pass.

## Exact whole object

''',f'''{r['paragraph_id']}; critical SHA256 `{r['critical_sha256']}`.

Complete Chinese:

{r['zh_critical'].strip()}

Complete proposed en:

{g['en']}

Entire mandatory segment.notes:

{g['notes']}
''','''
## Actual choice and real alternative

The corpse is petrified before this moment. Its previously sealed Ancient Demon aura/qi is being poured into it, and this paragraph explicitly says signs of recovery, 变 and slightly softer. The change is therefore not inferred merely because 不在 resembles 不再. No longer hard as stone gives that before-and-after relation explicit temporal force, following the actual local transformation. It does not say no longer hard at all: the comparison is stone, and the following a little softer limits the physical change.

A stative **it was not hard as stone, but a little softer** is a genuine competitor. It can describe the present texture without giving 不在 itself a cessation value, while the preceding context still carries change. It is not ungrammatical or incapable of being read with that context. The chosen no longer is more explicit and loses the literal locative possibilities of在. A reading that locates hardness somewhere is harder to resolve in this immediate syntax, but is not globally outlawed. The whole note preserves the written form and simple negative-state competitor rather than certifying a typo or letting disclosure justify any arbitrary aspect.

Recovery is deliberately narrower than returning to life, the initial draft's wording. The source gives subtle signs in a petrified body and an emerging star; neither a fully conscious revived Ancient Demon nor restoration of its old independent personality is established. The next paragraph's right eye is the corpse's, following the transfer into it; it is not a newly reappearing second star in Wang's eye. Both the entire unfinished star and the qi transfer are retained. Wang does not send a completed fully solid star, and no eighth Ancient God star is confused with this Ancient Demon star. A few breaths remains a short span, not an invented numbered completion.

## Necessary inherited component, exact scope

The current **Ancient Demon qi / the aura of an Ancient Demon** interface is inherited from the actual fully read L34 of `data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-CU-producer.md`,12867 B / SHA `C4D09FD0F5D411F001B0F19E45D7F4A5B149F3E74870E6E00C1805C38A25E623`, most recently reread06:00:41. It explicitly gives the energy/aura alternatives for the Ancient Demon component, keeps Ancient Yao distinct, and leaves generic魔气 as devil qi. Here the corpse, its qi and its star are explicitly Ancient Demon; the later shorter Demon star is the same immediate referent, not a new demon species or replacement for Ancient Yao. CULTURE current P2525413 B / `F450433C557DE1A7D47F39BB46CC0E270A04DEF9629B33D91BDBC809432CD851`, A147054 B / `EDA46B39BBF684565392E57376C1EE9CBFAB107E56A5C342B3B4949DB72D206C`, cultural-20261022 reading/current A paths as previously actually consumed in1459–64. The current energy component does not decide this paragraph's aspectual source problem or accept the new sentence on its own.

Earlier1419 or other 在/再 adjudications retain their exact scopes and are not claimed to approve this new corpse-texture use. Neither a general correction table nor a headword lookup replaces this full carrier/note judgment.

## Necessary complete local Chinese
''']
# Previous-chapter corpse construction is necessary exact context, not an extra source witness.
for l in open('data/source/history/paragraphs-BFB1F7BD9B4C.jsonl'):
 a=json.loads(l)
 if a['paragraph_id'] in [f'SU-001464-P{i:04}' for i in range(26,34)]:lines.append(f'\n{a["paragraph_id"]}: {a["zh_critical"].strip()}\n')
for n in [13,14,15,16,17,18,19,20,21,22,24,25]:
 a=zh[f'SU-001465-P{n:04}'];lines.append(f'\n{a["paragraph_id"]}: {a["zh_critical"].strip()}\n')
lines.append('''\n## Stop boundary

Only P23 complete en/whole note is held. The eight-star seed remains precarious; it is not completed, the unfinished Ancient Demon star is transferred to the corpse, and Tuosen's eighty-percent recovery remains separate. No unrelated naming root, completed author check, chapter count or Chinese graph is reopened. Root alone formally writes/installs/commits; independent real C/A still required. Continue1466–1467 and stop at V09 boundary; no1468, English edition, M6 or M7.
''')
out=s/'1465-softening-P.md';out.write_text(''.join(lines))
for q in [p,out]:b=q.read_bytes();print(q,len(b),hashlib.sha256(b).hexdigest().upper())
print(g['en']);print(g['notes'])
