import sys,json,re,hashlib
from pathlib import Path
from read_review_inputs import ROOT,JOB,log,resolve
P=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013.producer.json'
p=json.loads(P.read_text('utf-8-sig'))
def leaves(x,path=''):
    if isinstance(x,dict):
        for k,v in x.items():yield from leaves(v,path+'/'+k)
    elif isinstance(x,list):
        for i,v in enumerate(x):yield from leaves(v,path+'/'+str(i))
    elif isinstance(x,str):yield path,x
mode=sys.argv[1]
if mode=='short':
    seen=set(); out=[]
    for item in p['item_records']:
        vals=[]
        for k,v in leaves(item):
            if len(v)>90 or v in seen or not v:continue
            seen.add(v)
            if re.fullmatch(r'[A-F0-9]{64}|[A-Z]+-\d+(?:-\w+)?',v) or any(z in k.split('/')[-1] for z in ['path','sha256','id','source_unit','anchor','task','receipt','status','state','type','strategy','category','date','script','language','scope','pinyin']):continue
            if v.startswith(('build/','data/','https://','SU-','source-record-','RCP-')):continue
            vals.append((k,v))
        out.append((item['item_id'],vals))
    start,end=map(int,sys.argv[2:4])
    for id,vals in out[start-1:end]:
        print(id,json.dumps(vals,ensure_ascii=False))
    log(P,{'short_string_leaves_items':[start,end]})
elif mode=='asset':
    a=p['attachments'][int(sys.argv[2])]; path=ROOT/a['candidate_local_path']; print(a)
    rows=[json.loads(s) for s in path.read_text('utf-8-sig').splitlines()] if path.suffix=='.jsonl' else [json.loads(path.read_text('utf-8-sig'))]
    if len(sys.argv)==3:
        for i,row in enumerate(rows):print(i,json.dumps(row,ensure_ascii=False)[:700])
    else:
        s,e=map(int,sys.argv[3:5]);seen=set()
        for i,row in enumerate(rows[s:e],s):
            print('RECORD',i)
            for k,v in leaves(row):
                if v in seen:continue
                seen.add(v)
                if re.fullmatch(r'[A-F0-9]{64}',v) or k.split('/')[-1].endswith(('path','sha256')):continue
                print(k,v)
        log(path,{'complete_unique_string_payload_records_zero_based':[s,e]})
elif mode=='source':
    spec=[tuple(map(int,x.split(':'))) for x in sys.argv[2:]]
    path=ROOT/'build/manifests/paragraphs.jsonl'
    for line in path.open(encoding='utf-8-sig'):
        r=json.loads(line);u=int(r['source_unit_id'].split('-')[1]);n=r['ordinal']
        if any(u==a and b<=n<=c for a,b,c in spec):print(r['paragraph_id'],r['zh_critical'])
    log(path,{'new_critical_source_windows':spec})
elif mode=='json':
    path=resolve(sys.argv[2]);obj=json.loads(path.read_text('utf-8-sig'))
    # Explicit key substring scopes. Empty scope reads the entire JSON.
    scopes=sys.argv[3:]; print(path)
    for k,v in leaves(obj):
        if not scopes or any(s in k for s in scopes):print(k,v)
    log(path,{'json_leaf_paths_containing':scopes or ['ALL']})
