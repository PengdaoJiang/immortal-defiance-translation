from review_tools import *
import re
H={x['item_id']:x for x in asset('exact-P-scope-handoffs.jsonl')}
sources={x['item_id']:json.loads(x['effective_sources']['complete_selection_source_record']) for x in H.values()}
def leaves(v,p=''):
    if isinstance(v,dict):
        for k,x in v.items():yield from leaves(x,p+'/'+k)
    elif isinstance(v,list):
        for i,x in enumerate(v):yield from leaves(x,p+'/'+str(i))
    elif isinstance(v,str):yield p,v
def strings_for(x):
    q=x['exact_current_projection'];s=sources[x['item_id']]
    en=q['selection']['english_main'];zh=q['item']['zh_form'];split=s.get('accepted_m2_name_split',{})
    pairs=[(en,'{EN}'),(zh,'{ZH}')]
    for i,c in enumerate(q['rendering_candidates']):
        if c['english_form']!=en:pairs.append((c['english_form'],'{ALT'+str(i)+'}'))
    if split:pairs.append((split['surname']+'|'+split['given_name'],'{SPLIT}'))
    chosen=next(z for z in q['rendering_candidates'] if z['rendering_id']==x['selected_rendering_id'])
    v={'current':q,'N2':x['n2_correspondence'],'sourceP':{k:v for k,v in s.items() if k not in ['local_use_overrides','whole_book_use_binding','inherited_from','bounded_rework']}}
    for p,t in leaves(v):
        # provenance, hashes and superseded historic notes are verified separately.
        if len(t)<8 or re.fullmatch('[A-F0-9]{64}',t) or re.match('^(build/|data/|/root/|RCP-|NOM-|ENT-|NAME-|SU-|SRC-|ENPR-|REND-|FORM-)',t):continue
        if p.startswith('/current/selection/'):continue
        if '/promotion/owner_rows/' in p and p.endswith('/description') and t.startswith('Canonical M3 owner for '):continue
        if '/name_analysis/' in p and p.endswith('/notes'):continue
        for a,b in sorted(pairs,key=lambda x:-len(x[0])):
            if a:t=t.replace(a,b)
        yield p,t
seen=set();views=[]
for idx,x in enumerate(P['item_records']):
    q=x['exact_current_projection'];s=sources[x['item_id']]
    row={'i':idx,'id':x['item_id'],'zh':q['item']['zh_form'],'en':q['selection']['english_main'],'owner':q['promotion']['owner_id'],'name':[[a['name_analysis_id'],a['status'],a['structure_type'],a['surname_zh'],a['given_name_zh'],a['pinyin_form'],a['recommended_strategy']] for a in q['name_analysis']],'renderings':[[c['rendering_id'],c['english_form'],c['strategy'],c['status']] for c in q['rendering_candidates']],'forms':s.get('current_registered_forms',[]),'aliases':q['promotion']['matching_alias_rows'],'new_texts':[]}
    row['pronunciation']=s.get('pronunciation_review',{})
    row['short_forms']=s.get('locked_short_form_decisions',[])
    for p,t in strings_for(x):
        if t not in seen:
            seen.add(t);row['new_texts'].append([p,t])
    views.append(row)
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2])
    for row in views[lo:hi]:print(dump(row))
