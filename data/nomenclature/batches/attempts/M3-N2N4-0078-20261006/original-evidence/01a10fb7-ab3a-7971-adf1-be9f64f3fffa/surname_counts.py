import json,collections
forms=['司徒','欧阳','南宫','上官','司马','慕容','东临','端木','申公']
counts=collections.Counter(); rec=collections.Counter(); examples={x:[] for x in forms}
for line in open(r'.\build\manifests\paragraphs.jsonl',encoding='utf-8'):
 x=json.loads(line); s=x['zh_critical']
 for f in forms:
  n=s.count(f)
  if n: counts[f]+=n; rec[f]+=1
  if n and len(examples[f])<5: examples[f].append((x['paragraph_id'],s[:350]))
for f in forms:
 print('\n',f,counts[f],'paragraphs',rec[f])
 for p,s in examples[f]:print(p,s)
