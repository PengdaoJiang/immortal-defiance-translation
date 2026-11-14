from pathlib import Path
import hashlib,json
b=Path(__file__).resolve().parent;h=lambda x:hashlib.sha256(x).hexdigest().upper();ss=json.loads((b/'SU-001565-source.json').read_text());p=ss[12];f=b/'SU-001565-en.txt';ens=f.read_text().strip().split('\n\n');old=ens[12];new=old.replace('Even his bones trembled beneath that sword, until at last the repulsive force gathered in his index finger.','Even his bones trembled beneath that sword. At last, the repulsive force gathered in his index finger.');assert old!=new;note='The source reads zhizhi (直指, “point straight at”) before the force “finally gathers” in the finger. The English does not reproduce that irregular pointing phrase; it states the gathering separately, without setting a limit on the trembling. This does not establish 直至 (“until”) as corrected Chinese.'
s=f'''# SU1565 P13 — P2 response to the actual independent C

Actual continuing producer `/root/resume_1331_1338_drafts`, 2026-10-31 17:19–17:20 UTC. Intended formal original `data/editorial/m5/local-20261031/v10-1564-1571/local-issues/producer/1565-finger-endpoint-P2.md`. Root is the sole domain writer; this new candidate must be placed then personally cmp-frozen. Original P and C stay byte-for-byte intact. This is one replacement whole carrier/whole mandatory note, not a new full53-paragraph self-check or an A.

## Response and exact chain

I actually read the **complete** formal `local-issues/counter-review/1565-finger-endpoint-C.md` on17:19:15,16730 B / `3BB11235FB8B7D8BB8BB760349F5E5AE2E52AF2F63F2B179C93BE9960A03C0C4`, independent C `/root/review_1470_1475_surfaces`. It judges my original `local-issues/producer/1565-finger-endpoint-P.md`,8074 B / `A30572FC4981C5EB8260A380250F677F41BBDC83E22BF6ABECD262BB256AC328`.

**I accept the substantive narrow return.** My original `until at last` attached immediately to the bone-trembling sentence, and my original note expressly gave movement **and trembling** an endpoint. The force's eventual gathering is positive evidence of a final motion/event, but not enough to assign the same temporal boundary to all accompanying trembling. C correctly retained my denial of all pain ending; I do not recast its objection as that easier, already excluded claim. Nor do I claimP14's finger tremor proves every bone must still tremble. Its separate effort to steady the finger does, however, make it especially unwarranted to silently treat arrival and bodily stabilization as the same event. I withdraw the until/and trembling endpoint combination, not the whole surrounding passage.

This P2 chooses the lower-commitment independent-final-event route I had previously listed. A complete new actual wording, not C's hypothetical suggestion or an old note patched halfway, is submitted below. A still must judge it with the surviving directional loss and C history; no three-way agreement is preclaimed.

## Exact source / complete new payload

`{p['paragraph_id']}`, source_line{p['source_line']}, critical/diplomatic SHA256 `{p['critical_sha256']}`, patch_ids=[]:

> {p['zh_critical'].strip()}

Entire new English, {len(new.encode())} B / `{h(new.encode())}`:

> {new}

Entire new **mandatory** note, {len(note.encode())} B / `{h(note.encode())}`:

> {note}

The first two English sentences are byte-identical toP1. The old final sentence is replaced by two sentences; its entire former until link is gone. The whole old269-byte note is replaced, not retained with a contradictory disclaimer. The previous English269 B / `E8048A411FC1854B1AFB3A8BA869A3AD6270CD21B5CF2BB751E70C108FABAD11` and note269 B / `7EC4916669AB77ECF91DB9BF9326DDDA77D978ABE8D6EF0130761FFD39E6EE10` remain in frozenP1 and are not the current proposal.

## Why this successor is narrower, and what it loses

The final **At last** directly represents最终. It locates the force's gathering after the preceding motion but is not a subordinating until clause that bounds the duration of骨颤. The bones tremble in an independent sentence. No then ceased, grew still, stopped hurting, steadied or vanished is added. Gathering itself remains explicit; the passage is not reduced to an indefinite moving force that never reaches the finger. Body→right arm→index finger remains the source's local movement, not a new left/right ambiguity.

The cost is real: **the written pointing junction直指 is not positively reproduced in the English main text**. Separate sentences smooth the irregular connection and weaken a possible direct vector/pointing emphasis. I acknowledge that loss in the whole mandatory note. The note cannot turn the loss into evidence; the actual reason for this choice is to retain the explicit final event without assigning a narrower physiological time boundary than the local syntax supports. C/A can still find the lost pointing cue too important and require another full proposal.

The directional alternative remains viable: the whole process could be described as pointing/driving straight onward toward the finger. It has P12's explicit direction in its favor. But the visibleP13直指 is followed by a full clause with这股排斥之力 as subject, not by a simple finger object; writing a sword that points at the already-gathering force risks splitting the simile into two agents. Recasting the force itself as driving straight into the finger supplies a subject/link not overtly given by this exactjunction. It may be a good literary solution, but it is not automatically more literal merely because it containsstraight.

The old temporal solution's gain in momentum remains acknowledged; it was not based solely on a near-homophone. Nevertheless, the specific attachment and the old note's movement-and-trembling claim made an additional commitment. P2 does not preserve that commitment through a vague note saying the tremor might somehow continue despiteuntil. A visible uncertainty mark in the body would expose the Chinese hitch more strongly, at the cost of interrupting the pain/force movement. The current new whole note exposes it without declaring the main text a repaired Chinese reading.

## Bounded recheck and exclusions

I reread the actual localP12–P16 with the newP13 carrier: force selected from the rejection between bloodline immortal power and Daogu power; expansion toward the right index finger; the current soft-sword simile and bone tremor; P14's finger shaking and deliberate control under continued pain; P15's burst on contact with the circular glyph; P16's steady finger. P12 stays context, not a second source correction. P8/P31 source patches remain unrelated. No claim of a new anatomical mechanism, stopped global pain, bone fracture, literal flexible-sword artifact, or healed body appears.

The complete53-paragraph first bilingual and separate continuous-English checks already performed by this same P remain valid. Later prefreeze1565P22/P28 accepted measure-root restorations to incense-span are separate ordinary production responsibility, not asserted approved by this source C/A and not changes to the frozenP1 object. The only local independent object here isP13 whole English plus the new whole note.

No external lexical/medical claim or new research attachment is required for this source-English syntax decision. No existing English translation, source amendment, formal installation or Git change was made. The new candidate remains held until actual independent C/A of these bytes; honest note or previous C's hypothetical preference is not approval.
'''
f2=b/'1565-finger-endpoint-P2.md';assert not f2.exists();f2.write_text(s);ens[12]=new;f.write_text('\n\n'.join(ens)+'\n');p2=b/'segment-notes.json';ns=json.loads(p2.read_text());ns.setdefault('1565',{})['13']=note;p2.write_text(json.dumps(ns,ensure_ascii=False,indent=2)+'\n');print(f2.name,len(f2.read_bytes()),h(f2.read_bytes()));
for i in range(11,16):print('P',i+1,ss[i]['zh_critical'],'\n',ens[i])
print('NOTE',note)
