from pathlib import Path
import json,hashlib
r=Path(__file__).parent;s=json.loads((r/'SU-001527-source.json').read_text());x=s[32]
en='With a sweep of his right hand, he slammed his severed left arm against the ground, raising a thunderous crash. He swung faster and faster, the crashes growing louder. At last he leaped up and began hurling abuse at Wang Lin’s corpse.'
nt='The source has yuejia juli (literally, “increasingly distance”) for the rumbling. “Growing louder” follows the accelerating blows here; a change in the sound’s reach or distance remains another possible reading.'
H=lambda v:hashlib.sha256(v.encode()).hexdigest().upper()
a=f'''# SU1527 P33 — accelerating blows and 越加距离

Actual producer `/root/resume_1331_1338_drafts`, same continuing P; 2026-10-31. Intended formal `data/editorial/m5/local-20261031/v10-1524-1531/local-issues/producer/1527-rumbling-distance-P.md`. Root places this original before my byte freeze. This is one full carrier with one complete mandatory reader note, not a Chinese correction or chapter acceptance.

## Actual source and bounded reading

Generated `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`, SHA256 `BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD`. `{x['paragraph_id']}`, recorded source line {x['source_line']}; critical SHA256 `{x['critical_sha256']}`; patch_ids {x['patch_ids']}. Diplomatic and critical identical. I read the complete54 source paragraphs of SU1527 in the initial batch reading and have now reread the entire source while producing the chapter. No other witness or English edition was consulted.

> {x['zh_critical'].strip()}

Nearby P30–32: the increasingly angry madman cannot think of a way to heal Wang Lin, tears off his own left arm without bleeding, holds it and glares at Wang Lin while speaking incomprehensibly. P33 explicitly has his right hand swing the torn-off arm onto the ground, producing loud crashes, and swing faster and faster. P34 says his subsequent cursing lasts days. P35 reattaches the arm, revealing a round mark; that later mark does not repair the current sound wording.

## Proposal and real alternatives

I read 越加距离 locally as an intensification of the crashing, rendered **the crashes growing louder**. This is an actual interpretive replacement of the odd visible distance wording, not a faithful verbatim rendering and not proof that a particular missing original graph was 剧烈. The strongest local positive evidence is repeated percussion with ever faster swings within escalating anger, initially already called 轰轰巨响. Loudness is a plausible progression; frequency increasing by itself does not logically prove amplitude increasing. That gap and loss of visible 距离 must remain acknowledged.

**the rumbling carried farther and farther** is a genuine competitor, turning the distance noun into expanding acoustic reach; loud repeated blows can spread through the scene. It preserves a distance dimension but supplies a direction and spreading mechanism that are not explicitly given. **the rumbling grew more distant** also supplies a direction of recession, without any stated departure of the madman, Wang Lin or the observing viewpoint. **the crashes came faster and faster** aligns closely with his faster swings, but largely repeats the preceding speed and does not preserve the distance word either. **the rumbling intensified** leaves intensity open between loudness and density, avoiding the exact amplitude claim at the cost of a more general account of the sound. A literal broken English “the rumbling increasingly distance” would expose the source irregularity but impair this violent comic passage; it remains possible in an editorial transcription, not my chosen literary body.

I select the more immediate acoustic reading because the episode's escalation is expressed through gestures and sound rather than travel or a receding listener. The note discloses that selection, not an excuse to assume that disclosure makes any reading acceptable. No additional source patch, no restored Chinese 剧烈 and no assertion that an authorized variant already exists. Omitting the note is a real smoother-reading alternative but would conceal this actual change from 距离 to loudness; I therefore require the note for this proposal.

My earlier accepted SU1507 P5 surface was a different scene and a different constrained decision. Its disposition does not establish a global translation of 距离 or authorize this new intensification. I am not importing its approaching-sound interpretation, its degree limit or its source note here. This is an independently scoped present carrier.

## Complete English and note

> {en}

English SHA256 without terminal newline: `{H(en)}`.

Mandatory note:

> {nt}

Note SHA256 without terminal newline: `{H(nt)}`.

Right hand holds/swings the left arm; the left arm is not turned into a third object or made self-moving. The first impact and subsequent accelerating swings remain, as do the sudden leap, the cursing's target and the source's corpse description. “corpse” is preserved as the source's scene designation although previous narration lets readers know Wang Lin is conscious; it is not a new death finding. No duration of the cursing is moved into this paragraph, and no bodily harm is inferred from the sound. Only the sound's 越加距离 span and its necessary English syntax are new local interpretation; the rest is the full carrier required for judgment.

Requested independent C/A: judge this whole carrier plus whole note, including the alternative reach/distance/density readings and the cost of an amplitude selection. Full chapter readiness waits only on its actual pending dependencies; unaffected work continues.
'''
p=r/'1527-rumbling-distance-P.md';p.write_text(a);(r/'1527-rumbling-carrier.json').write_text(json.dumps({'english':en,'note':nt},ensure_ascii=False,indent=2)+'\n');print(len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest().upper())
