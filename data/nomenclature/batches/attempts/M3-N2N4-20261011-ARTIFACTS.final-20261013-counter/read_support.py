import json, pathlib, hashlib, sys, collections
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent
PP='data/nomenclature/batches/attempts/M3-N2N4-20261011-ARTIFACTS.final-20261013.producer.json'
def read(p):
    p=pathlib.Path(p)
    if not p.is_absolute(): p=ROOT/p
    b=p.read_bytes()
    entry={'path':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)}
    with (JOB/'access-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(entry)+'\n')
    return b.decode('utf-8-sig')
def jd(p):return json.loads(read(p))
D=jd(PP)
def emit(x):print(json.dumps(x,ensure_ascii=False,indent=1))
def make_views():
    # Lossless string interning: identical prose is read once, not paraphrased.
    # Local substitutions only for exact item strings, with round-trip assertions.
    templates={}; blocks=[]
    for i,x in enumerate(D['item_records']):
        p=x['exact_current_projection']; cand=p['rendering_candidates']; it=p['item']
        vals={'ITEM':x['item_id'],'ZH':it['zh_form'],'SU':it['first_source_unit'],'ANCHOR':it['context_anchor']}
        if cand: vals['FIRST_EN']=cand[0]['english_form']
        owners=p['promotion']['owner_rows']
        if owners and owners[0].get('pinyin'):vals['PINYIN']=owners[0]['pinyin']
        seen={}
        def walk(v,path):
            if isinstance(v,dict):return {k:walk(w,path+'/'+k) for k,w in v.items()}
            if isinstance(v,list):return [walk(w,path+'/'+str(k)) for k,w in enumerate(v)]
            if not isinstance(v,str) or len(v)<65:return v
            original=v
            # Only template the prose fields with repeated historical text.
            if any('/'+key in path for key in ['rendering_candidates','english_precedents','promotion']):
                for k,w in sorted(vals.items(),key=lambda kv:-len(kv[1])):
                    v=v.replace(w,'⟪'+k+'⟫')
                back=v
                for k,w in vals.items():back=back.replace('⟪'+k+'⟫',w)
                assert back==original,(i,path)
            if v not in templates:templates[v]='T'+str(len(templates)+1)
            return {'$text':templates[v]}
        out=walk(x,'/item_records/'+str(i));blocks.append({'index':i,'vars':vals,'full_record':out})
    (JOB/'lossless-text-dictionary.json').write_text(json.dumps({v:k for k,v in templates.items()},ensure_ascii=False,indent=1),encoding='utf-8')
    (JOB/'lossless-item-views.json').write_text(json.dumps(blocks,ensure_ascii=False,indent=1),encoding='utf-8')
    return templates,blocks
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='inventory':
        idx=jd(D['complete_literary_evidence_archive']['candidate_local_path'])
        emit({'index_shape':{k:(type(v).__name__,len(v) if hasattr(v,'__len__') else v) for k,v in idx.items()}})
        emit({k:v for k,v in idx.items() if not isinstance(v,list)})
        for k,v in idx.items():
            if isinstance(v,list):emit({k:v[:2]})
        c=collections.Counter((x['effective_inherited_literary_chain']['effective_package_A_path'],x['effective_inherited_literary_chain'].get('effective_local_overlay_id','')) for x in D['item_records'])
        emit({'chains':list(c.items())})
    elif mode=='items':
        a,b=map(int,sys.argv[2:4]);
        for i in range(a,b):
            print('ITEM_INDEX',i);emit(D['item_records'][i])
    elif mode=='file':
        s=read(sys.argv[2]); lines=s.splitlines();a=int(sys.argv[3]) if len(sys.argv)>3 else 1;b=int(sys.argv[4]) if len(sys.argv)>4 else len(lines)
        for n in range(a-1,min(b,len(lines))):print(f'{n+1}: {lines[n]}')
    elif mode=='overview':
        for i,x in enumerate(D['item_records']):
            p=x['exact_current_projection'];emit({'i':i,'id':x['item_id'],'zh':p['item']['zh_form'],'en':p['selection']['english_main'],'overlay':x['effective_inherited_literary_chain'].get('effective_local_overlay_id'), 'n2':x.get('n2_correspondence'),'candidates':[(r['rendering_id'],r['english_form'],r['strategy'],r['status']) for r in p['rendering_candidates']]})
    elif mode=='views':
        ts,bs=make_views();print(len(ts),sum(len(t) for t in ts))
