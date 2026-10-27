"""Read-only review navigation. All outputs are confined to this job."""
import json, pathlib, hashlib, sys, re, difflib
ROOT=pathlib.Path(r'.')
JOB=pathlib.Path(__file__).resolve().parent
P='data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-20261013.producer.json'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def record(path, mode, start, end):
    with (JOB/'reading-events.jsonl').open('a',encoding='utf-8') as f:
        f.write(json.dumps({'path':str(path.relative_to(ROOT)).replace('\\','/'),'sha256':sha(path),'mode':mode,'start':start,'end':end},ensure_ascii=False)+'\n')
def read(path,start=1,end=None):
    p=ROOT/path; lines=p.read_text(encoding='utf-8-sig').splitlines();end=end or len(lines)
    for n in range(start-1,min(end,len(lines))):print(f'{n+1}: {lines[n]}')
    record(p,'lines',start,min(end,len(lines)))
def items(start,end):
    p=ROOT/P; d=json.loads(p.read_text(encoding='utf-8-sig'))
    for n,i in enumerate(d['item_records'][start:end],start):
        print('ITEM',n,i['item_id']); print(json.dumps(i,ensure_ascii=False,separators=(',',':')))
    record(p,'item_records',start,end)
def compact():
    d=json.loads((ROOT/P).read_text(encoding='utf-8-sig'))
    seen={};bykey={};texts=[];refs=[];out=[]
    def walk(v,path):
        if isinstance(v,dict):
            for k,x in v.items():walk(x,path+'/'+k)
        elif isinstance(v,list):
            for k,x in enumerate(v):walk(x,path+'/'+str(k))
        else:
            key=path.rsplit('/',1)[-1]
            if isinstance(v,str) and len(v)>50 and not re.fullmatch('[A-Fa-f0-9]{64}',v):
                if v in seen: shown='REF '+str(seen[v])
                else:
                    n=len(texts);shown=f'T{n} '+json.dumps(v,ensure_ascii=False)
                    candidates=bykey.get(key,[])[-60:]
                    best=None
                    for ix in candidates:
                        old=texts[ix]
                        if len(old)*.7<len(v)<len(old)*1.4:
                            sm=difflib.SequenceMatcher(None,old,v,autojunk=False)
                            if sm.quick_ratio()>.83 and sm.ratio()>.83:
                                ops=[(tag,a,b,v[c:e]) for tag,a,b,c,e in sm.get_opcodes() if tag!='equal']
                                desc=f'T{n} EXACT-DELTA from T{ix} '+json.dumps(ops,ensure_ascii=False)
                                if len(desc)<len(shown) and (best is None or len(desc)<len(best)):best=desc
                    if best:shown=best
                    texts.append(v);seen[v]=n;bykey.setdefault(key,[]).append(n)
                refs.append({'pointer':path,'text_id':seen[v]})
            else:shown=json.dumps(v,ensure_ascii=False,separators=(',',':'))
            if v not in ('',None,[],{}):out.append(path+' = '+shown)
    # Repeated paths, hashes and stable navigation are mechanically preserved in original.
    for k,i in enumerate(d['item_records']):walk(i,'/'+str(k))
    (JOB/'projection-lossless-view.txt').write_text('\n'.join(out)+'\n',encoding='utf-8')
    (JOB/'projection-text-dictionary.json').write_text(json.dumps(texts,ensure_ascii=False),encoding='utf-8')
    (JOB/'projection-text-pointers.json').write_text(json.dumps(refs,ensure_ascii=False),encoding='utf-8')
    print('view',len(out),'lines',sum(len(s) for s in out),'chars','unique',len(texts))
if __name__=='__main__':
    if sys.argv[1]=='lines':read(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
    elif sys.argv[1]=='items':items(int(sys.argv[2]),int(sys.argv[3]))
    elif sys.argv[1]=='compact':compact()
