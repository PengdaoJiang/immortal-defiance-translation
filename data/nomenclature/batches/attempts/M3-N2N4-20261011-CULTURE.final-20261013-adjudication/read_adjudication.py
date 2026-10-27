import json, pathlib, hashlib, csv, io, re, sys
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent
C=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-20261013-counter'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def prepare():
    locks=json.loads((C/'input-locks.json').read_text('utf-8-sig'))['files']
    failures=[x['path'] for x in locks if sha(ROOT/x['path'])!=x['sha256']]
    assert not failures, failures
    paths=[]
    def add(p):
        p=pathlib.Path(p)
        if not p.is_absolute():p=ROOT/p
        if p not in paths:paths.append(p)
    base=ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete'
    for pattern in ['P-BL-*.md','P-BZ-*.md','P-CU-*.md','C-DD-*.md','adjudication.md','*.tsv']:
        for p in sorted(base.glob(pattern)):add(p)
    # Exact producer/reviewer bodies absent from the earlier C lock list are read too.
    for x in locks:
        p=x['path']
        if 'evidence-archive-' in p:continue
        if p.endswith('.md') and (p.startswith('data/nomenclature') or ('build/' in p and any(z in p for z in ['-du/','-dz/','-ef/','-ei/']))):add(p)
        if any(p.endswith(z) for z in ['precise-deltas.json','operation-dispositions.json','operation-reviews.json','effective-previews.json','P-overlay.json','C-decisions.json']):add(p)
    for p in base.glob('*'): 
        if 'producer' in p.name or p.name=='C-DD-review.md':add(p)
    ppath=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-20261013.producer.json'
    p=json.loads(ppath.read_text('utf-8-sig'))
    for x in p['actual_producer_confirmation']['confirmation_and_interpretation_artifacts'][:4]:add(x['path'])
    add(ppath)
    for x in p['attachments']:add(x['candidate_local_path'])
    for n in ['review.md','use-review.md','counter-review.json','findings.json','actual-use-dispositions.jsonl','n4-relationship-reviews.json','local-source-windows.jsonl'] :add(C/n)
    vals={}; pointers=[]; blocks=[]; seenfiles={}; inputlocks=[]
    def emit(value,pointer):
        if value is None:return
        s=str(value).strip()
        if not s:return
        pointers.append([pointer,s])
        if s in vals:return
        # Reuse only exact full strings already shown, never a semantic summary.
        if len(s)>35:
            for old in reversed(list(vals)):
                if len(old)>=len(s) and s in old:
                    vals[s]=vals[old];return
        # Machine identities and paths stay in the lossless pointer ledger.
        if re.fullmatch(r'[A-Fa-f0-9]{64}|(?:NOM|REND|TERM|FORM|SRC|ENPR|RCP|NAME|N4REL|ZHOR)-[\w-]+',s) or s.startswith(('build/','data/','docs/','C:/','C:\\')):
            vals[s]=0;return
        vid=len(blocks)+1; vals[s]=vid
        blocks.append(f'[{vid}] {pointer}\n{s}')
    def walk(o,loc):
        if isinstance(o,dict):
            for k,v in o.items():walk(v,loc+'/'+k)
        elif isinstance(o,list):
            for i,v in enumerate(o):walk(v,loc+'/'+str(i))
        else:emit(o,loc)
    for fi,path in enumerate(paths):
        rel=path.relative_to(ROOT).as_posix(); h=sha(path)
        inputlocks.append({'path':rel,'sha256':h,'bytes':path.stat().st_size})
        if h in seenfiles:continue
        seenfiles[h]=rel
        txt=path.read_text('utf-8-sig')
        label=f'F{fi}:{path.parent.name}/{path.name}'
        blocks.append('\nFILE '+label+' '+rel)
        if path.suffix=='.json':walk(json.loads(txt),label)
        elif path.suffix=='.jsonl':
            for i,line in enumerate(txt.splitlines()):
                if line.strip():walk(json.loads(line),label+f'/record{i+1}')
        elif path.suffix=='.tsv':
            for i,row in enumerate(csv.DictReader(io.StringIO(txt),delimiter='\t')):walk(row,label+f'/row{i+1}')
        else:
            for i,line in enumerate(txt.splitlines()):emit(line,label+f':L{i+1}')
    out=JOB/'reading';out.mkdir(exist_ok=True)
    chunks=[]; acc=[]; sz=0
    for block in blocks:
        if sz+len(block)>18000 and acc:chunks.append('\n'.join(acc));acc=[];sz=0
        acc.append(block);sz+=len(block)+1
    if acc:chunks.append('\n'.join(acc))
    for i,chunk in enumerate(chunks): (out/f'{i+1:03}.txt').write_text(chunk,encoding='utf-8')
    (JOB/'reading-source-locks.json').write_text(json.dumps(inputlocks,ensure_ascii=False,indent=2),encoding='utf-8')
    (JOB/'reading-value-pointers.json').write_text(json.dumps(pointers,ensure_ascii=False),encoding='utf-8')
    print(json.dumps({'files':len(paths),'locked_prior_inputs':len(locks),'hash_failures':failures,'chunks':len(chunks),'characters':sum(map(len,chunks))}))
def read(nums):
    for n in nums:
        p=JOB/'reading'/f'{int(n):03}.txt'
        print(f'BEGIN CHUNK {n}\n'+p.read_text('utf-8')+f'\nEND CHUNK {n}')
        with (JOB/'reading-events.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'chunk':int(n),'sha256':sha(p),'status':'emitted; completion judged only after visible tool output'})+'\n')
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare()
    else:read(sys.argv[1:])
