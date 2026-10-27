"""Read-only reproducibility/integrity checks, never literary acceptance or merge.

python -B verify_review.py --emit FILE prints a reproducible artifact to stdout.
The host/editor installs that text with apply_patch in this job only.
python -B verify_review.py checks the installed review package without writing.
"""
import argparse
import csv
import hashlib
import io
import json
import runpy
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
P = ROOT / 'build/cli-construction/resume-m2-current-name106-20261004-l/job-01'
K = ROOT / 'build/cli-construction/resume-m2-fullpool-linkage-astra-20261004-k/job-01'
M = ROOT / 'build/cli-construction/root-m2-combined-20261004-m'
PTASK = '01a105a6-dfa1-78e1-a702-b268f04af314'
CTASK = '01a105c7-f574-79d3-8597-d18bc3818cc6'
FIELDS = ['structure_type', 'surname_zh', 'given_name_zh', 'literal_elements',
          'allusion_or_resonance', 'relationship_scope', 'disclosure_constraint', 'notes']


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def js(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'


def table(path, key):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return {r[key]: r for r in csv.DictReader(f, delimiter='\t')}


def check(value, label):
    if not value:
        raise ValueError(label)


def event(path):
    with path.open(encoding='utf-8') as f:
        raw = f.readline().rstrip('\r\n')
    parsed = json.loads(raw)
    check(parsed['type'] == 'thread.started', 'real thread.started identity')
    return {'path': path.relative_to(ROOT).as_posix(), 'record': parsed,
            'record_utf8_sha256_without_newline': digest(raw.encode('utf-8'))}


def build():
    proposal = js(P / 'name-fields-before-after.json')
    handoff = js(P / 'handoff-lock.json')
    request = js(P / 'request.json')
    decisions = js(JOB / 'review-decisions.json')
    sync = js(JOB / 'synchronization-patch.json')
    pe, ce = event(P / 'stdout.jsonl'), event(JOB / 'stdout.jsonl')
    check(pe['record']['thread_id'] == PTASK == request['task_id'] == handoff['producer_task_id'], 'P identity')
    check(ce['record']['thread_id'] == CTASK == decisions['counter_task_id'], 'C identity')
    check(CTASK != PTASK, 'independent P/C tasks')
    check(request['status'] == 'completed', 'P completed before review')
    check(request['requested_model'] == 'gpt-6-astra' and request['requested_effort'] == 'xhigh', 'P authorized model/effort')
    own_request = js(JOB / 'request.json')
    check(own_request['requested_model'] == 'gpt-6-astra' and own_request['requested_effort'] == 'xhigh', 'C model/effort')
    locks = dict(proposal['input_locks'])
    for name, declared in handoff['artifacts'].items():
        path = P / name
        raw = path.read_bytes()
        check(len(raw) == declared['bytes'] and digest(raw) == declared['sha256'], 'locked P artifact ' + name)
        locks[path.relative_to(ROOT).as_posix()] = declared['sha256']
    for name in ['handoff-lock.json', 'request.json']:
        path = P / name
        locks[path.relative_to(ROOT).as_posix()] = digest(path.read_bytes())
    for path, expected in locks.items():
        check(digest((ROOT / path).read_bytes()) == expected, 'specific input hash ' + path)
    check(proposal['fields'] == FIELDS, 'eight Chinese fields only')
    check(len(decisions['rows']) == len(proposal['rows']) == 106, '106 whole rows')
    check(len({r['name_analysis_id'] for r in decisions['rows']}) == 106, 'unique C decisions')
    rows = []
    for p, c in zip(proposal['rows'], decisions['rows']):
        check((p['name_analysis_id'], p['item_id']) == (c['name_analysis_id'], c['item_id']), 'C/P scope and order')
        check(set(c['after_overrides']) <= set(FIELDS), 'override whitelist')
        check(set(p['before']) == set(p['after']) == set(FIELDS), 'P complete eight fields')
        after = {**p['after'], **c['after_overrides']}
        anchors = list(dict.fromkeys(p['read_anchors'] + c['additional_read_anchors']))
        rows.append({
            'name_analysis_id': p['name_analysis_id'], 'item_id': p['item_id'], 'zh_form': p['zh_form'],
            'source_tsv_line': p['source_tsv_line'], 'before': p['before'],
            'producer_after': p['after'], 'after': after,
            'changed_fields_from_original': [f for f in FIELDS if p['before'][f] != after[f]],
            'changed_fields_from_producer': [f for f in FIELDS if p['after'][f] != after[f]],
            'read_anchors': anchors, 'disposition': c['disposition'], 'counter_reason': c['rationale'],
            'current_group_ids': p['current_group_ids'], 'required_claim_ids': p['required_claim_ids'],
        })
    expected_c_changes = {
        'NAME-000634': ['literal_elements', 'allusion_or_resonance'],
        'NAME-000664': ['relationship_scope', 'disclosure_constraint'],
        'NAME-000882': ['notes'],
    }
    check({r['name_analysis_id']: r['changed_fields_from_producer'] for r in rows if r['changed_fields_from_producer']} == expected_c_changes, 'exact five C corrections')
    original = table(M / 'nomenclature/name-analysis.tsv', 'name_analysis_id')
    for r in rows:
        check(r['before'] == {f: original[r['name_analysis_id']][f] for f in FIELDS}, 'exact original before')
    original_windows = {p['paragraph_id']: p for r in js(K / 'name-local-windows.json')['rows'] for p in r['window']}
    original_windows.update({p['paragraph_id']: p for p in js(P / 'added-windows.json')['paragraphs']})
    old_ids = set(original_windows)
    extra_ids = {a for c in decisions['rows'] for a in c['additional_read_anchors']}
    check(len(old_ids) == 386 and len(extra_ids) == 35 and not old_ids & extra_ids, '386 inherited plus 35 new anchors')
    manifest = {}
    with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
        for line in f:
            r = json.loads(line)
            if r['paragraph_id'] in extra_ids:
                manifest[r['paragraph_id']] = r
    check(set(manifest) == extra_ids, 'new anchors exist in D758 manifest')
    extras = []
    for anchor in sorted(extra_ids):
        p = manifest[anchor]
        check(digest(p['zh_critical'].encode('utf-8')) == p['critical_sha256'], 'new paragraph hash ' + anchor)
        extras.append({**{k: p[k] for k in ['paragraph_id', 'source_unit_id', 'source_line', 'zh_critical', 'critical_sha256']},
                       'used_by': [r['name_analysis_id'] for r in rows if anchor in r['read_anchors']]})
    check({a for r in rows for a in r['read_anchors']} == old_ids | extra_ids, 'exact retained reading anchors')

    check(len(sync['rows']) == 9, 'nine minimal synchronization fields')
    lookup = {
        'nomenclature/items.tsv': table(M / 'nomenclature/items.tsv', 'item_id'),
        'nomenclature/chinese-origins.tsv': table(M / 'nomenclature/chinese-origins.tsv', 'claim_id'),
        'nomenclature/input-dispositions.json': {g['group_id']: g for g in js(M / 'nomenclature/input-dispositions.json')['dispositions']},
    }
    selected_claims = {c for r in rows for c in r['required_claim_ids']}
    selected_groups = {g for r in rows for g in r['current_group_ids']}
    sync_before_assertions = []
    for s in sync['rows']:
        check(lookup[s['table']][s['row_id']][s['field']] == s['before'], 'synchronization exact before ' + s['row_id'])
        check(s['before'] != s['after'], 'real synchronization change')
        if s['table'].endswith('chinese-origins.tsv'):
            check(s['row_id'] in selected_claims and s['field'] == 'notes', 'selected claim explanation only')
        elif s['table'].endswith('input-dispositions.json'):
            check(s['row_id'] in selected_groups and s['field'] in ['rationale', 'in_book_interpretation', 'limits'], 'selected group explanation only')
        else:
            check(s['row_id'] in {r['item_id'] for r in rows} and s['field'] == 'notes', 'scoped item notes only')
        sync_before_assertions.append({k: s[k] for k in ['table', 'id_column', 'row_id', 'field']} | {'before_utf8_sha256': digest(s['before'].encode('utf-8'))})

    out = {}
    out['input-locks.json'] = dump({
        'status': 'specific-review-inputs-only', 'producer_identity': pe, 'counter_identity': ce,
        'producer_run': {'status': 'completed', 'requested_model': request['requested_model'], 'requested_effort': request['requested_effort']},
        'counter_run': {'requested_model': own_request['requested_model'], 'requested_effort': own_request['requested_effort']},
        'file_locks': locks, 'synchronization_before_assertions': sync_before_assertions,
        'limits': '只锁-m与P的具体输入及所列逐字段before。根pipeline、-n/-o正常技术推进不构成本P失锁；自任务request和stdout仅取已指明字段/首事件，不冻结宿主运行日志。',
    })
    out['added-windows.json'] = dump({
        'status': 'counter-reading-evidence-not-accepted',
        'source_critical_sha256': proposal['input_locks']['build/zh-critical.txt'],
        'paragraph_manifest': 'build/manifests/paragraphs.jsonl',
        'paragraph_manifest_sha256': proposal['input_locks']['build/manifests/paragraphs.jsonl'],
        'paragraphs': extras,
        'limits': '35段为本C三处有限补核；检索时另见但未采用的无关命中不打包为新依赖。',
    })
    out['name-fields-before-after.json'] = dump({
        'status': 'unaccepted-counter-reviewed-candidate', 'producer_task_id': PTASK, 'counter_task_id': CTASK,
        'input_locks': 'input-locks.json', 'fields': FIELDS,
        'scope': '106行八中文字段；before为-m，producer_after为锁定P，after为本C待裁完整投影。治理及英语列不在载荷中。',
        'rows': rows,
    })
    f = io.StringIO(newline='')
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['name_analysis_id', 'item_id', 'zh_form', *FIELDS])
    for r in rows:
        w.writerow([r['name_analysis_id'], r['item_id'], r['zh_form'], *(r['after'][k] for k in FIELDS)])
    out['name-fields-after.tsv'] = f.getvalue()
    md = ['# 106项独立中文C逐项判断', '',
          '每项均审核P完整八栏及原值差分，实读锚如下。采用是提交第三任务裁定的意见，不是正式accepted。', '',
          '| NAME / item / 称形 | C意见 | 独立理由及限制 | 实际阅读锚 |',
          '|---|---|---|---|']
    for r in rows:
        md.append('| ' + ' / '.join([r['name_analysis_id'], r['item_id'], r['zh_form']]) + ' | ' + r['disposition'] + ' | ' + r['counter_reason'].replace('|', '\\|') + ' | ' + '、'.join(r['read_anchors']) + ' |')
    out['item-reviews.md'] = '\n'.join(md) + '\n'
    return out, rows


def verify(out, rows):
    # The locked producer verifier was read before use; it performs only reads.
    pmodule = runpy.run_path(str(P / 'verify_candidate.py'))
    psummary, _ = pmodule['verify'](ROOT)
    for name, expected in out.items():
        check((JOB / name).read_bytes() == expected.encode('utf-8'), 'reproducible output ' + name)
    report = (JOB / 'counter-review.md').read_text(encoding='utf-8')
    check(PTASK in report and CTASK in report, 'report real identities')
    return {
        'status': 'integrity-checks-passed-not-literary-acceptance',
        'producer_task_id': PTASK, 'counter_task_id': CTASK,
        'rows': 106, 'reviewed_chinese_fields': 848,
        'exact_producer_after_rows': sum(not r['changed_fields_from_producer'] for r in rows),
        'counter_corrected_rows': sum(bool(r['changed_fields_from_producer']) for r in rows),
        'counter_corrected_fields': sum(len(r['changed_fields_from_producer']) for r in rows),
        'retained_original_rows': sum(not r['changed_fields_from_original'] for r in rows),
        'changed_original_rows': sum(bool(r['changed_fields_from_original']) for r in rows),
        'changed_original_fields': sum(len(r['changed_fields_from_original']) for r in rows),
        'retained_unique_anchors': len({a for r in rows for a in r['read_anchors']}),
        'counter_added_paragraphs': 35,
        'inherited_selected_groups': psummary['selected_groups'],
        'inherited_selected_claims': psummary['selected_claims'],
        'inherited_selected_sources': psummary['selected_sources'],
        'synchronization_fields': 9,
        'projection_sha256': digest(out['name-fields-after.tsv'].encode('utf-8')),
        'payload_field_whitelist_checked': True,
        'limits': '哈希、范围、锚、来源索引、完整投影和逐字段before校验。文学判断见counter-review/item-reviews，不由脚本代审；未写正式表、receipt或gate，不宣布M2通过。',
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--emit', choices=['input-locks.json', 'added-windows.json', 'name-fields-before-after.json', 'name-fields-after.tsv', 'item-reviews.md'])
    args = parser.parse_args()
    artifacts, reviewed_rows = build()
    print(artifacts[args.emit] if args.emit else dump(verify(artifacts, reviewed_rows)), end='')
