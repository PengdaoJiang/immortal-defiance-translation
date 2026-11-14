from pathlib import Path
import json,hashlib,datetime
R=Path('.');S=Path('[historical staging path omitted]');H=lambda b:hashlib.sha256(b).hexdigest().upper()
p=R/'translation/en/units/SU-001250.json';old=p.read_bytes();assert H(old)=='72CA9083DF77B336A976888311855E44FCBE8C455ECF725E4548FE55D7EDBBB8';j=json.loads(old);new=old;expected=json.loads(old);changes=[]
for n in [14,43,52]:
 before=j['segments'][n-1]['en'];assert before.count('ancient god')==1;after=before.replace('ancient god','Ancient God');ob=json.dumps(before,ensure_ascii=False).encode();nb=json.dumps(after,ensure_ascii=False).encode();assert new.count(ob)==1;new=new.replace(ob,nb,1);expected['segments'][n-1]['en']=after;changes.append({'json_pointer':f'/segments/{n-1}/en','before':before,'after':after})
np='data/editorial/m5/local-20261030/v09-1459-1467/production-SU1250-R3.md';on=j['notes'];nn=on+'\n\nNarrow current-root restoration by /root/resume_1307_1314_drafts: '+np
ob=json.dumps(on,ensure_ascii=False).encode();nb=json.dumps(nn,ensure_ascii=False).encode();assert new.count(ob)==1;new=new.replace(ob,nb,1);expected['notes']=nn;assert json.loads(new)==expected;(S/'SU1250-R3.json').write_bytes(new)
body=f'''# SU1250 — bounded Ancient God species/body construction restoration

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope_id: SU-001250
formal_target: {np}
confirmed_at_utc: {datetime.datetime.now(datetime.timezone.utc).isoformat()}
base_producer_task_id: /root/draft_su228_230_scenes
state: final candidate pending root placement and actual domain confirmation

## Actual reading, responsibility, and decision

The complete original current production note `{on}` was actually read in the volume-production combination pass; it is 37328 B / {H((R/on).read_bytes())}. Its author's original full translation, bilingual self-check and continuous-English read remain that author's work and are inherited, not newly claimed by me. I newly read the actual connected Chinese/English scenes SU1249 P45–61 → SU1250 P1–15 and SU1250 P43–56 → SU1251 P1–12, then the narrow P12–15/P42–44/P51–54 context for this question. This was a scene/voice/disclosure read, not a corpus-wide species search or a second full-chapter self-check.

P14 refers to the named individual Tuosen as a member of the established 古神 species; P52 narrates the huge same individual, identified as Tuosen in P53. Neither is a generic old deity. The current root is **Ancient God**, so those two lower-case occurrences require capitalization. P43 is not another physically present species member: the entire carrier explicitly keeps the scene in Wang Lin's mind, Tuosen a phantom, and Wang Lin's answering body illusory. I separately verified the accepted **his Ancient God body** construction rather than extending a species head mechanically into a new compound. It supports exactly this body's root casing while preserving the illusory qualifier. Only the three letter-case spans change; no subject, being count, body status, action, speech rhythm or disclosure changes.

The directly adjacent mark/aura wording in P42 is not mechanically absorbed into this species/body restoration. In particular, an accepted lower-case material construction such as **ancient god blood** is a separate interface, not evidence that all Ancient God species designations should be lower-case, nor a license to capitalize all compounds. This proposal does not adjudicate or rename every 古神 derivative.

## Exact effective naming evidence actually consumed

All following paths are under `data/nomenclature/batches/attempts/`:

- `M3-N2N4-20261011-SPECIES.cultural-20261022.producer.reading.json`, 1947311 B / `5B4B5D773860E527B2348423C178DB64E519071D25EBA6F76B37E3E8CD8CFF06`: `/document/item_records/0`, NOM-000018, TERM-0022, selected REND-000044. I read the complete necessary item, selection, inherited-chain, rendering and system-review fields; the large occurrence-key index is navigation, not a claim to have read all those occurrences. Its wrapped original is `M3-N2N4-20261011-SPECIES.cultural-20261022.producer.json`, 2448636 B / `ABF978416DFB7437D24FFDD558CAC5FCDE2CCC5D5A735AEB60D9D3322F8902BA`.
- Current `M3-N2N4-20261011-SPECIES.cultural-20261022-adjudication/adjudication.json`, 78387 B / `3CBE25BA5BE93CBF831334B6912045769D6CAC559289F252AED653529F4DA9D3`, `/item_adjudications/0`, explicitly inherits the unchanged effective Ancient God judgment, full actual uses, voices and limits.
- `M3-species-20261007-complete/decisions-inherited.md`, 42619 B / `51B40B013E0ADB7330A8D54D8421CFC72ACD8DA14CC26B8BE75898F049CEC984`, complete L11: an Ancient God / Ancient Gods, body interface and the independent species sense, not an ordinary old god.
- `M3-species-20261007-complete/decisions-final.md`, 15082 B / `F900FFF6F16BAD9AB62E6704F70FDA6BA412D1BD3E40E478A51DF4BBFF9958E8`, actually read complete, including its Ancient God body provision and prohibition on erasing local bodily/illusory distinctions. Its royal FORM419 wording is not imported into this unrelated carrier.
- `M3-species-20261007-complete/producer-inherited.md`, 122921 B / `0675DAA0D930A61DE68C9A5A44572EE26EA183FA0EECF186445315A24001674A`, actual L109–115 context, especially L113: **an Ancient God's body / his Ancient God body** gives a limited body interface and does not assert complete inheritance. I did not newly read this whole 122921 B original.
- `M3-species-20261007-complete/form-review.md`, 6154 B / `C4546E2788E3C99FAA7124C8CA1E925EDF85B20A588C20D0765F7FD8A82BDEAC`, actual L33–39 complete construction block: Ancient God body is an examined construction, while like/form-of and material relations do not add living beings.
- `M3-species-20261007-complete/adjudication.md`, 6654 B / `0C09020A68CF94B37A2DEC0A3A88CA942721D7AD18521A7DC11C8790A0322163`, actually read complete: accepts the effective whole P/C with local limits and explicitly distinguishes bloodline, stars, body, skill phantoms and acquired true bodies. Those limits survive in these carriers.

This is application of already accepted exact roots/constructions, not a new name, cultural claim, independent naming approval or new P/C/A. No external source or existing English edition was consulted. Source: `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`, SHA `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`. P14 critical SHA `B7CCB3054CE1C0810099382D51859618E66B43CF1466F2949C8213E66288F397`; P43 `7D88524C77B84F828D2DD00BE3B5237C08821CE0C484C21FD83AC49BF375A13C`; P52 `32351AC45EBF157437BDC269EAE61A2FF04E30889270EC9CF75CB52F0CD098AE`. All three have no Chinese patch.

## Complete final carriers — all three retain absent segment-note state

### P14

{expected['segments'][13]['en']}

### P43

{expected['segments'][42]['en']}

### P52

{expected['segments'][51]['en']}

## Exact bytes and retained base responsibility

Formal unit `{p.relative_to(R)}` before: {len(old)} B / `{H(old)}`.
Complete candidate `SU1250-R3.json`: {len(new)} B / `{H(new)}`.

Raw reconstruction and complete JSON equality permit only the three en case spans and the append-only unit.notes suffix. The **entire original unit.notes text and its first production-note edge are preserved exactly**. The suffix identifies only my narrow new restoration. Title, source metadata, all other paragraphs, every segment note, status, original formatting and original author's role remain unchanged. Candidate proof `1250-root-restoration-R3-proof.json` supplies every complete before/after field. Root alone places/freezes through the actual producer, installs the exact combination and incorporates it in the eventual final manifest. No draft/paragraph count is added, and this is not M6/M7 or volume acceptance.
'''
q=S/'production-SU1250-R3.md';q.write_text(body);changes.append({'json_pointer':'/notes','before':on,'after':nn});proof={'task_id':'/root/resume_1307_1314_drafts','base_producer_task_id':'/root/draft_su228_230_scenes','old':{'path':str(p.relative_to(R)),'bytes':len(old),'sha256':H(old)},'new':{'candidate':str(S/'SU1250-R3.json'),'bytes':len(new),'sha256':H(new)},'notes_candidate':{'path':str(q),'bytes':len(q.read_bytes()),'sha256':H(q.read_bytes())},'exact_changes':changes};pf=S/'1250-root-restoration-R3-proof.json';pf.write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
for p in [S/'SU1250-R3.json',q,pf]:print(p.name,len(p.read_bytes()),H(p.read_bytes()))
