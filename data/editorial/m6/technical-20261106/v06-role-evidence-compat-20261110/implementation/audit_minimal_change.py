"""Standard-library source audit only. Does not import any project module."""
import ast
import hashlib
import json
import pathlib

here=pathlib.Path(__file__).resolve().parent
base=here.parent/'title-patch-metadata-compat-20261110/combined_adjudication.py'
candidate=here/'combined_adjudication.py'
old,new=base.read_text(),candidate.read_text()
assert (base.stat().st_size,hashlib.sha256(base.read_bytes()).hexdigest())==(38169,'ab331d708a0709ba13e19bc92bf20460a0dd60a47c791c9f6333c0bf6ec375a6')
def functions(text): return {node.name:ast.get_source_segment(text,node) for node in ast.parse(text).body if isinstance(node,ast.FunctionDef)}
a,b=functions(old),functions(new)
assert set(b)-set(a)=={'_role_group_edges'}
assert {name for name in a if a[name]!=b[name]}=={'prepare_combined_adjudication'}
assert a['_title_delta']==b['_title_delta'] and a['_title_operation']==b['_title_operation']
result={'base_bytes':base.stat().st_size,'base_sha256':hashlib.sha256(base.read_bytes()).hexdigest(),'candidate_bytes':candidate.stat().st_size,'candidate_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),'one_added_function':'_role_group_edges','one_existing_function_changed':'prepare_combined_adjudication','every_other_existing_function_exact_source_equal':True,'both_title_patch_id_sites_and_functions_unchanged':True}
(here/'MINIMAL_CHANGE_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
