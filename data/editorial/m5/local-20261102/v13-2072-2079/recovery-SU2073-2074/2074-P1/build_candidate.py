import json, pathlib
root = pathlib.Path('immortal-defiance-translation')
out = pathlib.Path('m5-redo-su2074')
source = pathlib.Path('recovered-wip/recovery-candidates/workspace/v13-2072-2079-resumed/SU-002074-source.json')
src = json.loads(source.read_text())
eng = (out / 'english-paragraphs.txt').read_text().splitlines()
assert len(eng) == len(src['paragraphs']) == 54
notes = {
 1: 'UNRESOLVED SOURCE: critical text reads 如鬼哭似凄后. 凄后 is not repaired in the generated source. The English renders the secure ghost-weeping comparison and explicitly marks the parallel comparison as unclear; it does not invent a queen, aftermath, or an emendation to 凄吼/凄厉. This is a material source reservation and an unfinished local wording, not an unqualified installation-ready paragraph.',
 5: 'Source reads 莫说着仙罡大陆. The English follows the explicit not-only/on-the-continent versus beyond-the-continent contrast; no Chinese emendation is asserted.',
 6: 'Source reads 没有收到太大的影响. Receival/impact relation is expressed naturally in English without recording a Chinese change to 受到.',
 13: 'Anonymous utterance: no individual speaker is assigned. The comparison is to the two days immediately preceding former openings, while twelve days remain now.',
 14: 'Anonymous utterance; no unsupported attribution to Xuanluo, Jiudi, or another named Venerable.',
 15: 'Anonymous utterance; the alarming difference remains speech, not a newly explained mechanism.',
 20: 'Anonymous warning is not retrospectively attributed to Wufeng merely because he is explicitly named in P0021. Tomorrow deaths and the Venerables being injured remain projected consequences.',
 22: '神念 here carries a mental message; it is not translated as an original spirit or physical speech. P0046 separately retains 神识 as spiritual consciousness.',
 24: 'NOM-000409 effective cultural chain: the Three Impairments and Seven Ordeals. The Seven Ordeals are internally distributed through the Three Impairments, not seven additional flat punishments; no such explanation is added to this departure scene.',
 26: 'Nine heaven-reaching pillars are descriptive here, not the separately named Heaven-Reaching Gate. The gap only seems wider.',
 32: 'Master is an emotional master-disciple address, not evidence that the earlier formal severing of the relationship has been reversed. Wang Lin predicts that even the three protecting Venerables cannot enter.',
 33: 'The protection removes felt pressure, as if the sound had vanished. It does not assert that the storm itself has stopped. 近百 remains nearly one hundred, consistent with P0025/P0032 fewer than one hundred.',
 34: 'Wang Lin is the continuing speaker. 应该 retains inference: Gudao has probably realized the problem, not certified narrator knowledge of his reasons.',
 36: '再次断臂 is the narrative metaphor for reducing the party again, made explicit by P0037. Cut away another part of its strength retains the sacrificial loss without falsely depicting cultivators literally amputating arms or being killed.',
 38: 'The eleven are the Ascendant Heavenly Venerables who chose to attend, not the complete worldwide population of that rank.',
 44: 'Only the three refers to the three protectors and their protected party in the counterfactual, not a literal global count that excludes Wang Lin. No source numeral is changed.',
 45: 'Day count preserved: three days remain, one elapses, then the hundredfold surge. P0048 states two days before opening.',
 46: 'The collapse is now an actual event, unlike SU2073\'s earlier seeming instability. Spiritual consciousness remains distinct from minds, bodies, original spirits and a new cultivation realm; emptiness is lower-case physical/narrative space.',
 47: 'Critical text reads 看眼中看到的一切. English retains the explicit visual evidence and contrast, without claiming an approved 看→但 source patch. 似 remains seemed.',
 50: 'Gudao tells Xuanluo and the other two Great Heavenly Venerables to stay and makes the nearly one hundred other clansmen vanish. No death or destination is added.',
 52: 'Eight = Wang Lin, Gudao and the six previously present Great Heavenly Venerables. 千丈 remains one thousand zhang. The time sequence reaches the final pre-opening day before the Immortal Clan trio leave.',
 54: '两个时辰 remains two shichen; no conversion to clock hours, altered duration, or death is supplied.'
}
d = {
 'schema_version': 1,
 'source_unit_id': 'SU-002074',
 'source_critical_sha256': src['unit']['critical_sha256'],
 'status': 'draft',
 'chapter_title_en': 'The Right to Enter',
 'notes': 'New M5 producer candidate by /root/draft_unit_2074. Unfrozen temporary handoff, not recovered former-P work, acceptance, or M6/M7. All 54 critical paragraphs have ordered target segments; P0001 contains an explicit unresolved comparison marker for source 凄后 and is not unqualified final wording. Parent is sole formal writer. Domain placement and exact-byte producer confirmation are required before freezing. See the accompanying producer-evidence.md for scope, source reservations, naming chain and limits.',
 'segments': []
}
for p, e in zip(src['paragraphs'], eng):
    seg = {'target_segment_id': p['paragraph_id'].replace('-P','-T'), 'source_paragraph_ids': [p['paragraph_id']], 'en': e}
    if p['ordinal'] in notes:
        seg['notes'] = notes[p['ordinal']]
    d['segments'].append(seg)
(out / 'SU-002074.candidate.json').write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
print(out / 'SU-002074.candidate.json')
