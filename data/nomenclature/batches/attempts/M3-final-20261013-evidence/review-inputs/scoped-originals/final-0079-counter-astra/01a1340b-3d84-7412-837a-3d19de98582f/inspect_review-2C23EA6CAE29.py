import json, hashlib, sys, collections, re
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P_PATH = 'data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-20261013.producer.json'
def read(path):
    f = ROOT / path
    b = f.read_bytes()
    lock = {'path':str(f.relative_to(ROOT)).replace('\\','/'), 'sha256':hashlib.sha256(b).hexdigest().upper(), 'bytes':len(b)}
    with (JOB/'observed-inputs.jsonl').open('a',encoding='utf-8') as out: out.write(json.dumps(lock,ensure_ascii=False)+'\n')
    return b.decode('utf-8-sig')
P = json.loads(read(P_PATH))
def attachments(name):
    a=next(x for x in P['attachments'] if x['candidate_local_path'].endswith('/'+name))
    s=read(a['candidate_local_path'])
    assert hashlib.sha256((ROOT/a['candidate_local_path']).read_bytes()).hexdigest().upper()==a['sha256']
    return s
def output(x): print(json.dumps(x,ensure_ascii=False,separators=(',',':')))
def scalarview(v,path='',seen=None):
    if seen is None: seen={}
    if isinstance(v,dict):
        for k,x in v.items(): yield from scalarview(x,path+'/'+k,seen)
    elif isinstance(v,list):
        for n,x in enumerate(v): yield from scalarview(x,path+'/'+str(n),seen)
    else:
        if isinstance(v,str) and (not v or re.fullmatch('[0-9A-Fa-f]{64}',v)): return
        if isinstance(v,str) and len(v)>80 and v in seen:
            yield path+' = SAME '+seen[v]
        else:
            if isinstance(v,str) and len(v)>80: seen[v]=path
            yield path+' = '+str(v)

cmd=sys.argv[1]
if cmd=='items':
    for i in P['item_records'][int(sys.argv[2])-1:int(sys.argv[3])]:
        print('\nITEM',i['item_id'])
        d={k:v for k,v in i.items() if k not in ('actual_uses','effective_inherited_literary_chain')}
        for ln in scalarview(d): print(ln)
elif cmd=='current-shapes':
    rows=[json.loads(x) for x in attachments('actual-use-current.jsonl').splitlines()]
    groups=collections.defaultdict(list)
    for j,x in enumerate(rows,1): groups[x['association']['source_tuple'][1]].append((j,x))
    for k,rr in groups.items():
        print('GROUP',k,len(rr)); print('PAYLOAD KEYS',collections.Counter(tuple(x['current_projection']['payload'].keys()) for _,x in rr));print('FIRST',rr[0][0]);output(rr[0][1]['current_projection']['payload'])
elif cmd=='read':
    s=read(sys.argv[2]); lines=s.splitlines(); a=int(sys.argv[3]) if len(sys.argv)>3 else 1;b=int(sys.argv[4]) if len(sys.argv)>4 else len(lines)
    for j in range(a-1,min(b,len(lines))):print(f'{j+1}: {lines[j]}')
    print(f'END {min(b,len(lines))}/{len(lines)}')
elif cmd=='archive':
    d=json.loads(read(P['complete_literary_evidence_archive']['candidate_local_path']))
    for x in d['files']:
        if re.search(sys.argv[2],x['original_path']): output(x)
elif cmd=='prepare':
    rows=[json.loads(x) for x in attachments('actual-use-current.jsonl').splitlines()]
    groups=collections.defaultdict(list)
    for j,x in enumerate(rows,1): groups[x['association']['source_tuple'][1]].append((j,x['current_projection']['payload']))
    dest=JOB/'reading-views';dest.mkdir(exist_ok=True)
    seen={}; pview=[]
    for i in P['item_records']:
        pview.append('\nITEM '+i['item_id'])
        d={k:v for k,v in i.items() if k not in ('actual_uses','effective_inherited_literary_chain')}
        pview.extend(scalarview(d,'/'+i['item_id'],seen))
    (dest/'P-all-fields.txt').write_text('\n'.join(pview),encoding='utf-8')
    for g,(path,rr) in enumerate(groups.items(),1):
        if g==4: continue
        unique={}; records=[]
        for j,x in rr:
            # Only positional fields are removed for grouped d1/d2 display.
            z={k:v for k,v in x.items() if not (g==6 and 'src' in x and k in ('n','a','x'))}
            key=json.dumps(z,ensure_ascii=False,sort_keys=True)
            unique.setdefault(key,[]).append(j)
        for k,jj in unique.items():
            records.append({'attachment_lines':jj,'payload':json.loads(k)})
        (dest/f'group-{g}.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
        print(g,path,'raw',len(rr),'unique',len(records),'chars',sum(len(k) for k in unique))
    print('P view chars',sum(len(x) for x in pview))
elif cmd=='payload':
    d=json.loads((JOB/'reading-views'/f'group-{sys.argv[2]}.json').read_text('utf-8'))
    seen={}
    for j,x in enumerate(d[int(sys.argv[3])-1:int(sys.argv[4])],int(sys.argv[3])):
        print('RECORD',j,'attachment_lines',x['attachment_lines'])
        for s in scalarview(x['payload'],'',seen):print(s)
    print('END',min(int(sys.argv[4]),len(d)),'OF',len(d))
elif cmd=='literary':
    d=json.loads((JOB/'reading-views/group-5.json').read_text('utf-8'))
    for j,x in enumerate(d[int(sys.argv[2])-1:int(sys.argv[3])],int(sys.argv[2])):
        z=x['payload'];print('RECORD',j,'line',x['attachment_lines']);
        output(z['current_literary_record'])
        output({'n2_projection':z['n2_source_projection_after_A_mapping'],'owner':z['proposed_owner_mapping']})
    print('END',min(int(sys.argv[3]),len(d)),'OF',len(d))
elif cmd=='projection':
    sources={}
    for i in P['item_records'][int(sys.argv[2])-1:int(sys.argv[3])]:
        x=i['exact_current_projection'];print('ITEM',i['item_id'])
        for k,v in x.items():
            if k=='rendering_candidates':
                output({k:v})
            elif k=='renderings':
                output({k:[{a:b for a,b in q.items() if a in ('rendering_id','english_form','strategy','status','review_receipt_id') or q['rendering_id']==i['selected_rendering_id']} for q in v]})
            elif k=='linked_sources':
                for s in v:sources[s['source_id']]=s
                print('source_ids',[s['source_id'] for s in v])
            else:output({k:v})
    print('SOURCES');output(sources)
