import ast, json, hashlib, re
from pathlib import Path
repo=Path(__file__).resolve().parents[6]
p=repo/'data/editorial/m6/v12/volume-producer-final2-20261113/output-locks.json'
a=repo/'data/editorial/m6/v12/volume-adjudication-restart-20261113/output-locks.json'
raw=p.read_text(); root=json.loads(raw); ar=json.loads(a.read_text())
assert hashlib.sha256(raw.encode()).hexdigest()=='8e8c5ba7e25d8a9e3a650e98d61dd45525ab5b81763027be1930b427c5778fdb'
assert hashlib.sha256(a.read_bytes()).hexdigest()=='ccbb2e38cb3384c3fcd8e841c0e6f03a67fd5436db047e7fe475bb5a385eb786'
tree=ast.parse((repo/'scripts/pipeline_governance.py').read_text()); fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='_parse_dossier_subject_sha256')
ns={'json':json,'re':re,'Any':object};exec(compile(ast.Module(body=[fn],type_ignores=[]),'isolated-original-parser','exec'),ns)
assert ns[fn.name](raw,suffix='.json',expected_producer_task_id=root['producer_task_id']) is None
assert root['role']!='actual whole-volume literary producer'
assert 'actual_final_literary_adjudication' not in ar['author_confirmation']
ai=json.loads((repo/ar['input_lock']['path']).read_text())
assert len(ai['direct_P_C_inputs'])==9 and all('path' in r and 'component_id' not in r and 'role' not in r for r in ai['direct_P_C_inputs'])
assert set(ar['candidate']['components'][0]['retained_scope'])=={'target_bases_reference','construction'}
print('PASS: old governance rejection and three downstream incompatible shapes reproduced; no implementation/prepare/QA')
