import pathlib,json,sys
p=pathlib.Path(__file__).resolve().parent
start=int(sys.argv[1]);budget=int(sys.argv[2]) if len(sys.argv)>2 else 9700
n=0;last=None
for l in (p/'build/supplement-paragraphs.jsonl').open(encoding='utf-8'):
 r=json.loads(l)
 if r['number']<start:continue
 if n and n+len(r['text'])>budget:break
 print('[S%d] %s\n%s'%(r['number'],r['anchor'],r['text']));n+=len(r['text']);last=r['number']
print('LAST',last,'CHARS',n)
