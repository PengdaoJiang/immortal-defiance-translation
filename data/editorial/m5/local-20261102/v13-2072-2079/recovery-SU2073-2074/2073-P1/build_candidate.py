import json,hashlib,pathlib
root=pathlib.Path('immortal-defiance-translation');out=pathlib.Path('m5-redo-su2073')
srcp=pathlib.Path('recovered-wip/recovery-candidates/workspace/v13-2072-2079-resumed/SU-002073-source.json')
src=json.loads(srcp.read_text());eng=(out/'english-paragraphs.txt').read_text().splitlines()
assert len(eng)==len(src['paragraphs'])==63
notes={
3:'Source has 再次会的攀升. The English carries the explicit further-rise sense without proposing a Chinese patch.',
11:'Translate the approved critical 模样, not diplomatic 摸样. Paragraph patch: PATCH-GLOBAL-0002; the empty unit.patch_ids array does not negate this paragraph-level patch.',
19:'Source reads 为对方的能有如此强大赶到喜悦. The English expresses the evident gladness at the disciple\'s strength without editing the Chinese.',
29:'UNRESOLVED SOURCE: critical text reads 犯人, not 凡人. Candidate retains prisoners and does not silently emend to mortals. This anomalous object requires a source disposition before unrestricted installation.',
30:'Source reads 冒险传入其内. English entering preserves the motion into the realm without asserting a source correction to 闯入 or adding a teleportation mechanism.',
34:'UNRESOLVED SOURCE: critical text reads 在四周的一切未知. Candidate preserves 未知 as all that was unknown, rather than silently correcting to 位置 or deleting the anomaly. No cosmological claim about unknown regions is intended; source disposition required.',
38:'Source reads 此出现 and compares fifteen days before opening with one week previously. Candidate retains the original one-week comparison without correcting Chinese wording or regularizing the calendar.',
39:'Xuanluo\'s projected danger remains his concerned assessment. Complete twenty-seven stars, rendering insubstantial and fusion remain distinct stated conditions; no additional rank or star distribution is invented.',
40:'Golden Venerable comparison belongs to Wang Lin\'s knowledge from living among the Ancient Clan; it does not grant every twenty-seven-star clansman an Immortal Clan office.',
61:'Current accepted cultural successor: 天尊涅之地 is consumed once as the grounds of the Heavenly Venerable’s Nirvana Trials. The named trial system is not a cultivation realm. Wang Lin recognizes many people, without unnamed figures acquiring supplied identities.',
62:'Retains 许是 causal uncertainty and 似 collapse comparison; arriving auras are not asserted as the proven cause, and no actual collapse is added.'
}
d={'schema_version':1,'source_unit_id':'SU-002073','source_critical_sha256':src['unit']['critical_sha256'],'status':'draft','chapter_title_en':'An Alarming Change','notes':'New M5 producer candidate by /root/draft_unit_2073. Unfrozen temporary handoff, not recovered former-P work, acceptance, or M6/M7. All 63 critical paragraphs translated. P0029 犯人 and P0034 一切未知 remain explicit source reservations. Parent is sole formal writer; domain placement and exact-byte producer confirmation required before freezing. See producer-evidence.md for scope, naming chain and limitations.','segments':[]}
for p,e in zip(src['paragraphs'],eng):
 s={'target_segment_id':p['paragraph_id'].replace('-P','-T'),'source_paragraph_ids':[p['paragraph_id']],'en':e}
 if p['ordinal'] in notes:s['notes']=notes[p['ordinal']]
 d['segments'].append(s)
(out/'SU-002073.candidate.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print('Created',out/'SU-002073.candidate.json')
