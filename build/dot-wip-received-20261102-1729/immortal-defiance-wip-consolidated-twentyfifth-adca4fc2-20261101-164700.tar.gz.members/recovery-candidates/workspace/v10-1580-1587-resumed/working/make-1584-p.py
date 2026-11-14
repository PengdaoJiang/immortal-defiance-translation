from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1];x=json.loads((b/'source-reading.json').read_text());es=(b/'working/1584-en.txt').read_text().splitlines();ps={p['ordinal']:p for p in x['paragraphs'] if p['source_unit_id']=='SU-001584'}
notes={6:'The source says 地方, “place,” where this reading takes the man as the recipient of the food. The following paragraph describes him receiving it; the Chinese has not been changed to 对方, “the other person.”',41:'The source has 那, “that/there,” in the phrase about the right hand before Wang Lin’s eyes. Taking and holding the hand is a contextual reading of the inspection, not a correction of 那 to 拿, “take.”',52:'The source writes 半空, “midair,” after “remained dazed.” “For a while” reads this as a pause rather than placing Wang Lin physically in the air. The Chinese is unchanged.'}
for folder,nums,name in [('local-surfaces-04/producer',[6,41,52],'carriers.jsonl'),('local-culture-01/producer',[30],'1584-P30-carrier.jsonl')]:
 cc=[{'carrier_id':f'C{i:02d}','source_paragraph_id':ps[n]['paragraph_id'],'source_critical_sha256':ps[n]['critical_sha256'],'en':es[n-1],'notes':notes.get(n,'')} for i,n in enumerate(nums,1)]
 (b/folder/name).write_text(''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in cc))
 t='\n## 完整联合载体\n'
 for a in cc:
  p=next(p for p in ps.values() if p['paragraph_id']==a['source_paragraph_id']);t+=f"\n### {a['carrier_id']} / {p['paragraph_id']} / source_line {p['source_line']}\n\nZH `{p['critical_sha256']}` / patch_ids `{p['patch_ids']}`：\n\n{p['zh_critical'].strip()}\n\nEN：{a['en']}\n\nNOTES {'mandatory整必注' if a['notes'] else '空字符串，无注'}：{a['notes'] or '`""`'}\n"
  for k in ['en','notes']:
   d=a[k].encode();t+=f"\n{k}: {len(d)} B / `{hashlib.sha256(d).hexdigest().upper()}`\n"
 (b/folder/(name+'.reading')).write_text(t)
