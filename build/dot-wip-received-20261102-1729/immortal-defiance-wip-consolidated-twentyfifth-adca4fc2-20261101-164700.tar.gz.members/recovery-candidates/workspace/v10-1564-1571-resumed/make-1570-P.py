from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parent;h=lambda x:hashlib.sha256(x).hexdigest().upper();ss=json.loads((b/'SU-001570-source.json').read_text());p=ss[4];en='“Origin of earth—Zero Burial!”';re=b/'1570-zero-burial-research-P.md';rh=h(re.read_bytes())
s=f'''# SU1570 P5 — new complete invocation, original P

Actual producer `/root/resume_1331_1338_drafts`, 2026-10-31. Proposed formal domain `data/editorial/m5/local-20261031/v10-1564-1571/local-issues/producer/1570-zero-burial-P.md`. Root alone places this original; I then personally cmp/freeze before different C/A. This file proposes one complete carrier with **null segment note**, not acceptance of the whole57-paragraph unit.

## Source and exact carrier

Source SU-001570, actual heading第1580章 激战, full critical SHA256 `A08893ED315C46E5E2C438C92CC5494116BFA0F95B9CECAD1BBAD7032EB2B08D`.
{p['paragraph_id']}, source_line{p['source_line']}, critical/diplomatic SHA256 `{p['critical_sha256']}`, patch_ids=[]:

> {p['zh_critical'].strip()}

Whole proposed English (UTF-8 {len(en.encode())} B / `{h(en.encode())}`):

> {en}

Whole segment note: **null**. Quotation/dash/terminal exclamation are part of the exact payload. No frozen predecessor is overwritten. The already held1565/66/68 cases and new1569ready unit are separate.

## Actual local evidence and accountable selection

I read the complete57 source paragraphs, with a new full read17:08:31, and actually checked P38's source patch (only duplicated纷纷 removed). P5 itself has no patch. P3–4: the old gray-robed attacker produces a round transparent bottle of yellow earth, breaks it, and sweeps the earth outward; it multiplies and gathers into a huge mass. P5 is his explicit invocation. P6 the mass rises toward the golden Spirit-Subjugating Seal. P10–12 involve all three attackers' earth/ghost nails/blood ice; P13–15 are their shouted土崩、魂杀、冰动, and P16 the target palm shatters. The later apparent conversion of wounded flesh toward earth is not proof of one unique doctrinal meaning of零. This named utterance is more than a freely described object: I do not use lowercase, pinyin, or absence of a head item to exempt it from independent scrutiny.

Finite check of current TECHNIQUES, OTHER,0080 and CULTURE item-name/projection entries found no direct葬零 naming permission. The substring魂杀 hits an unrelated Soul-Devouring Slaughter, First Form owner; that does not authorize this invocation. Parent also reported no held precise positive for葬零. I have not searched the entire project history or claimed global absence. Existing Origin usage supplies the general source category本源, but it does not automatically approve the new whole大地本源，葬零 construction. This P submits that whole clause, including **Origin of earth**, to the local independent judgment. Earth is the source material, not planet Earth, a new god, or the Earth Mansion artifact.

Selected **Zero Burial** keeps葬 as burial and零 as an audible, visibly unusual zero component. It is a coined English name for the source's terse utterance, not a professional translation allegedly attested in a real religion. Capitalization marks the invoked formula; the origin prefix remains Origin of earth, with earth a material/element designation. The dash carries the source's abrupt linking comma without adding a separate explanatory sentence or stating whether the Origin itself is being buried. I accept the cost that an English zero may sound mathematical/modern and that a compact noun compound leaves the precise internal syntax unresolved. The English does **not** assert that zero is an actual target being buried, that all matter becomes literal zero, that the victim has already died, or that the spell acts by absolute nothingness. The next paragraph's moving earth, not a new explanatory gloss, supplies the concrete action.

## Real competitors, not nominal options

- **Burial into Nothingness / Bury to Naught** make a strong final-erasure goal immediately intelligible, and have smoother fantasy cadence. But into/to imposes a resultative relation absent from the compact Chinese, and the visible attack still involves solid earth; annihilation into a distinct Void is not demonstrated. This is a genuine literary advantage/cost, not a ban on semantic adaptation.
- **Falling Burial / Scattering Burial** preserve a real nonnumeric零 sense supported by the dictionary and the earth's movement/collapse. Yet they select a specific downward or dispersal mechanism where P6 first rises and where the eventual shattering is a combined attack. The movement does not uniquely resolve the name.
- **Earth Burial** is immediately natural and contextually strong, but consumes the prefix's earth again while dropping零's distinct component. **Burial of Zero** overcommits零 as object; **Zeroing Burial** adds an explicit zero-producing process.
- **Zangling** retains the sound and avoids selecting one sense prematurely, but loses the written burial/zero or falling tension and supplies no independent scope from pinyin alone. It is a serious sound-preserving competitor, not automatically accepted nor excluded merely because unfamiliar.
- **Burial of Spirits / Spirit Burial** might fit the neighboring ghost attack, but it would read零 as灵 and conflate the gray man's earth with the black-robed woman's ghosts without a source patch. No such correction is proposed. Other lián/ethnonym/surname readings have no local person/ethnic evidence.

## Research and annotation decision

Necessary retained attachment: `data/research/m5/local-20261031/1570-zero-burial-P-sources.md`, {len(re.read_bytes())} B / `{rh}`. I directly read the Ministry of Education's relevant零 entry at17:10, which includes numerical, remainder, falling and scattered senses. The research is an actual lexical boundary, not evidence that the whole葬零 is a historical doctrine. No existing English edition, platform catalog or narrative metadata was used.

Null note is intentional, but does not claim ambiguity disappears. The proposed two-word coined name preserves an overtly strange component instead of silently regularizing the Chinese; readers are not given a fraudulent corrected source or a physical zero theory. A reader note listing all dictionary possibilities would break this single shouted beat without resolving its fictional sense. This is a literary choice subject to C/A, not a rule that honest internal explanation excuses a misleading name. If C finds Zero's mathematical construal materially misdirects this actual carrier, the full name must be reconsidered, not automatically saved by a note.

## Scope and next responsibility

This P covers **only P5 full English/null**. P3–4/P6/P10–17 are source context, not English payload signed by this chain. The three later source shouts are still ordinary local delivery decisions, not falsely approved whole new techniques under this name. No new character name or Chinese amendment is proposed. C must test this actual prefix/name/voice, senses and costs; A must dispose of that complete chain. The rest of1570 continues in my original authorship while only this dependency is held.
'''
f=b/'1570-zero-burial-P.md';assert not f.exists();f.write_text(s);print(f.name,len(f.read_bytes()),h(f.read_bytes()));print(re.name,len(re.read_bytes()),rh)
