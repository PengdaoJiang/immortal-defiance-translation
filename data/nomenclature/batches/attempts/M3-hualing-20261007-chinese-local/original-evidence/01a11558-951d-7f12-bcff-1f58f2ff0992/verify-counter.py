"""Bounded read-only verification of the Chinese C inputs; writes only this job."""
import copy
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P = ROOT / 'build/cli-construction/m3-resume-review-rework-20261007-ax/job-07'
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def write(name, value):
    path = JOB / name
    assert path.parent == JOB and name not in {'request.json', 'result.md', 'prompt.txt', 'stdout.jsonl', 'stderr.log'}
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def rows(name):
    with (ROOT / 'data/nomenclature' / (name + '.tsv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def main():
    with (JOB / 'stdout.jsonl').open(encoding='utf-8') as f:
        event = json.loads(f.readline())
    assert event == {'type': 'thread.started', 'thread_id': '01a11558-951d-7f12-bcff-1f58f2ff0992'}
    task = event['thread_id']
    expected = {
        'handoff-locks.json': '4ABA3F0535D27C821E822E49FA4DBB1B8F71D62CDCB284281472E067F69800BF',
        'producer.md': '0CF070C9297493015E0990A57DEA8895A708322C603F84002636EBD640D97846',
        'precise-chinese-delta.json': 'F060B92B4D2A27A949646158B40FE70AD13B90694A762E3565DFA5AFE30ADCAF',
    }
    for name, digest in expected.items():
        assert sha(P / name) == digest, name
    h = read(P / 'handoff-locks.json')
    assert h['task_id'] == '01a11549-7386-75d2-be00-3e88ee84fb74' != task
    locks = {}
    for entry in read(P / 'input-locks.json')['locks']:
        path = ROOT / entry['path']
        assert sha(path) == entry['sha256'], entry['path']
        locks[entry['path']] = dict(entry, access_scope='版本核验；文学接触/继承范围详见counter-review.md，非全文已读声明')
    for entry in h['outputs'] + [h['identity_evidence'], h['inputs']]:
        path = P / entry['path']
        assert sha(path) == entry['sha256'], entry['path']
        rel = path.relative_to(ROOT).as_posix()
        locks[rel] = {'path': rel, 'sha256': entry['sha256'], 'access_scope': '受审P锁定输出；具体实读范围见counter-review.md'}
    for rel in [
        P.relative_to(ROOT).as_posix() + '/handoff-locks.json',
        'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01/handoff-locks.json',
        'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01/choices.md',
        'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01/usage-map.md',
        'build/cli-construction/m3-materials-complete-counter-20261007-an/job-01/handoff-locks.json',
    ]:
        locks[rel] = {'path': rel, 'sha256': sha(ROOT / rel), 'access_scope': '本C接触的锁/058局部依赖；原材料P未重审整包'}
    original = ROOT / 'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01'
    assert sha(original / 'handoff-locks.json') == '38AF803A37C10FFA89A342E5C05DE79AB535C5F913DDCC3C6E845C4DF1B442ED'
    assert sha(original / 'choices.md') == '0BDF1AE60E0C0CAECA41F0435E40F66470E7C5AFADFDA6B56FC24A1A86692579'
    assert sha(original / 'usage-map.md') == 'AFC5E3AE336BDAA426FDE7AF60EBC8A3D2EF5425615BA64C1B2D4A0935277D22'
    assert sha(ROOT / 'build/cli-construction/m3-materials-complete-counter-20261007-an/job-01/handoff-locks.json') == '366D0C3E66D20A895FE12A686FA58D502E2184E18F14A38449ACA69C11512B58'
    d = read(P / 'precise-chinese-delta.json')
    item_id = 'NOM-000058'
    item = next(x for x in rows('items') if x['item_id'] == item_id)
    assert item['notes'] == d['item_delta']['old']
    changed = dict(item, notes=d['item_delta']['new'])
    assert [k for k in item if item[k] != changed[k]] == ['notes']
    tables = {name: [x for x in rows(name) if x['item_id'] == item_id] for name in ['forms', 'name-analysis', 'chinese-origins']}
    assert tables['forms'] == tables['name-analysis'] == []
    subjects = read(P / 'local-subject-check.json')
    for label, row in [('old', item), ('proposed', changed)]:
        assert pipeline.nomenclature_item_subject_sha256(item_id, 'M2', item_owners={item_id: row}, tables=tables) == subjects[label + '_item_m2_subject']
        assert pipeline.m2_n1_batch_subject_sha256([item_id], item_owners={item_id: row}, tables=tables) == subjects[label + '_singleton_m2_batch_subject']
    sd = d['screening_delta']
    actual = read(ROOT / sd['input']['path'])
    assert actual['dispositions'][15] == sd['before']
    manifest = read(ROOT / 'data/nomenclature/manifest.json')
    assert manifest['screening_evidence'] == sd['input']
    remainder = copy.deepcopy(sd['before'])
    remainder['input_ids'].remove('item:' + item_id)
    remainder['item_ids'].remove(item_id)
    assert remainder['local_anchors'].pop(2)['anchor'] == item['context_anchor']
    assert remainder == sd['after_remaining_group']
    single = sd['proposed_single_member_group']
    assert single['input_ids'] == ['item:' + item_id] and single['item_ids'] == [item_id]
    assert single['identity_change'] is True
    assert single['mode'] == sd['before']['mode'] == 'no-additional-external'
    assert single['required_claim_ids'] == [] and single['destination'] is None
    for key in ['input_ids', 'item_ids']:
        assert sorted(remainder[key] + single[key]) == sorted(sd['before'][key])
    assert len(remainder['item_ids']) == 10
    assert not any(g['group_id'] == single['group_id'] for g in actual['dispositions'])
    for meaning in d['meaning'].values():
        assert meaning in single['in_book_interpretation'] and meaning in changed['notes']
    for label, group in [('old_n07_record', sd['before']), ('proposed_remaining_n07_record', remainder), ('proposed_single_member_record_without_future_ca', single)]:
        assert pipeline.canonical_payload_sha256(group) == subjects[label]
        for ref in group['evidence']:
            assert sha(ROOT / ref['path']) == ref['sha256']
    ranges = [(19, 11, 24), (22, 1, 31), (24, 1, 25), (24, 34, 39), (52, 24, 27)]
    ids = {f'SU-{unit:06d}-P{p:04d}' for unit, start, end in ranges for p in range(start, end + 1)}
    local = [json.loads(line) for line in (P / 'local-source.jsonl').read_text(encoding='utf-8').splitlines()]
    wanted = {p['paragraph_id']: p for p in local}
    assert len(local) == len(wanted) == len(ids) == 80 and set(wanted) == ids
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
        current = {p['paragraph_id']: p for p in map(json.loads, f) if p['paragraph_id'] in ids}
    assert current == wanted
    for p in local:
        assert pipeline.sha256_text(p['zh_critical']) == p['critical_sha256']
    assert len(single['local_anchors']) == 17
    for anchor in single['local_anchors']:
        assert wanted[anchor['anchor']]['critical_sha256'] == anchor['sha256']
    for overlay in d['superseded_consumption']:
        path = ROOT / overlay['input']['path']
        selector = overlay['selector']
        assert sha(path) == overlay['input']['sha256']
        if selector.startswith('/item_records/17/'):
            field = selector.rsplit('/', 1)[1]
            value = read(path)['item_records'][17][field]
        elif selector.startswith('line 58/'):
            field = selector.rsplit('/', 1)[1]
            value = json.loads(path.read_text(encoding='utf-8').splitlines()[57])[field]
        else:
            field = 'novel_sense'
            value = path.read_text(encoding='utf-8').splitlines()[784]
        assert value == overlay['old'] and overlay['new_meaning'] == d['meaning'][field]
    ac = read(ROOT / d['downstream_consumers'][0]['path'])
    assert ac['items'][2] == item and ac['screening_groups'][0] == sd['before']
    assert ac['origins'][100] == next(x for x in tables['chinese-origins'] if x['claim_id'] == 'ZHOR-006130')
    assert read(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')['chinese_projection_sha256'] == subjects['current_project_projection']
    for name, key in [('counter-review', 'group_reviews'), ('adjudication', 'group_adjudications')]:
        groups = read(ROOT / ('data/nomenclature/discovery/m2-local-version-bind-20261007.' + name + '.json'))[key]
        assert not any(g['group_id'] == sd['before']['group_id'] for g in groups)
        assert not any('item:' + item_id in g.get('checked_input_ids', []) for g in groups)
    if '--capture' in sys.argv:
        write('identity.json', {'task_id': task, 'event': event, 'source': '本job stdout.jsonl首条thread.started；宿主可变日志不整文件冻结'})
        write('input-locks.json', {'task_id': task, 'path_base': ROOT.as_posix(), 'limits': '锁文件字节不等于全文文学复读；详见counter-review.md的实际读界。', 'locks': list(locks.values())})
        write('readback-scope.json', {'task_id': task, 'accessed_at': '2026-10-07', 'source': (P / 'local-source.jsonl').relative_to(ROOT).as_posix(), 'source_sha256': sha(P / 'local-source.jsonl'), 'ranges': ranges, 'unique_paragraphs': 80, 'all_displayed_in_full': True, 'same_records_as_current_manifest': True, 'paragraphs': [{'anchor': p['paragraph_id'], 'sha256': p['critical_sha256']} for p in local], 'limits': '仅这些80段；不是全四章或全书复读，24P26—33未读。P及旧C的范围不计作本C新增阅读。'})
    else:
        assert read(JOB / 'identity.json')['event'] == event
        assert read(JOB / 'input-locks.json')['locks'] == list(locks.values())
    result = {'task_id': task, 'checked_at': datetime.now(timezone.utc).isoformat(), 'passed': True, 'input_unique_files_locked': len(locks), 'producer_original_input_locks': 37, 'producer_handoff_reference_checks': 10, 'source_complete_paragraphs': 80, 'explicit_delta_anchors': 17, 'item_changed_fields': ['notes'], 'old_consumption_overlays_exact': 7, 'remaining_n07_members': 10, 'n07_other_content_unchanged': True, 'input_set_preserved': True, 'local_standard_subjects_match': True, 'formal_project_assembly_run': False, 'future_subject_presigned': False, 'project_writes': 0}
    if '--capture' in sys.argv:
        write('verification.json', result)
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
