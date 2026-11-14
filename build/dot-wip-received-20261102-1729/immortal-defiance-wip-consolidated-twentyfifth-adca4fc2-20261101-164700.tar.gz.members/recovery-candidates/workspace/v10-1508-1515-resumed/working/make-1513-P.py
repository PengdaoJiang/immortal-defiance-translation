from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1];d=b/'local-surfaces-03/producer';d.mkdir(parents=True,exist_ok=True);s=json.loads((b/'source-reading.json').read_text());en=(b/'working/1513-en.txt').read_text().splitlines();notes={19:'The Chinese reads 修饰 ("adornment" or "to embellish") where this passage concerns the Cloud Sea cultivators repeatedly trying to form formations. The translation follows those cultivators as the actors; it does not establish a correction of 修饰 to 修士 ("cultivators").',28:'The Chinese says 上方 ("the upper position" or "above"). The translation takes this as superiority in the fight, alongside the stated restriction on Hongshanzi\'s movement, rather than asserting a position overhead. It does not change the Chinese to 上风 ("the upper hand").'}
cs=[]
for n in notes:
 p=next(p for p in s['paragraphs'] if p['paragraph_id']==f'SU-001513-P{n:04d}');cs.append({'source_paragraph_id':p['paragraph_id'],'source_sha256':p['critical_sha256'],'zh_critical':p['zh_critical'],'en':en[n-1],'notes':notes[n]})
(d/'carriers.jsonl').write_text(''.join(json.dumps(c,ensure_ascii=False)+'\n' for c in cs))
