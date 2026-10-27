import json, hashlib, sys, re, collections
from pathlib import Path
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
PP='data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-20261013.producer.json'
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def read(p):
    f=ROOT/p; b=f.read_bytes()
    with (JOB/'observed-inputs.jsonl').open('a',encoding='utf-8') as o: o.write(json.dumps({'path':f.relative_to(ROOT).as_posix(),'sha256':sha(b),'bytes':len(b)},ensure_ascii=False)+'\n')
    return b.decode('utf-8-sig')
P=json.loads(read(PP))
def att(n):
    a=next(a for a in P['attachments'] if a['candidate_local_path'].endswith('/'+n)); s=read(a['candidate_local_path']); assert sha((ROOT/a['candidate_local_path']).read_bytes())==a['sha256'];return s
def out(x): print(json.dumps(x,ensure_ascii=False,separators=(',',':')))
def scalars(x,p='',seen=None):
    if seen is None: seen={}
    if isinstance(x,dict):
        for k,v in x.items(): yield from scalars(v,p+'/'+k,seen)
    elif isinstance(x,list):
        for k,v in enumerate(x): yield from scalars(v,p+'/'+str(k),seen)
    else:
        if isinstance(x,str) and (not x or re.fullmatch('[A-Fa-f0-9]{64}',x)): return
        if isinstance(x,str) and len(x)>60 and x in seen: yield p+' = SAME '+seen[x]
        else:
            if isinstance(x,str) and len(x)>60:seen[x]=p
            yield p+' = '+str(x)
cmd=sys.argv[1]
if cmd=='nie':
    one=json.loads((JOB/'reading-views/group-1.json').read_text('utf-8'))
    eight=json.loads((JOB/'reading-views/group-8.json').read_text('utf-8'));seen={}; repeated=set()
    for j in range(int(sys.argv[2])-1,int(sys.argv[3])):
        p=one[j]['payload'];q=eight[j]['payload'];print('NIE',j+1,'LINES',one[j]['attachment_lines'],eight[j]['attachment_lines'])
        z={'source_context':p['source_context'],'P':p['P_record'],'A_overlay':p['A_record'].get('inherited_A_overlay'),'later_A':q}
        for s in scalars(z,'',seen):
            if ' = SAME ' in s:continue
            if not re.search('/(witness_path|source_file|reading_attribution|reading|upstream_source_file|producer_pointer|producer_path|source_line|ordinal|source_unit_id|zh_diplomatic|A_task_id|line_1_based|upstream_index_0_based|upstream_line_1_based|upstream_pointer|use_index_0_based|operation_index_0_based|paragraph_id) =',s):
                if s not in repeated:print(s);repeated.add(s)
    sys.exit()
if cmd=='scan':
    d=json.loads((JOB/'reading-views'/f'group-{sys.argv[2]}.json').read_text('utf-8'));seen={};repeat=set()
    for j,x in enumerate(d,1):
        for s in scalars(x['payload']):
            if re.search(sys.argv[3],s,re.I): print(j,x['attachment_lines'],s)
    sys.exit()
if cmd=='compact':
    d=json.loads((JOB/'reading-views'/f'group-{sys.argv[2]}.json').read_text('utf-8'));seen={};repeat=set()
    for j,x in enumerate(d[int(sys.argv[3])-1:int(sys.argv[4])],int(sys.argv[3])):
        z=x['payload'];print('RECORD',j,'LINES',x['attachment_lines'])
        if sys.argv[2]=='2':
            z={k:v for k,v in z.items() if k not in ('A_record','job_local_P_source_copy')}
        for s in scalars(z,'',seen):
            if ' = SAME ' not in s and s not in repeat:print(s);repeat.add(s)
    print('END',min(int(sys.argv[4]),len(d)),'OF',len(d))
    sys.exit()
if cmd=='prepare':
    dest=JOB/'reading-views';dest.mkdir(exist_ok=True)
    seen={};view=[]
    for i in P['item_records']:
        view.append('ITEM '+i['item_id'])
        view.extend(scalars({k:v for k,v in i.items() if k not in ('actual_uses','effective_inherited_literary_chain')},'/'+i['item_id'],seen))
    (dest/'P-all-fields.txt').write_text('\n'.join(view),encoding='utf-8')
    rows=[json.loads(s) for s in att('actual-use-current.jsonl').splitlines()]
    groups=collections.defaultdict(list)
    for j,x in enumerate(rows,1): groups[x['association']['source_tuple'][1]].append((j,x))
    for g,(path,rr) in enumerate(groups.items(),1):
        unique={}
        for j,x in rr:
            k=json.dumps(x['current_projection']['payload'],ensure_ascii=False,sort_keys=True)
            unique.setdefault(k,[]).append(j)
        records=[{'attachment_lines':jj,'payload':json.loads(k)} for k,jj in unique.items()]
        (dest/f'group-{g}.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
        print(g,path,'raw',len(rr),'unique',len(records),'chars',sum(len(k) for k in unique))
    print('P chars',sum(map(len,view)))
elif cmd=='meta':
    chains=collections.defaultdict(list)
    for i in P['item_records']: chains[json.dumps(i['effective_inherited_literary_chain'],ensure_ascii=False,sort_keys=True)].append(i['item_id'])
    for k,ids in chains.items():out({'items':ids,'chain':json.loads(k)})
    for i in P['item_records']:out({'id':i['item_id'],'zh':i['exact_current_projection']['item']['zh_form'],'main':i['exact_current_projection']['selection']['english_main'],'rendering':i['selected_rendering_id']})
elif cmd=='archive':
    a=P['complete_literary_evidence_archive']; d=json.loads(read(a['candidate_local_path'])); print('KEYS',list(d))
    for x in d['files']:
        if re.search(sys.argv[2],x['original_path']):out(x)
elif cmd=='read':
    s=read(sys.argv[2]);ls=s.splitlines();a=int(sys.argv[3]) if len(sys.argv)>3 else 1;b=int(sys.argv[4]) if len(sys.argv)>4 else len(ls)
    for j in range(a-1,min(b,len(ls))):print(f'{j+1}: {ls[j]}')
    print('END',min(b,len(ls)),'OF',len(ls))
elif cmd=='payload':
    d=json.loads((JOB/'reading-views'/f'group-{sys.argv[2]}.json').read_text('utf-8'));seen={}
    for j,x in enumerate(d[int(sys.argv[3])-1:int(sys.argv[4])],int(sys.argv[3])):
        print('RECORD',j,'attachment_lines',x['attachment_lines'])
        for s in scalars(x['payload'],'',seen):print(s)
    print('END',min(int(sys.argv[4]),len(d)),'OF',len(d))
elif cmd=='items':
    seen={}
    for i in P['item_records'][int(sys.argv[2])-1:int(sys.argv[3])]:
        print('ITEM',i['item_id'])
        for s in scalars({k:v for k,v in i.items() if k not in ('actual_uses','effective_inherited_literary_chain')},'',seen):print(s)
elif cmd=='current':
    d=json.loads((JOB/'reading-views/group-5.json').read_text('utf-8'))
    for j in range(int(sys.argv[2])-1,int(sys.argv[3])):
        i=P['item_records'][j];x=i['exact_current_projection'];v=d[j]['payload'];print('ITEM',j+1,i['item_id'])
        z=dict(v['current_literary_record']);z.pop('exact_use_binding',None)
        if z.get('producer_reason')==z.get('p_rework_reason'):z['producer_reason']='same as p_rework_reason'
        if z.get('producer_reason','').startswith('The selected form survives the applicable six literary tests'):z['producer_reason']='shared six-test reason already displayed'
        out({'zh_notes':x['item']['notes'],'selected':[{k:q[k] for k in ('rendering_id','english_form','strategy')} for q in x['rendering_candidates'] if q['rendering_id']==i['selected_rendering_id']],'promotion':x['promotion'],'name_analysis':x['name_analysis'],'literary':z,'n2_projection':v['n2_source_projection_after_A_mapping'] if v['n2_source_projection_after_A_mapping']!=z['n2'] else 'equal to literary.n2'})
elif cmd=='routes-prepare':
    d=json.loads((JOB/'reading-views/group-6.json').read_text('utf-8'));unique={}
    for j,x in enumerate(d,1):
        z=x['payload'];z={k:v for k,v in z.items() if not ('src' in z and k in ('n','a','x'))}
        k=json.dumps(z,ensure_ascii=False,sort_keys=True);unique.setdefault(k,[]).append(j)
    dd=[{'records':jj,'payload':json.loads(k)} for k,jj in unique.items()]
    (JOB/'reading-views/routes-unique.json').write_text(json.dumps(dd,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Unique routes',len(dd),'characters',sum(len(k) for k in unique))
elif cmd=='routes':
    dd=json.loads((JOB/'reading-views/routes-unique.json').read_text('utf-8'));seen={}
    for j,x in enumerate(dd[int(sys.argv[2])-1:int(sys.argv[3])],int(sys.argv[2])):
        print('GROUP',j,'RECORDS',x['records'] if len(x['records'])<8 else str(len(x['records']))+' exact-equal records; full map in routes-unique.json')
        z={k:v for k,v in x['payload'].items() if k not in ('reader_task_id','source_input_lock','source_paragraph_sha256')}
        for k,v in list(z.items()):
            if isinstance(v,str) and len(v)>50:
                if v in seen:z[k]='SAME AS GROUP '+str(seen[v])
                else:seen[v]=j
        out(z)
    print('END',min(int(sys.argv[3]),len(dd)),'OF',len(dd))
