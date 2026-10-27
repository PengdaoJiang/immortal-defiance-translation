from build_read_views import P,H,sources,body
from review_tools import *
import re
META={'item_id','name_analysis_id','rendering_id','selected_rendering_id','candidate_ids','precedent_id','producer_task_id','producer_model','artifact_status','review_receipt_id','inherited_from','source_explanation_revision','selection_locator','effective_A_path','effective_A_sha256','selection_source_sha256','source_path','source_sha256','whole_book_use_binding','description'}
def flatten(v,p=''):
    out={}
    if isinstance(v,dict):
        for k,x in v.items():
            if k not in META:out.update(flatten(x,p+'/'+k))
    elif isinstance(v,list):
        if not v:out[p]=[]
        for i,x in enumerate(v):out.update(flatten(x,p+'/'+str(i)))
    else:out[p]=v
    return out
F=[];slots=[]
for x in P['item_records']:
    q=x['exact_current_projection'];s=sources[x['item_id']]
    en=q['selection']['english_main'];zh=q['item']['zh_form'];n=s.get('accepted_m2_name_split',{})
    pairs=[(en,'{EN}'),(zh,'{ZH}')]
    if n:pairs.append((n['surname']+'|'+n['given_name'],'{SPLIT}'))
    f=flatten(body(x))
    for k,v in f.items():
        if isinstance(v,str):
            for a,b in sorted(pairs,key=lambda x:-len(x[0])):
                if a:v=v.replace(a,b)
            f[k]=v
    F.append(f);slots.append({'item_id':x['item_id'],'zh':zh,'en':en,'split':n,'owner':q['promotion']['owner_id'],'rendering':x['selected_rendering_id']})
counts=collections.defaultdict(collections.Counter)
values={}
for f in F:
    for k,v in f.items():counts[k][dump(v)]+=1;values[dump(v)]=v
base={k:values[c.most_common(1)[0][0]] for k,c in counts.items() if c.most_common(1)[0][1]>=3}
diffs=[]
for i,f in enumerate(F):
    diffs.append({'index':i,**slots[i],'fields':{k:v for k,v in f.items() if k not in base or base[k]!=v},'absent_from_base':[k for k in base if k not in f]})
write('reading-common-fields.json',base);write('reading-item-differences.json',diffs)
print('basechars',len(dump(base)),'diffchars',len(dump(diffs)))
