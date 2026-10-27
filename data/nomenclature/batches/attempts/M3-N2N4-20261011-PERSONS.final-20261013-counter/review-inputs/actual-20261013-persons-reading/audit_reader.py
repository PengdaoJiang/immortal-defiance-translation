import json, pathlib, hashlib, sys, csv
ROOT=pathlib.Path(r'.')
JOB=pathlib.Path(__file__).parent
P_PATH='data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.final-20261013.producer.json'
P=json.loads((ROOT/P_PATH).read_text('utf-8-sig'))
ARCH=json.loads((ROOT/P['complete_literary_evidence_archive']['candidate_local_path']).read_text('utf-8-sig'))
def resolve(p):
    q=ROOT/p
    if q.exists(): return q
    for a in P['attachments']+ARCH['files']:
        if p in (a.get('original_path'),a.get('formal_target_path')):
            q=ROOT/a['candidate_local_path']
            if q.exists(): return q
    raise FileNotFoundError(p)
def read(p): return resolve(p).read_text('utf-8-sig')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def write(name,obj): (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='read':
        p=sys.argv[2]; t=read(p); start=int(sys.argv[3]) if len(sys.argv)>3 else 0; end=int(sys.argv[4]) if len(sys.argv)>4 else len(t)
        print(f'PATH={p} SHA={sha(resolve(p))} chars={len(t)} RANGE={start}:{min(end,len(t))}\n'+t[start:end])
    elif cmd=='build':
        seen={}; mappings=[]; pages=[]; page=''; outdir=JOB/'read-pages'; outdir.mkdir(exist_ok=True)
        def emit(text):
            global page
            if len(page)+len(text)>22000 and page: pages.append(page); page=''
            page+=text+'\n'
        def visit(v,ptr):
            s=json.dumps(v,ensure_ascii=False,separators=(',',':'))
            if len(s)>=50 and s in seen:
                mappings.append({'pointer':ptr,'same_value_at':seen[s]}); return
            if len(s)>=50: seen[s]=ptr
            if isinstance(v,dict):
                for k,w in v.items(): visit(w,ptr+'/'+k.replace('~','~0').replace('/','~1'))
            elif isinstance(v,list):
                if not v: emit(ptr+'=[]')
                for i,w in enumerate(v): visit(w,ptr+'/'+str(i))
            else: emit(ptr+'='+s)
        sources=[('P',P)]
        for a in P['attachments']:
            name=pathlib.Path(a['formal_target_path']).name
            if name.endswith('.jsonl'):
                sources.append((name,[json.loads(l) for l in read(a['formal_target_path']).splitlines()]))
        for name,obj in sources: visit(obj,name)
        if page: pages.append(page)
        for i,t in enumerate(pages): (outdir/f'{i:03}.txt').write_text(t,encoding='utf-8')
        write('read-dedup-map.json',mappings)
        print('pages',len(pages),'chars',sum(map(len,pages)),'duplicate nodes',len(mappings))
    elif cmd=='verify':
        refs=[{'path':P_PATH,'sha256':'5F55099C40DA8629A2C2999F9B4DF1633AA0274BCB63BC1BEDC6091C95931C81'}]
        for a in P['attachments']: refs.append({'path':a['formal_target_path'],'sha256':a['sha256']})
        refs.append({'path':P['complete_literary_evidence_archive']['candidate_local_path'],'sha256':P['complete_literary_evidence_archive']['sha256']})
        base='build/native-construction/m3-p-names-titles-20261013/final-standard-persons-v16-20261013/'
        for name,expected in [('output-locks.json','F8E1877CE1885289F8CDC9EE65046999EFE88BA593F6018F0AC289F9CEBB6E35'),('input-locks.json','968DDEDF60AE4647C5B33B87CF903249FD7F7289CA3098E6D11A1B827E2ECB3D')]:
            refs.append({'path':base+name,'sha256':expected})
            refs.extend(json.loads(read(base+name))['files'])
        rows=[]
        for ref in refs:
            try:
                f=resolve(ref['path']); actual=sha(f); rows.append({'declared_path':ref['path'],'resolved_path':f.as_posix(),'expected_sha256':ref['sha256'],'actual_sha256':actual,'match':actual==ref['sha256'].upper()})
            except Exception as e: rows.append({'declared_path':ref['path'],'error':str(e),'match':False})
        write('input-verification.json',rows); print('refs',len(rows),'failures',[r for r in rows if not r['match']])
    elif cmd=='compact':
        seen={}; refs=[]; chunks=[]; buf=''; pathmap=[]
        def emit(t):
            global buf
            if len(buf)+len(t)>18000 and buf: chunks.append(buf); buf=''
            buf+=t+'\n'
        def walk(v,ptr,key):
            if isinstance(v,str) and v and v[0] in '[{':
                try:
                    w=json.loads(v)
                    if isinstance(w,(dict,list)):
                        refs.append({'pointer':ptr,'decoded_json_string':True}); walk(w,ptr+'@decoded',key); return
                except ValueError: pass
            s=json.dumps(v,ensure_ascii=False,separators=(',',':'))
            if len(s)>30 and s in seen: refs.append({'pointer':ptr,'same_at':seen[s]}); return
            if len(s)>30: seen[s]=ptr
            if isinstance(v,dict):
                for k,w in v.items(): walk(w,ptr+'/'+k,k)
            elif isinstance(v,list):
                for i,w in enumerate(v): walk(w,ptr+'/'+str(i),key+f'[{i}]')
            elif v not in ('',None):
                if isinstance(v,str) and (len(v)==64 and all(c in '0123456789ABCDEFabcdef' for c in v) or v.startswith(('build/','data/','docs/','provenance/','materialization/','raw/','current/','nomenclature/','termbase/'))):
                    pathmap.append({'pointer':ptr,'value':v}); return
                emit(key+'='+s)
        for i,z in enumerate(P['item_records']):
            emit(f'ITEM[{i}] '+z['item_id'])
            walk(z['exact_current_projection'],f'P/item_records/{i}/exact_current_projection','projection')
        for a in P['attachments']:
            name=pathlib.Path(a['formal_target_path']).name
            if name in ('actual-use-current.jsonl','additional-current-use-projections.jsonl','conditional-forms-and-local-limits.jsonl','current-original-P-operations.jsonl','exact-P-scope-handoffs.jsonl','shared-additional-source-records.jsonl','shared-package-bounded-records.jsonl'):
                for i,l in enumerate(read(a['formal_target_path']).splitlines()):
                    emit(f'ASSET {name}:{i+1}'); walk(json.loads(l),name+'/'+str(i),name)
        if buf:chunks.append(buf)
        d=JOB/'compact-pages';d.mkdir(exist_ok=True)
        for i,t in enumerate(chunks): (d/f'{i:03}.txt').write_text(t,encoding='utf-8')
        write('compact-dedup-map.json',refs);write('compact-navigation.json',pathmap)
        print('compact pages',len(chunks),'chars',sum(map(len,chunks)))
