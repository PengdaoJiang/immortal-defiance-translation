import json,sys
sys.argv=['review_tools.py','noop']
from review_tools import ROOT,JOB,P,read,att,out
g5=json.loads((JOB/'reading-views/group-5.json').read_text('utf-8'))
items={x['payload']['current_literary_record']['item_id']:x for x in g5}
delta=json.loads(read('data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining/P-BA-literary-delta.json'))
diff=[];ok=0
for d in delta['item_field_overrides']:
 x=items[d['item_id']]
 for path,expected in d['set'].items():
  v=x['payload']['current_literary_record']
  for k in path.split('.'):v=v.get(k) if isinstance(v,dict) else None
  if v!=expected:diff.append({'item':d['item_id'],'lines':x['attachment_lines'],'path':path,'expected':expected,'actual':v})
  else:ok+=1
print('BA matched',ok,'different',len(diff))
for d in diff:out(d)
(JOB/'reading-views/BA-current-differences.json').write_text(json.dumps(diff,ensure_ascii=False,indent=2),encoding='utf-8')
g2=json.loads((JOB/'reading-views/group-2.json').read_text('utf-8'));g3=json.loads((JOB/'reading-views/group-3.json').read_text('utf-8'))
print('2/3 exact payload equality', [x['payload'] for x in g2]==[x['payload'] for x in g3])
g4=json.loads((JOB/'reading-views/group-4.json').read_text('utf-8'));unique={}
for n,x in enumerate(g4,1):
 v=x['payload'];k=json.dumps({k:v.get(k) for k in ('item_id','selected_english_main','use_policy','use_policy_source')},ensure_ascii=False,sort_keys=True);unique.setdefault(k,[]).append(n)
(JOB/'reading-views/base-use-policies.json').write_text(json.dumps([{'records':ns,'policy':json.loads(k)} for k,ns in unique.items()],ensure_ascii=False,indent=2),encoding='utf-8')
print('base policies',len(unique))
g7=json.loads((JOB/'reading-views/group-7.json').read_text('utf-8'));g1=json.loads((JOB/'reading-views/group-1.json').read_text('utf-8'))
matches=[sum(z['payload']['P_record']==x['payload'] for z in g1) for x in g7]
print('group7 matches group1 P_record',len(matches),sum(n==1 for n in matches),[i+1 for i,n in enumerate(matches) if n!=1])
