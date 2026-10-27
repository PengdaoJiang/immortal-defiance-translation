"""Read-only, bounded C checks; stdout only. Does not install any overlay."""
from pathlib import Path
import csv
import hashlib
import io
import json
import re

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P = ROOT / 'build/cli-construction/m3-cultural-two-local-producer-20261011-dh/job-01'
CU = 'build/cli-construction/m3-cultural-second-resume-20261007-cu/job-01/'
DD = 'build/cli-construction/m3-resumed-four-counters-20261011-dd/job-01/'
BL = 'build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-02/'
P_LOCK = '6EB4ACFAD2EB2C7106BEEA67C82DB41F1E940B2D4CBD57B5FF894034810AFC98'
P_ID = '01a12946-2333-7b61-9760-f6fd3552d599'
WINDOWS = {1143: [(1, 6), (9, 10), (20, 20), (27, 27)],
           1910: [(16, 18)], 1911: [(1, 1), (25, 33)], 1912: [(52, 54)],
           1921: [(17, 26)], 1994: [(50, 52)], 2033: [(48, 52)], 2045: [(62, 66)]}


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def js(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def check_entry(base, entry):
    raw = (base / entry['path']).read_bytes()
    assert sha(raw) == entry['sha256'], entry['path']
    assert len(raw) == entry['bytes'], entry['path']
    return raw


def source_paragraphs():
    selected = []
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as handle:
        for line in handle:
            rec = json.loads(line)
            unit = int(rec['source_unit_id'][3:])
            if unit in WINDOWS and any(a <= rec['ordinal'] <= b for a, b in WINDOWS[unit]):
                assert sha(rec['zh_critical'].encode('utf-8')) == rec['critical_sha256']
                selected.append({key: rec[key] for key in ('paragraph_id', 'zh_critical', 'critical_sha256')})
    assert len(selected) == 49 and len({x['paragraph_id'] for x in selected}) == 49
    return selected


def verify():
    assert sha((P / 'handoff-locks.json').read_bytes()) == P_LOCK
    ph = js(P / 'handoff-locks.json')
    assert ph['producer_task_id'] == P_ID
    for rec in ph['outputs']:
        check_entry(P, rec)
    pi = js(P / 'input-locks.json')
    for rec in pi['inputs']:
        check_entry(ROOT, rec)
    own_inputs = js(JOB / 'input-locks.json')
    for rec in own_inputs['inputs']:
        check_entry(ROOT, rec)
    identity = js(JOB / 'identity.json')
    with (JOB / 'stdout.jsonl').open('rb') as handle:
        first = handle.readline()
    assert json.loads(first) == identity['event']
    assert len(first) == identity['first_event_bytes']
    assert sha(first) == identity['first_event_bytes_sha256']
    assert identity['event']['type'] == 'thread.started'
    cid = identity['event']['thread_id']
    assert cid == own_inputs['counter_reviewer_task_id']
    assert cid not in [P_ID, *pi['upstream_task_ids']]
    with (P / 'stdout.jsonl').open('rb') as handle:
        pfirst = handle.readline()
    assert json.loads(pfirst) == ph['identity_evidence']['event']
    assert sha(pfirst) == ph['identity_evidence']['first_event_bytes_sha256']

    # Verify the exact relevant links, without treating other scopes as reread.
    cuh = js(ROOT / (CU + 'handoff-locks.json'))
    ddh = js(ROOT / (DD + 'handoff-locks.json'))
    for ref in (ph['direct_P'], ph['direct_C']):
        assert sha((ROOT / ref['path']).read_bytes()) == ref['sha256']
    assert ddh['producer']['sha256'] == ph['direct_P']['sha256']
    for prefix, handoff in ((CU, cuh), (DD, ddh)):
        check_entry(ROOT / prefix, handoff['input_manifest'])
        for rec in handoff['outputs']:
            relevant = prefix + rec['path']
            if any(x['path'] == relevant for x in pi['inputs']):
                check_entry(ROOT / prefix, rec)
    cu_inputs = js(ROOT / (CU + 'input-locks.json'))
    cu_lookup = {x['path']: x for x in cu_inputs['inputs']}
    for path in cuh['effective_representation']['mandatory_old_literary_files']:
        check_entry(ROOT, cu_lookup[path])
    assert ph['source_binding'] == cuh['source_binding'] == ddh['source_binding']
    for key, path in [('critical_sha256', 'build/zh-critical.txt'),
                      ('paragraphs_sha256', 'build/manifests/paragraphs.jsonl'),
                      ('m2_snapshot_sha256', 'data/editorial/m2-chinese-nomenclature-snapshot.json')]:
        assert sha((ROOT / path).read_bytes()) == ph['source_binding'][key]

    overlay_raw = (P / 'overlay.json').read_bytes()
    ov = json.loads(overlay_raw)
    assert re.findall(r'^subject_sha256: ([0-9A-F]{64})$', (P / 'producer.md').read_text(encoding='utf-8'), re.M) == [sha(overlay_raw)]
    expected = [('R1-CU-use43', CU + 'use-decisions.md', 43),
                ('Q1-BL-producer293', BL + 'producer.md', 293),
                ('Q1-CU-producer46', CU + 'producer.md', 46),
                ('Q1-CU-index45', CU + 'item-index.tsv', 45)]
    assert [(x['id'], x['target_path'], x['line_number']) for x in ov['replacements']] == expected
    expected_scope = ([CU + x for x in cuh['effective_representation']['mandatory_current']]
                      + [CU + 'item-index.tsv']
                      + cuh['effective_representation']['mandatory_old_literary_files'])
    assert ov['scan_scope'] == expected_scope
    base = {path: (ROOT / path).read_bytes() for path in expected_scope}
    effective = dict(base)
    changes = []
    for rec in ov['replacements']:
        raw = base[rec['target_path']]
        assert sha(raw) == rec['target_sha256']
        rows = raw.splitlines(keepends=True)
        old, new = check_entry(P, rec['old']), check_entry(P, rec['new'])
        assert len(old.splitlines()) == len(new.splitlines()) == 1
        assert rows[rec['line_number'] - 1] == old
        offset = sum(len(x) for x in rows[:rec['line_number'] - 1])
        assert offset == rec['byte_offset']
        old_fragment, new_fragment = rec['old_fragment'].encode(), rec['new_fragment'].encode()
        assert old.count(old_fragment) == 1
        assert new == old.replace(old_fragment, new_fragment, 1)
        assert old.endswith(b'\n') and new.endswith(b'\n')
        assert old.endswith(b'\r\n') == new.endswith(b'\r\n')
        delta = None
        if rec['issue'] == 'Q1':
            assert old_fragment == b'2033P51' and new_fragment == b'2033P50'
            assert len(old) == len(new)
            delta = sum(a != b for a, b in zip(old, new))
            assert delta == 1
            assert old.count(b'1994P51') == new.count(b'1994P51') == 1
            assert re.findall(rb'[A-Za-z]{2,}', old) == re.findall(rb'[A-Za-z]{2,}', new)
        else:
            assert old_fragment.decode() == '001921P22仍说未能真正成一整体。'
            assert re.findall(rb'[A-Za-z]{2,}', old) == re.findall(rb'[A-Za-z]{2,}', new)
        replacement = raw[:offset] + new + raw[offset + len(old):]
        assert replacement[:offset] == raw[:offset]
        assert replacement[offset + len(new):] == raw[offset + len(old):]
        effective[rec['target_path']] = replacement
        changes.append({'id': rec['id'], 'target_path': rec['target_path'],
                        'line_number': rec['line_number'], 'byte_offset': offset,
                        'old_sha256': sha(old), 'new_sha256': sha(new),
                        'old_bytes': len(old), 'new_bytes': len(new),
                        'same_length_changed_bytes': delta,
                        'virtual_target_sha256': sha(replacement),
                        'outside_fragment_and_line_unchanged': True,
                        'english_tokens_unchanged': True})
    error_pattern = re.compile(r'2033P51|002033-P0051|001921P22仍说未能真正成一整体')
    before_hits = []
    after_hits = []
    for paths, hits in ((base, before_hits), (effective, after_hits)):
        for path, raw in paths.items():
            for n, line in enumerate(raw.decode('utf-8-sig').splitlines(), 1):
                if error_pattern.search(line):
                    hits.append({'path': path, 'line': n})
    assert len(before_hits) == 4 and not after_hits
    def parse_index(raw):
        return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t'))
    before = parse_index(base[CU + 'item-index.tsv'])
    after = parse_index(effective[CU + 'item-index.tsv'])
    assert len(before) == len(after) == 206
    changed = []
    for a, b in zip(before, after):
        assert a.keys() == b.keys()
        for key in a:
            if a[key] != b[key]:
                changed.append([a['item_id'], key])
    assert changed == [['NOM-000409', 'choice_text']]
    qrow = next(x for x in after if x['item_id'] == 'NOM-000409')
    assert qrow['choice_text'] == effective[BL + 'producer.md'].decode('utf-8').splitlines()[292]
    selected = source_paragraphs()
    assert selected == js(JOB / 'source-evidence.json')['paragraphs']
    by_id = {x['paragraph_id']: x for x in selected}
    pe = js(P / 'source-evidence.json')
    assert len(pe['paragraphs']) == 38
    assert all(by_id[x['paragraph_id']] == x for x in pe['paragraphs'])
    decisions = js(JOB / 'decisions.json')
    assert decisions['counter_reviewer_task_id'] == cid
    assert decisions['reviewed_handoff_sha256'] == P_LOCK
    assert decisions['reviewed_overlay_sha256'] == sha(overlay_raw)
    assert len(decisions['replacements']) == 4
    for d, rec in zip(decisions['replacements'], ov['replacements']):
        assert d['replacement_id'] == rec['id']
        assert d['new_sha256'] == rec['new']['sha256']
        assert d['old_sha256'] == rec['old']['sha256']
        assert d['recommendation'] == 'support_exact_proposed_bytes_for_A'
    frozen = JOB / 'handoff-locks.json'
    if frozen.exists():
        for entry in js(frozen)['outputs']:
            check_entry(JOB, entry)
    return {'result': 'pass', 'scope': 'R1/Q1 independent bounded C byte and anchor checks',
            'counter_reviewer_task_id': cid, 'reviewed_producer_task_id': P_ID,
            'reviewed_handoff_sha256': P_LOCK, 'reviewed_overlay_sha256': sha(overlay_raw),
            'input_files_verified': len(own_inputs['inputs']),
            'producer_outputs_verified': len(ph['outputs']), 'producer_inputs_verified': len(pi['inputs']),
            'relevant_CU_DD_chain_and_six_old_literary_locks_match': True,
            'changes': changes, 'bounded_scan_files': expected_scope,
            'literal_errors_before': before_hits, 'literal_errors_after': after_hits,
            'index_rows_parsed_mechanically': 206, 'index_changed_fields': changed,
            'index_choice_equals_overlaid_BL_line': True,
            'C_direct_paragraphs_verified': len(selected), 'P_evidence_paragraphs_verified': 38,
            'source_binding': ph['source_binding'],
            'projection_check': 'inherited F0CA8E51 binding; no independent full-project recomputation',
            'writes_by_this_verifier': 0,
            'limitations': ['Literal scanning is limited to the eleven CU composite files; no exhaustive semantic absence claim.',
                           'No PROJECT validation, complete 206-item rereading, U3 review or new external research.',
                           'No installation, official receipt, A signature or accepted disposition.']}


if __name__ == '__main__':
    print(json.dumps(verify(), ensure_ascii=False, indent=2))
