from review_tools import *
import re
H={x['item_id']:x for x in asset('exact-P-scope-handoffs.jsonl')}
sources={x['item_id']:json.loads(x['effective_sources']['complete_selection_source_record']) for x in H.values()}
# These views are navigation, never literary decisions. All values remain in the input.
# Repeated long literal values are interned losslessly (no truncation).
STRINGS=collections.Counter()
def count(v):
    if isinstance(v,dict):
        for x in v.values():count(x)
    elif isinstance(v,list):
        for x in v:count(x)
    elif isinstance(v,str) and len(v)>65:STRINGS[v]+=1
def body(x):
    q=x['exact_current_projection'];s=sources[x['item_id']]
    return {'item':q['item'],'n2':x['n2_correspondence'],'n3':x['n3_rendering_design'],'n4':x['n4_system_review'],'rendering_candidates':q['rendering_candidates'],'name_analysis':q['name_analysis'],'promotion':q['promotion'],'english_precedents':q['english_precedents'],'linked_sources':q['linked_sources'],'source_P':{k:v for k,v in s.items() if k not in ['local_use_overrides']}}
for x in P['item_records']:count(body(x))
LIB={v:'T%04d'%i for i,(v,n) in enumerate(((v,n) for v,n in STRINGS.items() if n>1),1)}
def intern(v):
    if isinstance(v,dict):return {k:intern(x) for k,x in v.items()}
    if isinstance(v,list):return [intern(x) for x in v]
    if isinstance(v,str) and v in LIB:return {'literal_ref':LIB[v]}
    return v
write('literal-library.json',{s:v for v,s in LIB.items()})
views=[{'index':i,'item_id':x['item_id'],'body':intern(body(x))} for i,x in enumerate(P['item_records'])]
write('item-reading-view.json',views)
write('source-P-records.json',list(sources.values()))
print('library',len(LIB),sum(len(v) for v in LIB),'view chars',len(dump(views)))
