import audit_reader as a,json
old=json.loads((a.JOB/'local-source-paragraphs.json').read_text('utf-8'))
ids={x['paragraph_id'] for x in old}
ids.update(f'SU-000988-P{n:04d}' for n in range(14,33))
ids.add('SU-001412-P0063')
cur={}
for line in (a.ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'):
 x=json.loads(line)
 if x['paragraph_id'] in ids:cur[x['paragraph_id']]=x
a.write('current-source-register.json',list(cur.values()))
diff=[{'paragraph_id':r['paragraph_id'],'old':r['zh_critical'],'current':cur[r['paragraph_id']]['zh_critical']} for r in old if cur[r['paragraph_id']]['zh_critical']!=r['zh_critical']]
a.write('current-source-differences.json',diff)
print('Old local source paragraphs',len(old),'differences',len(diff))
print(json.dumps(diff,ensure_ascii=False,indent=2))
for k,v in cur.items():
 if k.startswith('SU-000988') or k=='SU-001412-P0063':print(k,v['zh_critical'])
