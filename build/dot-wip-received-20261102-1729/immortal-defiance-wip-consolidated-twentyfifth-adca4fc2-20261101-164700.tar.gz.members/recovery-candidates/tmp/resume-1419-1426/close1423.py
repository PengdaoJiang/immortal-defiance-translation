import json,re,hashlib
from pathlib import Path
r=Path.cwd();s=Path('[historical staging path omitted]');d=r/'data/editorial/m5/local-20261030/v09-1419-1426';base=s/'SU1423-root-restored-working.json';a=json.loads(base.read_text());p=d/'local-issues/producer/1423-heading-and-surfaces-P.md';c=d/'local-issues/counter-review/1423-heading-and-surfaces-C.md';ad=d/'local-issues/adjudication/1423-heading-and-surfaces-A.md'
def lock(p):b=p.read_bytes();return len(b),hashlib.sha256(b).hexdigest().upper()
assert lock(base)==(20354,'35AFEC38A4F79292CC81DACD69BAA7A3F90067F6E40863FF17DEAFB7BD9D0DF4')
assert lock(p)==(13917,'828634F8F961785BD282D77674631D8FEF29EF5B1A6B6D25B810B7EF7AB06345')
assert lock(c)==(7571,'B0D51658024EC8EC419B4D95BF18009502E898B5BB26FCC7F36A49576DD836FD')
assert lock(ad)==(10570,'3C1F70C3C9E9FA9C5FD3843B249A101EB1E775EB10819EBBD1C140CECFBFD5BB')
t=p.read_text();assert a['chapter_title_en']=='Fengtian Wolf'
for num in [9,14]:
 q=t.split(f'### SU-001423-P{num:04d}\n',1)[1].split('\n##',1)[0]
 en=q.split('Complete proposed en:\n\n',1)[1].split('\n\nEntire mandatory segment.notes:',1)[0]
 note=q.split('Entire mandatory segment.notes:\n\n',1)[1].strip()
 assert a['segments'][num-1]['en']==en,(num,'en')
 assert a['segments'][num-1]['notes']==note,(num,'note')
assert a['notes']=='data/editorial/m5/local-20261030/v09-1419-1426/production-SU1423.md'
assert 'Dao art' in a['segments'][24]['en'] and 'Daoart' not in a['segments'][24]['en']
assert not (s/'SU1423.json').exists();(s/'SU1423.json').write_bytes(base.read_bytes())
assert lock(d/'production-SU1422.md')==(19491,'651D228DFA735D439B8713D8AC6BEC16081F5889C2BCE1DC3247DB5C46773976')
intro='''# SU1423 — complete M5 draft after exact local closure

Actual producer `/root/resume_1307_1314_drafts`; 2026-10-31 02:46 UTC. Proposed domain `data/editorial/m5/local-20261030/v09-1419-1426/production-SU1423.md`. Root alone places and installs; my personal formal-domain byte confirmation is still required after placement. This is a complete M5 draft, not independent whole-unit acceptance.

Final complete `SU1423.json`: **20354 B / SHA256 `35AFEC38A4F79292CC81DACD69BAA7A3F90067F6E40863FF17DEAFB7BD9D0DF4`**; 58 one-to-one paragraphs, draft status, actual declared chapter **1434**, title **Fengtian Wolf**, source critical `47654923B453F3992BC7B943651AD27C76CA2D157333739F601B2042E3D2A906`. The top-level notes pointer is this production domain; the title has no new public note or invented title-note field.

## Exact effective local chain and actual consumption

Formal prefix `data/editorial/m5/local-20261030/v09-1419-1426/local-issues/`:

- P `producer/1423-heading-and-surfaces-P.md`: 13917 B / `828634F8F961785BD282D77674631D8FEF29EF5B1A6B6D25B810B7EF7AB06345`.
- C `counter-review/1423-heading-and-surfaces-C.md`: 7571 B / `B0D51658024EC8EC419B4D95BF18009502E898B5BB26FCC7F36A49576DD836FD`.
- A `adjudication/1423-heading-and-surfaces-A.md`: 10570 B / `3C1F70C3C9E9FA9C5FD3843B249A101EB1E775EB10819EBBD1C140CECFBFD5BB`.

Actual P is this producer; actual C `/root/review_1334_source_control`; actual A `/root/adjudicate_v09_pending_chains`, three distinct identities. The complete P was personally authored/read and domain-frozen earlier. The complete C was personally read 2026-10-30 23:18:22. Root conveyed A's personal domain freeze on this resumption, and I personally read the complete actual A 2026-10-31 02:46:08. Then I locally reread the accepted whole title/no-note state and P9/P14 whole English carriers plus both entire mandatory notes; mechanical exact string comparisons also confirm that the final base contains those same full payloads, not merely the chosen words. Historical pending/candidate sentences remain true at their original writing time, superseded only for present process status.

A accepts all three objects unchanged; no P2 or fresh producer choice is needed. I consume the actual reasoning, including its limits, as follows.

### Actual bare heading

The title connects this chapter's man, wolf brow mark, clan and manifested wolf without declaring them one biological entity. Bare Fengtian Wolf is a compressed title, not a count of exactly one animal, a new species or a universally authorized clan short form. Clan, The and plural Wolves would each add a particular category, individuation or collective emphasis. I inherit the accepted local choice and no public note: the chapter supplies its own connections without claiming they are fully resolved.

The semantic Heaven-Serving Wolf route is not barred by religious associations or by fictional adaptation. Current accepted Fengtian root has its own positive later reasoning; this chapter offers no substantive conflict warranting a global root change. A does not reapprove every Fengtian beast or art, and the whole title is not accepted merely because the longer clan name was already accepted. The earlier P's deliberate-resonance wording is not proof of authorial intent or a uniquely intended pun.

### P9: pain, poison and the complete action

Agony retains written 剧痛 and the ink simile. Nearby poison is strong positive evidence for a 剧毒 alternative, not a straw rival; poison can cause pain and both spreads can coexist. The chosen sentence focuses on the written experience without denying the surrounding poison. It neither proves intentional synesthesia nor treats Chinese characters as uninterpretable immutable meanings. Poison spread like ink would change the current focus; the poison's agony would build an extra causal compound; black poison would turn the simile into a substance/color assertion.

The full carrier keeps the nail as subject through penetration and shattering, then the spread through the hand and up the arm. It does not reverse the palm/nail relation, certify every finger's condition, declare the pursuer dead, or make the thrown nail permanently reusable. The complete note remains exact, showing both readings and no Chinese emendation. The girl's later credit for helping remove the poison remains her in-book account, not an externally established medical mechanism.

### P14: actual same-art identification at 此

P2's prediction, P14's step and merger with heaven and earth, P16's emergence and P17's renewed named use together support the same art. P17's 再次 alone could recall P2, so it does not prove the P14 graph must be 寸. Likewise a descriptive Shrinking the earth thus could still allow readers to recognize the art from context: I inherit C/A's correction to any categorical suggestion that it must lose co-reference. The accepted complete name makes the Inch component explicit while genuinely foregoing separate translation of 此's deictic meaning. That is a reasoned local trade-off, not a claim of lossless literal equivalence.

The complete note retains 此/寸 and the local continuity basis. The chosen carrier is not global free spelling substitution or a new travel-distance rule. The roar comes from within the just-sealed rift before the step; the disappearance is immediate, but escaping does not guarantee permanent safety. The leaf stays behind until the distinct three-breath delay, rather than being prematurely retrieved. Existing technique limits remain, not unrestricted instantaneous transport.

## Independent current-root repair preserved; no repeated whole-unit check

The final base is the already locally checked `SU1423-root-restored-working.json`, not the earlier working draft. Its sole difference from preserved `SU1423-working.json` (20353 B / `F52DF74F8F96CDC3B51FAE27CDA434926BE88714439A30B5E468374B3E72434E`) is P25's **Daoart → Dao art**. This is a separately inherited exact current-root restoration, not an alteration authorized by the three-object A. No other fields, segments or notes change at this closure.

The authentic bounded two-span record is already retained once in formal `data/editorial/m5/local-20261030/v09-1419-1426/production-SU1422.md`, 19491 B / `651D228DFA735D439B8713D8AC6BEC16081F5889C2BCE1DC3247DB5C46773976`, section **Authentic two-span record, preserved verbatim**, SU1423 P25 bullet. I verified that exact formal file here and inherit its actual current CULTURE /149 read and retained P-BZ L398 basis; no second whole-chain mirror or new naming decision is made.

The earlier 58-paragraph bilingual and independent continuous-English author checks remain valid. This closure only rereads the accepted full local payloads and confirms the separately restored root span. A independently judges three local objects, not the other56 English paragraphs or the entire chapter. No earlier reading is falsely reattributed to A or reported as newly repeated.

## Authentic earlier author record, preserved verbatim

The historical pending state, fused scratch spelling and old working hash below are superseded only by the explicit independent root repair and current closure above. The earlier source readings, author checks and actual reasoning retain their real date and identity.

'''
body=intro+(s/'1423-selfcheck-stop.md').read_text()+'\n\nRoot alone receives, allocates receipts, installs and commits. No Chinese patch, global naming change, English edition, M6 or M7.\n'
q=s/'production-SU1423.md';assert not q.exists();q.write_text(body)
for z in [s/'SU1423.json',q]:print(z.name,*lock(z))
