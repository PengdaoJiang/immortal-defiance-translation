from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1];x=json.loads((b/'source-reading.json').read_text());es=(b/'working/1583-en.txt').read_text().splitlines();ps={p['ordinal']:p for p in x['paragraphs'] if p['source_unit_id']=='SU-001583'}
def make(folder,nums,notes):
 out=[]
 for i,n in enumerate(nums,1):out.append({'carrier_id':f'C{i:02d}','source_paragraph_id':ps[n]['paragraph_id'],'source_critical_sha256':ps[n]['critical_sha256'],'en':es[n-1],'notes':notes.get(n,'')})
 (b/folder/'carriers.jsonl').write_text(''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in out));return out
c=make(Path('local-culture-01/producer'),[22,30,32,53],{})
s=make(Path('local-surfaces-03/producer'),[42],{42:'The source says “strips of paper” here, after referring to dry branches, and writes 点绕, with 绕 meaning to wind or encircle. “Caught” follows the fire that rises in the same sentence; neither Chinese expression has been corrected.'})
for folder,cc in [('local-culture-01/producer',c),('local-surfaces-03/producer',s)]:
 t='\n## 完整联合载体\n'
 for a in cc:
  p=next(p for p in ps.values() if p['paragraph_id']==a['source_paragraph_id']);t+=f"\n### {a['carrier_id']} / {p['paragraph_id']} / source_line {p['source_line']}\n\nZH critical `{p['critical_sha256']}`；实际patch_ids `{p['patch_ids']}`：\n\n{p['zh_critical'].strip()}\n\nEN：{a['en']}\n\nNOTES（{'mandatory完整必注' if a['notes'] else '准确空字符串，无注'}）：{a['notes'] or '`""`'}\n"
  for k in ['en','notes']:
   z=a[k].encode();t+=f"\n{k}: {len(z)} B / `{hashlib.sha256(z).hexdigest().upper()}`\n"
 (b/folder/'carrier-reading.txt').write_text(t)
