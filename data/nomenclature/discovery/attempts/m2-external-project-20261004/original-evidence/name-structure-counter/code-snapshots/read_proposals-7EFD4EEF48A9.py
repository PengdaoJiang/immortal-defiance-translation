"""Bounded display of the locked proposals, without dumping the 6 MB index."""
import collections,json,sys
from verify_review import PJOB,read_json
x=read_json(PJOB/'carryover.json')
rels=list(dict.fromkeys(q['projection']['relationship_scope'] for q in x['items']))
limits=list(dict.fromkeys(q['projection']['disclosure_constraint'] for q in x['items']))
if sys.argv[1]=='legend':
    for prefix,values in [('R',rels),('D',limits)]:
        for i,v in enumerate(values): print(f'{prefix}{i}: {v}')
else:
    start,end=map(int,sys.argv[1:3])
    for i,q in enumerate(x['items'][start:end],start):
        n=q['projection'];p=q['m2_n1_literary_ledgers']['producer']['fields']
        print(f"{i+1} {q['item_id']} {q['current_item']['zh_form']} {q['current_item']['kind']} {n['structure_type']} 姓={n['surname_zh'] or '∅'} 名={n['given_name_zh'] or '∅'} R{rels.index(n['relationship_scope'])} D{limits.index(n['disclosure_constraint'])}")
        print(n['literal_elements']+' '+n['allusion_or_resonance'])
        print(p['context_anchor']+' '+p['anchor_excerpt'])
