"""Check that lossless reading views refer to exact locked P values."""
import sys
sys.dont_write_bytecode=True
import re,json,collections
import review_reader as r
p=r.pj();byid={x['item_id']:x for x in p['item_records']}
values={};decoder=json.JSONDecoder()
for f in sorted((r.JOB/'read-views/projection-values').glob('*.txt')):
    for line in f.read_text('utf-8').splitlines():
        m=re.match(r'^(\d+) (.*)',line)
        if m:
            v,_=decoder.raw_decode(m[2]);values[int(m[1])]=v
mapping=json.loads((r.JOB/'projection-value-map.json').read_text('utf-8'))
covered=set()
for m in mapping:
    node=byid[m['item_id']]
    for component in m['path'].lstrip('/').split('/'):
        node=node[int(component)] if isinstance(node,list) else node[component]
    assert node==values[m['value_id']],m
    covered.add((m['item_id'],m['path']))
expected=set();hashed=[]
def walk(item,x,path=''):
    if isinstance(x,dict):
        for k,v in x.items():walk(item,v,path+'/'+k)
    elif isinstance(x,list):
        for i,v in enumerate(x):walk(item,v,path+'/'+str(i))
    elif x is not None and x!='':
        if isinstance(x,str) and re.fullmatch('[a-fA-F0-9]{64}',x):hashed.append((item,path))
        else:expected.add((item,path))
for item,x in byid.items():walk(item,x)
assert covered==expected, {'missing':list(expected-covered)[:10],'extra':list(covered-expected)[:10]}
q={'kind':'reading-view fidelity only, not literary acceptance','P_sha256':r.sha((r.ROOT/r.P_PATH).read_bytes()),'items':len(byid),'unique_displayed_values':len(values),'exact_nonempty_leaf_occurrences':len(covered),'hash_leaves_mechanical_only':len(hashed),'errors':[]}
attachment=next(a for a in p['attachments'] if a['formal_target_path'].endswith('/actual-use-current.jsonl'))
records=[json.loads(l) for l in (r.ROOT/attachment['candidate_local_path']).read_text('utf-8-sig').splitlines()]
nav=json.loads((r.JOB/'navigation-map.json').read_text('utf-8'))
nav_by_line={}
for name,rows in nav.items():
    for row in rows:
        no=row['line'];original=records[no-1]
        assert row['payload']==original['current_projection']['payload']
        assert row['links']==original['association']['linked_item_ids']
        assert name==original['current_projection']['source_path'].rsplit('/',1)[-1]
        nav_by_line[no]=row
assert len(nav_by_line)==19542
nav_values=json.loads((r.JOB/'navigation-value-map.json').read_text('utf-8'))
for row in nav_values:
    for loc in row['locations']:
        _,suffix=loc.split(':',1);no,_,pointer=suffix.partition('/')
        node=nav_by_line[int(no)]['payload']
        for component in pointer.split('/'):
            node=node[int(component)] if isinstance(node,list) else node[component]
        assert node==row['value'],loc
displayed={}
for f in sorted((r.JOB/'read-views/nav-prose').glob('*.txt')):
    for line in f.read_text('utf-8').splitlines():
        m=re.match(r'^(\d+) (.*)',line)
        if m:displayed[int(m[1])]=decoder.raw_decode(m[2])[0]
not_prose=[]
for row in nav_values:
    if row['id'] in displayed:assert displayed[row['id']]==row['value']
    else:
        assert not isinstance(row['value'],str),('unique undisplayed prose',row['id'],row['value'])
        not_prose.append(row['id'])
q.update({'navigation_records_exact':len(nav_by_line),'navigation_unique_prose_values_displayed':len(displayed),'nonprose_numeric_or_boolean_values':len(not_prose)})
shared=next(a for a in p['attachments'] if a['formal_target_path'].endswith('/shared-package-bounded-records.jsonl'))
shared_rows=[json.loads(l) for l in (r.ROOT/shared['candidate_local_path']).read_text('utf-8-sig').splitlines()]
by_aggregate={x['association']['aggregate_line_1_based']:x for x in records}
species_shared=[]
for no,row in enumerate(shared_rows,1):
    if 'NOM-000631' in json.dumps(row,ensure_ascii=False):
        original=by_aggregate[row['association']['aggregate_line_1_based']]
        assert row['current_projection']==original['current_projection']
        species_shared.append(no)
assert species_shared==[1,2,8]
q['shared_package_species_rows_equal_already_read_current']={'total_shared':len(shared_rows),'species_rows':species_shared}
(r.JOB/'reading-view-qa.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n','utf-8')
print(json.dumps(q))
