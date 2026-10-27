"""Job-local, read-only source recall. No literary decisions or formal assembly."""
import argparse
import csv
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def rows(name):
    return list(csv.DictReader((ROOT / name).open(encoding='utf-8-sig'), delimiter='\t'))

def dump(name, value):
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def initialize():
    items = [r for r in rows('data/nomenclature/items.tsv') if r['research_status'] != 'deprecated' and r['kind'] in ('other', 'ordinary-noun')]
    ids = {r['item_id'] for r in items}
    assert len(ids) == 129
    forms = [r for r in rows('data/nomenclature/forms.tsv') if r['item_id'] in ids]
    manifest = json.loads((ROOT / 'data/nomenclature/manifest.json').read_text(encoding='utf-8'))
    screening_path = manifest['screening_evidence']['path']
    assert sha(ROOT / screening_path) == manifest['screening_evidence']['sha256']
    screening = json.loads((ROOT / screening_path).read_text(encoding='utf-8'))
    groups = [g for g in screening['dispositions'] if ids.intersection(g.get('item_ids', [])) or {'item:' + i for i in ids}.intersection(g.get('input_ids', []))]
    claim_ids = {i for g in groups for i in g.get('required_claim_ids', [])}
    claims = [r for r in rows('data/nomenclature/chinese-origins.tsv') if r['item_id'] in ids and r['status'] == 'supported']
    sources = rows('data/research/sources.tsv')
    precedents = [r for r in rows('data/nomenclature/english-precedents.tsv') if r['item_id'] in ids]
    source_ids = {r['source_id'] for r in claims + precedents}
    dossiers = [r for r in rows('data/nomenclature/dossiers.tsv') if r['item_id'] in ids]
    paths = ['AGENTS.md', 'docs/workflow/nomenclature-research.md', 'data/nomenclature/schema.md', 'data/nomenclature/manifest.json', 'data/editorial/m2-chinese-nomenclature-snapshot.json', 'build/zh-critical.txt', 'data/nomenclature/items.tsv', 'data/nomenclature/forms.tsv', 'data/nomenclature/chinese-origins.tsv', 'data/nomenclature/dossiers.tsv', 'data/nomenclature/english-precedents.tsv', 'data/research/sources.tsv', 'scripts/novel_pipeline.py', 'data/editorial/patches.json', screening_path]
    lock = {'producer_task_id': '01a115a4-fd20-7ed3-adef-4851dc6fbba5', 'identity_evidence': 'stdout.jsonl: first thread.started event (host-maintained)', 'inputs': [{'path': p, 'sha256': sha(ROOT / p)} for p in paths]}
    dump('input-locks.json', lock)
    dump('scope-inputs.json', {'items': items, 'forms': forms, 'screening_groups': groups, 'selected_claim_ids': sorted(claim_ids), 'supported_claims': claims, 'source_records': [r for r in sources if r['source_id'] in source_ids], 'old_english_precedents': precedents, 'dossier_navigation': dossiers})
    spec = importlib.util.spec_from_file_location('novel_pipeline', ROOT / 'scripts/novel_pipeline.py')
    pipeline = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = pipeline
    spec.loader.exec_module(pipeline)
    _, _, _, _, corpus, critical_hash = pipeline._current_corpus_for_assembly()
    assert critical_hash == manifest['source_critical_sha256'] == sha(ROOT / 'build/zh-critical.txt')
    documents = [{'anchor': p.paragraph_id, 'unit': p.source_unit_id, 'text': p.zh_critical, 'line': p.source_line} for p in corpus.paratext_paragraphs + corpus.paragraphs]
    documents += [{'anchor': u.source_unit_id + '#heading', 'unit': u.source_unit_id, 'text': u.heading_critical, 'line': u.source_line_start} for u in corpus.units]
    documents.sort(key=lambda x: (x['line'], x['anchor']))
    surface_map = {r['item_id']: [r['zh_form']] + [f['zh_form'] for f in forms if f['item_id'] == r['item_id']] for r in items}
    recalled = []
    for d in documents:
        hits = {i: [s for s in ss if s in d['text']] for i, ss in surface_map.items()}
        hits = {i: ss for i, ss in hits.items() if ss}
        if hits:
            recalled.append(dict(d, hits=hits))
    with (JOB / 'recall.jsonl').open('w', encoding='utf-8') as out:
        for n, d in enumerate(recalled, 1):
            out.write(json.dumps(dict(n=n, **d), ensure_ascii=False) + '\n')
    print(json.dumps({'critical_sha256': critical_hash, 'items': len(items), 'forms': len(forms), 'unique_recalled_documents': len(recalled), 'characters': sum(len(d['text']) for d in recalled), 'counts': {i: sum(i in d['hits'] for d in recalled) for i in ids}}, ensure_ascii=False))

def main():
    a = argparse.ArgumentParser()
    a.add_argument('mode', choices=['init', 'read', 'item', 'claims', 'context'])
    a.add_argument('values', nargs='*')
    args = a.parse_args()
    if args.mode == 'init':
        initialize()
        return
    data = json.loads((JOB / 'scope-inputs.json').read_text(encoding='utf-8'))
    if args.mode == 'read':
        start, stop = map(int, args.values)
        for line in (JOB / 'recall.jsonl').read_text(encoding='utf-8').splitlines()[start-1:stop]:
            d = json.loads(line)
            print(f"[{d['n']} {d['anchor']} {' '.join(i[4:] for i in d['hits'])}] {d['text']}")
    elif args.mode == 'item':
        selected = [r for r in data['items'] if not args.values or r['item_id'] in args.values]
        for r in selected:
            print(r['item_id'], r['zh_form'], r['notes'])
    elif args.mode == 'claims':
        selected = [r for r in data['supported_claims'] if r['claim_id'] in data['selected_claim_ids'] and (not args.values or r['item_id'] in args.values)]
        for r in selected:
            print(json.dumps(r, ensure_ascii=False))
    elif args.mode == 'context':
        from scripts import novel_pipeline as pipeline
        _, _, _, _, corpus, critical_hash = pipeline._current_corpus_for_assembly()
        assert critical_hash == sha(ROOT / 'build/zh-critical.txt')
        docs = [{'anchor': p.paragraph_id, 'unit': p.source_unit_id, 'text': p.zh_critical, 'line': p.source_line} for p in corpus.paratext_paragraphs + corpus.paragraphs]
        docs += [{'anchor': u.source_unit_id + '#heading', 'unit': u.source_unit_id, 'text': u.heading_critical, 'line': u.source_line_start} for u in corpus.units]
        docs.sort(key=lambda x: (x['line'], x['anchor']))
        indexes = {n for n,d in enumerate(docs) if any(s == d['anchor'] or s == d['unit'] for s in args.values)}
        indexes = sorted({i for n in indexes for i in range(max(0,n-1),min(len(docs),n+2))})
        for n in indexes:
            d=docs[n]
            print(d['anchor'],d['text'])

if __name__ == '__main__':
    main()
