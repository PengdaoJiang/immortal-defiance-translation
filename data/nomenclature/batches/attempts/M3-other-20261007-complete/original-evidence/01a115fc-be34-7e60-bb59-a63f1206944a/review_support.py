import csv, hashlib, json, re, sys
sys.dont_write_bytecode = True
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-final-natural-producers-20261007-bp/job-02'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def lines(p, a=1, b=None):
    data = p.read_text(encoding='utf-8-sig').splitlines()
    print(f'{p}: total {len(data)} lines')
    for i, line in enumerate(data, 1):
        if i >= a and (b is None or i <= b):
            print(f'{i}: {line}')

def verify():
    lock = json.loads((P/'handoff-locks.json').read_text(encoding='utf-8-sig'))
    checks = []
    for key, base in [('input_files_relative_to_repository', ROOT), ('output_files_relative_to_job', P)]:
        for row in lock[key]:
            f = base/row['path']
            actual = sha(f)
            checks.append({'path':str(f.relative_to(ROOT)).replace('\\','/'), 'expected':row['sha256'], 'actual':actual, 'equal':actual==row['sha256']})
    data = {'producer_handoff_sha256':sha(P/'handoff-locks.json'),'files':checks,'all_equal':all(x['equal'] for x in checks)}
    (JOB/'input-verification.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'producer_handoff_sha256':data['producer_handoff_sha256'],'file_count':len(checks),'all_equal':data['all_equal'],'mismatches':[x for x in checks if not x['equal']]},ensure_ascii=False))

def context(specs):
    sys.path.insert(0,str(ROOT))
    from scripts import novel_pipeline as pipeline
    _, _, _, _, corpus, critical_hash = pipeline._current_corpus_for_assembly()
    assert critical_hash == sha(ROOT/'build/zh-critical.txt')
    out=[]
    for spec in specs:
        unit,a,b = map(int,spec.split(':'))
        su=f'SU-{unit:06}'
        for p in corpus.paragraphs:
            if p.source_unit_id == su and a <= int(p.paragraph_id.rsplit('P',1)[1]) <= b:
                out.append({'anchor':p.paragraph_id,'text':p.zh_critical})
    with (JOB/'context-extracts.jsonl').open('a',encoding='utf-8') as f:
        for row in out:
            f.write(json.dumps(row,ensure_ascii=False)+'\n')
            print(row['anchor'],row['text'])

def info():
    d=json.loads((P/'scope-inputs.json').read_text(encoding='utf-8-sig'))
    for k,v in d.items(): print(k,len(v),list(v[0]) if isinstance(v,list) and v and isinstance(v[0],dict) else '')
    old=d['old_english_precedents']; ids={r['source_id'] for r in old if r['source_id']}
    print('OLD SOURCES')
    for r in d['source_records']:
        if r['source_id'] in ids: print(json.dumps(r,ensure_ascii=False))
    print('READ PROGRESS')
    pr=json.loads((P/'read-progress.json').read_text(encoding='utf-8'))
    for k,v in pr.items(): print(k, len(v) if isinstance(v,list) else v)

def selected(mode, values):
    d=json.loads((P/'scope-inputs.json').read_text(encoding='utf-8-sig'))
    if mode=='old':
        for r in d['old_english_precedents']:
            print(' | '.join(r[k] for k in ['precedent_id','item_id','english_form','source_id','evidence_type','status','sense_scope']))
    else:
        for r in d['items']:
            if r['item_id'] in values: print(json.dumps(r,ensure_ascii=False))

if __name__ == '__main__':
    if sys.argv[1] == 'verify': verify()
    elif sys.argv[1] == 'lines': lines(P/sys.argv[2], int(sys.argv[3]) if len(sys.argv)>3 else 1, int(sys.argv[4]) if len(sys.argv)>4 else None)
    elif sys.argv[1] == 'context': context(sys.argv[2:])
    elif sys.argv[1] == 'info': info()
    elif sys.argv[1] in ('old','items'): selected(sys.argv[1],sys.argv[2:])
