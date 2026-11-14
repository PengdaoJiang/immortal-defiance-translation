from pathlib import Path
import json,hashlib,datetime
R=Path('.');S=Path('[historical staging path omitted]')
a=json.loads((R/'translation/en/units/SU-001170.json').read_text());b=json.loads((R/'translation/en/units/SU-001174.json').read_text());old=a['segments'][63]['en'];tail=old[old.index(' The words from the jade slip'):];new=b['segments'][39]['en']+tail
note="The same Chinese sentence is recited again in SU1174P40; its wording is retained here as the same refrain, although here it is recalled from the jade slip in Wang Lin's mind, not spoken by an identified voice. ‘Inscribe resolve’ chooses an imperative reading of 铭志, and ‘imprison Heaven's Way and seal it fast’ takes 天之道 as the object of both verbs. A noun-like ‘resolve, engraved’ and a different division of 囚封天之道 remain possible. ‘One obsession’ gives 执念 an insistent coloring; it does not establish a named doctrine, a voluntary oath, a known speaker or a completed imprisonment of Heaven. The following paragraph expressly says that Wang Lin does not fully understand the sentence and that it admits several interpretations. The Chinese is unchanged."
# Local explanatory note must not disclose future wording or role; remove future-anchor info from reader note.
note="This compressed recitation admits more than one reading. ‘Inscribe resolve’ chooses an imperative reading of 铭志, and ‘imprison Heaven's Way and seal it fast’ takes 天之道 as the object of both verbs. A noun-like ‘resolve, engraved’ and a different division of 囚封天之道 remain possible. ‘One obsession’ gives 执念 an insistent coloring; it does not establish a named doctrine, a voluntary oath, a known speaker or a completed imprisonment of Heaven. These words are recalled from the jade slip in Wang Lin's mind, not identified as an audible voice. The Chinese is unchanged."
paths=['translation/en/units/SU-001170.json','translation/en/units/SU-001174.json','translation/en/units/SU-001185.json','data/editorial/m5/local-20261030/v09-1163-1170/production-notes.md','data/editorial/m5/local-20261030/v09-1171-1178/local-issues-01/adjudication/scripture-carriers-A.md','data/editorial/m5/local-20261030/v09-1179-1186/production-notes.md','data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-CU-producer.md','data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md','data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.cultural-20261022.producer.reading.json','data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.cultural-20261022-adjudication/adjudication.json']
rows='\n'.join(f'| `{p}` | {(R/p).stat().st_size} | `{hashlib.sha256((R/p).read_bytes()).hexdigest().upper()}` |' for p in paths)
text=f'''# TR-V09 local production seam — SU1170P64 recitation

task_id: /root/resume_1307_1314_drafts
role: producer
stage: M5
scope_id: SU-001170-P0064
formal_target: data/editorial/m5/local-20261030/v09-1459-1467/local-issues/producer/1170-recitation-seam-P.md
candidate_at_utc: {datetime.datetime.now(datetime.timezone.utc).isoformat()}
state: unfrozen candidate; root placement and my actual domain confirmation required

## Actual new responsibility and proposed disposition

I propose one complete paragraph-plus-note successor for the volume's repeated recitation, not a correction of every Heavenly Dao phrase. Original SU1170 author remains `/root/complete_su220_draft`; that author is unavailable, and I do not impersonate its reply or full chapter checks. This is my new volume-producer literary integration judgment. The original complete draft and production notes remain immutable. No Chinese, title, other paragraph or older P/C/A is changed here; no accepted status is claimed.

The exact Chinese sentence in1170P64 is repeated verbatim in1174P40. At1170 it is recalled from a jade slip;1171P1 expressly leaves its meaning uncertain. At1174 an unlocated plurality of voices recites it, alongside two further passages.1185P38 subsequently joins the wording into one mental utterance with specific Chinese omissions. I actually read1170P61–64,1171P1–2,1174P39–43 and1185P37–39 in generated Chinese and installed English, the full effective1174 A, full current production notes for both writers, current CULTURE197 item_records/18 in full, corresponding current A18, P-CU L28–44 and the complete old CULTURE A. I did not reread all old chain or all three chapters.

The existing1170 rendering is intelligible and not uniquely disproved. Its nominal opening and linked infinitives sustain meditation; boundless ordeals is licensed generic language, not an erroneous named Boundless Ordeal. Later1174's independent A accepts an imperative opening, a clearly joint object and a more insistent fragment. I select the already accepted1174P40 verse verbatim here so that an exactly repeated remembered sentence is audibly recognizable when the voices emerge and when the full sequence coalesces. The new note confines itself to uncertainties already present at1170 and does not reveal later voices, the other two stanzas, true-self explanations or future plot. It is mandatory for this proposed new joint object, not a rule requiring notes on every repeated sentence.

## Current root boundary, not mechanical global normalization

Current CULTURE NOM-000197, item_records/18, selects **the Heavenly Dao**. Its current A inherits the complete old A. P-CU L38 expressly withdraws early BZ **Heaven's Dao**, allows **the Dao of Heaven** conditionally in ordinary exposition, and controls the Heavenly Dao opening. This excludes pretending the old BZ phrase remains the current technical head. It does not, by itself, decide this poem's 天之道 segmentation or annul a later exact local recitation decision.1174 A explicitly accepts **imprison Heaven's Way and seal it fast** as the two verbs with天之道 as object while preserving other cuts. I therefore do not mechanically impose **the Heavenly Dao** on1170 or rewrite1174/1185. The reason for this successor is the exact repeated verse and inherited valid local interpretation, not a blanket ban on a possessive construction.

Retaining1170's distinct early English would leave two legitimate readings visible, but the text does not identify a changed Chinese wording or a new interpretive paraphrase at that point; the reader loses the exact echo across the volume. Standardizing the whole identical first stanza makes the repetition perceptible, with the accepted imperative and obsession coloring honestly disclosed rather than presented as uniquely literal. A complete new carrier remains necessary because the surrounding narrative is not1174's utterance situation. Different C/A must decide this actual choice; the old1174 A is not claimed to have reviewed1170's new full paragraph or new note.

## Source and complete proposed joint object

Generated1170P64:
> “铭志，囚封天之道，众生需渡无量劫，离开深狱一执念，奉至修真行……”王林脑中回荡之前那骸骨旁玉简的内容，望着眼前这个七彩的世界，默默的点了点头。

Previous entire English:
> {old}

Proposed entire P64.en:
> {new}

Proposed entire P64.notes (mandatory; previously absent):
> {note}

The prose after the closing quotation is byte-identical to the old P64 tail: the jade-slip recall, skeleton adjacency, gaze and silent nod remain. No audible speech is assigned. The existing heading and its inherited refrain remain unchanged. Only P64.en and P64.notes would change in prose; root would additionally update the top-level production-notes pointer after proper chain closure. My old/full-volume selfcheck is not being fabricated; I read the proposed carrier, note and cited short surrounding sequence as this new intervention.

## Exact necessary originals

| Path | Bytes | SHA256 |
|---|---:|---|
{rows}

The generated paragraph original is `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`, SHA BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD. Current CULTURE reading view declares original producer F450433C557DE1A7D47F39BB46CC0E270A04DEF9629B33D91BDBC809432CD851 at its exact Git340 input, not an invented rewritten original. No external English edition or new external research.

This candidate affects only1170P64. Other valid volume-production evidence and all unmodified unit responsibility remain inherited. It is not M6, a source emendation, formal installation or a produced-volume claim.
'''
p=S/'1170-recitation-seam-P.md';p.write_text(text);print(p,len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest().upper())
(S/'1170-recitation-seam-payload.json').write_text(json.dumps({'en':new,'notes':note},ensure_ascii=False,indent=2)+'\n')
