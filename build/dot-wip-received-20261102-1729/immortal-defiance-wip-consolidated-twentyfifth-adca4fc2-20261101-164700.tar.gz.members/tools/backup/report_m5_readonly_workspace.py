import pathlib,json,subprocess,datetime,collections,sys
r=pathlib.Path('.'); src={x['source_unit_id']:x for x in map(json.loads,next((r/'data/source/history').glob('source-units-*.jsonl')).read_text().splitlines())}
def count(entries):
 c=collections.Counter(); ids=set();bad=[]; us=[]
 for name,blob in entries:
  d=json.loads(blob);u=d['source_unit_id']; c[d['status']]+=1
  p=[p for s in d['segments'] for p in s['source_paragraph_ids']]
  if p != [f'{u}-P{i:04}' for i in range(1,src[u]['paragraph_count']+1)] or d['source_critical_sha256']!=src[u]['critical_sha256'] or any(not s['en'].strip() for s in d['segments']):bad.append(u)
  if d['status']=='draft':ids.update(p);us.append(u)
 return {'statuses':dict(c),'drafts':len(us),'source_paragraphs':len(ids),'bad':bad,'units':us}
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=r,text=True).strip();fs=sorted((r/'translation/en/units').glob('*.json')); before=[(str(p),p.stat().st_mtime_ns,p.stat().st_size) for p in fs]
w=count((p.name,p.read_bytes()) for p in fs)
names=subprocess.check_output(['git','ls-tree','-r','--name-only',head,'translation/en/units/'],cwd=r,text=True).splitlines();h=count((p,subprocess.check_output(['git','show',head+':'+p],cwd=r)) for p in names if p.endswith('.json'))
after=[(str(p),p.stat().st_mtime_ns,p.stat().st_size) for p in fs]
o={'collected_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'head':head,'stable':before==after and head==subprocess.check_output(['git','rev-parse','HEAD'],cwd=r,text=True).strip(),'worktree':w,'committed':h};old=json.loads(pathlib.Path(sys.argv[1]).read_text()); prior_paras=old['worktree'].get('source_paragraphs',old['worktree'].get('unique_source_paragraphs')); prior_rate=old.get('metrics',old).get('standard_3h_rate'); n=w['source_paragraphs']-prior_paras;o['metrics']={'percent':w['source_paragraphs']/120697*100,'unit_percent':w['drafts']/2079*100,'new_drafts':w['drafts']-old['worktree']['drafts'],'new_paragraphs':n,'percentage_points':n/120697*100,'standard_3h_rate':n/3,'rate_change_percent':((n/3)/prior_rate-1)*100 if prior_rate else None};pathlib.Path(sys.argv[2]).open('x').write(json.dumps(o,indent=2));print(json.dumps({**o,'worktree':{k:v for k,v in w.items() if k!='units'},'committed':{k:v for k,v in h.items() if k!='units'}},indent=2))
