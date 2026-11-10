"""Source-only r2 scope audit; no project imports or prepare calls."""
import ast
import hashlib
import json
import pathlib
here=pathlib.Path(__file__).resolve().parent
r1=here.parent/'combined_adjudication.py'; r2=here/'combined_adjudication.py'
def funcs(path):
    text=path.read_text(); return {node.name:ast.get_source_segment(text,node) for node in ast.parse(text).body if isinstance(node,ast.FunctionDef)}
a,b=funcs(r1),funcs(r2)
assert set(a)==set(b)
assert {name for name in a if a[name]!=b[name]}=={'_role_group_edges'}
assert a['prepare_combined_adjudication']==b['prepare_combined_adjudication']
assert a['_title_delta']==b['_title_delta'] and a['_title_operation']==b['_title_operation']
result={'r1':{'bytes':r1.stat().st_size,'sha256':hashlib.sha256(r1.read_bytes()).hexdigest()},'r2':{'bytes':r2.stat().st_size,'sha256':hashlib.sha256(r2.read_bytes()).hexdigest()},'only_changed_function':'_role_group_edges','function_set_unchanged':True,'prepare_entry_function_exact_source_equal':True,'all_other_functions_exact_source_equal':True,'both_title_patch_id_functions_unchanged':True}
(here/'SOURCE_DIFF_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
