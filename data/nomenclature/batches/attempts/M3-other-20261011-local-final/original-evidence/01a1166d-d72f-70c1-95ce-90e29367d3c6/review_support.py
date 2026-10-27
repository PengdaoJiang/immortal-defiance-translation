"""Local C evidence reader. All writes are confined to this unfrozen job."""
import sys
sys.dont_write_bytecode = True
import json, hashlib
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-other-local-rework-20261007-cl/job-01'
EXPECTED = 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest().upper()

def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def save(name, obj):
    assert not (JOB/'handoff-locks.json').exists(), 'C is frozen'
    dest = (JOB/name).resolve()
    assert dest.parent == JOB
    dest.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def get_corpus():
    sys.path.insert(0, str(ROOT))
    from scripts import novel_pipeline
    *_, corpus, digest = novel_pipeline._current_corpus_for_assembly()
    assert digest == EXPECTED == sha_bytes((ROOT/'build/zh-critical.txt').read_bytes())
    return corpus

def source(specs):
    corpus = get_corpus()
    old = load(JOB/'c-source-read.json') if (JOB/'c-source-read.json').exists() else []
    rows = {r['anchor']:r for r in old}
    for spec in specs:
        unit, first, last = map(int, spec.split(':'))
        for p in corpus.paragraphs:
            if p.source_unit_id == f'SU-{unit:06}' and first <= int(p.paragraph_id.rsplit('P',1)[1]) <= last:
                row = {'anchor':p.paragraph_id, 'text':p.zh_critical, 'text_sha256':sha_bytes(p.zh_critical.encode())}
                rows[p.paragraph_id] = row
                print(p.paragraph_id, p.zh_critical)
    save('c-source-read.json', sorted(rows.values(), key=lambda r:r['anchor']))
    specs_old = load(JOB/'c-reading-windows.json') if (JOB/'c-reading-windows.json').exists() else []
    save('c-reading-windows.json', specs_old + [s for s in specs if s not in specs_old])

def previews(first,last):
    for i,r in enumerate(load(P/'combined-preview.json'),1):
        if int(first) <= i <= int(last):
            print(f"\nPREVIEW {i} {r['path']}:{r['line']} {','.join(r['operations'])}\n{r['new_line_preview']}")

def routes(first,last):
    for i,r in enumerate(load(P/'affected-use-routing.json')['uses_and_explicit_exclusions'],1):
        if int(first) <= i <= int(last):
            print(i, json.dumps(r,ensure_ascii=False))

if __name__ == '__main__':
    cmd,*args=sys.argv[1:]
    if cmd=='source': source(args)
    elif cmd=='previews': previews(*args)
    elif cmd=='routes': routes(*args)
