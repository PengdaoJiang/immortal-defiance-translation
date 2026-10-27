import json, pathlib, hashlib, sys, csv, re
ROOT=pathlib.Path(r'.')
JOB=pathlib.Path(__file__).parent
PP='data/nomenclature/batches/attempts/M3-N2N4-20261011-ORGANIZATIONS.final-20261013.producer.json'
P=json.loads((ROOT/PP).read_text(encoding='utf-8-sig'))
IDX=json.loads((ROOT/P['complete_literary_evidence_archive']['candidate_local_path']).read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def resolve(s):
    p=ROOT/s
    if p.exists(): return p
    hit=[x for x in IDX['files'] if x['original_path']==s or x['formal_target_path']==s]
    if hit:return ROOT/hit[-1]['candidate_local_path']
    raise FileNotFoundError(s)
def log(s, mode, detail):
    p=resolve(s)
    with (JOB/'reading-events.jsonl').open('a',encoding='utf8') as f:
        f.write(json.dumps({'path':s,'resolved_path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'mode':mode,'detail':detail},ensure_ascii=False)+'\n')
def read(s, start=1,end=None):
    p=resolve(s);ls=p.read_text(encoding='utf-8-sig').splitlines()
    end=end or len(ls)
    print('FILE',s,'LINES',start,end,'TOTAL',len(ls))
    for n in range(start-1,min(end,len(ls))):print(f'{n+1}: {ls[n]}')
    log(s,'full-text-lines',{'start':start,'end':min(end,len(ls)),'total':len(ls)})
def arch(pattern):
    seen=set()
    for i,x in enumerate(IDX['files']):
        if re.search(pattern,x['original_path'],re.I) and x['sha256'] not in seen:
            seen.add(x['sha256']);print(i,x['bytes'],x['original_path'])
def item_views():
    # Lossless review aid: repeated strings are dictionary references, never summaries.
    seen={}; out=[]; dictionary={}
    for i,x in enumerate(P['item_records']):
        p=x['exact_current_projection']; main=p['selection']['english_main']; zh=p['item']['zh_form']
        substitutions=[(main,'{MAIN}'),(zh,'{ZH}')]
        defs={}
        def compact(v,k=''):
            if isinstance(v,dict):return {a:compact(b,a) for a,b in v.items()}
            if isinstance(v,list):return [compact(b,k) for b in v]
            if isinstance(v,str):
                if len(v)<90:return v
                z=v
                for old,new in substitutions:
                    if old:z=z.replace(old,new)
                if z not in seen:
                    t='T'+str(len(seen)+1);seen[z]=t;dictionary[t]=z;defs[t]=z
                return {'ref':seen[z]}
            return v
        c=compact(x)
        out.append({'index':i,'item_id':x['item_id'],'MAIN':main,'ZH':zh,'new_exact_templates':defs,'record':c})
    (JOB/'item-reading-view.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in out),encoding='utf8')
    (JOB/'item-template-dictionary.json').write_text(json.dumps(dictionary,ensure_ascii=False,indent=2),encoding='utf8')
    print('VIEW chars',sum(len(json.dumps(x,ensure_ascii=False)) for x in out),'templates',len(dictionary))
def items(a,b):
    for i in range(a,b):
        x=P['item_records'][i]; p=x['exact_current_projection']
        print('\nITEM',i,x['item_id'],p['item']['zh_form'],'=>',p['selection']['english_main'])
        print('Chinese',p['item']['notes'])
        print('selection',json.dumps({k:v for k,v in p['selection'].items() if k in ['raw_selected_expression','conditional_constructions','conditional_limit','selection_state','selection_route']},ensure_ascii=False))
        for c in p['rendering_candidates']:
            print('REND',c['rendering_id'],c['english_form'],c['strategy'],c['status'],c.get('notes',''))
        print('owner',json.dumps(p['promotion'],ensure_ascii=False))
        if p['name_analysis']:print('NAME',json.dumps(p['name_analysis'],ensure_ascii=False))
        print('N2',json.dumps(p['english_precedents'],ensure_ascii=False))
        if p['linked_sources']: print('sources',json.dumps(p['linked_sources'],ensure_ascii=False))
    log(PP,'current-item-literary-projection',{'indices_zero_based':[a,b-1],'fields':'item.notes/selection/candidate identity,strategy,status,notes/full promotion/full NAME/full ENPR/full sources; other fields remain for exact comparison/read'})
if __name__=='__main__':
    if sys.argv[1]=='read':read(sys.argv[2],*[int(x) for x in sys.argv[3:]])
    elif sys.argv[1]=='arch':arch(sys.argv[2])
