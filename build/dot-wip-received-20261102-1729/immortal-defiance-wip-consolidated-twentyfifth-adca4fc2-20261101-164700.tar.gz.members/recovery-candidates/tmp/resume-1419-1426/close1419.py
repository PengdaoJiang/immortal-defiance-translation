import json,hashlib,re
from pathlib import Path
R=Path('.');D=Path('[historical staging path omitted]');B=R/'data/editorial/m5/local-20261030/v09-1419-1426';W=D/'SU1419-working.json';d=json.loads(W.read_text())
locks=[('producer/1419-surfaces-and-generations-P.md',14730,'59FA33A9C6F3FC088BC8F8554C139631761218144F4AF6B6CD9D296B345146A8'),('counter-review/1419-surfaces-and-generations-C.md',12785,'CBEF23DCE5C4D61FAB433E72DAA3D210AD4423B216C431225B24BC8BC1A95E4A'),('adjudication/1419-surfaces-and-generations-A.md',11962,'6BD9F44310235A3754D1B344CDB74CD3D4695274A088C1FB1B607FEF2C059032')]
for p,n,h in locks:
 b=(B/'local-issues'/p).read_bytes();assert len(b)==n and hashlib.sha256(b).hexdigest().upper()==h
p=(B/'local-issues'/locks[0][0]).read_text();objects={}
for m in re.finditer(r'### SU-001419-P(\d+)\n(.*?)(?=\n### |\n## Narrow|\Z)',p,re.S):
 i=int(m[1]);part=m[2];en=part.split('Complete proposed en:\n\n',1)[1].split('\n\nEntire actual segment.notes:',1)[0];note=part.split('Entire actual segment.notes:\n\n',1)[1].strip();seg=d['segments'][i-1];assert seg['en']==en,(i,'en');assert (not seg.get('notes')) if note=='None proposed.' else seg.get('notes')==note,(i,'note');objects[i]=(en,note)
assert set(objects)=={1,13,14,17,22,32,33,48};assert len(d['segments'])==61
final=D/'SU1419.json';assert not final.exists();final.write_bytes(W.read_bytes());sha=hashlib.sha256(final.read_bytes()).hexdigest().upper();n=len(final.read_bytes())
s='''# SU1419 — complete M5 draft after exact local independent closure

Actual producer `/root/resume_1307_1314_drafts`; 2026-10-30 22:04 UTC. Proposed domain `data/editorial/m5/local-20261030/v09-1419-1426/production-SU1419.md`. Root placement and my personal exact-byte confirmation remain required before installation. This is an M5 draft, not an independently accepted whole translation.

I personally read the complete frozen P, the complete independent C and the complete independent A, including every disposition, competitor and qualification. Their formal domain prefix is `data/editorial/m5/local-20261030/v09-1419-1426/local-issues/`:

'''
for p,n0,h in locks:s+=f'- `{p}`, {n0} B / SHA256 `{h}`.\n'
s+='''
Actual P is this author; actual C `/root/review_1416_1420_surfaces`; actual A `/root/adjudicate_1416_1420_surfaces`. Root conveyed A's personal formal-domain confirmation. The three identities remain distinct. I do not claim A's additional evidence readings as my own.

The ruling accepts P1/P13/P14/P17/P32/P33 as six complete no-note carriers, and P22/P48 only jointly with their entire respective notes. I compared every complete en string and exact note/no-note state with the locked P and confirmed all eight unchanged in the final JSON. No new paraphrase or separator repair was required. These eight objects were also locally reread while consuming C/A; the earlier complete bilingual and continuous-English author passes remain valid and are not repeated.

The ordinal decisions are these actual uses, not a blanket grant from Sixth or for later generations. First gives the feather; Third remains wicked without newly asserting a particular rebellion or illegitimate birth; Second's help is Wang's strong personal inference. The unique feather does not imply a bird with only one anatomical feather. The source spirit is living, the personal spirit cultivated, and a member of the clan is neither automatically every living bird nor proof of Wang's formal membership. P14's full locally accepted sentence preserves those distinctions without claiming the earlier natal phrase exclusively mandates one English syntax. P17's expression resembles the old First; resemblance is not identity or possession.

P22's temporal association has positive spoken-sequence support but loses an independent locative component. A preserves the glyph-location reading as a real possibility, not intrinsically impossible; the chosen full note retains 处/出 and no source correction. P48's ceased has a stronger dynamic commitment than a negative state. It denotes arrested incipient breakup, not complete disintegration followed by reassembly. Negative-state wording remains a genuine viable competitor. The continuing cracks forbid healed damage, permanent stabilization or invulnerability. The entire note remains mandatory; disclosure itself is not a substitute for the accepted contextual justification.

'''
s+=f'Final complete `SU1419.json`: **{n} B / SHA256 `{sha}`**, exactly the current working JSON bytes. It has all 61 one-to-one paragraphs, critical SHA256 `C301246FF6BEB4E5C7B1F671C4EB0353547912C821FFED79604AA1872781EDC4`, actual declared chapter 1430, title **Open the Parasol—Destroy the World!!**. Top-level notes points to this formal production domain. No text or metadata field was altered merely to mark closure; the actual independent ruling closes the local hold. Other 53 paragraphs retain their valid author checks, not new independent approval.\n\n'
s+='''No Chinese patch, global nomenclature grant, English-edition consultation, formal writer action, M6 or M7. Only the root may formally install and allocate receipts.

## Earlier authentic author record, preserved verbatim

The following original record is retained byte-for-byte as text. Its earlier pending statements describe that true earlier state; only the explicit closure above supersedes them. Two source notes were added and locally read before P freeze; their exact current bytes are those accepted and checked above, not a claim that they existed at the earlier 21:12 stop.

'''+(D/'1419-selfcheck-stop.md').read_text()
p=D/'production-SU1419.md';assert not p.exists();p.write_text(s)
for p in [final,p]:print(p,len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest().upper())
