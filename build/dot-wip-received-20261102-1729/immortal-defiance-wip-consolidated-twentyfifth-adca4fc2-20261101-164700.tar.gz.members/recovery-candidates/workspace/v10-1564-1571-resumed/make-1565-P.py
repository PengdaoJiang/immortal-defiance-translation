from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent;s=json.loads((p/'SU-001565-source.json').read_text());en=(p/'SU-001565-en.txt').read_text().strip().split('\n\n')[12]
note='The source reads zhizhi (直指, “point straight at”) before the force “finally gathers” in the finger. “Until” takes this as the endpoint of the described movement and trembling, not of all pain; it does not establish 直至 as a corrected Chinese reading.'
ns=json.loads((p/'segment-notes.json').read_text());ns.setdefault('1565',{})['13']=note;(p/'segment-notes.json').write_text(json.dumps(ns,ensure_ascii=False,indent=2)+'\n')
h=lambda x:hashlib.sha256(x.encode()).hexdigest().upper()
text=f'''# SU1565 P13 — 直指 at the force's gathering: bounded source-surface P

Actual producer `/root/resume_1331_1338_drafts`,2026-10-31. Formal intended original `data/editorial/m5/local-20261031/v10-1564-1571/local-issues/producer/1565-finger-endpoint-P.md`. Only root places formal bytes; my own domain comparison/freeze precedes a distinct actual C/A. This is one entire paragraph plus one mandatory reader note, not a Chinese patch or whole-chapter approval.

## Exact source and actually read continuity

Source `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`,80836528B/`BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`; manifest `data/source/history/source-units-8E0A7047DCB2.jsonl`,1370066B/`8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141`. ActualSU1565《第1575章 原点》53paragraphs,unitcritical `F53CC79B3B6450E80A30470C1AEEB363DB2C6CF87E9550FD944C8D19446DE904`. Full assigned Chinese458paragraphs actually read16:20:56–16:21:18,including all53here. ExactP12–15were revisited for this local decision, not an unseen suggestion that similar letters must be a typo.

Target `SU-001565-P0013`,source_line96308,critical `{s[12]['critical_sha256']}`,patch_ids empty. P8/P31have their different actual patches; neither authorizes changing this target.

ZH, complete (display indentation omitted):

{s[12]['zh_critical'].strip()}

Necessary context P12,source_line96307,critical `{s[11]['critical_sha256']}`:

{s[11]['zh_critical'].strip()}

P14,source_line96309,critical `{s[13]['critical_sha256']}`:

{s[13]['zh_critical'].strip()}

P15,source_line96310,critical `{s[14]['critical_sha256']}`:

{s[14]['zh_critical'].strip()}

## Proposed reading and its real cost

I propose **until at last** for the junction written直指before这股排斥之力最终凝聚其食指. This interprets the end of the sentence as the endpoint of the force's described inward-to-arm-to-index movement and associated trembling. The positive evidence is the explicit最终凝聚其食指in the same sentence, P12's intended spread toward the right index finger, P14's now-trembling index finger, and P15's subsequent deliberate finger contact. These are a local action sequence, not a claim to reconstruct the novelist's lost wording.

The exact graph直指ordinarily supplies directional pointing/aiming rather than the temporal conjunctionuntil. My rendering therefore sacrifices the visible directional predicate at that junction and makes the endpoint relation grammatically explicit. It must not be represented as a word-for-word translation or as an already installed直指→直至patch. Phonetic resemblance would not itself justify this reading.

A genuine lower-commitment alternative is to finish the sword/trembling description and follow with a separate sentence, **The repulsive force finally gathered in his index finger.** That retains the explicit final gathering but does not expressly assign a temporal endpoint to all preceding movement. It would still leave the literal直指predicate unrepresented. A more literal directional treatment, **pointing straight toward…**, can preserve指's directional force, but this actual syntax then offers the gathering force as its apparent target rather than the finger or a location. That is a real rival parse, not an impossible dictionary meaning; however, it risks creating a sword/force aiming relation not otherwise established in this physiological simile. The flexible sword is the comparison for the movement of the force, not clearly a second agent aiming at that same force.

A bracketed crux could preserve the grammatical obstacle more conspicuously in the main text, at the cost of breaking the bodily sequence. I chooseuntilfor its coherent local endpoint, with the exact source and uncorrected state disclosed in the mandatory note. I do not dismiss the alternatives merely for being less smooth, and the presence of a note does not excuse unsupported new action.

**The endpoint is not a claim that all pain has ceased.** P14explicitly retains agony and a trembling index finger; the following tracing intensifies pain. The current clause closes the preceding movement/trembling description at the force's concentration, without supplying recovery, intact meridians, anesthesia or a completed cure. A reader could hearuntilas a stronger stop to those immediately preceding effects than the Chinese's irregular junction guarantees; that is the actual temporal cost submitted for independent judgment, not erased by the note. If this stronger relation is rejected, the original locked P must be preserved and a complete successor chosen rather than silently deletinguntil.

P12is context, not an additional proposed correction: my draft uses the spread toward the right index finger, preserving蔓延and指's directional function without signing a missing到/至graph. Its local grammar is awkward, but I am not converting every irregular graph into a separate source case. P13is the specific place where I actually choose a temporal construction in place of a directional surface.

## Entire proposed English — {len(en.encode())} B / `{h(en)}`

{en}

## Entire mandatory segment note — {len(note.encode())} B / `{h(note)}`

{note}

## Whole-carrier scope, inheritance and boundary

The initial bodily pain remains abrupt; flexible sword is the source's simile, not a carried weapon or a named art. Twisting/stabbing, entry into the right arm, shredding flesh/meridians and even bones trembling are all retained without inventing bone fracture, amputation or a literal metal sword. The final finger is the already specified right index finger, not a changed hand. The short initial sentence and following comparison preserve sudden shock then sustained bodily movement; no new speaker or external observer appears.

Ordinary body-part/meridian and repulsive-force vocabulary uses the previously valid source-specific technical boundaries. There is no new named power in this paragraph and no foreign cultural fact requiring an external etymological dossier; no existing English novel text or platform catalog has been consulted. The other unit's already accepted roots do not automatically decide this source surface. Only this complete English-plus-note is submitted; the rest ofSU1565remains my drafting/self-check responsibility, with no claim to independent acceptance. The note is mandatory if this proposed text is accepted; a null-note smooth version is not this proposal.
'''
f=p/'1565-finger-endpoint-P.md';assert not f.exists();f.write_text(text);b=f.read_bytes();print(f.name,len(b),hashlib.sha256(b).hexdigest().upper());print('EN',len(en.encode()),h(en),'NOTE',len(note.encode()),h(note))
