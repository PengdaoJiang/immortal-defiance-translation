from pathlib import Path
import json,hashlib
D=Path('[historical staging path omitted]');R=Path('.');dom='data/editorial/m5/local-20261030/v09-1379-1386'
def lock(p):
 b=p.read_bytes();return f'{len(b)} B / SHA256 `{hashlib.sha256(b).hexdigest().upper()}`'
def obj(t,i,rep=False):
 b=t.split(f'### SU-001383-P{i:04d}',1)[1].split('\n### ',1)[0];en=b.split('Complete '+('replacement' if rep else 'proposed')+' en:\n\n',1)[1].split('\n\n',1)[0].strip();lab='Entire '+('replacement ' if rep else '')+'mandatory segment.notes:\n\n';note=b.split(lab,1)[1].split('\n\n',1)[0].strip() if lab in b else None
 if note and note.startswith('None proposed'):note=None
 return en,note
ps={s:(R/dom/f'local-issues/producer/1383-local-surfaces-{s}.md').read_text() for s in ['P','P2','P3']}
base=D/'SU1383-P2-root-working.json';d=json.loads(base.read_text());old=json.loads(base.read_text());d['segments'][18]['notes']=d['segments'][18]['notes'].rstrip('\n');en,note=obj(ps['P3'],23,True);d['segments'][22]['en']=en;d['segments'][22]['notes']=note
for s,ids,rep in [('P',[28,30,51,53],False),('P2',[19,38],True),('P3',[23],True)]:
 for i in ids:
  e,n=obj(ps[s],i,rep);assert d['segments'][i-1]['en']==e;assert d['segments'][i-1].get('notes')==n,(i,n)
for i,(x,y) in enumerate(zip(old['segments'],d['segments']),1):assert i in [19,23] or x==y
assert len(d['segments'])==59;assert d['notes']==dom+'/production-SU1383.md'
out=D/'SU1383.json';out.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
chain=[]
for folder,suf in [('producer','P'),('counter-review','C'),('producer','P2'),('counter-review','P2-C'),('adjudication','P2-A'),('producer','P3'),('counter-review','P3-C'),('adjudication','P3-A')]:
 rel=f'local-issues/{folder}/1383-local-surfaces-{suf}.md';chain.append(f'- `{rel}`: {lock(R/dom/rel)}.')
text=f'''# SU1383 — complete M5 draft; final P23 local closure

Actual producer `/root/resume_1307_1314_drafts`; 2026-10-30 21:30 UTC. Proposed formal domain `{dom}/production-SU1383.md`. Root placement and my personal cmp/bytes/SHA confirmation required before installation. This is an M5 draft, not approved whole-unit translation.

## Effective chain actually consumed

I personally read the complete P1/C1, P2/C2 and first final A during the earlier work, authored and reread complete P3, and now fully read the complete independent C3 and A3 at 21:29. The latter includes its explicit disposition of the former return, actual missing-original limit, full-name competition, whole new carrier and entire new note. Actual C `/root/review_1334_source_control`; actual A `/root/adjudicate_v09_pending_chains`; three identities remain distinct. Root conveyed each current role's formal-domain personal freeze. Relative paths below resolve from `{dom}`.

'''+ '\n'.join(chain)+f'''

A2's six accepted joint objects are inherited unchanged: P2 P19/full new note and P38/no note; P1 P28/full note, P30/no note, P51/full note and P53/full note. A3 accepts only P3's complete P23 with its whole new note and closes the sole remaining return. I do not replace A2 with A3 or pretend either accepts all 59 paragraphs.

## Real P23 resolution and retained disagreement

The current ARTIFACTS /93 and complete old artifacts A section8 actually accept the full Ninety-Nine Fujing Swords, not merely an unextended short head. My first P/C's narrower account was wrong; P3 and C3 explicitly respond to that concrete contrary evidence. Stable source catalogues—Greedy Wolf's taken treasures in 1376 P21–24, then his treasures taken out one by one in 1383 P22–27—provide positive continuity, not mere shared sound or absence of another object. P3 chooses the already accepted full designation for this local continuous catalogue.

Fujing does not transparently express the present floating/crystal image. That real cost remains in the whole mandatory note. Floating-Crystal is a credible semantic successor, not permanently prohibited or necessarily a claim of crystal material; changing the actually accepted whole name would require a positive successor rationale. Here continuity and naming stability outweigh that benefit. Current 晶 and earlier 惊 remain distinct; neither is corrected, no formal owner merge/alias or universal identity is claimed, and no crystalline material is added. The note's existing English designation now has actual older-A support rather than circular support from my own proposal.

The current A expressly closes without pretending missing AY118 or its other unknown use conditions were read. I preserve the exact missing-original limitation recorded in P3/A2/A3; no further historical hash hunt, repaired old address or fabricated full read. This bounded closure rests on the actually read complete old A, current ART93, source continuity, full local carrier and distinct current C/A. A future concrete contrary condition could affect its actual scope; abstract possibility is not an indefinite waiting gate.

The accepted full P23 preserves Greedy Wolf's remembered Ancient Yao head, no stars in those eyes, all99 bloodstained swords in a formation, and separately Wang Lin's present right-hand sweep and circling swords of identical shape with cold aura. His memories belongs to Greedy Wolf, not a new Wang eyewitness claim. Severed head reads the independent head as detached; no decapitator, death cause or time is supplied. Ancient Yao does not become the later Ancient God head; the remembered formation is not a newly named array or proof Wang activates it now. The entire new note is consumed, never the old Floating-Crystal note.

## Six earlier accepted objects and root restoration

P19 retains the substantive grown-in reading of 种, not the former neutral from; its new entire note discloses the cultivation/planting interpretation without inventing farming mechanics. The accepted Dao Fruit pointer is ART115, not P1's mistaken236. P19 and P38 use actual current supernatural power(s); P38's independently accepted Ancestral Soul Aegis remains a new local name, not a bracer/art merger, Greek identity or guarantee of invulnerability. The complete P28 ordinal/stone/bone tension, P30 whole name with no extra note, P51 抢/枪 weapon interpretation and P53 成古 conjecture remain exactly as accepted with all full notes and voice limits; no reinterpretation is introduced by closing P23.

The separate current-root restoration record `{dom}/shentong-current-root-restoration.md`, 16595 B / SHA256 `DB0993B3EE1C920F3DECC1ADEE66E194DB5567FDF4469948745D3FC011045DBE`, was already personally domain-frozen. P33/P37 ordinary 神通 restoration stays exact, outside this local A3 scope; P39 was unchanged for its genuine anaphoric/术 relation. Base `SU1383-P2-root-working.json`: {lock(base)}, already combining those root spans with A2's P19/P38. The final replaces its P23 full paragraph and full note. It also removes one terminal separator newline accidentally retained in the preparatory P19 note string; the entire accepted note wording is unchanged and now matches the whole P2 note without its Markdown separator. All other base fields and segments remain identical.

Final complete `SU1383.json`: **{lock(out)}**. 59 one-to-one source/target paragraphs; title **{d['chapter_title_en']}**; unit critical SHA256 `{d['source_critical_sha256']}`. Top notes points to this formal production record. Exact complete-carrier/full-note/no-note comparison against all seven effective objects and mechanical one-to-one coverage checks passed. Whole59 paired bilingual and separate continuous-English checks were already completed and remain valid; only changed local carriers and full actual chains are newly read. No repeat whole-unit check or reattributed independent research is claimed.

No source patch, boundary change, English-edition consultation, new global name/identity assertion, formal-writer action or M6/M7.

## Original completed author-check record, verbatim

This authentic earlier record remains unchanged. Its working lock and pending states are superseded only by the explicit new closure and exact final combination above; actual completed work and historical disagreements remain.

'''+(D/'1383-selfcheck-stop.md').read_text()
p=D/'production-SU1383.md';p.write_text(text);print(out.name,lock(out));print(p.name,lock(p));print('P23',en,note,sep='\n')
