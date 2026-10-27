"""Read-only input/coverage checks; writes only this job's mechanical report.

This does not certify literary reading, naming, review or acceptance.
"""
import ast
import csv
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path(r'.')
JOB = pathlib.Path(__file__).resolve().parent
OLD = ROOT / 'build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-01'
TASK = '01a1154b-062a-76e2-a579-8b55c69f7f61'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def document(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8-sig').splitlines()]


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def main():
    inherited = document(OLD / 'inputs.json')
    current = [r for r in table(ROOT / 'data/nomenclature/items.tsv')
               if r['kind'] == 'ability' and r['research_status'] != 'deprecated']
    ids = {r['item_id'] for r in current}
    checks = {'active_171_exact_rows': current == inherited['items'] and len(ids) == 171}
    for name in ('forms', 'chinese-origins', 'english-precedents', 'dossiers'):
        subset = [r for r in table(ROOT / ('data/nomenclature/' + name + '.tsv')) if r['item_id'] in ids]
        checks[name + '_subset_unchanged'] = subset == inherited[name]
    sourceids = {r['source_id'] for name in ('chinese-origins', 'english-precedents')
                 for r in inherited[name] if r.get('source_id')}
    checks['sources_subset_unchanged'] = [r for r in table(ROOT / 'data/research/sources.tsv')
                                        if r['source_id'] in sourceids] == inherited['sources']
    navpath = ROOT / 'build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl'
    nav = [r for r in rows(navpath) if r['current_kind'] == 'ability' and r['research_status'] != 'deprecated']
    checks['navigation_subset_unchanged'] = nav == inherited['navigation']
    checks['navigation_exact_scope'] = {(r['item_id'], r['current_zh_form']) for r in nav} == {(r['item_id'], r['zh_form']) for r in current}
    manifest = document(ROOT / 'data/nomenclature/manifest.json')
    screening = document(ROOT / manifest['screening_evidence']['path'])
    groups = [r for r in screening['dispositions'] if ids.intersection(r.get('item_ids', []))
              or any('item:' + i in r.get('input_ids', []) for i in ids)]
    checks['screening_120_groups_unchanged'] = groups == inherited['screening'] and len(groups) == 120
    checks['screening_declared_hash_matches'] = digest(ROOT / manifest['screening_evidence']['path']) == manifest['screening_evidence']['sha256']
    input_locks = []
    for entry in inherited['input_locks']:
        actual = digest(ROOT / entry['path'])
        input_locks.append(dict(entry, current_sha256=actual, unchanged=actual == entry['sha256']))
    checks['all_inherited_input_bytes_unchanged'] = all(r['unchanged'] for r in input_locks)
    snapshot = document(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    checks['snapshot_bound_to_critical'] = snapshot['source_critical_sha256'] == digest(ROOT / 'build/zh-critical.txt')
    checks['snapshot_declares_F0CA'] = snapshot['chinese_projection_sha256'] == 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
    corpus = []
    for name in ('paragraphs', 'paratext'):
        corpus += [{'anchor': r['paragraph_id'], 'text': r['zh_critical'], 'source_line': r['source_line']}
                   for r in rows(ROOT / ('build/manifests/' + name + '.jsonl'))]
    corpus += [{'anchor': r['source_unit_id'] + '#heading', 'text': r['heading_critical'], 'source_line': r['source_line_start']}
               for r in rows(ROOT / 'build/manifests/source-units.jsonl')]
    corpus.sort(key=lambda r: r['source_line'])
    source = {r['anchor']: r for r in corpus}
    selected = {name: rows(OLD / (name + '-passages.jsonl')) for name in ('candidate', 'additional', 'ellipsis')}
    for name, rs in selected.items():
        checks[name + '_anchors_text_lines_match_current_source'] = all(
            r['anchor'] in source and all(source[r['anchor']][k] == r[k] for k in ('text', 'source_line')) for r in rs)
        checks[name + '_unique_anchors'] = len(rs) == len({r['anchor'] for r in rs})
    formmap = {r['item_id']: {r['zh_form']} | {f['zh_form'] for f in inherited['forms'] if f['item_id'] == r['item_id']}
               for r in current}
    allforms = set().union(*formmap.values())
    checks['main_selector_complete'] = [r['anchor'] for r in corpus if any(f in r['text'] for f in allforms)] == [r['anchor'] for r in selected['candidate']]
    tree = ast.parse((OLD / 'extra_navigation.py').read_text(encoding='utf-8'))
    extra = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'FORMS' for t in n.targets))
    extrawords = set(w for words in extra.values() for w in words)
    checks['additional_selector_complete'] = [r['anchor'] for r in corpus if any(w in r['text'] for w in extrawords)] == [r['anchor'] for r in selected['additional']]
    occupied = {r['anchor'] for name in ('candidate', 'additional') for r in selected[name]}
    ellipsiswords = ['本源', '意境', '因果', '生死', '轮回', '地融', '元化', '道意', '火种', '本命', '黄泉']
    checks['ellipsis_selector_complete'] = [r['anchor'] for r in corpus if r['anchor'] not in occupied and any(w in r['text'] for w in ellipsiswords)] == [r['anchor'] for r in selected['ellipsis']]
    oldprose = (OLD / 'producer.md').read_text(encoding='utf-8')
    selected_ids = re.findall(r'^\| (\d{1,4}) [^|]+\|', oldprose, re.M)
    checks['171_primary_decisions_exact_scope'] = len(selected_ids) == 171 and {'NOM-' + i.zfill(6) for i in selected_ids} == ids
    form_ids = re.findall(r'^\| (\d{6}) \|', oldprose, re.M)
    checks['46_form_decisions_exact_scope'] = len(form_ids) == 46 and {'FORM-' + i for i in form_ids} == {r['form_id'] for r in inherited['forms']}
    own = (JOB / 'producer.md').read_text(encoding='utf-8')
    ranges = [(int(a), int(b)) for a, b in re.findall(r'^### L(\d+)–(\d+)', own, re.M)]
    checks['written_L_batch_ranges_continuous_721_3054'] = [i for a, b in ranges for i in range(a, b + 1)] == list(range(721, 3055))
    first_thread = next(r['thread_id'] for r in rows(JOB / 'stdout.jsonl') if r.get('type') == 'thread.started')
    checks['actual_thread_identity'] = first_thread == TASK
    inherited_thread = next(r['thread_id'] for r in rows(OLD / 'stdout.jsonl') if r.get('type') == 'thread.started')
    checks['inherited_thread_distinct'] = inherited_thread == '01a11487-b58d-7141-8072-09e21240baa6' and inherited_thread != TASK
    union = {r['anchor'] for rs in selected.values() for r in rs}
    report = {'scope': 'mechanical checks only; no literary or acceptance certification', 'task_id': TASK,
              'inherited_task_id': inherited_thread, 'checks': checks, 'all_mechanical_checks_pass': all(checks.values()),
              'counts': {'items': len(ids), 'forms': len(form_ids), 'main_candidates': len(selected['candidate']),
                         'additional_total': len(selected['additional']), 'additional_new': len(occupied) - len(selected['candidate']),
                         'ellipsis': len(selected['ellipsis']), 'all_unique_candidates': len(union),
                         'inherited_L': 720, 'personally_read_new_L': 2334},
              'input_locks': input_locks,
              'projection_limit': 'F0CA checked as the unchanged accepted snapshot binding; no PROJECT validator or full-registry reassembly run.',
              'literary_completion_authority': 'producer.md narrative declaration, not these counts',
              'old_artifacts': [{'path': str((OLD / name).relative_to(ROOT)).replace('\\', '/'), 'sha256': digest(OLD / name)}
                                for name in ('producer.md', 'inputs.json', 'candidate-passages.jsonl', 'additional-passages.jsonl',
                                             'ellipsis-passages.jsonl', 'local_reader.py', 'extra_navigation.py', 'stdout.jsonl')]}
    output = JOB / 'verification.json'
    if output.resolve().parent != JOB:
        raise RuntimeError('output escaped current job')
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'checks': checks, 'counts': report['counts'], 'input_changes': [r for r in input_locks if not r['unchanged']]}, ensure_ascii=False))
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
