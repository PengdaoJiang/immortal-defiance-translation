"""Print existing input judgments without repeated provenance boilerplate."""
import sys,json
from inventory import D
ids={f'NOM-{int(x):06}' for x in sys.argv[1:]}
for r in D['items']:
    if r['item_id'] not in ids:continue
    print('\n'+r['item_id']+' '+r['zh_form']+' '+r['context_anchor'])
    print(r['notes'])
    for f in D['forms']:
        if f['item_id']==r['item_id']:print('FORM',f['zh_form'],f['context_anchor'],f['relation_type'],f['notes'])
    keys=set()
    for g in D['screening_groups']:
        if r['item_id'] in g.get('item_ids',[]):
            print('M2',g['group_id'],g['mode'],g.get('limits',''))
            keys.update(g.get('required_claim_ids',[]))
    for c in D['selected_claims']:
        if c['claim_id'] in keys:
            print('CLAIM',json.dumps({k:c[k] for k in ('claim_id','claim_text','source_id','locator','evidence_excerpt_or_fact','accessed_at')},ensure_ascii=False))
