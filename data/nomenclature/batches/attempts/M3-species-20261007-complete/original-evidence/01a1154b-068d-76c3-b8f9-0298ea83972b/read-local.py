"""Read-only display of inherited drafts and remaining Chinese navigation."""
import pathlib,json,sys
ROOT=pathlib.Path('.')
OLD=ROOT/'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02'
JOB=pathlib.Path(__file__).resolve().parent
mode=sys.argv[1]
if mode=='draft':
    lines=(OLD/sys.argv[2]).read_text(encoding='utf-8').splitlines()
    a,b=map(int,sys.argv[3:5])
    for n in range(a-1,min(b,len(lines))): print(f'{n+1}: {lines[n]}')
elif mode=='next':
    rows=[json.loads(l) for l in (OLD/'inputs/lexical-hits.jsonl').read_text(encoding='utf-8').splitlines()]
    seen={json.loads(l)['anchor'] for l in (OLD/'use-map.jsonl').read_text(encoding='utf-8').splitlines()}
    start,budget=map(int,sys.argv[2:4]); used=0
    for n in range(start,len(rows)):
        r=rows[n]
        if r['anchor'] in seen: continue
        if used and used+len(r['text'])>budget: print('NEXT',n);break
        print(n,r['anchor'],'/'.join(sorted({f for fs in r['matches'].values() for f in fs})),r['text']);used+=len(r['text'])
    else:print('END',len(rows))
elif mode=='context':
    rows=[json.loads(l) for l in (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8').splitlines()]
    for sel in sys.argv[2:]:
        unit,a,b=sel.split(':');a,b=int(a),int(b)
        for r in rows:
            if r['source_unit_id']==f'SU-{int(unit):06}' and a<=int(r['paragraph_id'].split('-P')[-1])<=b:
                print(r['paragraph_id'],r['zh_critical'])
