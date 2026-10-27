import json, pathlib, hashlib, sys

ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-changzun-cross-package-local-20261007-ce/job-01'
CB = ROOT / 'build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-02'
WINDOWS = [
    (930,21,35),(1194,50,52),(1195,1,4),(1354,18,28),
    (1387,53,70),(1388,1,7),(1393,19,25),(1402,12,23),(1415,1,5),
    (1506,41,44),(1506,68,72),(1513,20,28),(1517,16,27),(1517,41,46),
    (1518,13,15),(1518,31,34),(1524,25,32),(1536,22,26),(1537,43,48),
    (1651,1,5),(1657,29,40),(1680,1,7)]

def read(path):
    return json.loads(path.read_text('utf-8-sig'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def paragraphs():
    path = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/paragraphs.jsonl'
    data = [json.loads(line) for line in path.read_text('utf-8-sig').splitlines()]
    return data

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'uses':
        a,b=map(int,sys.argv[2:4]); data=read(P/'use-bindings.json')
        ps=paragraphs(); print('paragraph schema',list(ps[0]))
        pm={x.get('paragraph_id',x.get('id')):x for x in ps}
        seen=set()
        for i in range(a,b+1):
            x=data[i-1]; an=x['anchor']
            print('U%03d'%i,an,x['span_0_based'],x['surface'],'=>',x['new'], '| old=',x['old'], '|',x['disposition'])
            print('meta',x.get('item_ids'),x.get('form_id'),x.get('related_issue_item'),x.get('AY_reading_index'),x['reading'])
            for y in x['bx_exact_inputs']:print('BX',y['array_index'],y['old_span'],y['old_surface'],y['old_english'])
            if an not in seen:
                print('SOURCE',pm[an]['zh_critical']);seen.add(an)
    elif mode == 'coverage':
        x=read(P/'coverage.json')
        for k,v in x.items():
            print(k)
            if isinstance(v,list):
                for a in v:print(json.dumps(a,ensure_ascii=False))
            else:print(v)
    elif mode == 'context':
        a,b=map(int,sys.argv[2:4]); ps=paragraphs()
        for unit,lo,hi in WINDOWS[a:b]:
            print('WINDOW',unit,lo,hi)
            for x in ps:
                if x['source_unit_id']==f'SU-{unit:06d}' and lo<=x['ordinal']<=hi:
                    print(x['paragraph_id'],x['zh_critical'])
    elif mode == 'related':
        terms=['长尊会','掌尊会','长尊……','大司','云落','Changzun','Grand Intendant','Grand Diviner','Chief Officer','Assembly of Elder Venerables','Assembly of the Presiding','chief diviner']
        for rel in sys.argv[2:]:
            p=ROOT/rel; lines=p.read_text('utf-8-sig').splitlines(); shown=set()
            print('\nFILE',rel)
            for n,line in enumerate(lines):
                if any(t in line for t in terms):
                    for j in range(max(0,n-1),min(len(lines),n+2)):
                        if j not in shown: print(str(j+1)+': '+lines[j]);shown.add(j)
