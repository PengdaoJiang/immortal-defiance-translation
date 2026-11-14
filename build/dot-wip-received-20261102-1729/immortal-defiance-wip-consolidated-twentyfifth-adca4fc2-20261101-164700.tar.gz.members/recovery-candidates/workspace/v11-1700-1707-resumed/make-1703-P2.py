from pathlib import Path
import json,hashlib,datetime
s=Path(__file__).resolve().parent;r=Path('.');base='data/editorial/m5/local-20261101/v11-1700-1707'
h=lambda b:hashlib.sha256(b).hexdigest().upper();f=chr(96)*3
old=(s/'SU-001703.working.json').read_bytes();assert h(old)=='33196F5E12E74FAFB5C0216254A74E0F4341348B855F6F8746BD9798DC7434B5'
a=json.loads(old);b=json.loads(old);before=a['segments'][41];after=b['segments'][41]
assert before['en'].count('How could I have forgotten him!')==1
after['en']=after['en'].replace('How could I have forgotten him!','How could he have forgotten me!')
del after['notes']
bb=(json.dumps(b,ensure_ascii=False,indent=2)+'\n').encode();(s/'SU-001703.P2-working.json').write_bytes(bb)
assert all(a[k]==b[k]for k in a if k!='segments')
assert all(x==y for i,(x,y)in enumerate(zip(a['segments'],b['segments']))if i!=41)
assert {k:v for k,v in before.items()if k not in ['en','notes']}=={k:v for k,v in after.items()if k!='en'}
assert [i for i,x in enumerate(b['segments'],1)if'notes'in x]==[29,53]
src=json.loads((s/'SU-001703.source.json').read_text())
out=f"""# SU1703 P42 — producer's sole source-role successor after the actual split A

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope: SU-001703-P0042 only; complete revised English paragraph with segment notes key absent
formal_target: {base}/local-issues/producer/1703-three-surfaces-P2.md
status: candidate for root placement and personal formal comparison; new joint awaits independent C2/A2
prepared_at_utc: {datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}

## Result and unchanged accepted work

I propose one complete successor that keeps **Tianyunzi as the potential forgetting agent and Wang Lin as the person potentially forgotten**. I remove the old explanatory note because the new English no longer performs the interpretive reversal that note disclosed. That absence is an explicit part of this proposed joint, not a deletion presumed to have been approved by A.

The two other joints remain exactly accepted as P29 225 B EN +196 B mandatory note and P53 77 B EN +237 B mandatory note. Their entire text and note locks are unchanged. The earlier frozen P/C/A, research and owner-use addition remain untouched. This is not a reopening of their decisions, a new all-chapter check or a request for an annotated Chinese correction.

The actual C illustration “How could he have forgotten me!” helped make the participant distinction explicit. I have independently chosen that natural English construction after reading the complete source and reasons; I do not treat its presence in C as pre-approval. Its English grammar is active, but it preserves the Chinese passive's semantic roles. The new complete paragraph and absent-note policy still require independent review.

## Exact effective chain personally consumed

Paths in the first three rows are relative to {base}.

| Artifact | Bytes | SHA256 |
|---|---:|---|
| local-issues/producer/1703-three-surfaces-P.md | 37382 | 546A81845C144DD6C8057E1BECB7470E18EC342DA66457A02E820C51AF2D9C1F |
| local-issues/counter-review/1703-three-surfaces-C.md | 24751 | 101C66A3DE5D66CFB84EE675B9CEFD091DC1B9F9735BA342DBB46A5B820D31A0 |
| local-issues/adjudication/1703-three-surfaces-A.md | 28671 | 12D50117D39F62484E770C85CC6D47CE3413689F4052EDB7C8C0D62821660243 |
| local-issues/producer/1703-owner-interface-consumption.md | 6269 | 299CD880A14EF5A61314D85BE9614FA3A0160CFA9D0A7B1F85BCACF4762DF396 |
| data/research/sources/reading-extracts/20261101-su1703-jiezi.md | 5844 | 11938680C255D8AF08D554460C8D046ED93ECD46F74C710E9B824B90A4B9E2A9 |

The real C is **/root/review_1703_three_surfaces**; the real A is **/root/adjudicate_1703_three_surfaces**. At15:13:40Z I actually read the full formal24751-byte C, and at15:13:48Z the full28671-byte A, without truncation. At15:14:22.554312Z I recomputed the three direct input locks and inspected the current full P42 fields. Root has reported each independent author's own formal freeze. The retained candidate-status wording in those files is historical, not a reason to erase or invent signatures.

The full C/A gave split dispositions. P29's functional medium and P53's preserved six/ten tension are accepted with real costs; P42's current active reconstruction is rejected despite its honest annotation. I have consumed all those distinctions, not merely the final table. The A also read my later P7/P24 owner-use addition under its actual timing. The original C did not read that later addition, and neither this P2 nor the A converts it into new whole-sentence acceptance. My already completed responsible same-object use remains recorded, not reopened.

## Native anchor and necessary complete thought sequence

SU-001703/V11, actual 第1713章 斩鬼帆！,61 paragraphs. Unit critical SHA256 BBD633D1697A6083F94E3505E48D7860B5EA8EBDA310961E0A704ED9CED9EF04; source anchor DF1B80552B5A1E0EE789681B5426F73E34EF40D42AEDA5D7ED7DC258BC852FF2. P42 source line104453, critical SHA2569D2929C5594E87D399239E130DCF3A6591B38CDDEE1371246A71B29D1212F709. The unit and actual paragraph patch lists remain empty. No Chinese byte changes.

The source sequence below is copied from my preserved native extraction for this exact current unit, not reconstructed from the English. These complete necessary paragraphs were actually read in the original full61 production and are revisited here for the single successor; the rest of the chapter is not reread.
"""
for n in range(39,48):
 p=src['paragraphs'][n-1];out+=f"\n**P{n}, line{p['source_line']}**\n\n> {p['zh_critical'].strip()}\n"
out+=f"""
## Sole complete proposed successor

{f}text
{after['en']}
{f}

Entire EN: **{len(after['en'].encode())} B / {h(after['en'].encode())}**.

**Segment notes: key absent.** No empty string, empty list, shortened old note or top-level pointer substitutes for it. The new proposal is this complete paragraph plus that precise absent-note state.

## My substantive response to C/A

I accept the final source-role objection. My original choice did have a genuine local benefit: P39–41 first show a sudden realization, then Wang Lin saying he has left someone out, then identifying Tianyunzi. Repeating his own lapse in P42 gives a smooth chain of self-reproach. I do not now pretend that this was a random pronoun error, a dishonest note or a reading without context. The frozen original records that earlier responsible but ultimately rejected preference.

The more persuasive comparison is the one C/A made within P42 itself. His extraordinary scheming, repeated earlier designs against Wang Lin and present concealment support the fear that he has not forgotten his target. “I left him out; he has not left me out” adds an ominous asymmetry rather than an incoherence. The next paragraphs' speculation about his soul identity and motives then continues the renewed assessment of that hidden enemy. No source event or speaker change needs to be supplied to make this direction work.

The original Chinese's expressed roles are clear. What may remain uncertain is the author's intended wording, not which participant the existing 被 construction makes agent and patient. My old note's last phrase blurred that distinction by calling the passive reading unresolved. Its candid admission of reversal was valuable evidence, but neither candor nor annotation made the reversal preferable. I adopt A's sharper distinction rather than retain the same reasoning with a more discreet note.

The new “he ... me” relation therefore follows the source's expressed proposition. It remains a rhetorical question/exclamation in Wang Lin's thought, not an omniscient announcement that Tianyunzi is currently watching, knows his exact location or has already begun a specific new plot. The perfect “have forgotten” concerns whether Wang Lin has slipped from the adversary's reckoning by now; it does not add a completed act of deliberate forgetting or a universal promise of eternal pursuit. “How could” leaves the force in Wang Lin's conviction and fear.

I considered retaining an English passive—“How could I have been forgotten by him!” It would make the grammatical correspondence explicit, but is heavier at the end of this urgent internal speech. A more idiomatic “How could I have slipped his mind!” keeps the roles but brings a slightly casual, accidental lapse image. “He has certainly not forgotten me” would lose the rhetorical form and harden the inference. “As if he would forget me” changes the modal/time shape and sounds more dismissive. The chosen version is the clearest compact role-preserving clause in this actual paragraph, not an assertion that all other constructions are impermissible.

The rest of the full paragraph remains exactly original: the high assessment of scheming, repeated early targeting, current hiding, and exceedingly grim expression. I do not use a local return to improve unrelated style, add present surveillance, change Tianyunzi's name or introduce later identity knowledge. The exclamation mark retains the source's force; it is part of this new complete proposal and is not claimed to have been separately pre-signed.

### Why I propose no segment note

The old note exists to explain an intentional participant reversal. Once the narrative stops doing that, keeping it would falsely describe the new English and force the reader back into a conjectural repair the text no longer performs. A rewritten note could acknowledge the earlier active alternative, but it would interrupt an otherwise coherent fearful thought with the history of a now rejected editorial choice.

The loss from no note is real: an English reader will not be alerted at this point that self-reproach was considered as a possible intended reading. That alternative and its reasons remain visible in the frozen P, actual C/A and this successor dossier. I judge a narrative note unnecessary for faithfully representing an already coherent surface proposition. This is a local note-policy choice, not a rule that passive constructions never need notes or that rejected interpretive history may be erased.

I am not silently deleting an accepted mandatory note. The A rejected the whole old198+281 joint and expressly required a newly owned complete successor with a stated note policy. This proposal supplies that object. C2/A2 must decide whether the complete new paragraph without annotation is acceptable; their decision cannot be inferred from the prior A's direction alone.

## Exact candidate difference and preservation proof

Original preserved whole working JSON: **{len(old)} B / {h(old)}**.
New separate SU-001703.P2-working.json: **{len(bb)} B / {h(bb)}**.
The old working filename and frozen P are left unchanged. The new candidate is not submitted for formal installation before its independent chain closes.

The only semantic JSON-pointer changes are:
1. **/segments/41/en**: the complete old198-byte field, SHA25622F7CE8F2A84C58AD019E9490096CB6040BE60A8FDDECC2FF5685F81E36B555C, is replaced by the entire field locked above. Within it the only text substitution is {json.dumps('How could I have forgotten him!')} → {json.dumps('How could he have forgotten me!')}.
2. **/segments/41/notes**: remove the old281-byte complete note, SHA25652BBCA0913550CFDD0EFD09C4C1BD3D535F42227708EEE5525CF3A201B494FC4. The key is absent in the new object.

All other top-level fields, the source-critical SHA, title, top-level production pointer,61 source/target segment IDs, and the other60 segment objects compare equal. The helper used here only checks and writes my scratch successor; it does not change formal files or substitute for the literary judgment above.

P29 remains EN225/5401CAFEAF67E50139DB894BD116417A511B63F66BAE3AE65E9CF6C362CCA59D and note196/02A3B0FB66C95C54E187D7C1D2E8D5DBCA7B509BC4FD5A9BE9314F99CCA87FEE. P53 remains EN77/1C9CE301D269999FA10A0B85FBA2C3676846677A0289CA92740F3796016CFB29 and note237/42C2647972C075E56181BEEE426C8DD58A40D21C9F9941A6ACB6F3265BD275EE. P51/P52/P54 still carry their original ten-day wording. There is no time-count adjustment hidden in this pronoun change.

The P7/P24 same-owner continuation carriers also remain exactly167/1FD25624E089EDF957C15366FBD1EAA925DFE3B26FF8442D9C79D2BB5E6EEB87 and204/13058173FE3EB1BC4E9A521FA4429923F55E8A07CD69DCF31F451A16457F9E80, both notes key absent. The completed actual-use consumption is inherited at its true scope; this P2 adds no whole-carrier approval there.

## Responsibility and handoff

I have read the new full paragraph against P39–47 and then as a continuous English thought, including its absent-note policy, before handing this P2 to root. The original all61 paired source/English check and independent continuous English read remain valid for the unchanged material. Native QA will verify the separate full successor structurally; it cannot confer literary acceptance.

Root may place this P2 in the stated producer domain, after which I will personally compare its bytes and freeze it for the original independent continuation. C2/A2 need only examine the real P42 successor and the preservation of accepted P29/P53, not repeat the whole chapter or reopen the unrelated roots. Until that result, SU1703 remains a complete produced working draft with this one local joint pending, not an installable accepted unit. No receipt, global name change, Chinese patch, formal prose write or M6/M7 action is performed.
"""
(s/'1703-three-surfaces-P2.md').write_text(out);z=(s/'1703-three-surfaces-P2.md').read_bytes();print('P2',len(z),h(z));print('JSON',len(bb),h(bb));print('EN',len(after['en'].encode()),h(after['en'].encode()))
print('SOURCE/NEW-CONTINUOUS')
for n in range(39,48):print(n,src['paragraphs'][n-1]['zh_critical'],b['segments'][n-1]['en'])
