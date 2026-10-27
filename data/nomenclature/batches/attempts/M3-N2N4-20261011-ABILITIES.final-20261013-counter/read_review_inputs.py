"""Read-only paginated evidence viewer. Writes only this job's reading log."""
import sys, json, hashlib
from pathlib import Path
ROOT = Path('.')
JOB = Path(__file__).parent
INDEX = ROOT/'build/native-construction/m3-final-combination-astra-20261013/standard-packages-species-repair-v4/installation-root/data/nomenclature/batches/attempts/M3-final-20261013-evidence/archive-index-v2.json'

def log(path, scope):
    b=path.read_bytes()
    row={'path':str(path),'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b),'displayed_scope':scope}
    with (JOB/'reading-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')

def resolve(s):
    if s.isdigit():
        a=json.loads(INDEX.read_text('utf-8-sig'))['files'][int(s)]
        for key in ['candidate_local_path','original_path','formal_target_path']:
            p=ROOT/a[key]
            if p.exists():
                assert hashlib.sha256(p.read_bytes()).hexdigest().upper()==a['sha256']
                return p
        raise FileNotFoundError(a)
    if s in ['producer-inherited','producer-continuation','counter-review','counter-item-review','counter-form-review','counter-use-review','counter-n2-evidence','adjudication']:
        return ROOT/'data/nomenclature/batches/attempts/M3-abilities-20261007-complete'/f'{s}.md'
    return ROOT/s

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='read':
        p=resolve(sys.argv[2]);lines=p.read_text('utf-8-sig').splitlines();start=int(sys.argv[3]) if len(sys.argv)>3 else 1;end=int(sys.argv[4]) if len(sys.argv)>4 else len(lines)
        print(f'FILE {p}\nLINES {start}–{min(end,len(lines))} / {len(lines)}')
        for n,line in enumerate(lines[start-1:end],start):print(f'{n}: {line}')
        log(p,{'lines':[start,min(end,len(lines))]})
    elif mode=='index':
        for n,a in enumerate(json.loads(INDEX.read_text('utf-8-sig'))['files']):
            if any(s.lower() in a['original_path'].lower() for s in sys.argv[2:]):print(n,a['bytes'],a['original_path'])
    elif mode in ['p','p2']:
        p=JOB/('producer-compact-reading.txt' if mode=='p' else 'producer-delta-reading.txt');chunks=p.read_text('utf-8').split('\n\n');s=int(sys.argv[2]);e=int(sys.argv[3]);print(f'PRODUCER ITEMS {s}–{e} / 171; exact templates with current item vars, repeated template text read once')
        print('\n\n'.join(chunks[s-1:e]));log(p,{'items':[s,e]})
