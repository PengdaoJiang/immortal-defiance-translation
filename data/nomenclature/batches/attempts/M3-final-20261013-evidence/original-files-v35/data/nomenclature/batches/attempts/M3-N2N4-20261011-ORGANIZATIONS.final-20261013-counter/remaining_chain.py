import csv,json,re,sys
import review_tools as t
import inspect_current as c
paths=[
'data/nomenclature/batches/attempts/M3-organizations-additions-20261011-english-final/C-override-dispositions.tsv',
'data/nomenclature/batches/attempts/M3-organizations-additions-20261011-english-final/construction-adjudication.tsv',
'build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-02/delta-review.json',
'build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-02/use-review.json',
'build/cli-construction/m3-three-local-counters-20261007-bw/job-02/delta-opinions.tsv',
'build/cli-construction/m3-three-local-counters-20261007-bw/job-02/use-opinions.tsv',
]
def prepare():
 units=[json.loads(s) for s in (t.JOB/'exact-text-units.jsonl').read_text(encoding='utf8').splitlines()]
 known={u['text']:'exact-text-unit:'+str(u['id']) for u in units}
 ev=[json.loads(s) for s in (t.JOB/'reading-events.jsonl').read_text(encoding='utf8').splitlines()]
 docs={e['resolved_path']:t.resolve(e['resolved_path']).read_text(encoding='utf8') for e in ev if e['mode']=='full-text-lines'}
 new=[];refs=[];seen={}
 for path in paths:
  q=t.resolve(path)
  if q.suffix=='.tsv':rr=list(csv.DictReader(q.open(encoding='utf-8-sig',newline=''),delimiter='\t'))
  else:rr=json.loads(q.read_text(encoding='utf8'))
  for ptr,v in c.walk(rr):
   if not isinstance(v,str) or not v:continue
   if len(v)<40 and not any('\u4e00'<=ch<='\u9fff' for ch in v):continue
   if re.fullmatch('[0-9A-Fa-f]{64}',v) or (' ' not in v and ('/' in v or '\\' in v)):continue
   match=known.get(v)
   if not match:match=next((p for p,s in docs.items() if v in s),None)
   if match:refs.append({'path':path,'pointer':ptr,'read_reference':match});continue
   if v not in seen:
    seen[v]=len(new);new.append({'id':len(new),'path':path,'pointer':ptr,'text':v})
   refs.append({'path':path,'pointer':ptr,'new_text_id':seen[v]})
 (t.JOB/'remaining-chain-texts.json').write_text(json.dumps({'unseen':new,'references':refs},ensure_ascii=False,indent=2),encoding='utf8')
 print('unseen',len(new),'chars',sum(len(x['text']) for x in new),'references',len(refs))
def show(a,b):
 rr=json.loads((t.JOB/'remaining-chain-texts.json').read_text(encoding='utf8'))['unseen']
 for x in rr[a:b]:print(x['id'],x['path'].split('/')[-1],x['pointer'],x['text'])
if __name__=='__main__':
 if sys.argv[1]=='prepare':prepare()
 else:show(int(sys.argv[1]),int(sys.argv[2]))
