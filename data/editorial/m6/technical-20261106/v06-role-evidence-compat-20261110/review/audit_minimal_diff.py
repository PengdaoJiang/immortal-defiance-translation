import ast
import hashlib
import json
import pathlib
import sys
p=sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and p and not pathlib.Path(p).exists() and not pathlib.Path(p).is_symlink()
here=pathlib.Path(__file__).resolve().parent
left=(here/'base_combined_adjudication.py').read_text(); right=(here/'candidate_combined_adjudication.py').read_text()
def definitions(raw):
    tree=ast.parse(raw)
    return {x.name:ast.get_source_segment(raw,x) for x in tree.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))}
a=definitions(left);b=definitions(right)
changed=[name for name in a if a[name]!=b.get(name)]
added=sorted(set(b)-set(a));removed=sorted(set(a)-set(b))
assert changed==['prepare_combined_adjudication'] and added==['_role_group_edges'] and not removed
assert a['_title_delta']==b['_title_delta'] and a['_title_operation']==b['_title_operation']
result={'old_function_count':len(a),'unchanged_old_function_count':sum(a[n]==b.get(n) for n in a),'changed_existing_functions':changed,'added_functions':added,'removed_functions':removed,'both_title_patch_id_function_sources_exactly_preserved':True,'base_bytes':len(left.encode()),'base_sha256':hashlib.sha256(left.encode()).hexdigest(),'candidate_bytes':len(right.encode()),'candidate_sha256':hashlib.sha256(right.encode()).hexdigest()}
(here/'DIFF_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
