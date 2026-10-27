"""Producer-selected exact surfaces; retrieval only, no semantic assignment."""
import csv,json,pathlib,re,sys
P=pathlib.Path(__file__).resolve().parent
patterns={r'七[系宗]|[赤橙黄绿青蓝紫][系宗]':'NOM-000446',r'雷神殿|雷仙大殿':'NOM-000662',r'仙龙宗':'NOM-003115',r'大魂宗':'NOM-001270',r'昆虚修真总':'NOM-000863',r'归元总':'NOM-000945',r'悼亡祖':'NOM-001434',r'古道一脉':'NOM-001225',r'青龙、白虎、玄武三圣宗':'NOM-000869|NOM-000899|NOM-000898'}
seen={r['anchor'] for r in csv.DictReader((P/'build/inherited/use-candidates.tsv').open(encoding='utf-8'),delimiter='\t')}
seen.update(json.loads(l)['anchor'] for l in (P/'build/supplement-paragraphs.jsonl').open(encoding='utf-8'))
rows=[]
for f in ['paragraphs.jsonl','source-units.jsonl']:
 for l in (P/'build/inputs'/f).open(encoding='utf-8-sig'):
  r=json.loads(l);a=r.get('paragraph_id',r['source_unit_id']+'#heading');t=r.get('zh_critical',r.get('heading_critical'));hits=[]
  for pat,ids in patterns.items():
   for m in re.finditer(pat,t):hits.append([m.start(),m.end(),m.group(),ids])
  if hits:rows.append((r.get('source_line',r.get('source_line_start')),a,t,hits))
rows.sort();new=[r for r in rows if r[1] not in seen];num={r[1]:i for i,r in enumerate(new,1)}
if '--index' in sys.argv:
 with (P/'targeted-candidates.tsv').open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['targeted_paragraph','anchor','start','end','surface','candidate_items','already_read'])
  for _,a,t,h in rows:
   for st,en,s,ids in h:w.writerow([num.get(a,''),a,st,en,s,ids,a in seen])
 with (P/'build/targeted-paragraphs.jsonl').open('w',encoding='utf-8') as f:
  for i,(_,a,t,h) in enumerate(new,1):f.write(json.dumps({'number':i,'anchor':a,'text':t},ensure_ascii=False)+'\n')
 print('NEW',len(new),'CHARS',sum(len(r[2]) for r in new),'ALREADY_READ',len(rows)-len(new))
else:
 start=int(sys.argv[1]);budget=int(sys.argv[2]) if len(sys.argv)>2 else 9700;n=0;last=None
 for i,(_,a,t,h) in enumerate(new,1):
  if i<start:continue
  if n and n+len(t)>budget:break
  print('[T%d] %s\n%s'%(i,a,t));n+=len(t);last=i
 print('LAST',last,'TOTAL',len(new),'CHARS',n)
