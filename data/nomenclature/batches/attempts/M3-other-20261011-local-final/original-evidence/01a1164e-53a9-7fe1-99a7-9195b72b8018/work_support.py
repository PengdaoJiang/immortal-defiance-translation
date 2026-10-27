import sys, json, hashlib, re
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def write(name, obj):
    assert not (JOB/'handoff-locks.json').exists(), 'frozen submission; no mutation'
    (JOB/name).write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def register(path, scope):
    p = Path(path)
    if not p.is_absolute(): p = ROOT/p
    record = {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'read_scope':scope}
    f=JOB/'read-inputs.json'
    rows=json.loads(f.read_text(encoding='utf-8')) if f.exists() else []
    if record not in rows: rows.append(record)
    write('read-inputs.json',rows)
    return p
def read(path, pattern=None):
    p=register(path, 'full' if pattern is None else 'matching lines: '+pattern)
    lines=p.read_text(encoding='utf-8-sig').splitlines()
    for i,s in enumerate(lines,1):
        if pattern is None or re.search(pattern,s): print(f'{p.relative_to(ROOT).as_posix()}:{i}: {s}')
def context(specs):
    assert not (JOB/'handoff-locks.json').exists(), 'frozen submission; no mutation'
    sys.path.insert(0,str(ROOT))
    from scripts import novel_pipeline as pipeline
    _,_,_,_,corpus,h=pipeline._current_corpus_for_assembly()
    assert h == sha(ROOT/'build/zh-critical.txt') == 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
    f=JOB/'source-extracts.jsonl'
    old=[json.loads(s) for s in f.read_text(encoding='utf-8').splitlines()] if f.exists() else []
    rows={r['anchor']:r for r in old}
    for spec in specs:
        u,a,b=map(int,spec.split(':'))
        for p in corpus.paragraphs:
            if p.source_unit_id==f'SU-{u:06}' and a<=int(p.paragraph_id.rsplit('P',1)[1])<=b:
                row={'anchor':p.paragraph_id,'text':p.zh_critical,'text_sha256':hashlib.sha256(p.zh_critical.encode()).hexdigest().upper()}
                rows[row['anchor']]=row
                print(row['anchor'], row['text'])
    f.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in sorted(rows.values(),key=lambda r:r['anchor'])),encoding='utf-8')
    register('scripts/novel_pipeline.py','read-only standard _current_corpus_for_assembly call')
    register('build/zh-critical.txt','continuous paragraphs printed in source-extracts.jsonl; reconstruction hash checked')
if __name__=='__main__':
    if sys.argv[1]=='read':read(*sys.argv[2:])
    elif sys.argv[1]=='context':context(sys.argv[2:])
    elif sys.argv[1]=='locate':
        sys.path.insert(0,str(ROOT))
        from scripts import novel_pipeline as pipeline
        _,_,_,_,corpus,h=pipeline._current_corpus_for_assembly()
        for p in corpus.paragraphs:
            if any(q in p.zh_critical for q in sys.argv[2:]): print(p.paragraph_id,p.zh_critical)
