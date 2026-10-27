"""Scoped, read-only source selection; no literary decisions or formal assembly."""
import csv
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(r'.')
JOB = pathlib.Path(__file__).resolve().parent

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def read_json(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def rows(rel):
    return list(csv.DictReader((ROOT / rel).open(encoding='utf-8-sig'), delimiter='\t'))

def write_json(name, data):
    path = JOB / name
    if path.exists():
        raise RuntimeError('Refusing to overwrite captured input: ' + name)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def capture():
    locks = []
    def bind(rel):
        p = ROOT / rel
        locks.append({'path': rel, 'sha256': sha(p)})
        return p
    item_rows = rows('data/nomenclature/items.tsv')
    items = [x for x in item_rows if x['kind'] == 'artifact' and x['research_status'] != 'deprecated']
    ids = {x['item_id'] for x in items}
    assert len(ids) == 316
    nav = [json.loads(s) for s in bind('build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl').read_text(encoding='utf-8').splitlines()]
    assert {x['item_id'] for x in nav if x['current_kind'] == 'artifact'} == ids
    for rel in ['AGENTS.md', 'docs/workflow/nomenclature-research.md', 'data/nomenclature/schema.md', 'data/nomenclature/items.tsv', 'data/nomenclature/forms.tsv', 'data/nomenclature/chinese-origins.tsv', 'data/nomenclature/english-precedents.tsv', 'data/research/sources.tsv', 'data/nomenclature/manifest.json', 'data/editorial/gate.json', 'data/editorial/m2-chinese-nomenclature-snapshot.json', 'build/zh-critical.txt', 'build/manifests/paragraphs.jsonl', 'build/manifests/source-units.jsonl', 'build/manifests/paratext.jsonl', 'build/manifests/volumes.jsonl', 'build/cli-construction/root-m2-install-20261007-q/installation-result.json']:
        bind(rel)
    manifest = read_json(ROOT / 'data/nomenclature/manifest.json')
    screening_path = bind(manifest['screening_evidence']['path'])
    assert sha(screening_path) == manifest['screening_evidence']['sha256']
    screening = read_json(screening_path)
    groups = [x for x in screening['dispositions'] if ids.intersection(x.get('item_ids', []))]
    selected_claim_ids = {c for g in groups for c in g['required_claim_ids']}
    claims = [x for x in rows('data/nomenclature/chinese-origins.tsv') if x.get('claim_id') in selected_claim_ids]
    precedents = [x for x in rows('data/nomenclature/english-precedents.tsv') if x['item_id'] in ids and x['source_id']]
    source_ids = {x['source_id'] for x in claims + precedents}
    forms = [x for x in rows('data/nomenclature/forms.tsv') if x['item_id'] in ids]
    data = {'items': items, 'forms': forms, 'screening_groups': groups, 'selected_claims': claims, 'old_qualified_precedents': precedents, 'sources': [x for x in rows('data/research/sources.tsv') if x['source_id'] in source_ids], 'navigation': [x for x in nav if x['item_id'] in ids]}
    write_json('artifact-inputs.json', data)
    form_owners = {}
    for x in items + forms:
        form_owners.setdefault(x['zh_form'], set()).add(x['item_id'])
    rx = re.compile('|'.join(re.escape(s) for s in sorted(form_owners, key=len, reverse=True)))
    uses = []
    def add(anchor, text):
        matches = sorted(set(m.group() for m in rx.finditer(text)))
        if matches:
            uses.append({'anchor': anchor, 'text': text, 'matched_forms': matches, 'candidate_item_ids': sorted({i for m in matches for i in form_owners[m]}), 'reading_status': 'unread-retrieval-only'})
    for rel in ['paragraphs.jsonl', 'paratext.jsonl']:
        for line in (ROOT / 'build/manifests' / rel).open(encoding='utf-8'):
            p = json.loads(line)
            add(p['paragraph_id'], p['zh_critical'])
    for line in (ROOT / 'build/manifests/source-units.jsonl').open(encoding='utf-8'):
        p = json.loads(line)
        add(p['source_unit_id'] + '#heading', p['heading_critical'])
    write_json('artifact-retrieval.json', uses)
    write_json('input-locks.json', {'task_id': '01a1146c-1b29-79a3-9173-53f6d0323b1d', 'identity_evidence': 'stdout.jsonl first thread.started', 'root_inputs': locks, 'scoped_copies': [{'path': name, 'sha256': sha(JOB/name)} for name in ['artifact-inputs.json', 'artifact-retrieval.json']], 'reading_claim': 'Retrieval only; these records are not evidence of literary reading.'})
    print(json.dumps({'items': len(items), 'forms': len(forms), 'groups': len(groups), 'selected_claims': len(claims), 'sources': len(data['sources']), 'retrieval_paragraphs_and_headings': len(uses)}))

if __name__ == '__main__':
    if sys.argv[1:] == ['capture']:
        capture()
    else:
        raise SystemExit('Only capture is supported. No root writes, classification, or assembly.')
