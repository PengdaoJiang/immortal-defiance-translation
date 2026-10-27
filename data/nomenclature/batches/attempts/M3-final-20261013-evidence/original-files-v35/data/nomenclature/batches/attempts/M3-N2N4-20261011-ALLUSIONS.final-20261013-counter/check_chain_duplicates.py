import inspect_review as s
import re,csv,json
known='\n'.join(s.read(s.ARCH['files'][k]['candidate_local_path']) for k in [605,4918,4919,777,779,782,791,4794,4795,4796,4797,4798,4920,4921,4925,4926,1264,1265,1266,1267])
known+='\n'+s.read(s.attachment('actual-use-current.jsonl'))
audit=[];shown=[]
def walk(x,p):
 if isinstance(x,dict):
  for k,v in x.items():walk(v,p+'/'+k)
 elif isinstance(x,list):
  for k,v in enumerate(x):walk(v,p+'/'+str(k))
 elif isinstance(x,str):
  if len(x)<24 or re.fullmatch('[A-F0-9]{64}',x) or x.startswith(('build/','data/')):mode='metadata'
  elif x in known:mode='exact-in-read-full-chain'
  elif x in [v for _,v in shown]:mode='exact-repeat-in-this-view'
  else:mode='shown';shown.append((p,x))
  audit.append({'pointer':p,'mode':mode,'value':x})
for k in [785,4928]:walk(json.loads(s.read(s.ARCH['files'][k]['candidate_local_path'])),str(k))
groups=list(csv.DictReader(s.read(s.ARCH['files'][778]['candidate_local_path']).splitlines(),delimiter='\t'))
gtext=s.read(s.ARCH['files'][779]['candidate_local_path'])
assert len(groups)==29 and all(g['adjudicator_reason'] in gtext for g in groups)
(s.JOB/'reading-views/structured-chain-duplicate-audit.json').write_text(s.dump(audit),encoding='utf-8')
(s.JOB/'reading-views/structured-chain-residual.txt').write_text('\n'.join(p+' '+v for p,v in shown),encoding='utf-8')
print('\n'.join(p+' '+v for p,v in shown));print('rows',len(audit),'shown',len(shown),'groups29 exact')
