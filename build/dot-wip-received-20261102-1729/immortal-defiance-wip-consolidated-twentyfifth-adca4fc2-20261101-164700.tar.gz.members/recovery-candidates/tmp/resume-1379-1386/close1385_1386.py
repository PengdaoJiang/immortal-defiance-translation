from pathlib import Path
import json,hashlib,re
D=Path('[historical staging path omitted]'); R=Path('.'); domain='data/editorial/m5/local-20261030/v09-1379-1386'
def ident(p):
 b=p.read_bytes();return f'{len(b)} B / SHA256 `{hashlib.sha256(b).hexdigest().upper()}`'
def carrier(t,n,i,rep=False):
 b=t.split(f'### SU-00{n}-P{i:04d}',1)[1].split('\n### ',1)[0]
 en=b.split('Complete '+('replacement' if rep else 'proposed')+' en:\n\n',1)[1].split('\n\n',1)[0]
 label='Entire '+('replacement ' if rep else '')+'mandatory segment.notes:\n\n'
 note=b.split(label,1)[1].split('\n\n',1)[0] if label in b else None
 if note and (note.startswith('No actual') or note.strip()=='None proposed.'):note=None
 return en.strip(),note.strip() if note else None
reasons={1385:'''The effective six-object combination is P1's complete P16/P30/P32/P40 and their entire notes, plus P2's complete P41 with its entire replacement note and P42 with no note. I retained all original unaffected prose and exact notes, extracted the two accepted full replacement paragraphs from P2, and compared the final six complete en/note objects against their effective locked carriers. P41 distinguishes rending forces from primal magnetic force; P42 reduces both considerably at each selection, not to zero. Several fixed passages do not become newly created magnetic tunnels or unrestricted access.

I inherit the real C1 return and P2's substantive correction: finding no exact old head did not authorize omission of 元. Primal retains an elementary/root coloring with a real interpretive cost; it neither necessarily creates an Origin class nor proves cosmic chronology, ancient technical terminology or ordinary terrestrial magnetism. Primordial magnetic force, yuanci force and primal magnetism remain genuine alternatives with different costs, not prohibited rivals. The entire note qualifies the actual chosen prose; it is not a substitute for keeping the written component.

P16 retains the written 身/声 competition and the coercive scene rather than silently correcting the source. P30's an Ancient remains a conjectural identity, not a new rank or narrator-certified answer. P32 deliberately keeps the unusual fist-sharpening image without certifying a fixed idiom, metal or blades. P40's ruler-abode reading is a contextual choice, not a correction of written 地; the land/earth competitor remains genuine. All four entire notes remain mandatory. A's independent judgments and additional evidence reading are its responsibility, not newly claimed as my own.''',1386:'''The effective five-object combination is P2's complete P3 with its entire new note, P11 with no note, P62 with no note; and P1's complete P25 with no note and P55 with its entire original note. I extracted the three full replacement paragraphs and whole replacement note from the accepted P2, and compared all five resulting en/note objects against their effective locked carriers. The P3 note retains both the entire 有/由 qualification and the new 元/磁 component explanation; neither half is optional.

P3's non-solid fine lines remain streaks torn out by various repelling primal magnetic forces, not all the huge rifts of P2, nor solid strings or a specified material. Written 有 is not corrected to 由. The causal reading is positively supported by the explicit tearing/result relation but does not exclude a competing existential construal. Primal retains the marked 元 with elementary/root coloring and acknowledged interpretive cost; it neither necessarily creates an Origin class nor proves an origin era or modern physical mechanism. Primordial magnetic force, yuanci force and primal magnetism remain real alternatives. The 1385 shared component judgment is not a substitute for actual 1386 source application.

P11 and P62 retain the locally combined primal magnetic rending forces, not 1385's separately coordinated forces. The chief's explanation still requires everyone to arrive, opening from within and one-by-one entry; P62 separately depicts mist churning, sounds coming out from within and a passage thrusting outward into view, without naming the opener, method or disappearance of all mist. Their explicit no-note states remain, relying on the full P3 note rather than duplicating it.

The new local name Yundunzi is actually accepted by this distinct A; it is not a surname split, birth-name certification or general rule for 子. Master Cloudflight remains a strong honorific competitor that need not imply office; Yundunzi loses its immediate visible clan-root relation. The full P25 preserves purple Daoist robes, pallor, the carrying voice and the speaker's personal claims of past help, without guaranteeing friendship. Two full Fellow Cultivator Greedy Wolf addresses and the final pronoun are the accepted actual wording, not a claim of mechanically retaining every address.

P55's reason-question reading remains an interpretation of 因为, not a source correction to 为何. The alternative of a secretly known dismissal despite widespread rumor is not logically excluded. Its whole note remains, and widely circulated fact of it remains inside the crowd's reported dismissal, never narrator certification. No actual dismissal cause, secret-keeper, identity of Wang known to the crowd, or merger of the ninth/thirteenth elders is supplied. A's additional evidence reading belongs to that A; I have fully read its disposition without claiming to have newly repeated its separate source research.'''}
for n,unchanged,changed,count,rootparas in [(1385,[16,30,32,40],[41,42],59,[12,36]),(1386,[25,55],[3,11,62],64,[4,50])]:
 p1=(R/domain/f'local-issues/producer/{n}-local-surfaces-P.md').read_text();p2=(R/domain/f'local-issues/producer/{n}-local-surfaces-P2.md').read_text()
 base=D/f'SU{n}-root-restored-working.json';d=json.loads(base.read_text())
 old=json.loads(base.read_text())
 for i in changed:
  en,note=carrier(p2,n,i,True);s=d['segments'][i-1];s['en']=en
  if note:s['notes']=note
  else:s.pop('notes',None)
 for i in unchanged+changed:
  en,note=carrier(p1 if i in unchanged else p2,n,i,i in changed);s=d['segments'][i-1]
  assert s['en']==en,(n,i,'en');assert s.get('notes')==note,(n,i,'note',s.get('notes'),note)
 assert len(d['segments'])==count
 for i,(x,y) in enumerate(zip(old['segments'],d['segments']),1):assert i in changed or x==y
 assert d['notes']==domain+f'/production-SU{n}.md'
 out=D/f'SU{n}.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
 chain=[]
 for folder,suf,role in [('producer','P','P1'),('counter-review','C','C1'),('producer','P2','P2'),('counter-review','P2-C','C2'),('adjudication','P2-A','A')]:
  rel=f'local-issues/{folder}/{n}-local-surfaces-{suf}.md';chain.append(f'- {role} `{rel}`: {ident(R/domain/rel)}.')
 text=f'''# SU{n} — complete M5 draft after exact independent local closure

Actual producer `/root/resume_1307_1314_drafts`; 2026-10-30 21:24 UTC. Proposed domain `{domain}/production-SU{n}.md`. Root placement and my personal cmp/bytes/SHA confirmation are required before formal installation. M5 draft, not approved whole translation.

## Complete effective chain consumed

I personally read the complete P1, C1 and P2 during production and the complete C2 and final A now (1385 at 21:19; 1386 at 21:23). All complete carriers, whole notes, competing readings, distinct dispositions and limits were consumed. Actual C `/root/review_1334_source_control`; actual A `/root/adjudicate_v09_pending_chains`; the three identities are distinct. Root conveyed each role's personal formal-domain freeze. Paths below resolve from `{domain}`.

'''+ '\n'.join(chain)+'\n\n'+reasons[n]+f'''

## Exact combination with separately inherited current root

Base `SU{n}-root-restored-working.json`: {ident(base)}. Its ordinary 神通 changes in P{'/P'.join(map(str,rootparas))} are preserved exactly, separately from this local A. Their substantive current-root consumption and complete old/new carriers are recorded in `{domain}/shentong-current-root-restoration.md`, 16595 B / SHA256 `DB0993B3EE1C920F3DECC1ADEE66E194DB5567FDF4469948745D3FC011045DBE`, already personally domain-frozen. This is inheritance of the actual current ABILITIES supernatural power(s) judgment, not another new naming proposal, not part of the present local A's scope and not a global replacement. No accepted local carrier is overwritten by the restoration.

Final complete `SU{n}.json`: **{ident(out)}**. {count} one-to-one source/target paragraphs; title **{d['chapter_title_en']}**; unit critical SHA256 `{d['source_critical_sha256']}`. Top-level notes points to this production record. Relative to the root-restored base, only P{'/P'.join(map(str,changed))} accepted complete carriers and the one accepted replacement note change; the other paragraphs, IDs, source hash, status, title and note states are unchanged. Exact carrier comparison and JSON coverage assertions succeeded. The previously completed whole-unit bilingual and separate continuous-English checks remain valid and are not redone or reattributed. Newly changed full paragraphs and notes have been locally read. The local chain does not independently approve the remainder or whole unit.

No source patch, boundary change, new external cultural claim, English-edition consultation, formal-writer action or M6/M7 work.

## Original completed author-check record, verbatim

The following authentic record remains unchanged. Its earlier working-file lock and pending-local-chain language are superseded only by the exact current combination and closure above; all completed reading, authorship and limitations remain.

'''+(D/f'{n}-selfcheck-stop.md').read_text()
 note=D/f'production-SU{n}.md';note.write_text(text)
 print(out.name,ident(out));print(note.name,ident(note))
