"""Validate a narrow, unapplied F2 code candidate; never writes to the repository."""
import ast
import copy
import difflib
import hashlib
import itertools
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
PATH = ROOT / 'scripts/novel_pipeline.py'
raw = PATH.read_bytes()
base_sha = hashlib.sha256(raw).hexdigest().upper()
assert base_sha == 'AF88D8CD837121343A778F44CE8BDB56441D74707E378C3E7BC33DAF6C14067E', base_sha
before = raw.decode('utf-8').replace('\r\n', '\n')
changes = [
    ('unused-counter', '    precedent_decisions: Counter[str] = Counter()\n', ''),
    ('verified-count', '            precedent_decisions[row["item_id"]] += 1\n', ''),
    ('excluded-count', '        elif row["status"] == "excluded":\n            precedent_decisions[row["item_id"]] += 1\n', ''),
    ('row-quota', '        and precedent_decisions[row["item_id"]] >= 1\n', ''),
    ('diagnostic',
     'nomenclature manifest declares English naming complete but one or more items lack an approved rendering, a documented precedent disposition, or an accepted M3 Codex dossier',
     'nomenclature manifest declares English naming complete but one or more active items lack approved status, a canonical owner, exactly one approved rendering, or an accepted M3 Codex dossier'),
]
# Remove the excluded branch first, so the identical verified increment is unambiguous.
after = before
for index in [2, 0, 1, 3, 4]:
    _, old, new = changes[index]
    assert after.count(old) == 1, changes[index][0]
    after = after.replace(old, new, 1)
assert 'precedent_decisions' not in after
compile(after, str(JOB / 'unapplied-novel-pipeline.py'), 'exec')
old_ast, new_ast = ast.parse(before), ast.parse(after)
old_funcs = {n.name: n for n in old_ast.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
new_funcs = {n.name: n for n in new_ast.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
changed_funcs = [name for name in old_funcs if ast.dump(old_funcs[name]) != ast.dump(new_funcs[name])]
assert changed_funcs == ['validate_nomenclature'], changed_funcs

def expression(tree):
    return next(node.value for node in ast.walk(tree)
                if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'english_rows_complete' for t in node.targets))

old_code = compile(ast.Expression(expression(old_ast)), '<old completeness>', 'eval')
new_code = compile(ast.Expression(expression(new_ast)), '<F2 completeness>', 'eval')
results = []
for approved, owner, renderings, dossiers, precedents in itertools.product([False, True], [False, True], [0, 1, 2], [0, 1, 2], [0, 1, 2]):
    key = 'NOM-TEST'
    env = {
        'active_items': [{'item_id': key, 'research_status': 'approved' if approved else 'zh-reviewed', 'canonical_owner_id': 'TERM-TEST' if owner else ''}],
        'approved_renderings': {key: renderings}, 'accepted_english_dossiers': {key: dossiers},
        'precedent_decisions': {key: precedents},
    }
    old_result, new_result = eval(old_code, env), eval(new_code, env)
    expected = approved and owner and renderings == 1 and dossiers == 1
    assert new_result == expected
    assert old_result == (expected and precedents >= 1)
    results.append({'approved': approved, 'owner': owner, 'renderings': renderings, 'dossiers': dossiers,
                    'precedents': precedents, 'old': old_result, 'candidate': new_result})
for active in [[], [
    {'item_id': 'A', 'research_status': 'approved', 'canonical_owner_id': 'TERM-A'},
    {'item_id': 'B', 'research_status': 'approved', 'canonical_owner_id': 'TERM-B'},
]]:
    env = {'active_items': active, 'approved_renderings': {'A': 1, 'B': 1},
           'accepted_english_dossiers': {'A': 1, 'B': 0}, 'precedent_decisions': {'A': 1, 'B': 1}}
    assert eval(new_code, env) is False

patch = ''.join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                  fromfile='a/scripts/novel_pipeline.py', tofile='b/scripts/novel_pipeline.py'))
(JOB / 'pipeline-f2-candidate.patch').write_text(patch, encoding='utf-8', newline='\n')
report = {
    'status': 'candidate only; main adjudication required; no implementation',
    'base_path': 'scripts/novel_pipeline.py', 'base_sha256': base_sha,
    'earlier_read_sha256': '8A68D1C1BB4BFCB54CCF26177B80B47204363550564B6B3BF4053045AA5C6951',
    'candidate_lf_sha256': hashlib.sha256(after.encode('utf-8')).hexdigest().upper(),
    'mainline_writes': 0, 'english_table_writes': 0,
    'changed_functions': changed_funcs, 'compile': 'passed',
    'boolean_cases': len(results) + 2,
    'only_changed_boolean_case': [r for r in results if r['old'] != r['candidate']],
    'unchanged_functions': [name for name in old_funcs if name not in changed_funcs],
    'exact_replacements': [{'id': label, 'old_value': old, 'new_value': new} for label, old, new in changes],
    'limits': 'Tests exercise the actual completeness expression and compare all function ASTs. They do not certify literary sufficiency, fabricate a receipt chain, run full build, or open M3. The readable existing M3 chain remains responsible for N2 judgments; no mandatory prose slots are added.',
}
(JOB / 'technical-checks.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
assert PATH.read_bytes() == raw
print(json.dumps({k: report[k] for k in ('base_sha256', 'candidate_lf_sha256', 'changed_functions', 'compile', 'boolean_cases', 'only_changed_boolean_case', 'mainline_writes')}, ensure_ascii=False, indent=2))
