from pathlib import Path
import json,hashlib,datetime
R=Path('.');S=Path('[historical staging path omitted]');D='data/editorial/m5/local-20261030/v09-1459-1467';H=lambda b:hashlib.sha256(b).hexdigest().upper();J=lambda s:json.dumps(s,ensure_ascii=False)
p=R/'translation/en/units/SU-001170.json';old=p.read_bytes();assert H(old)=='ABC066E7CDF7BE0DF052E51534C801EA5F220D298030891571BA3DCA2FE8CF41';j=json.loads(old);payload=json.loads((S/'1170-recitation-seam-payload.json').read_text());assert H(payload['en'].encode())=='968E59C3686B642A0C6EF7962EC56915F1FB3A9133FF8C7FDE8D0FB98D6555DD';assert H(payload['notes'].encode())=='AC54004C0B5D75A14A9C2D6221D2C185E1F7F4F788A342165015543C840AC419'
chain=[('producer/1170-recitation-seam-P.md',8511,'0893C257186B2848F3CBA91827270BFAB1E31066D55A73E2FAC1FF00BF6BFBE7'),('counter-review/1170-recitation-seam-C.md',8373,'A52F7F68862130B959FA372A200F9562FEA8462066F6F1C81AC6B743FA7A01EF'),('adjudication/1170-recitation-seam-A.md',12316,'7ECE739801AF01F534C8CB570B05369270B471DAC08BAADC65893E48251D6E78')]
for q,n,h in chain:b=(R/D/'local-issues'/q).read_bytes();assert len(b)==n and H(b)==h
before=j['segments'][63]['en'];assert 'notes' not in j['segments'][63];oldline='      "en": '+J(before)+'\n';newline='      "en": '+J(payload['en'])+',\n      "notes": '+J(payload['notes'])+'\n';assert old.count(oldline.encode())==1;new=old.replace(oldline.encode(),newline.encode(),1)
np=D+'/production-SU1170-R3.md';on=j['notes'];nn=on+'\n\nNarrow recitation-seam successor by /root/resume_1307_1314_drafts: '+np
ob=J(on).encode();nb=J(nn).encode();assert new.count(ob)==1;new=new.replace(ob,nb,1);expected=json.loads(old);expected['segments'][63].update(payload);expected['notes']=nn;assert json.loads(new)==expected;(S/'SU1170-R3.json').write_bytes(new)
assert expected['segments'][:63]==j['segments'][:63];assert expected['chapter_title_en']==j['chapter_title_en'];assert payload['en'][payload['en'].index(' The words from the jade slip'):]==before[before.index(' The words from the jade slip'):]
rows='\n'.join(f'| `{D}/local-issues/{q}` | {n} | `{h}` |'for q,n,h in chain)
body=f'''# SU1170 — final narrow recitation-seam successor

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope_id: SU-001170-P0064
formal_target: {np}
confirmed_at_utc: {datetime.datetime.now(datetime.timezone.utc).isoformat()}
base_producer_task_id: /root/complete_su220_draft
state: complete candidate combination pending root placement and actual domain confirmation

## Effective disposition actually consumed

I have actually read the complete frozen P/C/A listed below. The actual independent A `/root/adjudicate_v09_pending_chains` accepts the exact whole P64.en and whole mandatory new P64.notes, with no new literary required change. C is `/root/review_1334_source_control`; P is my present actual identity. The original SU1170 producer `/root/complete_su220_draft` is unavailable; this is not its reply, not its new self-check, and not a reassignment of the chapter to me.

| Exact current object | Bytes | SHA256 |
|---|---:|---|
{rows}

The accepted new paragraph preserves the precise audible echo of the identical Chinese first stanza at1174P40, while the narrative tail remains the original1170 memory of jade-slip words. I consume A's actual independent choice, not a claim that repeated Chinese or the older1174 A automatically approves this new location. Its real costs remain explicit: imperative Inscribe resolve rather than the original nominal Resolve, engraved; a joint object for the two verbs; and One obsession rather than the calmer unwavering resolve. The original alternatives remain intelligible and are not proven wrong. The source does not say Wang Lin has reworded the quotation or fully understood it;1171's uncertainty remains intact.

The new whole note is mandatory, not optional attachment prose. It exposes those actual choices without saying that all ambiguity survives equally in the English. It does not identify the unknown author/speaker, establish a named doctrine or voluntary oath, diagnose a character, or declare completed imprisonment of Heaven. The phrase seal it fast means firmly, not rapid casting. The universal must/tribulations statement remains within the recitation, not narrator-certified success by all beings. The deep prison is not thereby identified with a particular mechanism of the seven-hued world. The nod is not an oath. A skeleton near the jade slip is not newly named its author. The note reveals no later voices, further stanzas or future answer.

The current ordinary concept head the Heavenly Dao and the withdrawn old technical Heaven's Dao are not conflated with this accepted local Heaven's Way verse. This successor is **not** an authorization for free global variants or a mechanical Dao-word replacement. The exact1174/1185 old paragraph/note combinations,1185's compressed omissions and1297's different recitation remain untouched. All effective competing readings and scope limits in the new C/A survive this assembly.

## Actual reading and inherited whole-chapter work

The original current production explanation `{on}` is30241B / `DA2609F61AE70F519A9EDF4F133EE167949503CC933F01D8536F62A66459DDF7`. I actually read that complete current explanation during the volume combination pass and inherit its original author's full64-paragraph draft/check responsibility. I did not newly translate or perform a whole64-paragraph bilingual/continuous-English self-check. My new actual paired reading for this intervention was1170P61–64,1171P1–2,1174P39–43 and1185P37–39, plus the exact current CULTURE root and old/local decisions listed in the frozen P. Current A's own wider27-paragraph reading belongs to A, not to me. C's full current domain document was actually read at08:25; root subsequently supplied its real08:19 domain-freeze fact. A's full exact domain document was actually read at08:33. Neither later statement rewrites earlier frozen process prose.

I now read the final P64 and whole note together and verified the final raw assembly against the accepted P/A string locks. This is the bounded new successor self-check, not a fresh claim of whole-volume or whole-chapter review. Generated source remains `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`, SHA `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`; exact source paragraph `SU-001170-P0064`, critical `A7466E834CB721475DCAB011FCFDDB986B0EA3F9BA577F49132174377422A612`, no paragraph patch. Unit critical remains `A6FDAE65C118D614638C55C1BCCA99F50AA2D5A702D144FA41CB5FF78281A589`; actual chapter is1184, not inferred fromSU1170. Existing English title **In Devotion, the Path of Truth** is unchanged.

## Exact complete new joint object

### P64.en

{payload['en']}

String UTF-8 SHA (no extra newline): `968E59C3686B642A0C6EF7962EC56915F1FB3A9133FF8C7FDE8D0FB98D6555DD`.

### P64.notes — mandatory, newly added; originally absent

{payload['notes']}

String UTF-8 SHA (no extra newline): `AC54004C0B5D75A14A9C2D6221D2C185E1F7F4F788A342165015543C840AC419`.

## Exact full-unit combination and base responsibility

Original formal path `{p.relative_to(R)}`: {len(old)}B / `{H(old)}`.
Final complete candidate `SU1170-R3.json`: {len(new)}B / `{H(new)}`.

The raw proof `1170-recitation-seam-R3-proof.json` reconstructs only `/segments/63/en`, the previously absent `/segments/63/notes`, and an append-only `/notes` suffix. The entire original top-level notes text, including **its first original production-notes edge**, is retained unchanged. The appended edge names this narrow successor and my responsibility only. The frozen P's earlier prospective wording about updating a pointer is not consumed as permission to replace that first edge or original base authorship. All other63 segments, metadata, status, source IDs, title, existing note states and raw formatting stay unchanged. The quoted-verse narrative tail is byte-identical to the original. Adding the new note necessarily inserts only its field line/comma in the P64 object; this is not whole-file reserialization.

Root alone retains the original old version, places this note/proof, installs the exact confirmed full-unit bytes and prepares the final volume manifest/native subject. Source paragraph and draft counts do not increase. The new A accepts this one joint object, not the whole chapter or volume. No Chinese patch, M6/M7, external edition, metadata approval, receipt allocation or formal writer action is performed by this producer.
'''
q=S/'production-SU1170-R3.md';q.write_text(body)
proof={'task_id':'/root/resume_1307_1314_drafts','base_producer_task_id':'/root/complete_su220_draft','old':{'path':str(p.relative_to(R)),'bytes':len(old),'sha256':H(old)},'new':{'candidate':str(S/'SU1170-R3.json'),'bytes':len(new),'sha256':H(new)},'notes_candidate':{'path':str(q),'bytes':len(q.read_bytes()),'sha256':H(q.read_bytes())},'exact_changes':[{'json_pointer':'/segments/63/en','before':before,'after':payload['en']},{'json_pointer':'/segments/63/notes','before_exists':False,'before':None,'after':payload['notes']},{'json_pointer':'/notes','before':on,'after':nn}],'raw_operations':[{'before':oldline,'after':newline},{'before':J(on),'after':J(nn)}],'preserved_original_first_notes_edge':True,'other_63_segments_equal':True,'quoted_verse_narrative_tail_equal':True};pf=S/'1170-recitation-seam-R3-proof.json';pf.write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
for p in [S/'SU1170-R3.json',q,pf]:print(p.name,len(p.read_bytes()),H(p.read_bytes()))
