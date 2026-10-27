import readnav as r,sys,collections,re,json
mode=sys.argv[1]
if mode=='residual':
 rows=[json.loads(s) for s in r.read(r.CP+'projection-residual-navigation.jsonl').splitlines()]; groups={}
 for row in rows:
  s=json.dumps(row['literal'],ensure_ascii=False,separators=(',',':')) if not isinstance(row['literal'],str) else row['literal']
  if row['field']=='phonology_review':s=re.sub(r'\d+','{COUNT}',s)
  if row['field']=='precedents':s=re.sub(r'M2-locked technique owner [^;]+;', 'M2-locked technique owner {ZH};',s)
  k=(row['field'],s);groups.setdefault(k,[]).append(row)
 vals=list(groups.items());a,b=map(int,sys.argv[2:4]);print('TOTAL',len(vals))
 for i,(k,v) in enumerate(vals[a:b],a):print(i,*k,'ORIGINAL_GROUPS',[x['n'] for x in v])
 (r.JOB/'residual-second-level-map.json').write_text(json.dumps([{'field':k[0],'template':k[1],'original_groups':v} for k,v in vals],ensure_ascii=False),encoding='utf8')
 r.log({'kind':'residual-lossless-second-level','range0':[a,min(b,len(vals))],'total':len(vals)})
elif mode=='reasons':
 for i in map(int,sys.argv[2:]):
  p=r.path(i); rows=r.table(p);cols=[k for k in rows[0] if re.search('reason|disposition|scope|navigation_kind',k)];groups=collections.defaultdict(list)
  for z in rows:groups[tuple(z[k] for k in cols)].append(z)
  print('FILE',i,'ROWS',len(rows),'GROUPS',len(groups),'COLUMNS',cols)
  for j,(k,v) in enumerate(groups.items()):print(j,len(v),k)
  (r.JOB/f'grouped-reasons-{i}.json').write_text(json.dumps([{'values':k,'rows':v} for k,v in groups.items()],ensure_ascii=False),encoding='utf8')
  r.log({'kind':'exact-reason-groups','file':p,'rows':len(rows),'groups':len(groups)})
elif mode=='currentextras':
 us=[json.loads(s) for s in r.read(r.path(1)).splitlines()]
 for n,u in enumerate(us,1):
  cp=u['current_projection'];pl=cp['payload']
  if cp.get('item_id'):continue
  print('LINE',n);print(json.dumps(cp,ensure_ascii=False))
elif mode=='currentops':
 for i in [5,6,12]:
  print('FILE',i)
  for z in [json.loads(s) for s in r.read(r.path(i)).splitlines()]:
   print(json.dumps({k:v for k,v in z.items() if k not in ['basis','literary_basis','evidence','historical_raw_record','locked_P_inputs','current_aggregate_file','current_aggregate_file_sha256']},ensure_ascii=False))
  r.log({'kind':'P-current-operation-projection','file':r.path(i)})
