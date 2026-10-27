"""Read-only, bounded identity/hash/overlay checks; no literary decisions or assembly."""
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-rolling-source-title-org-closures-20261011-ee/job-03'
DN = ROOT / 'build/cli-construction/m3-organizations-additions-english-20261011-dn/job-01'
A = ROOT / 'build/cli-construction/m3-five-ready-adjudications-spirit-counter-20261011-dz/job-01'
C_ID = '01a129d9-b433-7283-905f-1a4ddb7b93f0'
P_ID = '01a129cd-cb95-7520-9c80-fdb5029140d2'


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def readj(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def rows(path):
    return list(csv.DictReader(io.StringIO(path.read_text(encoding='utf-8-sig')), delimiter='\t'))


def run():
    checks = []

    def check(name, ok):
        if not ok:
            raise AssertionError(name)
        checks.append(name)

    expected = {
        'handoff-locks.json': '13FE2353DC6E43D0D7DC12C3C3870D34A49CE2B56AE6C93B1BAFC5A3BFB20EEA',
        'producer.md': 'D7A1A88B3097DDA4AD4B373F9A2431BCBF11ABF53B11996F03DA3B5D249FF86D',
        'construction-units.json': 'D59DB555AA52F97EF00EC13F95C02C8AE5089109F46304AF765636BF37B7D7C7',
        'precise-delta.json': '4B7B0673F81F887329D7EEC95D9960C57094ED212A4ABD4603FFFD6D5E886977',
    }
    for name, digest in expected.items():
        check('dispatch-lock:' + name, sha((P / name).read_bytes()) == digest)
    for base in (P, DN, A):
        for entry in readj(base / 'handoff-locks.json')['outputs']:
            path = base / entry['path']
            if not path.exists():
                path = ROOT / entry['path']
            data = path.read_bytes()
            check('handoff-output:' + str(path.relative_to(ROOT)), sha(data) == entry['sha256'])
            if 'bytes' in entry:
                check('length:' + str(path.relative_to(ROOT)), len(data) == entry['bytes'])
    for entry in readj(P / 'input-locks.json')['inputs']:
        check('P-input:' + entry['path'], sha((ROOT / entry['path']).read_bytes()) == entry['sha256'])
    a_copy = ROOT / 'data/nomenclature/batches/attempts/M3-organizations-additions-20261011-english-final/adjudication.md'
    check('governing-A-archive-exact', sha(a_copy.read_bytes()) == '556C6708258D14399FDE547328855D4F26CC558C057AABDEFDAF9761F7A03BBC')
    for base, task_id in ((JOB, C_ID), (P, P_ID)):
        with (base / 'stdout.jsonl').open('rb') as f:
            event = json.loads(f.readline())
        check('real-first-event:' + task_id, event == {'type': 'thread.started', 'thread_id': task_id})
    check('P-C-distinct', C_ID != P_ID)

    source = [json.loads(line) for line in (P / 'source-windows.jsonl').read_text(encoding='utf-8').splitlines()]
    selected = {row['paragraph_id']: row for row in source}
    check('96-unique-complete-source-paragraphs', len(source) == len(selected) == 96)
    critical = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8')
    for row in source:
        check('paragraph-hash:' + row['paragraph_id'], sha(row['zh_critical'].encode('utf-8')) == row['critical_sha256'])
        check('in-current-generated-text:' + row['paragraph_id'], row['zh_critical'] in critical)
    para = ROOT / 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/paragraphs.jsonl'
    found = set()
    with para.open(encoding='utf-8-sig') as f:
        for line in f:
            row = json.loads(line)
            pid = row.get('paragraph_id')
            if pid in selected:
                check('canonical-paragraph:' + pid, all(row[k] == v for k, v in selected[pid].items()))
                found.add(pid)
    check('all-selected-paragraphs-mapped', found == set(selected))

    units = readj(P / 'construction-units.json')['units']
    overlay = rows(P / 'span-overlay.tsv')
    overrides = rows(P / 'use-overrides.tsv')
    delta = readj(P / 'precise-delta.json')
    check('four-units-five-spans-twelve-operations', (len(units), len(overlay), len(delta['operations'])) == (4, 5, 12))
    check('exact-five-span-lines', {int(r['P_use_map_line']) for r in overlay} == {309, 310, 313, 739, 370})
    original_map = rows(DN / 'use-map.tsv')
    unit_by_anchor = {u['anchor']: u for u in units}
    for u in units:
        para_row = selected[u['anchor']]
        check('unit-source:' + u['unit_id'], para_row['zh_critical'][u['unit_start']:u['unit_end']] == u['chinese_unit'] and para_row['critical_sha256'] == u['paragraph_sha256'])
        matching = [o for o in overrides if o['anchor'] == u['anchor'] and o['local_key'] == u['local_key']]
        check('override-unit-sync:' + u['unit_id'], len(matching) == 1 and matching[0]['english_construction'] == u['english_unit'] and matching[0]['limits'] == u['limits'] and matching[0]['chinese_unit_or_context'] == u['chinese_unit'])
        for name in ('producer.md', 'use-review.md'):
            check('prose-unit-sync:' + name + ':' + u['unit_id'], u['english_unit'] in (P / name).read_text(encoding='utf-8'))
    for row in overlay:
        u = unit_by_anchor[row['anchor']]
        old = original_map[int(row['P_use_map_line']) - 2]
        check('overlay-span:' + row['P_use_map_line'], all(row[k] == old[k] for k in ('anchor', 'start', 'end', 'surface', 'paragraph_sha256', 'local_key')) and selected[row['anchor']]['zh_critical'][int(row['start']):int(row['end'])] == row['surface'])
        check('overlay-English-and-authorship:' + row['P_use_map_line'], row['complete_english_unit'] == u['english_unit'] and row['unit_id'] == u['unit_id'] and row['adopted_name_unchanged'] == old['english_name_fragment'] and row['inherited_name_producer_task_id'] == old['new_english_producer_task_id'] and row['new_construction_producer_task_id'] == P_ID and row['consume_once_per_anchor'] == 'true' and row['accepted'] == 'false')

    modified = {}
    originals = {}
    for op in delta['operations']:
        path = ROOT / op['path']
        data = path.read_bytes()
        lines = data.decode('utf-8-sig').splitlines()
        originals.setdefault(op['path'], lines)
        modified.setdefault(op['path'], lines.copy())
        check('operation-base:' + op['id'], sha(data) == op['file_sha256'])
        if op['kind'] == 'append-override-row':
            check('override-absent:' + op['id'], not any(all(r[k] == v for k, v in op['absence_assertion'].items()) for r in rows(path)))
            modified[op['path']].append(op['new_line'])
        else:
            check('operation-exact-old:' + op['id'], lines[op['line']-1] == op['old_line'] and data[op['utf8_byte_start']:op['utf8_byte_end']].decode('utf-8') == op['old_line'])
            modified[op['path']][op['line']-1] = op['new_line']
        if op['kind'] == 'replace-exact-markdown-line':
            check('limited-markdown-segment:' + op['id'], op['old_line'].count(op['exact_old_segment']) == 1 and op['old_line'].replace(op['exact_old_segment'], op['exact_new_segment'], 1) == op['new_line'])
        if 'new' in op:
            columns = op.get('columns', lines[0].split('\t'))
            check('exact-new-fields:' + op['id'], '\t'.join(op['new'][k] for k in columns) == op['new_line'])
            if op.get('old') is not None:
                check('exact-old-fields:' + op['id'], '\t'.join(op['old'][k] for k in columns) == op['old_line'])
        if op['kind'] == 'replace-exact-use-map-row':
            changed = [k for k in op['old'] if op['old'][k] != op['new'][k]]
            check('only-three-routing-fields:' + op['id'], changed == op['changed_fields'] == ['construction_and_limits', 'anchor_specific_priority', 'local_note'])
        if 'override' in op['kind']:
            u = unit_by_anchor[op['new']['anchor']]
            check('delta-override-sync:' + op['id'], op['new']['english_construction'] == u['english_unit'] and op['new']['limits'] == u['limits'])
    for rel, lines in originals.items():
        new = modified[rel]
        changed = [i+1 for i, (a, b) in enumerate(zip(lines, new)) if a != b]
        if rel.endswith('/use-map.tsv'):
            check('only-five-routes-changed', changed == [309, 310, 313, 370, 739] and len(lines) == len(new) == 1240)
            check('1234-other-routes-preserved', sum(a == b for a, b in zip(lines[1:], new[1:])) == 1234)
            check('P29-Qian-F03-preserved', all(lines[n-1] == new[n-1] for n in (311, 371, 616, 619)))
        elif rel.endswith('/use-review.md'):
            check('only-three-use-review-lines-changed', changed == [21, 25, 58] and len(lines) == len(new))
        else:
            check('one-override-replaced-three-appended', changed == [41] and len(lines) == 103 and len(new) == 106)
            check('101-existing-overrides-preserved', sum(a == b for a, b in zip(lines[1:], new[1:103])) == 101)
    check('46-main-choices-untouched', len(rows(DN / 'choices.tsv')) == 46 and all(not o['path'].endswith('/choices.tsv') for o in delta['operations']))
    return {'counter_reviewer_task_id': C_ID, 'producer_task_id': P_ID, 'status': 'bounded-mechanical-checks-passed', 'check_count': len(checks), 'checks': checks, 'literary_acceptance': False, 'formal_merge_performed': False, 'scope': {'units': 4, 'spans': 5, 'operations': 12, 'complete_source_paragraphs': 96}, 'limits': 'Read-only checks. In-memory projection only; this script does not produce or decide literary wording, write source/table/receipt, run formal assembly, or certify project acceptance.'}


if __name__ == '__main__':
    print(json.dumps(run(), ensure_ascii=False, indent=2))
