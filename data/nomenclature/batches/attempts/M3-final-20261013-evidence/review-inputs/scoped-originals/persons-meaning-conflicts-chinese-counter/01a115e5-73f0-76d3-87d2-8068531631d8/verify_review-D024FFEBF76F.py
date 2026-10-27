"""独立C有限机械核验；仅本job产生报告和issues夹具，不安装任何修订。"""
import sys
sys.dont_write_bytecode = True
import csv
import hashlib
import importlib.util
import json
import subprocess
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-persons-chinese-local-producer-20261007-bt/job-01'
if (JOB / 'handoff-locks.json').exists():
    raise SystemExit('本job已冻结；拒绝写入。')

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def load(path):
    return json.loads(path.read_text('utf-8-sig'))

def write(name, obj):
    target = (JOB / name).resolve()
    assert target.is_relative_to(JOB)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', 'utf-8')

def rows(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

expected_handoff = '0BB1A4492FE798B5AF1A443498A780E2DAE893EFAA4012EEFE8D9FF8C0F7B9AB'
assert sha((P / 'handoff-locks.json').read_bytes()) == expected_handoff
handoff = load(P / 'handoff-locks.json')
checks = []
for e in handoff['inputs'] + handoff['outputs'] + [handoff['dispatch_prompt']]:
    actual = sha((ROOT / e['path']).read_bytes())
    assert actual == e['sha256'], e['path']
    if 'bytes' in e:
        assert (ROOT / e['path']).stat().st_size == e['bytes']
    checks.append({'path': e['path'], 'sha256': actual})
for path, digest in load(P / 'input-locks.json').items():
    assert sha((ROOT / path).read_bytes()) == digest
identity_line = (JOB / 'stdout.jsonl').read_bytes().splitlines()[0]
identity = json.loads(identity_line)
assert identity['type'] == 'thread.started'
assert identity['thread_id'] == '01a115e5-73f0-76d3-87d2-8068531631d8'
p_identity_line = (P / 'stdout.jsonl').read_bytes().splitlines()[0]
p_identity = json.loads(p_identity_line)
assert p_identity['thread_id'] == handoff['task_id'] == '01a115c7-af16-7ce0-b046-33cf272f36c6'
assert sha(p_identity_line) == handoff['identity']['line_sha256_without_line_ending']
assert p_identity['thread_id'] != identity['thread_id']
write('identity.json', {'source': '本job stdout.jsonl首条thread.started；不用owner或环境ID', 'record': identity, 'line_sha256_without_line_ending': sha(identity_line)})

baseline_bytes = (ROOT / '仙逆.txt').read_bytes()
baseline = baseline_bytes.decode('utf-8').splitlines()
critical_lines = set((ROOT / 'build/zh-critical.txt').read_text('utf-8').splitlines())
paragraphs = [json.loads(s) for s in (ROOT / 'build/manifests/paragraphs.jsonl').read_text('utf-8').splitlines()]
byid = {p['paragraph_id']: p for p in paragraphs}
source_counts = Counter(p['source_line'] for p in paragraphs)
anchors_doc = load(P / 'patch-anchors.json')
anchors = anchors_doc['points']
proposal = load(P / 'patches.proposed.json')
old_ledger = load(ROOT / 'data/editorial/patches.json')
patches_byid = {p['patch_id']: p for p in proposal['patches']}
assert len(anchors) == 15 and len(patches_byid) == 14
assert proposal['baseline_sha256'] == anchors_doc['baseline_sha256'] == sha(baseline_bytes)
assert anchors_doc['current_critical_sha256'] == sha((ROOT / 'build/zh-critical.txt').read_bytes())
anchor_results = []
for a in anchors:
    old, new = a['baseline_full_line'], a['proposed_full_line']
    p = byid[a['paragraph_id']]
    assert old == baseline[a['source_line']-1] == p['zh_diplomatic'] == p['zh_critical'] == a['current_critical_full_line']
    assert old in critical_lines
    assert p['source_line'] == a['source_line'] and source_counts[a['source_line']] == 1
    assert not p['patch_ids'] and not a['current_paragraph_patch_ids']
    assert not a['composite_source_line'] and not a['existing_line_patches']
    assert not [q for q in old_ledger['patches'] if q.get('source_line') == a['source_line']]
    assert sha(old.encode()) == a['baseline_line_sha256_utf8_without_eol'] == a['current_critical_paragraph_sha256'] == p['critical_sha256']
    assert sha(new.encode()) == a['proposed_line_sha256_utf8_without_eol']
    e = a['edit']
    if e:
        start, end = e['old_start_0based'], e['old_end_exclusive']
        assert old[start:end] == e['old']
        assert new == old[:start] + e['new'] + old[end:]
        assert e['old_start_1based'] == start + 1 and e['old_end_inclusive_1based'] == end
        assert e['baseline_utf8_byte_start'] == len(old[:start].encode())
        assert e['baseline_utf8_byte_end_exclusive'] == len(old[:end].encode())
        assert new[e['new_start_0based']:e['new_end_exclusive']] == e['new']
        q = patches_byid[a['patch_id']]
        assert q['source_line'] == a['source_line'] and q['expected'] == old
        assert q['replacement'] == [new] and q['kind'] == 'replace_line' and q['status'] == 'proposed'
        assert '\r' not in new and '\n' not in new
    else:
        assert a['point'] == 2 and old == new and a['patch_id'] is None
    # 模拟既有全局补丁的先后顺序，只在这两条字符串上核无作用；不生成读本。
    old_after, new_after = old, new
    for g in old_ledger['patches']:
        if g['kind'] == 'replace_global' and g['status'] == 'approved':
            assert old_after.count(g['expected']) == new_after.count(g['expected']) == 0
            old_after = old_after.replace(g['expected'], g['replacement'])
            new_after = new_after.replace(g['expected'], g['replacement'])
    assert old_after == old and new_after == new
    anchor_results.append({'point': a['point'], 'paragraph_id': a['paragraph_id'], 'source_line': a['source_line'], 'patch_id': a['patch_id'], 'old': old, 'new': new, 'edit': e, 'mechanical_check': '通过；文学意见见counter-review.md', 'old_line_sha256': sha(old.encode()), 'new_line_sha256': sha(new.encode())})
write('anchor-verification.json', {'baseline_sha256': sha(baseline_bytes), 'points': anchor_results})

new_issues = rows(P / 'issues.proposed.tsv')
assert len(new_issues) == 14
assert {r['issue_id'] for r in new_issues} == {q['issue_id'] for q in proposal['patches']}
for q in proposal['patches']:
    issue = next(x for x in new_issues if x['issue_id'] == q['issue_id'])
    a = next(x for x in anchors if x['patch_id'] == q['patch_id'])
    assert issue['source_location'] == str(a['source_line']) + ';' + a['paragraph_id']
    assert issue['observed'] in q['expected'] and issue['proposal'] in q['replacement'][0]
    assert issue['status'] == 'open'
fixture = JOB / 'contract-validation'
(fixture / 'data/editorial').mkdir(parents=True, exist_ok=True)
old_issue_bytes = (ROOT / 'data/editorial/issues.tsv').read_bytes()
new_issue_lines = (P / 'issues.proposed.tsv').read_text('utf-8').splitlines()
assert old_issue_bytes.endswith(b'\n')
assert old_issue_bytes.splitlines()[0].decode() == new_issue_lines[0]
(fixture / 'data/editorial/issues.tsv').write_bytes(old_issue_bytes + ''.join(s+'\n' for s in new_issue_lines[1:]).encode())
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location('review_pipeline', ROOT / 'scripts/novel_pipeline.py')
pipeline = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pipeline
spec.loader.exec_module(pipeline)
pipeline.ROOT = fixture
config = load(ROOT / 'project.json')
active_before = pipeline.validate_patch_ledger(old_ledger, config)
combined = {**old_ledger, 'patches': old_ledger['patches'] + proposal['patches']}
active_after = pipeline.validate_patch_ledger(combined, config)
assert active_before == active_after

names = rows(ROOT / 'data/nomenclature/name-analysis.tsv')
items = rows(ROOT / 'data/nomenclature/items.tsv')
origins = rows(ROOT / 'data/nomenclature/chinese-origins.tsv')
successors = rows(P / 'name-successors.proposed.tsv')
changes_doc = load(P / 'nomenclature-successors.proposed.json')
assert len(successors) == 2 and list(names[0]) == list(successors[0])
assert len(changes_doc['changes']) == 4
for claim in changes_doc['formal_current_claims']:
    assert claim == next(x for x in origins if x['claim_id'] == claim['claim_id'])
for row in successors:
    assert None not in row and row['status'] == 'proposed'
    assert row['review_receipt_id'] == row['recommended_strategy'] == row['pinyin_form'] == ''
    assert row['name_analysis_id'] not in {x['name_analysis_id'] for x in names}
for c in changes_doc['changes']:
    if c['file'].endswith('name-analysis.tsv'):
        old = next(x for x in names if x['name_analysis_id'] == c['key'])
        assert old == c['old_row']
        assert c['after_acceptance_lifecycle_only'] == {'status': 'superseded'}
        assert c['preserve_substantive_text_and_original_receipt'] is True
        assert c['proposed_successor_row'] in successors
        assert len([x for x in names if x['item_id'] == old['item_id']]) == 1
    else:
        old = next(x for x in items if x['item_id'] == c['key'])
        assert c['field'] == 'notes' and old['notes'] == c['old']
        assert c['old'].split('不确定性：')[0] == c['new'].split('不确定性：')[0]
        assert c['old'].split('；证据锚：')[1] == c['new'].split('；证据锚：')[1]
        assert c['old'] != c['new']

search_command = ['rg', '-l', '--glob', '*.tsv', '--glob', '*proposed*.json', 'NAME-00129[78]', 'data/nomenclature', 'build/cli-construction']
scan = subprocess.run(search_command, cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
assert scan.returncode in (0, 1), scan.stderr
write('name-id-scan.json', {'command': search_command, 'cwd': str(ROOT), 'matches': scan.stdout.splitlines(), 'scope_limit': '只核本时刻正式表与所列glob文件；非全球预留，未穷查其他格式或未交付草稿。'})

read_evidence = [json.loads(s) for s in (JOB / 'read-evidence.jsonl').read_text('utf-8').splitlines()]
for row in read_evidence:
    assert row == byid[row['paragraph_id']]
    assert row['zh_critical'] in critical_lines
assert {a['paragraph_id'] for a in anchors} <= {p['paragraph_id'] for p in read_evidence}
p_evidence = [json.loads(s) for s in (P / 'source-evidence.jsonl').read_text('utf-8').splitlines()]
assert all(p == byid[p['paragraph_id']] for p in p_evidence)
for e in load(P / 'payload-manifest.json')['files']:
    assert sha((P / e['path']).read_bytes()) == e['sha256']
subject = sha((P / 'payload-manifest.json').read_bytes())
assert (P / 'producer.md').read_text('utf-8').count('subject_sha256: ' + subject) == 1
snapshot = load(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
assert 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C' in json.dumps(snapshot)

write('input-locks.json', {'root': str(ROOT), 'direct_producer_handoff': {'path': (P/'handoff-locks.json').relative_to(ROOT).as_posix(), 'sha256': expected_handoff}, 'verified_producer_entries': checks, 'newly_used_code_dependencies': [{'path': p, 'sha256': sha((ROOT/p).read_bytes())} for p in ['scripts/m3_m2_validation_reuse.py','scripts/pipeline_governance.py','scripts/m2_recall_projection.py']], 'literary_reading_limit': '校验64份不等于全文阅读64份。实际新读和继承范围见read-scope.md。'})
write('verification.json', {'task_id': identity['thread_id'], 'role': 'counter-reviewer', 'checked_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'status': '有限机械核验通过，不代表accepted', 'producer_handoff_sha256': expected_handoff, 'producer_locked_entries_verified': len(checks), 'producer_payload_manifest_sha256': subject, 'source_points': len(anchors), 'proposed_patches': len(patches_byid), 'unchanged_point': 'SU-000506-P0002', 'source_line_paragraph_unicode_and_utf8_spans_exact': True, 'old_same_line_patches': 0, 'old_global_effect_on_reviewed_lines': 0, 'standard_validator': 'scripts/novel_pipeline.py:validate_patch_ledger', 'new_active_patches': len(active_after)-len(active_before), 'apply_patches_called': False, 'critical_text_regenerated': False, 'formal_files_written': False, 'name_successors': len(successors), 'items_notes_clause_only_changes': 2, 'old_claim_rows_exact': True, 'newly_read_distinct_paragraphs': len(read_evidence), 'producer_evidence_rows_mechanically_compared': len(p_evidence), 'limits': '仅源锁、锚、差分、补丁契约及ID有限查重；不重算M2投影，不运行PROJECT/M1/M2/M3接受，不证明意义。'})
print((JOB / 'verification.json').read_text('utf-8'))
