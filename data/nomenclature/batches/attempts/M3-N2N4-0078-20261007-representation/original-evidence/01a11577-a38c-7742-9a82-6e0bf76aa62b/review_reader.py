"""Read-only bounded views for the 0078 independent C; no candidate writes."""
import collections
import json
import pathlib
import sys

ROOT = pathlib.Path('.')
BASE = ROOT / 'build/cli-construction'
AT = BASE / 'm3-0078-confirmed-delta-materialization-20261007-at/job-01/packages/0078'
N = BASE / 'm3-reviewed-representation-20261007-n/job-01'
AO = BASE / 'm3-projected-producer-confirmation-20261007-ao/job-01'

def read(p):
    return json.loads(p.read_text('utf-8-sig'))

def jl(p):
    return [json.loads(s) for s in p.read_text('utf-8-sig').splitlines()]

def out(x):
    print(json.dumps(x, ensure_ascii=False, separators=(',', ':')))

mode = sys.argv[1]
if mode == 'candidate':
    x = read(AT/'producer-candidate.json')
    a,b = map(int, sys.argv[2:4])
    if a == 0:
        out({k:v for k,v in x.items() if k != 'item_records'})
    for i,row in enumerate(x['item_records'][a:b],a+1):
        print('ITEM',i)
        out(row)
elif mode == 'rows':
    rows=jl(AT/'row-diff.jsonl')
    a,b=map(int,sys.argv[2:4])
    for i,row in enumerate(rows[a:b],a+1):
        print('ROW',i)
        # Full after row plus changed before values; unchanged before is identical.
        old,new=row.get('before'),row.get('after')
        view={k:v for k,v in row.items() if k != 'before'}
        view['before_changed_fields']={k:v for k,v in old.items() if not isinstance(new,dict) or new.get(k)!=v} if isinstance(old,dict) else old
        out(view)
elif mode == 'delta':
    out(read(AO/'precise-delta.json'))
elif mode == 'dispositions':
    rows=jl(N/'effective-exclusion-dispositions.jsonl')
    print('COUNT',len(rows),'KEYS',list(rows[0]))
    groups=collections.OrderedDict()
    for i,row in enumerate(rows,1):
        omit={'paragraph_id','source_unit_id','source_record','source_record_ref','reclassification_source_record','source_map_path','source_map_line','source_critical_sha256','source_span','source_use_id','representation_lineage'}
        x={k:v for k,v in row.items() if k not in omit}
        sig=json.dumps(x,ensure_ascii=False,sort_keys=True)
        groups.setdefault(sig,[]).append(i)
    print('GROUPS',len(groups))
    for i,(sig,lines) in enumerate(groups.items(),1):
        print('DISPOSITION',i,'LINES',lines,sig)
elif mode == 'file':
    print((ROOT/sys.argv[2]).read_text('utf-8-sig'))
