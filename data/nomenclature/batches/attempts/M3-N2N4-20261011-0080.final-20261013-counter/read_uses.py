from review_tools import *
u=asset('actual-use-current.jsonl')
A=[x for x in u if 'effective_use_after' in x['current_projection']['payload']]
seen=set();vv=[]
for i,x in enumerate(A):
 p=x['current_projection']['payload'];v=p['effective_use_after'];r={k:v[k] for k in ['delta_id','family','item_ids','anchor','span_0_based','surface','english','role','route','note'] if k in v}
 r['i']=i;r['new_C_reason']=p['C_use_review_row']['counter_reason'] if p['C_use_review_row']['counter_reason'] not in seen else ''
 seen.add(p['C_use_review_row']['counter_reason']);vv.append(r)
if __name__=='__main__':
 for r in vv[int(sys.argv[1]):int(sys.argv[2])]:print(dump(r))
