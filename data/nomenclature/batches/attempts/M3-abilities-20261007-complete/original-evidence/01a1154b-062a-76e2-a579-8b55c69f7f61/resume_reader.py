"""Read-only navigation of inherited literary work and the fixed Chinese text."""
import hashlib, json, pathlib, re, sys
ROOT = pathlib.Path(r'.')
OLD = ROOT / 'build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-01'
JOB = pathlib.Path(__file__).resolve().parent

def rows(name):
    return [json.loads(s) for s in (OLD / name).read_text(encoding='utf-8-sig').splitlines()]

mode = sys.argv[1]
if mode == 'producer':
    a,b = map(int,sys.argv[2:4])
    for i,s in enumerate((OLD/'producer.md').read_text(encoding='utf-8').splitlines(),1):
        if a <= i <= b: print(str(i)+': '+s)
elif mode == 'ellipsis':
    a,b = map(int,sys.argv[2:4])
    for p in rows('ellipsis-passages.jsonl')[a-1:b]:
        print('L'+str(p['ellipsis_index']),p['anchor'],p['text'].strip())
elif mode == 'anchors':
    requested = set(sys.argv[2:])
    for name in ['paragraphs','paratext']:
        for s in (ROOT/f'build/manifests/{name}.jsonl').read_text(encoding='utf-8-sig').splitlines():
            p=json.loads(s)
            if p['paragraph_id'] in requested: print(p['paragraph_id'],p['zh_critical'].strip())
elif mode == 'audit-log':
    log=rows('stdout.jsonl')
    for e in log:
        it=e.get('item',{})
        if e['type']=='thread.started': print(json.dumps(e))
        if e['type']=='item.completed' and 'ellipsis-read' in it.get('command',''):
            out=it.get('aggregated_output','')
            inds=[int(x) for x in re.findall(r'^L(\d+) ',out,re.M)]
            print(it['id'],it['command'].split('-Command')[-1],len(inds),min(inds),max(inds),'truncation',bool(re.search('truncated|截断',out)))
    for e in log[-2:]: print(json.dumps(e,ensure_ascii=False))
