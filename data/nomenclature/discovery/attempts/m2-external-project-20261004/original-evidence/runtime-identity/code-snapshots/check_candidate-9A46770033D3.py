"""Reviewable minimal diff and immutable input checks; writes only this job."""
import ast
import difflib
import hashlib
import json
from pathlib import Path

ROOT=Path('.')
JOB=Path(__file__).resolve().parent
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def write(name,obj):
    (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
baseline=JOB/'baseline.pipeline.py'
candidate=JOB/'candidate/scripts/novel_pipeline.py'
assert sha(baseline)=='AF88D8CD837121343A778F44CE8BDB56441D74707E378C3E7BC33DAF6C14067E'
old=baseline.read_text(encoding='utf-8'); new=candidate.read_text(encoding='utf-8')
diff=''.join(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),
    fromfile='a/scripts/novel_pipeline.py',tofile='b/scripts/novel_pipeline.py'))
(JOB/'main-to-candidate.pipeline.diff').write_text(diff,encoding='utf-8',newline='\n')
tree1,tree2=ast.parse(old),ast.parse(new)
added='_validate_m2_inherited_adjudicator_runtime'
changed='_validate_m2_external_inherited_chain'
defs1={x.name:ast.dump(x) for x in tree1.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
defs2={x.name:ast.dump(x) for x in tree2.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
assert defs2.keys()-defs1.keys()=={added}
assert {k for k in defs1 if defs1[k]!=defs2.get(k)}=={changed}
strip=lambda tree: ast.dump(ast.Module(body=[x for x in tree.body if not isinstance(x,(ast.FunctionDef,ast.ClassDef)) or x.name not in {added,changed}],type_ignores=[]))
assert strip(tree1)==strip(tree2)
checks=[]
for ref in json.loads((JOB/'input-locks.json').read_text(encoding='utf-8')):
    current=sha(ROOT/ref['path'])
    checks.append(dict(**ref,current_sha256=current,unchanged=current==ref['sha256']))
    if ref['path']!='scripts/novel_pipeline.py':
        assert current==ref['sha256'],ref['path']
tests=json.loads((JOB/'baseline-locks.json').read_text())
for relative,digest in tests.items():
    assert sha(ROOT/relative)==digest,relative
log=(JOB/'tests-final.log').read_text(encoding='utf-8')
assert 'Ran 126 tests' in log and log.rstrip().endswith('OK')
write('self-check.json',dict(baseline_sha256=sha(baseline),candidate_sha256=sha(candidate),
    added_definitions=[added],changed_definitions=[changed],unchanged_definitions=len(defs1)-1,
    other_ast_unchanged=True,added_lines=sum(x.startswith('+') and not x.startswith('+++') for x in diff.splitlines()),
    deleted_lines=sum(x.startswith('-') and not x.startswith('---') for x in diff.splitlines()),
    unchanged_original_test_modules=tests,input_checks=checks,tests_total=126,original_tests=104,new_tests=22,
    tests_final_sha256=sha(JOB/'tests-final.log'),scratch_remaining=[p.name for p in (JOB/'tmp').iterdir()]))
test=JOB/'candidate/tests/test_m2_runtime_identity.py'
(JOB/'new-tests.diff').write_text(''.join(difflib.unified_diff([],test.read_text(encoding='utf-8').splitlines(keepends=True),fromfile='/dev/null',tofile='b/tests/test_m2_runtime_identity.py')),encoding='utf-8',newline='\n')
print(json.dumps({key:sha(JOB/key) for key in ['candidate/scripts/novel_pipeline.py','candidate/tests/test_m2_runtime_identity.py','candidate/tests/run_targeted.py','main-to-candidate.pipeline.diff','runtime-witnesses.json','tests-final.log','input-locks.json','self-check.json']},indent=2))
print('AST unchanged definitions:',len(defs1)-1)
print('Production lines +',sum(x.startswith('+') and not x.startswith('+++') for x in diff.splitlines()),'-',sum(x.startswith('-') and not x.startswith('---') for x in diff.splitlines()))
