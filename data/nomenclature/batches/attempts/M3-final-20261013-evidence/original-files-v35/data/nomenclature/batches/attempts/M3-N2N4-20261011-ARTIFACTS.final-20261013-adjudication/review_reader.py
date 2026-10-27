import json, pathlib, hashlib, sys, re
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent
PP='data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.final-20261013.producer.json'
CP='data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.final-20261013-counter/'
def read(p):
    p=pathlib.Path(p); p=p if p.is_absolute() else ROOT/p
    b=p.read_bytes()
    with (JOB/'access-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'path':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)})+'\n')
    return b.decode('utf-8-sig')
def jd(p):return json.loads(read(p))
def emit(x):print(json.dumps(x,ensure_ascii=False,separators=(',',':')))
def make():
    p=jd(PP);c=jd(CP+'counter-review.json');seen={};blocks=[];dictionary={}
    for i,(x,y) in enumerate(zip(p['item_records'],c['item_reviews'])):
        assert x['item_id']==y['item_id']
        q=x['exact_current_projection'];it=q['item'];rc=q['rendering_candidates'];o=q['promotion']['owner_rows']
        vals={'ID':x['item_id'],'ZH':it['zh_form'],'SU':it['first_source_unit'],'ANCHOR':it['context_anchor'],'OWNER':it['canonical_owner_id']}
        if rc: vals['EN0']=rc[0]['english_form']
        if o and o[0].get('pinyin'):vals['PIN']=o[0]['pinyin']
        if rc:
            m=re.search(r"root '(.*?)' remains",rc[0].get('semantic_review',''))
            if m:vals['ROOT']=m.group(1)
        fresh={}
        def walk(v,path=''):
            if isinstance(v,dict):return {k:walk(w,path+'/'+k) for k,w in v.items()}
            if isinstance(v,list):return [walk(w,path+'/'+str(k)) for k,w in enumerate(v)]
            if not isinstance(v,str) or len(v)<55:return v
            orig=v
            for k,w in sorted(vals.items(),key=lambda kv:-len(kv[1])):
                if w:v=v.replace(w,'⟪'+k+'⟫')
            back=v
            for k,w in vals.items():back=back.replace('⟪'+k+'⟫',w)
            if back!=orig:v=orig
            if v not in seen:
                key='S'+str(len(seen)+1);seen[v]=key;dictionary[key]=v;fresh[key]=v
            return {'$text':seen[v]}
        z=walk({'P':x,'C':y})
        # Compact exact structural repeats, while retaining all field paths and values.
        blocks.append({'i':i,'vars':vals,'new_text':fresh,'record':z})
    (JOB/'lossless-review.jsonl').write_text('\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in blocks)+'\n',encoding='utf-8')
    (JOB/'text-dictionary.json').write_text(json.dumps(dictionary,ensure_ascii=False,indent=1),encoding='utf-8')
    # A semantic reading view: every new string + each current scalar with paths.
    rows=[]
    for b in blocks:
        rows.append(f"ITEM {b['i']} "+json.dumps(b['vars'],ensure_ascii=False))
        for k,v in b['new_text'].items():rows.append(k+'='+v)
        def flatten(v,path):
            if isinstance(v,dict):
                if '$text' in v:
                    rows.append(path+'='+v['$text']);return
                for k,w in v.items():flatten(w,path+'/'+k)
            elif isinstance(v,list):
                for n,w in enumerate(v):flatten(w,path+'/'+str(n))
                if not v: rows.append(path+'=[]')
            else:rows.append(path+'='+json.dumps(v,ensure_ascii=False))
        flatten(b['record'],'')
    (JOB/'flat-review.txt').write_text('\n'.join(rows)+'\n',encoding='utf-8')
    print('items',len(blocks),'unique text',len(dictionary),'unique text chars',sum(map(len,dictionary.values())))
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='make':make()
    elif mode=='list':
        fs=jd(CP+'input-locks.json')['files'];a=int(sys.argv[2]);b=int(sys.argv[3])
        for i in range(a,b):print(i,fs[i]['path'],fs[i]['bytes'])
    elif mode=='file':
        p=sys.argv[2]
        if p.isdigit():p=jd(CP+'input-locks.json')['files'][int(p)]['path']
        lines=read(p).splitlines();a=int(sys.argv[3]) if len(sys.argv)>3 else 1;b=int(sys.argv[4]) if len(sys.argv)>4 else len(lines)
        print('FILE',p,'TOTAL_LINES',len(lines))
        for i in range(a-1,min(b,len(lines))):print(str(i+1)+': '+lines[i])
    elif mode=='items':
        bs=[json.loads(x) for x in (JOB/'lossless-review.jsonl').read_text(encoding='utf-8').splitlines()]
        for b in bs[int(sys.argv[2]):int(sys.argv[3])]:emit(b)
