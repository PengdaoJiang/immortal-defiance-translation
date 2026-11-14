import json,hashlib,re
from pathlib import Path
R=Path('.');D=Path('[historical staging path omitted]');B=R/'data/editorial/m5/local-20261030/v09-1419-1426';W=D/'SU1420-working.json';d=json.loads(W.read_text())
locks=[('producer/1420-three-surfaces-P.md',12945,'205E4B770E635F3FA77EA4798CDF3F1067BAC1498A1688201A50A75304A0A96E'),('counter-review/1420-three-surfaces-C.md',13988,'C9FCFBC0641741B495742DA1DF1ADCAA0714223ABDF2D0AED9C6FF3FBE58D49A'),('adjudication/1420-three-surfaces-A.md',12799,'DB2EB1D8A915C8DC37A916027403371DE8CD99323FE3AE480BD0517A4D4A245C')]
for p,n,h in locks:
 b=(B/'local-issues'/p).read_bytes();assert len(b)==n and hashlib.sha256(b).hexdigest().upper()==h
p=(B/'local-issues'/locks[0][0]).read_text();objects={}
for m in re.finditer(r'### SU-001420-P(\d+)\n(.*?)(?=\n### |\n## Substantive|\Z)',p,re.S):
 i=int(m[1]);part=m[2];en=part.split('Complete proposed en:\n\n',1)[1].split('\n\nEntire mandatory segment.notes:',1)[0];note=part.split('Entire mandatory segment.notes:\n\n',1)[1].strip();seg=d['segments'][i-1];assert seg['en']==en,(i,'en');assert seg.get('notes')==note,(i,'note');objects[i]=(en,note)
assert set(objects)=={10,38,63};assert len(d['segments'])==67
final=D/'SU1420.json';assert not final.exists();final.write_bytes(W.read_bytes());sha=hashlib.sha256(final.read_bytes()).hexdigest().upper();n=len(final.read_bytes())
s='''# SU1420 — complete M5 draft after three exact local closures

Actual producer `/root/resume_1307_1314_drafts`; 2026-10-30 22:11 UTC. Proposed domain `data/editorial/m5/local-20261030/v09-1419-1426/production-SU1420.md`. Root placement and my personal exact-byte confirmation remain required before formal installation. This is an M5 draft, not an independently accepted whole chapter.

I personally read the complete frozen P, complete actual C and complete final A, including each competitor, disposition and scope limit. The formal prefix is `data/editorial/m5/local-20261030/v09-1419-1426/local-issues/`:

'''
for p,n0,h in locks:s+=f'- `{p}`, {n0} B / SHA256 `{h}`.\n'
s+='''
Actual P is this producer; actual C `/root/review_1416_1420_surfaces`; actual A `/root/adjudicate_1416_1420_surfaces`. Root conveyed A's personal formal-domain confirmation; the three identities are distinct. Their own additional dictionary/Chinese-context/root readings are not attributed to me. The necessary 1421 continuation had already been personally read for my assigned chapter and was supplied through root as source evidence, not as accepted 1421 English.

The final ruling accepts all three exact full English paragraphs P10/P38/P63 only with their respective entire notes, unchanged. I compared each complete en and complete segment.notes against the locked domain P; all six strings are already exactly present. I locally reread those joint objects and C/A's real qualifications. No new wording, source patch or whole-chapter self-check was needed. The valid full67 bilingual and separate continuous-English author passes remain inherited.

P10's passive names a fire-agent relation not lexically written as 被. The accepted action sequence supports that choice: shock waves meet the fire, break and are burned away while the fire continues. Disappearance/submergence or engulfment remains a real competitor, not rejected as absurd; into/in also mediates the syntax. The note exposes 没 without treating it as a certified correction. Neither the living bird's death nor extinction of the fire qi is asserted. The source's destructive sweep through living things is not weakened into possible danger.

P38's pressure-causes-shock linkage is stronger than an additive/topic-comment alternative. The latter is a real grammatical competitor, not a second Wang Lin or nonsense. A accepts the local causal commitment on the pressure/proximity/extrusion relation while preserving 另/令 in the whole note. Less than seven chi remains literal and unconverted. Original spirit differs from mind and ordinary soul; its departure is only incipient/seeming, not completed.

P63's enter my service retains the enticing current question and the enemy's conditional resurrection promise. C/A's necessary continuation strengthens service over a presumed 徒 repair: repeated 士, prospective 死士, then 奴士/obedience/lost freedom are substantive evidence, not generic dictionary equivalence. I expressly inherit that weighting. The note's disciple possibility is residual, not equally supported or already established. Become one of my men is a strong alternative without necessarily inventing a military unit. Retainer may suggest a more institutional role. Current service must neither import later explicit slave-language early nor be read as proof of benign employment, pay or freedom to resign. The praise and I can remain the enemy's voice. Awakening the wife's soul and true revival remain distinct claims, not a certified resurrection or an original-spirit substitution.

The actual Ancient-God Armguard/the guard successor from the retained original L192, and Ancient God's Protection's ABIL L851 actual1420 counterstrike, remain untouched outside this local chain. They are not treated as new conclusions of the three-source A. All other unchanged prose/root responsibilities remain as recorded below.

'''
s+=f'Final complete `SU1420.json`: **{n} B / SHA256 `{sha}`**, exactly the existing working JSON bytes. All 67 one-to-one paragraphs; source critical SHA256 `E7FA0C8A38A017C96D8FFFB006C161946EE5229C70B174B2A5505EAA6EF18C16`; actual declared chapter 1431, title **That Day Had Come!**. Top-level notes points to this production domain. Closure changes no JSON wording merely to announce acceptance; the real A resolves the three local holds. Other 64 paragraphs are author-checked draft prose, not independently accepted by this local A.\n\n'
s+='''No Chinese patch, new naming owner, global source normalization, English-edition research, formal writer action, M6 or M7. Root alone places, receives, installs and allocates formal receipts.

## Earlier authentic author record, preserved verbatim

The following actual completed self-check record is retained unchanged. Its earlier placement/pending state is superseded only by the explicit current closure above; its historical facts and genuine authorship remain intact.

'''+(D/'1420-selfcheck-stop.md').read_text()
p=D/'production-SU1420.md';assert not p.exists();p.write_text(s)
for p in [final,p]:print(p,len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest().upper())
