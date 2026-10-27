import json, pathlib, hashlib, sys, re
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent
P_PATH='data/nomenclature/batches/attempts/M3-N2N4-20261011-OTHER.final-20261013.producer.json'
P=json.loads((ROOT/P_PATH).read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def record(p,scope):
    p=p.resolve(); out=JOB/'read-log.jsonl'
    with out.open('a',encoding='utf-8') as f: f.write(json.dumps({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'displayed_scope':scope},ensure_ascii=False)+'\n')
def asset(name):
    a=next(a for a in P['attachments'] if a['formal_target_path'].endswith('/'+name));p=ROOT/a['candidate_local_path'];assert sha(p)==a['sha256'];return p
def read(p):return p.read_text(encoding='utf-8-sig')
def dump(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def walk(v,ptr=''):
    if isinstance(v,dict):
        for k,x in v.items():yield from walk(x,ptr+'/'+k)
    elif isinstance(v,list):
        for i,x in enumerate(v):yield from walk(x,ptr+'/'+str(i))
    else:yield ptr,v
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='text':
        p=ROOT/sys.argv[2]; ls=read(p).splitlines();a=int(sys.argv[3]) if len(sys.argv)>3 else 1;b=int(sys.argv[4]) if len(sys.argv)>4 else len(ls)
        print('FILE',sys.argv[2],'LINES',len(ls),'READ',a,b)
        for i in range(a-1,min(b,len(ls))):print(f'{i+1}: {ls[i]}')
        record(p,{'lines_inclusive':[a,min(b,len(ls))]})
    elif mode=='bindings':
        f=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/final-standard-inspection-v12-20261013/effective-literary-archive-bindings.jsonl'
        rows=[json.loads(x) for x in read(f).splitlines()]
        for i,x in enumerate(rows):print(i,x['original_path'],x['sha256'][:12])
    elif mode=='unique':
        source=sys.argv[2];a,b=map(int,sys.argv[3:5]);seen={};out=[];mapping=[]
        if source=='P': p=ROOT/P_PATH;objects=P['item_records']
        elif source=='lineage':
            p=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/final-standard-other-20261013/lineage-head-interpretations.jsonl';objects=[json.loads(x) for x in read(p).splitlines()]
        else:
            p=asset(source) if '/' not in source else ROOT/source
            objects=[json.loads(x) for x in read(p).splitlines()] if p.suffix=='.jsonl' else json.loads(read(p))
            if isinstance(objects,dict):objects=[objects]
        for i,x in enumerate(objects):
            entries=[]
            for ptr,v in walk(x):
                if not isinstance(v,str) or not v or re.fullmatch('[A-Fa-f0-9]{64}',v):continue
                if v in seen: mapping.append([i,ptr,seen[v]]);continue
                n=len(out);seen[v]=n;mapping.append([i,ptr,n]);out.append({'record':i,'pointer':ptr,'text':v})
        key=hashlib.sha256(source.encode()).hexdigest()[:10]
        (JOB/('view-map-'+key+'.json')).write_text(dump({'source':str(p),'unique':out,'mapping':mapping}),encoding='utf-8')
        print('UNIQUE',len(out),'CHARS',sum(len(x['text']) for x in out),'RANGE',a,b)
        for i in range(a,min(b,len(out))):
            x=out[i];v=x['text']
            if v.startswith(('build/','data/')) or re.fullmatch(r'(NOM|REND|TERM|NAME|ENT|FORM|ENPR|DOS|RCP|SU)-[A-Z0-9;-]+',v):continue
            print(str(i)+' r'+str(x['record'])+' '+x['pointer'].split('/')[-1]+': '+v)
        record(p,{'unique_string_indices_half_open':[a,min(b,len(out))],'view_map':'view-map-'+key+'.json','view':'Exact-string deduplication only. All original pointers retained in view map. Hashes and non-string values separately mechanically checked.'})
    elif mode=='items':
        a,b=map(int,sys.argv[2:4]);seen={}
        for i in range(a,b):
            x=P['item_records'][i];print('\nITEM',i,x['item_id'])
            for ptr,v in walk(x):
                if isinstance(v,str) and (re.fullmatch('[A-F0-9]{64}',v) or not v):continue
                if isinstance(v,str) and len(v)>80 and v in seen:print(ptr,'[same text as '+seen[v]+']');continue
                if isinstance(v,str) and len(v)>80:seen[v]=str(i)+ptr
                print(ptr,dump(v))
        record(ROOT/P_PATH,{'item_indices_half_open':[a,b],'view':'all leaf fields; digest and empty strings elided; exact repeated strings cross-referenced'})
    elif mode=='uses':
        name=sys.argv[2];a,b=map(int,sys.argv[3:5]);p=asset(name);rows=[json.loads(x) for x in read(p).splitlines()];seen={}
        for i in range(a,min(b,len(rows))):
            print('\nRECORD',i+1)
            for ptr,v in walk(rows[i]):
                if isinstance(v,str) and (re.fullmatch('[A-F0-9]{64}',v) or not v):continue
                if isinstance(v,str) and len(v)>50 and v in seen:print(ptr,'[same text as '+seen[v]+']');continue
                if isinstance(v,str) and len(v)>50:seen[v]=str(i+1)+ptr
                print(ptr,dump(v))
        record(p,{'record_indices_half_open':[a,min(b,len(rows))],'view':'all leaf fields; digest and empty strings elided; exact repeats cross-referenced'})
    elif mode=='unseen':
        # Display exact strings not already displayed in earlier untruncated views.
        # This is navigation only; read-log records still expose every original view.
        seen=set()
        for line in read(JOB/'read-log.jsonl').splitlines():
            entry=json.loads(line);scope=entry['displayed_scope']
            if 'view_map' in scope:
                mp=json.loads(read(JOB/scope['view_map']))
                lo,hi=scope['unique_string_indices_half_open']
                seen.update(x['text'] for x in mp['unique'][lo:hi])
        source=sys.argv[2];p=asset(source) if '/' not in source else ROOT/source
        obj=[json.loads(s) for s in read(p).splitlines()] if p.suffix=='.jsonl' else json.loads(read(p))
        missing=[]
        for ptr,v in walk(obj):
            if not isinstance(v,str) or not v or v in seen or re.fullmatch('[A-Fa-f0-9]{64}',v):continue
            seen.add(v)
            if v.startswith(('build/','data/')) or re.fullmatch(r'(NOM|REND|TERM|NAME|ENT|FORM|ENPR|DOS|RCP|SU)-[A-Z0-9;-]+',v):continue
            missing.append({'pointer':ptr,'text':v})
        dest=JOB/('unseen-view-'+hashlib.sha256(source.encode()).hexdigest()[:10]+'.json')
        dest.write_text(dump({'source':str(p),'new_strings':missing}),encoding='utf-8')
        print('NEW UNIQUE STRINGS',len(missing))
        for x in missing:print(x['pointer']+': '+x['text'])
        record(p,{'unseen_view':dest.name,'exact_string_deduplication_against_prior_unique_views':True,'new_strings':len(missing)})
