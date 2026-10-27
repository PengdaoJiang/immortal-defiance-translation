"""Read-only navigation of inherited, fixed B571 place inputs. No completion flags."""
import csv, json, pathlib, sys, hashlib, collections
OLD = pathlib.Path(r'.\build\cli-construction\m3-three-natural-packages-producer-20261007-w\job-02')
ROOT = pathlib.Path(r'.')
P = OLD/'inputs'
def rows(n): return list(csv.DictReader((P/n).open(encoding='utf-8-sig'), delimiter='\t'))
def jl(n): return [json.loads(x) for x in (P/n).read_text(encoding='utf-8-sig').splitlines()]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
mode = sys.argv[1]
if mode=='verify':
    lock=json.loads((OLD/'input-locks.json').read_text(encoding='utf-8'))
    for rec in lock['inputs']:
        p=pathlib.Path(rec['fixed_path']); assert sha(p)==rec['sha256'],p
    for name in ['producer.md','use-review.md','sources.md','input-locks.json']:
        print(name,sha(OLD/name))
    gate=json.loads((ROOT/'data/editorial/gate.json').read_text(encoding='utf-8-sig'))
    print('DECISIONS',gate['editorial_decisions'])
    for name in ['build/zh-critical.txt','build/manifests/paragraphs.jsonl','data/editorial/m2-chinese-nomenclature-snapshot.json']:
        print(name,sha(ROOT/name))
    print('OLD_FIXED_LOCKS_VALID',len(lock['inputs']))
    events=[json.loads(l) for l in (OLD/'stdout.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    print('OLD_IDENTITY',events[0])
    for e in events[-12:]:
        s=json.dumps(e,ensure_ascii=False)
        print(s[:1200], ' ...' if len(s)>1200 else '')
    own=pathlib.Path(__file__).parent/'stdout.jsonl'
    if own.stat().st_size:
        print('OWN_IDENTITY',own.open(encoding='utf-8').readline().strip())
elif mode=='literary':
    name=sys.argv[2]; a=int(sys.argv[3]); b=int(sys.argv[4])
    for i,line in enumerate((OLD/name).read_text(encoding='utf-8-sig').splitlines()[a:b],a): print(f'{i+1}: {line}')
elif mode=='items':
    take=sys.argv[2:]; ids={f'NOM-{int(n):06}' for n in take if n.isdigit()}
    ids.update(r['item_id'] for r in rows('place-items.tsv')+rows('place-forms.tsv') if r['zh_form'] in take)
    for n in ['place-items.tsv','place-forms.tsv','place-chinese-origins.tsv']:
        for r in rows(n):
            if r['item_id'] in ids:
                fields=['item_id','zh_form','notes'] if n=='place-items.tsv' else ['form_id','item_id','zh_form','notes'] if n=='place-forms.tsv' else ['claim_id','item_id','claim_type','claim_text','source_id','locator','accessed_at','notes']
                print(n,json.dumps({k:r[k] for k in fields},ensure_ascii=False))
    groups=json.loads((P/'selected-dispositions.json').read_text(encoding='utf-8'))['dispositions']
    selected=[g for g in groups if ids.intersection(g['item_ids']) or any('item:'+i in g['input_ids'] for i in ids)]
    required={c for g in selected for c in g['required_claim_ids']}
    for g in selected: print('DISPOSITION',json.dumps({k:g[k] for k in ['group_id','mode','required_claim_ids','rationale','limits','in_book_interpretation'] if k in g},ensure_ascii=False))
    for r in rows('place-chinese-origins.tsv'):
        if r['claim_id'] in required and r['item_id'] not in ids: print('REQUIRED',json.dumps(r,ensure_ascii=False))
else:
    ss=collections.defaultdict(list)
    for i in rows('place-items.tsv')+rows('place-forms.tsv'): ss[i['zh_form']].append(i['item_id'])
    pars=jl('paragraphs.jsonl')+jl('paratext.jsonl')
    for u in jl('source-units.jsonl'):pars.append({'paragraph_id':u['source_unit_id']+'#heading','source_line':u['source_line_start'],'zh_critical':u['heading_critical']})
    for v in jl('volumes.jsonl'):pars.append({'paragraph_id':v['volume_id']+'#heading','source_line':v['source_line'],'zh_critical':v['heading_critical']})
    pars.sort(key=lambda x:x['source_line'])
    if mode=='uses':
        hits=[]
        for p in pars:
            match=[s for s in ss if s in p['zh_critical']]
            if match:hits.append((p,match))
        print('TOTAL_NAVIGATION',len(hits))
        for n in range(int(sys.argv[2]),min(int(sys.argv[3]),len(hits))):
            p,match=hits[n];print(f"[{n}] {p['paragraph_id']} ({'|'.join(match)}) {p['zh_critical']}")
    elif mode=='context':
        ats=sys.argv[2].split(','); where=[i for i,p in enumerate(pars) if p['paragraph_id'] in ats];take=set()
        for i in where:take.update(range(max(0,i-2),min(len(pars),i+3)))
        for i in sorted(take): print(pars[i]['paragraph_id'],pars[i]['zh_critical'])
    elif mode=='search':
        import re
        pat=re.compile(sys.argv[2])
        found=[p for p in pars if pat.search(p['zh_critical']) and ('--new' not in sys.argv or not any(s in p['zh_critical'] for s in ss))]
        nums=[int(a) for a in sys.argv[3:] if a.isdigit()]
        a,b=(nums+[0,len(found)])[:2] if nums else (0,len(found))
        print('TOTAL_SEARCH',len(found),'DISPLAY',a,min(b,len(found)))
        for i,p in enumerate(found[a:b],a): print(f'[{i}]',p['paragraph_id'],p['zh_critical'])
