"""Reproduce independent seven-edit and immutable-boundary checks inside this job."""
import ast
import csv
import difflib
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
P = ROOT / 'build/cli-construction/legacy-assets-core-compat-20261004-a/job-01/candidate'


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def read(path): return json.loads(path.read_text(encoding='utf-8'))
def ref(path): return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path)}


manifest = read(P / 'compatibility-candidate.json')
locks = {
    P / 'handoff.md': 'B023B8387A740BB91156C8C0D5F2CDF5B6F687BE2313CC5497834ABCF88D249D',
    P / 'compatibility-candidate.json': '0BC550B5FA9E016DADCBD12D060E4C190F55D7B3E9AECA627B201DD6FD7214A1',
    P / 'm2_recovery_successor.py': '657D44A2B1257B50BF54A124BA9F7D04E2AA1802A09C47B18278E94D54401849',
    P / 'build_candidate.py': 'B28ACF9E2FE3C26A385F4E2C5D5C9342AA14E9859C68FCBC47B160A122E5B2E5',
    P / 'finalize_technical_review.py': 'B789959CBC64E5E34A6306DC8365DD192258DE92E53B477DEBBB21706D09A96B',
    P / 'test_legacy_asset_compatibility.py': 'F7285200B469963B0CC65C8B7EBD4DE9C83F29C41F288EC4BE1D8DE7F516ECF5',
    ROOT / 'scripts/m2_recovery_successor.py': '3D7CDFCCB8725CE4AB3C9D24EAE6BAC7D4B679BD6513005C2B963B596C1CC136',
    ROOT / 'scripts/novel_pipeline.py': 'AF88D8CD837121343A778F44CE8BDB56441D74707E378C3E7BC33DAF6C14067E',
    ROOT / 'build/cli-construction/resume-m2-new-id-inheritance-20261004-d/job-01/candidate/scripts/novel_pipeline.py': 'AF88D8CD837121343A778F44CE8BDB56441D74707E378C3E7BC33DAF6C14067E',
}
locks.update({ROOT / row['path']: row['sha256'] for row in manifest['source_authority'] + manifest['corrected_edits']})
for path, expected in locks.items(): assert sha(path) == expected, str(path)

a, b, h = [read(ROOT / row['path']) for row in manifest['corrected_edits']]
edits = {
    'AGENTS.md': [row for row in a['edits'] if row['id'] in ('A01', 'A02')],
    'docs/editorial/codex-governance.md': [row for row in b['edits'] if row.get('edit_id') in ('B06', 'B07', 'B08')],
    'data/editorial/milestones.json': [row for row in h['proposals'] if row['id'] in ('H-02', 'H-03')],
}
transitions = []
for row in manifest['file_transitions']:
    before_path, after_path = ROOT / row['before_copy'], ROOT / row['candidate_copy']
    assert sha(before_path) == row['before_sha256']
    assert sha(after_path) == row['after_sha256']
    assert sha(ROOT / row['path']) == row['before_sha256'], 'main target drifted'
    before, after = before_path.read_bytes(), after_path.read_bytes()
    if row['path'] == 'AGENTS.md':
        text = before.decode('utf-8')
        for edit in edits[row['path']]:
            start = text.index(edit['locator']['replace_entire_heading_range_start'])
            end = text.index(edit['locator']['stop_before_heading'])
            assert hashlib.sha256(text[start:end].encode()).hexdigest().upper() == edit['old_range_sha256']
            text = text[:start] + edit['new_text'] + '\n\n' + text[end:]
        assert text.encode() == after
    elif row['path'].endswith('.md'):
        text = before.decode('utf-8')
        for edit in edits[row['path']]:
            assert text.count(edit['old']) == 1
            text = text.replace(edit['old'], edit['new'])
        assert text.encode() == after
    else:
        expected = json.loads(before)
        removed = expected['milestones'][2]['deliverables'].pop(5)
        assert removed == edits[row['path']][0]['old']
        assert expected['milestones'][2]['exit_criteria'][3] == edits[row['path']][1]['old']
        expected['milestones'][2]['exit_criteria'][3] = edits[row['path']][1]['new']
        assert expected == json.loads(after), 'DAG/non-M2/other field changed'
        # Independently reconstruct exact byte lines for the two JSON operations.
        removed_token = (json.dumps(removed, ensure_ascii=False) + ',').encode()
        old_line, = [line for line in before.splitlines(keepends=True) if line.strip() == removed_token]
        assert before.count(old_line) == 1
        rebuilt = before.replace(old_line, b'')
        old_token = json.dumps(edits[row['path']][1]['old'], ensure_ascii=False).encode()
        new_token = json.dumps(edits[row['path']][1]['new'], ensure_ascii=False).encode()
        assert rebuilt.replace(old_token, new_token) == after
    transitions.append({'path': row['path'], 'exact_edits': [e.get('id', e.get('edit_id')) for e in edits[row['path']]],
                        'before_sha256': row['before_sha256'], 'after_sha256': row['after_sha256']})

# The original recovery functions and legacy branch remain byte/text-equivalent.
main = (ROOT / 'scripts/m2_recovery_successor.py').read_text(encoding='utf-8')
candidate = (HERE / 'm2_recovery_successor.py').read_text(encoding='utf-8')
main_ast, candidate_ast = ast.parse(main), ast.parse(candidate)
old_functions = {n.name: n for n in main_ast.body if isinstance(n, ast.FunctionDef)}
new_functions = {n.name: n for n in candidate_ast.body if isinstance(n, ast.FunctionDef)}
preserved = []
for name, node in old_functions.items():
    successor = new_functions[name]
    if name == 'm0_external_route_compatibility':
        successor.body = successor.body[:1] + successor.body[3:]
    assert ast.dump(node) == ast.dump(successor), name
    preserved.append(name)

patch = ''.join(difflib.unified_diff(main.splitlines(keepends=True), candidate.splitlines(keepends=True),
                                   fromfile='a/scripts/m2_recovery_successor.py', tofile='b/scripts/m2_recovery_successor.py'))
(HERE / 'm2_recovery_successor.patch').write_text(patch, encoding='utf-8', newline='\n')

boundary_paths = ['仙逆.txt', 'data/editorial/patches.json', 'data/governance/task-receipts.tsv',
                  'data/editorial/gate.json', 'data/alignment/zh-review.tsv', 'build/zh-critical.txt',
                  'AGENTS.md', 'docs/editorial/codex-governance.md', 'data/editorial/milestones.json',
                  'scripts/novel_pipeline.py', 'scripts/m2_recovery_successor.py']
boundaries = [ref(ROOT / rel) for rel in boundary_paths]
receipts = list(csv.DictReader((ROOT / 'data/governance/task-receipts.tsv').open(encoding='utf-8', newline=''), delimiter='\t'))
recovery = read(ROOT / 'data/governance/incidents/M2-RECOVERY-M0-ROUTE-SUCCESSOR-20260919.json')
m0_ids = recovery['m0_authority']['receipt_ids']
m0 = [next(row for row in receipts if row['receipt_id'] == rid) for rid in m0_ids]
assert len({row['task_id'] for row in m0}) == 3
assert m0 == recovery['registry_transition']['appended_rows']
states = {row['milestone_id']: row['state'] for row in read(ROOT / 'build/reports/milestones.json')['milestones']}
report = {'new_literary_acceptance': False, 'validated_input_locks': [ref(path) for path in locks],
          'initial_main_pipeline_observed_sha256': '8A68D1C1BB4BFCB54CCF26177B80B47204363550564B6B3BF4053045AA5C6951',
          'parallel_main_pipeline_update': 'AF88D8 matches the read-only new-ID inheritance candidate; this job supplies only the additive fingerprint patch and does not adopt its literary mappings.',
          'exact_seven_edits': transitions, 'old_recovery_functions_preserved': preserved,
          'boundaries': boundaries, 'receipt_count': len(receipts), 'm0_original_chain': m0,
          'observed_existing_build_states': states,
          'old_recovery_registry_expected': recovery['current_governance_prestate']['task_receipts'],
          'registry_current_bytes': (ROOT / 'data/governance/task-receipts.tsv').stat().st_size}
(HERE.parent / 'test-results/input-audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'exact_edits': 7, 'receipt_count': len(receipts), 'states': states,
                  'old_functions_preserved': preserved, 'new_literary_acceptance': False}, ensure_ascii=False))
