"""Bounded mechanical transcription of the dispatched native C's explicit opinions.

Reuses the frozen formatter's producer checks, encoding and pipeline schema checks.
Never calls its native writer; all writes remain in this job. No literary judgment.
"""
import sys
sys.dont_write_bytecode = True
import argparse
import collections
import copy
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
FORMAT_DIR = 'build/cli-construction/m3-titles-native-format-sol-20261015/job-01/'
PREDECESSOR = 'build/cli-construction/m3-next-reading-format-two-scopes-sol-20261013/job-02/counter-review.predecessor.json'
P_PATH = 'data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.final-20261013.producer.json'
C_DIR = 'build/native-construction/m3-titles-final-counter-20261015/'
C_TASK = '/root/m3_titles_final_counter'
SPEC = importlib.util.spec_from_file_location('frozen_titles_formatter', ROOT / (FORMAT_DIR + 'prepare_titles_format.py'))
F = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(F)
encode, digest = F.encode, F.digest
LABEL = 'mechanical transcription draft; awaits the same native C exact-byte confirmation; no literary signature, receipt or acceptance'


def build():
    inputs = {}

    def read(path, expected=None, purpose='mechanical transcription input'):
        raw = (ROOT / path).read_bytes()
        sha = digest(raw)
        assert expected is None or sha == expected, ('input drift', path)
        inputs[path] = {'path': path, 'sha256': sha, 'bytes': len(raw), 'purpose': purpose}
        return raw

    first = (JOB / 'stdout.jsonl').open('rb').readline().rstrip(b'\r\n')
    event = json.loads(first)
    assert event['type'] == 'thread.started'
    mechanical_id = event['thread_id']
    assert mechanical_id != C_TASK
    read('AGENTS.md', purpose='applicable workspace rules; fully read')
    read('data/governance/schema.md', purpose='applicable receipt contract; fully read; no receipt written')
    for path in ['scripts/novel_pipeline.py', F.OLD_HELPER]:
        read(path, purpose='existing formatter dependency, mechanical reuse only')
    frozen = json.loads(read(FORMAT_DIR + 'titles-native-output-locks.json'))
    frozen_shas = {x['path']: x['sha256'] for x in frozen['files']}
    for name in ['prepare_titles_format.py', 'titles-native-handoff.md']:
        path = FORMAT_DIR + name
        read(path, frozen_shas[path], 'dispatched frozen native formatting mechanism/instructions')
    old_raw = read(PREDECESSOR, '7A9DFBFF5D9A9F8658C608503B5CC9FE5D39A7156C1B9E8638D34E857B1F798C', 'complete existing predecessor; history copied without change')
    base = json.loads(old_raw)
    p_raw = read(P_PATH, F.SIGNED_P_SHA, 'exact signed P; never stripped or rebound to unsigned P')
    p, unsigned = F.checked_producer(ROOT / P_PATH)
    read(F.PRODUCER, F.P_SHA, 'existing formatter comparison dependency only; not the reviewed P')
    for a in p['attachments']:
        raw = read(a['candidate_local_path'], a['sha256'], 'exact signed P attachment; byte check only')
        assert len(raw) == a['bytes']
    review_raw = read(C_DIR + 'review.md', '84AE1120B2C87B9E80768D6B950D07DEBFD3F1BC79B16ACE3DA368C6F6A37616', 'native C explicit complete original opinion; fully read')
    add_raw = read(C_DIR + 'review-addendum-final.md', 'B4F942B00E6B52EACAADB34EDBDB3944069ADCB6BB0FDCBE7DBCB4111CB85AC3', 'native C explicit complete final addendum; fully read; limited override')
    review, addendum = review_raw.decode('utf-8'), add_raw.decode('utf-8')

    def section(text, heading):
        start = text.index(heading)
        end = text.find('\n## ', start + len(heading))
        return text[start:] if end < 0 else text[start:end]

    roster_text = section(review, '### 343项准确处分名册')
    roster = re.findall(r'^- (AH\d{2}|AY\d{2})：([^\r\n]+)', roster_text, re.M)
    groups = dict(re.findall(r'^\|(AH\d{2}|AY\d{2})\|([^\r\n]+)\|\r?$', review, re.M))
    assert len(roster) == len(groups) == 17
    membership = {}
    for group, line in roster:
        for item in re.findall(r'NOM-\d{6}', line):
            assert item not in membership
            membership[item] = group
    p_ids = [x['item_id'] for x in p['item_records']]
    assert len(membership) == 343 and set(membership) == set(p_ids)
    common = re.search(r'除 R1 外各列项 recommendation=`accepted`；各项 reason 共同为：`([^`]+)`', review).group(1)
    specials = {
        'C01': section(review, '## C01：'),
        'C02': section(review, '## C02：'),
        'R1': section(review, '## R1：'),
        'I1': section(review, '## I1：'),
        'R2': section(addendum, '## R2：'),
    }
    special_items = {'NOM-001360': 'C01', 'NOM-003127': 'C01', 'NOM-002765': 'C02', 'NOM-002005': 'I1'}
    assert 'NOM-000927' in specials['R2'] and 'NOM-003161' in specials['R1']
    assert '341 accepted' in addendum and '0 unresolved' in addendum
    form_text = section(review, '## 49形及有效局部链的明确处分')
    forms = re.findall(r'FORM-\d{6}', form_text)
    assert len(forms) == len(set(forms)) == 49

    draft = copy.deepcopy(base)
    draft.update(counter_reviewer_task_id=C_TASK, producer_output_sha256=digest(p_raw),
                 recommendation='rework-required', status=LABEL,
                 recommendation_counts={'accepted': 341, 'rework-required': 2, 'unresolved': 0})
    # Existing optional report field carries both COMPLETE texts, including their
    # historical counts. Only the addendum's explicit scope overrides the first.
    draft['report'] = (
        '机械转写稿：意见作者 /root/m3_titles_final_counter；尚未经该 C 最终核对确认准确字节。'
        '本整理不声称文学审读、代署、收据或接受。两件全文同时附入；补充优先仅限其明示覆盖部分。\n\n'
        + '## 完整原意见：' + C_DIR + 'review.md\nSHA-256: ' + digest(review_raw) + '\n\n'
        + review
        + '\n\n## 完整最终补充：' + C_DIR + 'review-addendum-final.md\nSHA-256: ' + digest(add_raw) + '\n\n'
        + addendum)
    by_id = {x['item_id']: x for x in p['item_records']}
    for row in draft['item_reviews']:
        item = row['item_id']
        assert row['item_subject_sha256'] == by_id[item]['item_subject_sha256']
        group = membership[item]
        row['recommendation'] = 'accepted'
        row['reason'] = common + '\n\n' + group + '：' + groups[group]
        row['new_C_disposition'] = 'review.md：343项准确处分名册/' + group + '；未变有效结论与全部用途的处分/' + group
        if item in special_items:
            key = special_items[item]
            row['reason'] += '\n\n' + specials[key]
            row['new_C_disposition'] += '；review.md/' + key
        if item == 'NOM-003161':
            row['recommendation'] = 'rework-required'
            row['reason'] = specials['R1'] + '\n\n' + group + '：' + groups[group]
            row['new_C_disposition'] = 'review.md/R1；343项准确处分名册/AY07；非主名或全部实际用途否决'
        if item == 'NOM-000927':
            row['recommendation'] = 'rework-required'
            row['reason'] = specials['R2'] + '\n\n' + group + '：' + groups[group]
            row['new_C_disposition'] = 'review-addendum-final.md/R2；仅覆盖review.md中NOM-000927逐项支持及342/1旧计数；主名、FORM-000297和实际用途支持仍保留'

    # Same required-key, exact membership and declared subject checks used by the
    # frozen formatter, WITHOUT invoking format_review or its native writer.
    errors = F.pipeline._required_object_keys(draft, F.pipeline.M3_N2N4_REVIEW_REQUIRED_KEYS, label='mechanical draft')
    indexed = F.pipeline._records_by_declared_item_set(draft['item_reviews'], p_ids, label='item_reviews', errors=errors)
    for item, (_, row) in indexed.items():
        errors += F.pipeline._required_object_keys(row, F.pipeline.M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS, label=item)
        assert row['item_subject_sha256'] == by_id[item]['item_subject_sha256']
    assert not errors, errors
    root_changes = {'producer_output_sha256', 'counter_reviewer_task_id', 'recommendation', 'status'}
    assert all(draft[k] == v for k, v in base.items() if k not in root_changes | {'item_reviews'})
    item_changes = {'recommendation', 'reason', 'new_C_disposition'}
    for before, after in zip(base['item_reviews'], draft['item_reviews']):
        assert set(before) == set(after)
        assert all(after[k] == v for k, v in before.items() if k not in item_changes)
    counts = dict(collections.Counter(x['recommendation'] for x in draft['item_reviews']))
    assert counts == {'accepted': 341, 'rework-required': 2}
    assert {x['item_id'] for x in draft['item_reviews'] if x['recommendation'] == 'rework-required'} == {'NOM-003161', 'NOM-000927'}
    assert review in draft['report'] and addendum in draft['report']
    assert draft['report'][draft['report'].index(review):][:len(review)].encode('utf-8') == review_raw
    assert draft['report'][draft['report'].index(addendum):][:len(addendum)].encode('utf-8') == add_raw
    assert draft['subject_sha256'] == F.SUBJECT
    assert F.pipeline.canonical_payload_sha256([{'item_id': x['item_id'], 'item_subject_sha256': x['item_subject_sha256']} for x in p['item_records']]) == F.SUBJECT
    payload = encode(draft)
    assert encode(json.loads(payload)) == payload
    qa = {
        'status': LABEL, 'mechanical_task_id': mechanical_id,
        'opinion_author_task_id': C_TASK, 'draft_sha256': digest(payload), 'errors': errors,
        'counts': {'items': 343, 'accepted': 341, 'rework-required': 2, 'unresolved': 0, 'explicit_groups': 17, 'explicit_forms': 49, 'signed_P_attachments_verified': 20},
        'rework_required': ['NOM-000927', 'NOM-003161'],
        'checks': ['exact dispatched signed P and both opinion hashes', 'complete explicit C roster equals all 343 P items; all item subjects equal', 'both complete opinion bodies recover byte-for-byte from report', 'all predecessor fields preserved except four current root fields and three new-C fields per item', '17 group reasons and C01/C02/R1/I1/R2 copied from explicit C text only', '49 forms and local-chain prose retained in full report', 'signed P retains all 20 exact attachments including confirmation', 'existing formatter required-key and item-set checks pass; encode is stable'],
        'limits': ['No whole-chain literary reading or judgment by this mechanical task.', 'Native author identity faithfully transcribed from dispatched opinions; no native existence verification or signature by this task.', 'Native format writer was not run. The same real C must inspect and confirm final exact bytes.', 'No formal table, receipt, accepted state or future P bytes changed.']}
    input_lock = {'mechanical_task_id': mechanical_id, 'identity_source': {'thread_started': event, 'first_record_sha256_without_ending': digest(first)}, 'status': 'frozen mechanical inputs; hashes are not literary reading claims', 'files': sorted(inputs.values(), key=lambda x: x['path'])}
    command = (
        'python -B ./' + FORMAT_DIR + 'prepare_titles_format.py'
        + ' --format-existing-review ' + (JOB / 'titles-review-schema-draft.json').as_posix()
        + ' --signed-producer ./' + P_PATH
        + ' --native-c-task-id ' + C_TASK
        + ' --out-dir ./' + C_DIR + 'standard-format-native-20261015-01')
    handoff = (
        '# TITLES343 原生 C 意见机械转写交付\n\n'
        + f'整理身份 `{mechanical_id}` 来自本job首条thread.started。意见作者字段忠实记 `{C_TASK}`；本件未获该C最终字节确认，不是文学C/A、签名、receipt或接受。\n\n'
        + '草稿：`' + (JOB / 'titles-review-schema-draft.json').as_posix() + '`\n\n'
        + 'SHA-256：`' + digest(payload) + '`\n\n'
        + '341 accepted / 2 rework-required / 0 unresolved，总rework-required。返修仅NOM-003161（R1）及NOM-000927（R2）；0927仅当前owner两字段定位建议，主名/形式/用途支持。两份意见全文共同嵌入report，17组名册/理由、C01/C02/R1/I1、49形式及局部链原文均保留；补充仅按其明示范围覆盖。全部前件历史字段/全文保真，20附件不删，343 item subjects与准确签P对应。\n\n'
        + '签P SHA-256：`' + F.SIGNED_P_SHA + '`；subject：`' + F.SUBJECT + '`。输入锁与窄机械QA见 titles-opinions-input-locks.json、titles-opinions-qa.json。没有从旧A推出新意见，没有修改旧签名、正式表或C目录。\n\n'
        + '以下命令仅交真实原生C自行运行，本整理未运行；输出必须是尚不存在的C根目录直接子目录，若该目录已被占用，由真实C选另一个全新直接子目录。格式成功仍需该C实际核对新意见及历史原字并确认最终准确字节：\n\n```powershell\n'
        + command + '\n```\n\n'
        + '只读复核本整理冻结：`python -B ' + (JOB / Path(__file__).name).as_posix() + ' --verify`。本job输入/输出和QA已冻结；机械冻结不替C确认，也不预签未来P后继。M3尚未接受。\n')
    return {'titles-review-schema-draft.json': payload, 'titles-opinions-qa.json': encode(qa), 'titles-opinions-input-locks.json': encode(input_lock), 'titles-opinions-handoff.md': handoff.encode('utf-8')}


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--freeze', action='store_true')
    mode.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    lock_path = JOB / 'titles-opinions-output-locks.json'
    if args.freeze:
        assert not lock_path.exists(), 'own frozen outputs cannot be overwritten'
    output = build()
    if args.freeze:
        for name, raw in output.items():
            target = JOB / name
            assert target.parent == JOB and not target.exists()
            target.write_bytes(raw)
        output[Path(__file__).name] = Path(__file__).read_bytes()
        files = [{'path': (JOB / name).relative_to(ROOT).as_posix(), 'sha256': digest(raw), 'bytes': len(raw)} for name, raw in sorted(output.items())]
        lock_path.write_bytes(encode({'status': LABEL, 'files': files}))
    else:
        for name, raw in output.items():
            assert (JOB / name).read_bytes() == raw, ('nonreproducible output', name)
        for row in json.loads(lock_path.read_bytes())['files']:
            raw = (ROOT / row['path']).read_bytes()
            assert len(raw) == row['bytes'] and digest(raw) == row['sha256'], row['path']
    print(json.dumps({'mode': 'freeze' if args.freeze else 'read-only verify', 'draft_sha256': digest(output['titles-review-schema-draft.json']), 'output_lock_sha256': digest(lock_path.read_bytes()), 'status': LABEL}, ensure_ascii=False))


if __name__ == '__main__':
    main()
