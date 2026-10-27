"""Read-only, bounded verification of prepared sources and lossless structure."""
import sys
sys.dont_write_bytecode=True
import json
from task_scopes import container_shapes, walk

def reconstruct(rows,shapes,values):
    nodes={}
    for s in shapes:nodes[s['pointer']]={} if s['type']=='object' else [None]*s['length']
    for r in rows:nodes[r['pointer']]=r['value'] if 'value' in r else values[r['reference']]
    for s in reversed(shapes):
        ptr=s['pointer'];node=nodes[ptr]
        keys=s['keys'] if s['type']=='object' else range(s['length'])
        for k in keys:
            child=ptr+'/'+str(k).replace('~','~0').replace('/','~1')
            node[k]=nodes[child]
    return nodes['']

def verify_structures(scope,m,read_object,at):
    cache={x['path']:read_object(x['path']) for x in m['sources']}
    def check(obj,rows,shapes):
        assert container_shapes(obj)==shapes
        expected=list(walk(obj))
        got=[(r['pointer'],r['value'] if 'value' in r else m['values'][r['reference']]) for r in rows
             if not isinstance(r.get('value',None),(list,dict))]
        assert json.dumps(expected,ensure_ascii=False)==json.dumps(got,ensure_ascii=False)
        rebuilt=reconstruct(rows,shapes,m['values'])
        assert json.dumps(rebuilt,ensure_ascii=False)==json.dumps(obj,ensure_ascii=False)
    grouped={}
    for row in m['mapping']:grouped.setdefault(row['source'],[]).append(row)
    for source,obj in cache.items():check(obj,grouped[source],m['containers'][source])
    from prepare_reading import helpers
    for ex in m['embedded_expansions']:
        parsed=helpers['embedded'](at(cache[ex['source']],ex['pointer']))[0]
        cache[ex['parsed_source']]=parsed
        check(parsed,ex['mapping'],m['embedded_containers'][ex['parsed_source']])

def main():
    from prepare_reading import verify
    verify()

if __name__=='__main__': main()
