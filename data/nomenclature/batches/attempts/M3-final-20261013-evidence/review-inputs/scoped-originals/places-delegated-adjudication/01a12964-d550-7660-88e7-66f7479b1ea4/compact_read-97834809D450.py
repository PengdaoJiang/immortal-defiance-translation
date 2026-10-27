from read_locked import *
import csv
mode=sys.argv[1]
if mode=='index':
 p=path('CC','review-index.md'); vocab={}; rows=[]
 for i,l in enumerate(p.read_text(encoding='utf-8-sig').splitlines(),1):
  if l.startswith('| NOM-') or l.startswith('| FORM-'):
   c=[x.strip() for x in l.strip('|').split('|')]; opinion=c[2]
   if opinion not in vocab:vocab[opinion]='C'+str(len(vocab)+1)
   loc=c[3]
   for k,v in DIRS.items():loc=loc.replace('build/cli-construction/'+v,k)
   rows.append(f'L{i} {c[0]} {c[1]} {vocab[opinion]} {loc}')
  elif not l.startswith('|'):print(f'L{i} {l}')
 for v,k in vocab.items():print(k,v)
 start=int(sys.argv[2]);end=int(sys.argv[3]);print('\n'.join(rows[start:end])); print('total',len(rows))
elif mode=='delta':
 p=path('CR','precise-delta.json'); d=json.loads(p.read_text(encoding='utf-8-sig'))
 start=int(sys.argv[2]);end=int(sys.argv[3])
 for i,o in enumerate(d['operations'][start:end],start):print('OP',i,json.dumps(o,ensure_ascii=False))
 if end>=182:
  print('OTHER',json.dumps({k:v for k,v in d.items() if k!='operations'},ensure_ascii=False))
elif mode=='uses':
 p=path('CR','use-bindings.json'); d=json.loads(p.read_text(encoding='utf-8-sig')); c=json.loads(path('CV','delta-dispositions.json').read_text(encoding='utf-8-sig'))
 rows=list(csv.DictReader(path('CV','use-review.tsv').open(encoding='utf-8-sig'),delimiter='\t')); vocab={}
 def intern(s):
  if s not in vocab:vocab[s]='T'+str(len(vocab)+1)
  return vocab[s]
 matrix=[]
 for i,r in enumerate(d['records']):
  cr=c['operations'][i+7]; op=cr['reviewed_operation']; tr=rows[i]
  bits={k:intern(v) for k,v in r.items() if isinstance(v,str) and k not in ['source_anchor','source_text_sha256','upstream_source_file','upstream_pointer','consumed_surface','upstream_surface']}
  for k in ['C_disposition','reason_group','C_reason']: bits[k]=intern(cr[k])
  bits['tsv_reason']=intern(tr['C_reason']);bits['tsv_group']=intern(tr['reason_group'])
  bits['op_old']=intern(op['old']);bits['op_new']=intern(op['new']);bits['op_status']=intern(op['status'])
  matrix.append([i,r['source_anchor'],r['upstream_span'],r['consumed_span'],r['consumed_surface'],op['selector'],r['source_paragraph_also_read_this_round'],bits])
 print('COMMON',json.dumps({k:v for k,v in d.items() if k!='records'},ensure_ascii=False))
 start=int(sys.argv[2]);end=int(sys.argv[3]);
 if start==0:
  for s,k in vocab.items():print(k,s)
 print('matrix columns: index,anchor,upstream_span,consumed_span,surface,selector,P_read; refs in order=',list(matrix[0][-1]))
 for row in matrix[start:end]:print(json.dumps(row[:-1]+[list(row[-1].values())],ensure_ascii=False))
elif mode=='context':
 p=path('CV','review-source-context.jsonl'); rows=[json.loads(l) for l in p.read_text(encoding='utf-8-sig').splitlines()]
 start=int(sys.argv[2]);end=int(sys.argv[3]);
 for i,r in enumerate(rows[start:end],start):print(i,r['anchor'],r.get('binding_indices_0_based'),r['text'])
 print('total',len(rows))
elif mode=='cccontext':
 p=path('CC','chinese-context-read.jsonl'); unique={}
 cv={json.loads(l)['anchor'] for l in path('CV','review-source-context.jsonl').read_text(encoding='utf-8-sig').splitlines()}
 for l in p.read_text(encoding='utf-8-sig').splitlines():
  r=json.loads(l); unique[r['paragraph_id']]=r
 rows=[r for a,r in unique.items() if a not in cv]
 start=int(sys.argv[2]);end=int(sys.argv[3])
 for i,r in enumerate(rows[start:end],start):print(i,r['paragraph_id'],r['zh_critical'])
 print('unique',len(unique),'additional',len(rows),'already-read-CV',len(unique)-len(rows))
with (JOB/'display-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'mode':mode,'path':p.relative_to(ROOT).as_posix(),'sha256':digest(p),'range':sys.argv[2:],'note':'Exact prose displayed; hashes/metadata mechanically checked separately; no verdict inferred.'},ensure_ascii=False)+'\n')
