"""Read-only set, anchor, and byte-lock QA. Writes no formal files or reading claims.

Run in this job: python qa.py > qa.json
The prose producer is responsible for literary completion; matches prove only linkage.
"""
from pathlib import Path
import csv
import hashlib
import json
import re

ROOT = Path(r'.')
HERE = Path(__file__).resolve().parent
W = ROOT / 'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-02'
AY = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-02'
INPUTS = W / 'inputs'
TASK = '01a115c3-0f75-7fb3-a57e-05db8cc4f29f'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def document(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def jsonl(path):
    with path.open(encoding='utf-8-sig') as f:
        return [json.loads(line) for line in f if line.strip()]


def check(condition, explanation):
    if not condition:
        raise AssertionError(explanation)


def main():
    report = {'task_id': TASK, 'scope': 'sets, anchors, and locks only; no literary approval'}
    with (HERE / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
        event = json.loads(f.readline())
    check(event.get('type') == 'thread.started' and event.get('thread_id') == TASK, event)
    report['identity'] = event
    inherited = {
        'w': (W, {
            'producer.md': 'B2512546D88AE5277E11EB1612C416BE17F8DEF43E0B1C15362B9D296455C6EE',
            'use-review.md': 'C4F6AFC44A94F82CDCBAD9AC9F37DE137ABEC9AFE9FC8DB787684464444F8A9B',
            'sources.md': '1E1E213F37462381379F2227B348E6CBC211ABD50505870B32B631B8D3A5C20B'}),
        'ay': (AY, {
            'producer.md': '0B7B4B91B6DCFDEFA6101F369B640BC3F27FB629CCC9A7051EA9CE80C83BF78A',
            'use-review.md': '9813975B54B41A99C2FBDC2578C98B85138F849507C3A2F9B365471A15D68304',
            'sources.md': '116472E60C7B2C841D05CB4DDFE55B4CBDEA82B8D518D0A83412F878B115D05A'})}
    report['inherited_literary_bytes'] = []
    for layer, (base, names) in inherited.items():
        for name, expected in names.items():
            actual = digest(base / name)
            check(actual == expected, str(base / name))
            report['inherited_literary_bytes'].append({'layer': layer, 'path': str(base / name), 'sha256': actual})
    input_lock = document(W / 'input-locks.json')
    for entry in input_lock['inputs']:
        check(digest(Path(entry['fixed_path'])) == entry['sha256'], entry['fixed_path'])
    report['fixed_input_locks_verified'] = len(input_lock['inputs'])
    report['current_source_hash_comparison'] = []
    for entry in input_lock['inputs']:
        source = Path(entry['source_path'])
        actual = digest(source)
        report['current_source_hash_comparison'].append({
            'path': str(source), 'sha256': actual, 'matches_original_source_hash': actual == entry['source_sha256']})
    snap = document(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    check(digest(ROOT / 'build/zh-critical.txt') == 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0', 'critical drift')
    check(digest(ROOT / 'build/manifests/paragraphs.jsonl') == '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD', 'paragraph drift')
    check(digest(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json') == 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA', 'M2 drift')
    check(snap['chinese_projection_sha256'] == 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C', 'captured projection mismatch')
    report['captured_chinese_projection_sha256'] = snap['chinese_projection_sha256']
    report['projection_scope'] = 'verified value in unchanged captured snapshot; not a new global projection computation'
    decisions = document(ROOT / 'data/editorial/gate.json')['editorial_decisions']
    check(decisions['full_text_alignment_completed'] and decisions['chinese_nomenclature_research_completed'], 'M1/M2 gate')
    check(not decisions['english_naming_system_approved'], 'M3 state changed')
    report['gate'] = decisions

    items = rows(INPUTS / 'place-items.tsv')
    forms = rows(INPUTS / 'place-forms.tsv')
    expected_ids = {x['item_id'] for x in items}
    current = [x for x in rows(ROOT / 'data/nomenclature/items.tsv') if x['kind'] == 'place' and x['research_status'] != 'deprecated']
    check(len(items) == len(expected_ids) == 369, 'selected place cardinality')
    check({x['item_id'] for x in current} == expected_ids, 'current place set differs')
    check(sorted(current, key=lambda x: x['item_id']) == sorted(items, key=lambda x: x['item_id']), 'current selected rows differ')
    current_forms = [x for x in rows(ROOT / 'data/nomenclature/forms.tsv') if x['item_id'] in expected_ids]
    check(len(forms) == 55 and sorted(current_forms, key=lambda x: x['form_id']) == sorted(forms, key=lambda x: x['form_id']), 'form set differs')
    nav_index = jsonl(ROOT / 'build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl')
    check({x['item_id'] for x in nav_index if x['current_kind'] == 'place'} == expected_ids, 'initial index place set')
    check(digest(ROOT / 'build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl') == '31DE4F3324EB534FB247B7DAB32F3F09AE9C8490D48DE76B6123B56AAB186131', 'index lock')
    report['sets'] = {'active_places': len(items), 'forms': len(forms), 'origins': len(rows(INPUTS / 'place-chinese-origins.tsv')), 'm2_dossiers': len(rows(INPUTS / 'place-m2-dossiers.tsv')), 'retired_683_not_reinstated': 'NOM-000683' not in expected_ids}

    pars = jsonl(INPUTS / 'paragraphs.jsonl') + jsonl(INPUTS / 'paratext.jsonl')
    pars += [{'paragraph_id': u['source_unit_id'] + '#heading', 'source_line': u['source_line_start'], 'zh_critical': u['heading_critical']} for u in jsonl(INPUTS / 'source-units.jsonl')]
    pars += [{'paragraph_id': u['volume_id'] + '#heading', 'source_line': u['source_line'], 'zh_critical': u['heading_critical']} for u in jsonl(INPUTS / 'volumes.jsonl')]
    pars.sort(key=lambda p: p['source_line'])
    anchors = {p['paragraph_id']: p for p in pars}
    check(len(pars) == len(anchors), 'duplicate navigation anchors')
    anchor_issues = []
    for row in items + forms:
        anchor = row['context_anchor']
        if anchor not in anchors or row['zh_form'] not in anchors[anchor]['zh_critical']:
            anchor_issues.append({'id': row.get('form_id', row['item_id']), 'surface': row['zh_form'], 'anchor': anchor})
    report['selected_anchor_exact_surface_exceptions'] = anchor_issues
    check(not anchor_issues, anchor_issues)
    surface_pattern = re.compile('|'.join(re.escape(s) for s in sorted({x['zh_form'] for x in items + forms}, key=len, reverse=True)))
    canonical = [p for p in pars if surface_pattern.search(p['zh_critical'])]
    canonical_ids = {p['paragraph_id'] for p in canonical}
    check(len(canonical) == 16642 and canonical[-1]['paragraph_id'] == 'SU-002079-P0084', 'inherited navigation reconstruction')
    report['canonical_navigation'] = {'anchors': len(canonical), 'headings': sum('#heading' in p['paragraph_id'] for p in canonical), 'body': sum(p['paragraph_id'].startswith('SU-') and '#heading' not in p['paragraph_id'] for p in canonical), 'paratext': sum(p['paragraph_id'].startswith('PT-') for p in canonical), 'last': canonical[-1]['paragraph_id'], 'inherited_reading_attribution': {'w': [0, 6549], 'ay': [6550, 16641]}}

    review = (HERE / 'use-review.md').read_text(encoding='utf-8')
    query_strings = re.findall(r'`([^`\n]+ --new)`', review)
    query_labels = ['A', 'A-Sanmo-dependency-only', 'B', 'C', 'D', 'D-extra', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O']
    counts = [235, 96, 397, 963, 749, 44, 633, 876, 873, 94, 370, 518, 253, 3, 107, 347, 27]
    check(len(query_strings) == len(query_labels), 'query record changed')
    report['supplement_navigation'] = []
    supplement_ids = set()
    for label, query, expected in zip(query_labels, query_strings, counts):
        regex = re.compile(query.removesuffix(' --new'))
        hits = [p for p in pars if p['paragraph_id'] not in canonical_ids and regex.search(p['zh_critical'])]
        check(len(hits) == expected, {'query': label, 'expected': expected, 'actual': len(hits)})
        included = hits[:45] if label == 'A-Sanmo-dependency-only' else hits
        supplement_ids.update(p['paragraph_id'] for p in included)
        report['supplement_navigation'].append({'batch': label, 'regex': regex.pattern, 'matched': len(hits), 'producer_recorded_range': [0, len(included) - 1], 'first': included[0]['paragraph_id'], 'last': included[-1]['paragraph_id']})
    report['supplement_distinct_anchors_in_completed_queries_and_45_dependency_hits'] = len(supplement_ids)
    report['supplement_count_limit'] = 'Excludes separately read contexts, exploratory displays/prefixes, and the 60+3 narrow single-character-state dependency hits in M; overlap between completed queries is deduplicated. This script verifies the navigation, not the truth of literary reading.'

    table_ids = set()
    for base in [W, AY]:
        for line in (base / 'producer.md').read_text(encoding='utf-8-sig').splitlines():
            if not line.startswith('|'):
                continue
            col = line.split('|')[1]
            values = re.findall(r'NOM-(\d{6})', col)
            if not values:
                values = re.findall(r'(?<![\d\w-])(\d{2,4})(?=\s+[\u4e00-\u9fff])', col)
            table_ids.update('NOM-' + value.zfill(6) for value in values)
    non_table = {
        399: ('bs', '### NOM-000399'), 745: ('bs', '### NOM-000745'),
        1230: ('ay', 'NOM-001230昆虚一灵选'), 1248: ('ay', 'NOM-001248洞府界选'),
        1301: ('ay', 'NOM-001301三百残原界选'), 1306: ('ay', 'NOM-001306东临池选'),
        1313: ('ay', '下位单洲用'), 1314: ('ay', '仙族上位方位州选'),
        1315: ('ay', '仙族上位方位州选'), 1316: ('ay', '仙族上位方位州选'),
        1350: ('ay', '1350鬼峰'), 1390: ('bs', '### NOM-001390'),
        1482: ('ay', '1482周临国'), 1483: ('ay', '1482周临国'),
        1484: ('ay', '1482周临国'), 1486: ('ay', '1482周临国'),
        1490: ('ay', '1491逆尘界采用'), 1491: ('ay', '1491逆尘界采用'),
        2763: ('bs', '### NOM-002763'), 3054: ('bs', 'NOM-003054界内四大星域的最终完整名'),
        3126: ('ay', '3126绿魔蝎庙')}
    report['non_table_literary_locations'] = []
    for value, (layer, prefix) in non_table.items():
        base = {'ay': AY, 'bs': HERE}[layer]
        matches = [n for n, line in enumerate((base / 'producer.md').read_text(encoding='utf-8-sig').splitlines(), 1) if line.startswith(prefix)]
        check(len(matches) == 1, prefix)
        report['non_table_literary_locations'].append({'item_id': f'NOM-{value:06d}', 'path': str(base / 'producer.md'), 'line': matches[0]})
    covered = table_ids | {f'NOM-{n:06d}' for n in non_table}
    check(not expected_ids - covered, sorted(expected_ids - covered))
    report['literary_reference_linkage'] = {'table_linked': len(expected_ids & table_ids), 'prose_linked': len(non_table), 'total': len(expected_ids & covered), 'meaning': 'reference locations only; no algorithmic certification of choices, six tests, or all actual uses'}
    full_refs = set(re.findall(r'(?:SU|PT)-\d{6}-P\d{4}', review + (HERE / 'producer.md').read_text(encoding='utf-8')))
    check(not full_refs - set(anchors), sorted(full_refs - set(anchors)))
    report['explicit_full_anchor_references_resolve'] = len(full_refs)
    report['checks_completed'] = True
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
