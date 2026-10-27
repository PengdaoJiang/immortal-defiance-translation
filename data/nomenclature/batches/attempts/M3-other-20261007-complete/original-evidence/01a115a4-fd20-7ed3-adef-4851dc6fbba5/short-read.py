"""Read-only local recall for named short forms and explicitly selected context.
The printed records are candidates, never an automatic literary verdict.
"""
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline

def prepare(config_name='short-scope.json', output_name='short-recall.jsonl'):
    _, _, _, _, corpus, digest = pipeline._current_corpus_for_assembly()
    assert digest == 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
    docs = [{'anchor': p.paragraph_id, 'unit': p.source_unit_id, 'text': p.zh_critical, 'line': p.source_line} for p in corpus.paratext_paragraphs + corpus.paragraphs]
    docs += [{'anchor': u.source_unit_id+'#heading', 'unit': u.source_unit_id, 'text': u.heading_critical, 'line': u.source_line_start} for u in corpus.units]
    docs.sort(key=lambda x:(x['line'],x['anchor']))
    config = json.loads((JOB/config_name).read_text(encoding='utf-8'))
    done = set(json.loads((JOB/'read-progress.json').read_text(encoding='utf-8'))['full_paragraph_read_n'])
    read_anchors = {r['anchor'] for r in map(json.loads,(JOB/'recall.jsonl').read_text(encoding='utf-8').splitlines()) if r['n'] in done}
    if output_name != 'short-recall.jsonl':
        read_anchors.update(r['anchor'] for r in map(json.loads,(JOB/'short-recall.jsonl').read_text(encoding='utf-8').splitlines()))
    selected = {}
    for n,d in enumerate(docs):
        tags = []
        if d['unit'] in config['whole_context_units']:
            tags.append('chosen-context')
        for rule in config['short_forms']:
            u = int(d['unit'][3:]) if d['unit'].startswith('SU-') else 0
            if rule.get('unit_range') and not rule['unit_range'][0] <= u <= rule['unit_range'][1]:
                continue
            if any(x in d['text'] for x in rule['forms']):
                tags.append(rule['item'])
        if tags:
            selected.setdefault(n,set()).update(tags)
            for k in (n-1,n+1):
                if 0<=k<len(docs): selected.setdefault(k,set()).add('adjacent')
    rows=[dict(docs[n],tags=sorted(tags)) for n,tags in sorted(selected.items()) if docs[n]['anchor'] not in read_anchors]
    with (JOB/output_name).open('w',encoding='utf-8') as out:
        for n,r in enumerate(rows,1):out.write(json.dumps(dict(s=n,**r),ensure_ascii=False)+'\n')
    print('New complete paragraphs/headings for actual reading:',len(rows))

if sys.argv[1]=='prepare':
    prepare(*sys.argv[2:])
else:
    start,stop=map(int,sys.argv[1:3])
    rows=list(map(json.loads,(JOB/(sys.argv[3] if len(sys.argv)>3 else 'short-recall.jsonl')).read_text(encoding='utf-8').splitlines()))
    for r in rows[start-1:stop]:print(f"[S{r['s']} {r['anchor']} {','.join(r['tags'])}] {r['text']}")
