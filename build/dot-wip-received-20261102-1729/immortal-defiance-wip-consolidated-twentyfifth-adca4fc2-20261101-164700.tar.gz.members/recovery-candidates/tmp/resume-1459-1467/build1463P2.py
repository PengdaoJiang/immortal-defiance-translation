from pathlib import Path
import json,hashlib
R=Path('.');S=Path('[historical staging path omitted]');old=S/'SU1463-working.json';d=json.loads(old.read_text());before=d['segments'][45].copy();assert 'swept up his right hand' in before['en'];d['segments'][45]['en']=before['en'].replace('swept up his right hand','waved his right hand');d['segments'][45]['notes']='The source writes 挥其, with 其 (“its/his”) after the movement verb, rather than the directional 起 (“rise/raise”). The English retains a wave of the right hand without specifying its direction or an unstated object. An upward sweep remains possible, but the later explicit raising is a subsequent action and does not determine this gesture. No Chinese graph is corrected.'
new=S/'SU1463-gesture-revised-working.json';new.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');original=json.loads(old.read_text());assert {k:v for k,v in d.items() if k!='segments'}=={k:v for k,v in original.items() if k!='segments'}
for i,(a,b) in enumerate(zip(original['segments'],d['segments'])):
 if i!=45:assert a==b
 else:assert {k:v for k,v in a.items() if k not in ('en','notes')}=={k:v for k,v in b.items() if k not in ('en','notes')}
z={}
for l in (R/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl').open():
 x=json.loads(l)
 if x['source_unit_id']=='SU-001463' and 45<=x['ordinal']<=52:z[x['ordinal']]=x
out='''# SU1463 P46 — unique original-producer P2, gesture and entire note

Actual original producer `/root/resume_1307_1314_drafts`,2026-10-31 06:52 UTC. Proposed formal path `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/producer/1463-three-local-objects-P2.md`. Root alone places exact bytes; this producer then personally confirms/freezes. Only P46's whole en/note combination is superseded; original P1 and working bytes remain unchanged. P63 with its full note and P65 with no note retain exact P1 bytes and C support, not an assumed A acceptance.

## Actual C and response

Complete frozen domain C personally read06:50:56: `data/editorial/m5/local-20261030/v09-1459-1467/local-issues/counter-review/1463-three-local-objects-C.md`,11436 B / `6F64A0A4B563BD3EEBF2244FFD700802EABC7F991C71C1129715F2312680C412`, actual C `/root/review_1334_source_control`. Its complete reading and real disagreement are preserved. Original P1 `local-issues/producer/1463-three-local-objects-P.md` under the same batch,19548 B / `2CF2EEB6FAA91FB431EF400734948FF253751013517213BC113DCE0D926D36A8`. These are domain inputs, not temporary work treated as accepted.

I accept the actual directional objection. P46 makes the overhead imprint descend; P47–50 then show the delay, Wang's countermove and the fissure contracting; only in P51 does the man step forward and explicitly raise his right hand to merge with the imprint. My P1 used that later raising plus the overhead position to support an upward earlier sweep. The source does not make the two gestures identical. In fact, the intervening action makes the later raising a distinct narrative beat. An overhead object can be summoned by many gesture directions. My inference was possible but insufficiently grounded for a positive **up** here.

I therefore choose **waved his right hand**, not a silent deletion that leaves the old upward-sweep note in place. Wave is a natural motion verb for 挥 in this control gesture and does not specify its trajectory. It is not a new salutation: the immediate descending palm imprint supplies the action's combat context. The complete new note explicitly leaves both the directional choice and unstated-object relation unresolved. It does not assert that 挥其 itself is a standard complete transitive phrase or that I have corrected it to 挥起.

An upward sweep remains a real competitor. C did not say that such a motion is contradicted or that English can never infer a direction. Outward or downward motions are also possible here; none is selected merely to replace one unsupported vector with another. **Made a sweeping motion with his right hand** is another fluent nondirectional option, more expansive than the source's abrupt gesture. **Swung his right hand at it** would supply an object and a targeting relation the written 其 does not securely establish. The chosen brief wave best retains the positive motion without adding those commitments. The whole note is retained in revised form because the pronominal/unfinished source relation has not disappeared merely because the English is now less specific.

Other C-supported aspects of P46 remain exact: the delayed remark reaches the black-robed man's mind through the will/fissure; he shudders and acts without hesitation; the enormous overhead palm imprint descends toward the fissure but has not yet struck. A fine is a pointed evaluation, not certified sincere admiration or a power-ranking statement. Draw the Moon from the Well and generic supernatural power are unchanged valid roots, not new candidates. No whole-chapter pass or settled nomenclature root is reopened.

## Exact whole replacement object

Anchor SU-001463-P0046, critical SHA `7A9B4CFB486DDD7BA2113E0F9B6500404CD3CA1189430BD1170E6E4E1E2EAEE3`. Generated source `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528 B / `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`. Unit metadata and all source/declared-title identities remain exactly P1's, with no patch.

Complete Chinese:

'''+z[46]['zh_critical'].strip()+'\n\nComplete replacement en:\n\n'+d['segments'][45]['en']+'\n\nEntire replacement mandatory segment.notes:\n\n'+d['segments'][45]['notes']+'''

The new note does not simply preserve P1's factual disclosure while contradicting its selected action. It now reports the selected nondirectional wave, names the source's 其/起 distinction, and locates the explicit raising as later rather than pretending that it proves the earlier motion. The source itself is unchanged. This whole replacement paragraph and note, not an isolated wave token, is the object for different C and A.

## Necessary full local Chinese reread06:51:14
'''
for n in (45,47,48,49,50,51,52):out+=f'\nSU-001463-P{n:04d}: {z[n]["zh_critical"].strip()}\n'
out+='''
## Unchanged roots and precise combination

The actually consumed TECHNIQUES/112 current root and full applicable original L114 of `data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/dispositions.tsv`,240770 B / `12E86B52AD642C3C472ADD23BFF405784CAE7F982A39C2DEDC424C1463E9838F`, remain inherited with P1/C's exact efficacy/reflection/soul limits. The idiom does not make the in-world technique futile, and mentioning it does not cast it here. No new original lookup or false claim of full technical-A rereading. P63's protective-function decision and P65's new temporal bare title remain their own complete P1 objects; C's support of those is retained for A, not silently folded into this gesture rewrite or treated as already approved.

Only P46.en **swept up his right hand → waved his right hand** and P46's entire note change in the separate proposed working successor. All other69 paragraphs, other notes, source IDs and top-level fields are mechanically identical. The complete new P46 body/note is locally read bilingually and in English after assembly; the whole70-paragraph author checks remain valid and are not repeated. Original P1's disagreement remains visible in the historical carrier/note and its rationale. Root must place P2 and this producer confirm its exact domain identity before the real review chain continues. No formal unit installation, acceptance claim, Chinese patch, global verb-replacement rule, English edition, M6/M7 orV10.
'''
out+=f'\nOld working21847 B / `F09CCB26BFD448F0ACB3AAA03BA3E80E59EB7FBDA1E0BEFD1273ADA2529D82FA` remains preserved. Separate new working `{new.name}`:{len(new.read_bytes())} B / `{hashlib.sha256(new.read_bytes()).hexdigest().upper()}`. Final accepted combination will be locked in the production record only after actual A.\n'
q=S/'1463-three-local-objects-P2.md';q.write_text(out)
print(z[46]['zh_critical']);print(d['segments'][45]['en']);print(d['segments'][45]['notes'])
for f in (q,new):print(f.name,len(f.read_bytes()),hashlib.sha256(f.read_bytes()).hexdigest().upper())
