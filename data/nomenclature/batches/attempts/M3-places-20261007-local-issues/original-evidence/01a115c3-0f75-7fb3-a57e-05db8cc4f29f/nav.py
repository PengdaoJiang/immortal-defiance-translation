"""Read-only navigation and set/hash checks for this place continuation. No literary completion flags."""
import csv, json, pathlib, sys, re, hashlib, collections
ROOT=pathlib.Path(r'.')
HERE=pathlib.Path(__file__).resolve().parent
W=ROOT/'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-02'
AY=ROOT/'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-02'
I=W/'inputs'
def rows(p):
    return list(csv.DictReader(p.open(encoding='utf-8-sig'),delimiter='\t'))
def jl(p): return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
mode=sys.argv[1]
if mode=='verify':
    lock=json.loads((W/'input-locks.json').read_text(encoding='utf-8-sig'))
    for x in lock['inputs']: assert sha(pathlib.Path(x['fixed_path']))==x['sha256'],x
    print('fixed inputs verified',len(lock['inputs']))
    for p in [ROOT/'build/zh-critical.txt',ROOT/'build/manifests/paragraphs.jsonl',ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json']:
        print(p.relative_to(ROOT),sha(p))
    print('gate',json.loads((ROOT/'data/editorial/gate.json').read_text(encoding='utf-8-sig'))['editorial_decisions'])
    for base in [W,AY]:
        for name in ['producer.md','use-review.md','sources.md']: print(base.parent.name,name,sha(base/name),len((base/name).read_text(encoding='utf-8-sig').splitlines()))
        with (base/'stdout.jsonl').open(encoding='utf-8-sig') as f: print('identity',f.readline().strip())
    if (HERE/'stdout.jsonl').stat().st_size:
        with (HERE/'stdout.jsonl').open(encoding='utf-8-sig') as f: print('own identity',f.readline().strip())
elif mode=='lit':
    base={'w':W,'ay':AY}[sys.argv[2]]
    lines=(base/sys.argv[3]).read_text(encoding='utf-8-sig').splitlines()
    a,b=map(int,sys.argv[4:6]); print('LINES',len(lines))
    for n in range(a,min(b,len(lines))): print(f'{n+1}: {lines[n]}')
else:
    pars=jl(I/'paragraphs.jsonl')+jl(I/'paratext.jsonl')
    pars += [dict(paragraph_id=u['source_unit_id']+'#heading',source_line=u['source_line_start'],zh_critical=u['heading_critical']) for u in jl(I/'source-units.jsonl')]
    pars += [dict(paragraph_id=u['volume_id']+'#heading',source_line=u['source_line'],zh_critical=u['heading_critical']) for u in jl(I/'volumes.jsonl')]
    pars.sort(key=lambda p:p['source_line'])
    surfaces={r['zh_form'] for r in rows(I/'place-items.tsv')+rows(I/'place-forms.tsv')}
    canonical={p['paragraph_id'] for p in pars if any(s in p['zh_critical'] for s in surfaces)}
    if mode=='search':
        pat=re.compile(sys.argv[2]); hits=[p for p in pars if pat.search(p['zh_critical']) and ('--new' not in sys.argv or p['paragraph_id'] not in canonical)]
        nums=[int(s) for s in sys.argv[3:] if s.isdigit()]; a,b=nums if len(nums)==2 else (0,len(hits))
        print('TOTAL',len(hits),'DISPLAY',a,min(b,len(hits)))
        for n,p in enumerate(hits[a:b],a): print(f"[{n}] {p['paragraph_id']} {p['zh_critical']}")
    elif mode=='context':
        wanted=set(sys.argv[2].split(',')); keep=set()
        for n,p in enumerate(pars):
            if p['paragraph_id'] in wanted: keep.update(range(max(0,n-2),min(len(pars),n+3)))
        for n in sorted(keep): print(pars[n]['paragraph_id'],pars[n]['zh_critical'])
    elif mode=='counts':
        print('canonical navigation',len(canonical))
        for s in sys.argv[2:]:
            hits=[p for p in pars if s in p['zh_critical']]
            print(s,len(hits),sum(p['paragraph_id'] not in canonical for p in hits))
    elif mode=='stems':
        for r in rows(I/'place-items.tsv'):
            s=re.sub(r'(?:试炼之地|星域|大陆|之地|山脉|丛林|皇城|大殿|坊市|山林|郡|洲|国|星|城|峰|山|阁|府|界|潭|庙|谷|村|寺|塔|海)$','',r['zh_form'])
            if len(s)<2 or s==r['zh_form']: continue
            hits=[p for p in pars if s in p['zh_critical'] and p['paragraph_id'] not in canonical]
            if hits: print(r['item_id'],r['zh_form'],s,len(hits))
