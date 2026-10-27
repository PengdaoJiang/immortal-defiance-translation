"""Bounded no-decision checks of the exact unsigned-P reuse boundary."""
import sys
sys.dont_write_bytecode=True
import ast, json
from five_scope import ROOT,JOB,spec_data,sha
from format_review import compare,SOURCE
results=[]
tree=ast.parse(SOURCE.read_text('utf8'))
assert any(isinstance(x,ast.FunctionDef) and x.name=='format_review' for x in tree.body)
for scope,spec in spec_data().items():
 try:compare(scope,ROOT/spec['prepared_producer_path'],spec['prepared_producer_sha256'])
 except AssertionError as error:
  assert str(error)=='actual signed P required',str(error)
 else:raise AssertionError('unsigned P was incorrectly treated as signed')
 p=json.loads((JOB/scope/'C-format-predecessor.json').read_bytes())
 assert p['counter_reviewer_task_id'] is None and p['recommendation'] is None and p['report'] is None
 assert all(x['reason'] is None and x['recommendation'] is None for x in p['item_reviews'])
 results.append({'scope':scope,'exact_unsigned_P_rejected_as_signed':True,'all_future_C_decisions_empty':True})
report={'checks':results,'reused_actual_C_formatter':str(SOURCE.relative_to(ROOT)),
 'source_sha256':sha(SOURCE.read_bytes()),'actual_signed_P_or_C_execution_tested':False,
 'limit':'No actual signed P has been supplied. These checks do not manufacture signature/identity/opinions or certify a future C.'}
if '--report' in sys.argv:
 assert not (JOB/'output-locks.json').exists()
 (JOB/'format-compatibility-checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8',newline='')
elif (JOB/'format-compatibility-checks.json').exists():assert json.loads((JOB/'format-compatibility-checks.json').read_bytes())==report
print('Existing-format compatibility and all five unsigned-P rejection boundaries verified.')
