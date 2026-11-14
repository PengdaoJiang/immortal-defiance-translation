from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent;s=json.loads((p/'SU-001568-source.json').read_text());e=(p/'SU-001568-en.txt').read_text().strip().split('\n\n')[42];h=lambda x:hashlib.sha256(x).hexdigest().upper();rr=(p/'1568-xuan-paper-research-P.md').read_bytes()
t=f'''# SU1568 P43 — Xuan paper in the spreading-cloud simile: bounded P

Actual continuing P `/root/resume_1331_1338_drafts`,2026-10-31. Intended original `data/editorial/m5/local-20261031/v10-1564-1571/local-issues/producer/1568-xuan-paper-P.md`. One whole carrier, expressly **null reader-note**. Root alone places formal bytes; my domain cmp/freeze must precede distinct C/A. No independent acceptance is claimed.

## Source and exact proposed carrier

Generated Chinese `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528B/BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD; manifest `data/source/history/source-units-8E0A7047DCB2.jsonl`,1370066B/8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141. SU1568actual《第1578章 天变》57paragraphs;unitcritical1BDAFAB32A7092A5F2A87ACE39F728019508A7D087F5041803741EB8082C5686. Target`SU-001568-P0043`,source_line96512,critical{s[42]['critical_sha256']},patch_ids[];wholeunitunpatched. All57source/English paragraphs compared16:54:18and a distinct full continuous English read completed16:55:16. Those checks do not resolve this new cultural correspondence independently.

Whole ZH:

{s[42]['zh_critical'].strip()}

Whole EN — {len(e.encode())}B/{h(e.encode())}:

{e}

**segment.notes: null.** No omitted internal placeholder, no invisible source correction, no mandatory note proposed.

## Positive material and literary basis

I propose **Xuan paper**, with the ordinary material head paper, rather than bare Xuan. Necessary new attachment: `data/research/m5/local-20261031/1568-xuan-paper-P-sources.md`,{len(rr)}B/{h(rr)}. Its actual available positive source is the [HKU University Museum and Art Gallery entry](https://ulearninglabs.umag.hku.hk/en/dictionaries/xuan-paper/),opened/read2026-10-31. It supplies that professional English name and the relevant ink-spreading property. The attachment distinguishes its successful access from UNESCO's blocked direct page and a failed Chinese-language link. None of those unavailable pages is silently promoted to evidence.

This is a culturally specific physical paper in a visual simile, not a fictional new artifact name. The spoken/painted comparison turns the expanding dark clouds into spreading ink on a sheet. Paper gives a reader an immediate material object; Xuan preserves the paper specificity and accepts a small unfamiliarity cost. Ink spreading remains overt in the English sentence, rather than an explanatory assertion tacked on about a manufacturing process. I do not claim all English readers know Xuan or that professional attestation alone guarantees better literary prose.

**Rice paper** is a genuine familiar rival and can evoke an East Asian painting surface economically. It is not dismissed as an impossible English expression. Here it foregrounds rice where the Chinese names a paper type; the actual material evidence does not justify defining that type by rice alone. It also risks recalling other rice-paper products irrelevant to this ink image. These are local reasons to prefer the more exact professional form, not a universal terminological ban.

**Calligraphy paper** is smoother functional English and can carry the ink association without an unfamiliar word. But it substitutes a use-category for the specific paper and may narrow the image toward written characters where the source describes spilled ink, not an act of calligraphy. **Painting paper** better accommodates the picture but remains generic. **Absorbent paper** puts the physical behavior before the reader immediately; it makes an explanatory property explicit while losing the source's particular cultural object. **Paper** alone is most unobtrusive but drops宣entirely. These are viable translation routes, not wrong merely because less exact. I choose Xuan paper because the head and the surrounding action keep the image legible while retaining the specific material.

The English does not state a province, period, recipe, local craftsman's presence, sizing grade or supernatural manufacture. A sheet is the ordinary count carrier for ink spread over paper, not an additional sheet literally appearing in the sky. Spilled retains洒's dispersed ink rather than changing it to a brushstroke or ink painting made by an identified artist. “Across” expresses outward extension; the image is not ink dripping downward through a hole. No added black-ink formula is necessary: the preceding clouds are already black, and the source leaves墨水unmodified.

## Full paragraph beyond the material noun

Sky darkening is gradual and reaches complete darkness. Thunder booms, apparently drawing closer to Wang Lin's mountain; seeming preserves似rather than certifying a measured approach. “His mountain” is local scene reference, not new property ownership. The final cloud sentence retains rolling and spreading; paper is a simile, not transformed physical terrain. The stillness of dust and stones is deliberately left to P45/P46; this paragraph does not tell the reader the hidden attackers or prematurely certify an artificial sky. No voice has been moved from Wang Lin into an external scientific narrator.

I propose no public note because the named material remains accompanied by paper and the visually explicit ink action. A gloss such as “Chinese painting paper” could further explain the unfamiliar word, but would insert an external narrator's cultural geography into a fast-building storm scene. The process evidence, professional limits and real loss/competition remain here; null note is submitted for independent judgment, not an exemption from it.

## Necessary local Chinese

P41: {s[40]['zh_critical'].strip()}

P42: {s[41]['zh_critical'].strip()}

P44: {s[43]['zh_critical'].strip()}

P45: {s[44]['zh_critical'].strip()}

P46: {s[45]['zh_critical'].strip()}

## Bounded status

The finite current cultural/materials/item/use search did not yield an actual old complete许可 for this paper use; root likewise holds no confirmed positive old boundary. This is not a claim that no record exists anywhere in project history. I do not use lower case or pinyin as automatic permission. The earlier draft's lower-case xuan became professional Xuan before freezing this P; no old locked object is overwritten. Only P43's exact whole carrier/null is submitted. Other57paragraph work remains my responsibility, and unrelated1569continues. No M6/M7, formal project edit, source patch or whole-volume acceptance.
'''
f=p/'1568-xuan-paper-P.md';assert not f.exists();f.write_text(t);print(f.name,len(f.read_bytes()),h(f.read_bytes()));print('research',len(rr),h(rr))
