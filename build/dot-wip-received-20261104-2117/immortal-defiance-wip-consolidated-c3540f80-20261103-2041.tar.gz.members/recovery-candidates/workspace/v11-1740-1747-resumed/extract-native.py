from pathlib import Path
import sys,json,dataclasses,hashlib
b=Path(__file__).resolve().parent
sys.path.insert(0,'scripts');import novel_pipeline as n
*_,c,h=n._current_corpus_for_assembly()
ids={f'SU-{i:06d}' for i in range(1739,1748)}
us={u.source_unit_id:dataclasses.asdict(u) for u in c.units if u.source_unit_id in ids}
ps=[dataclasses.asdict(p) for p in c.paragraphs if p.source_unit_id in ids]
x={'critical_sha256':h,'units':us,'paragraphs':ps}
(b/'source-reading.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
(b/'source-lock.json').write_text(json.dumps({'critical_sha256':h,'units':us},ensure_ascii=False,indent=2)+'\n')
for uid,u in us.items():
 rows=[p for p in ps if p['source_unit_id']==uid]
 (b/'working'/f'{int(uid[3:])}-zh.txt').write_text(u['heading_critical']+'\n'+'\n'.join(f"P{p['ordinal']} [{','.join(p['patch_ids'])}] {p['zh_critical']}" for p in rows)+'\n')
 print(uid,u['heading_critical'],u['declared_occurrence'],u['paragraph_count'],u['critical_sha256'], [(p['ordinal'],p['patch_ids']) for p in rows if p['patch_ids']])
print('TOTAL',sum(us[i]['paragraph_count'] for i in ids if i!='SU-001739'),'GLOBAL',h)
