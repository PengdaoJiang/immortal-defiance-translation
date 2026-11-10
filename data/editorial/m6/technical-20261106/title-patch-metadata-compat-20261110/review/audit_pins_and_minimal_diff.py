"""Read-only, stdlib-only pin/diff/source-row evidence audit, no project imports."""
import argparse
import ast
import difflib
import hashlib
import json
import pathlib
import subprocess

p = argparse.ArgumentParser()
p.add_argument('--repository', required=True)
p.add_argument('--proposal', required=True)
p.add_argument('--output', required=True)
a = p.parse_args()
r = pathlib.Path(a.repository).resolve()
c = pathlib.Path(a.proposal).resolve()
out = pathlib.Path(a.output).resolve()
assert not out.exists() and out.parent.is_dir() and not out.is_relative_to(r)
head = 'ebeb1e88a76b5088b9d53142773bc9957bde04f2'
def sha(raw): return hashlib.sha256(raw).hexdigest()
def identity(raw): return {'bytes':len(raw), 'sha256':sha(raw)}
def git(*args):
    assert args[0] in {'show','rev-parse','ls-tree'}
    return subprocess.check_output(['git','-C',str(r),*args])
def blob(path): return git('rev-parse', head+':'+path).strip().decode()
pins_raw = (c/'PINS.json').read_bytes()
assert identity(pins_raw) == {'bytes':4333,'sha256':'4d436193eb36a2b78a241582eb9be3d4afaf29575ea53b9ae04b5ee130181b77'}
pins = json.loads(pins_raw)
assert pins['head'] == head
verified_inputs = {}
for path, expected in pins['input_files'].items():
    raw = git('show', head+':'+path)
    assert identity(raw) == expected, path
    assert (r/path).read_bytes() == raw, path
    verified_inputs[path] = {**expected, 'git_blob':blob(path), 'worktree_equal_fixed':True}
verified_outputs = {}
for path, expected in pins['outputs'].items():
    assert identity((c/path).read_bytes()) == expected, path
    verified_outputs[path] = expected
original = git('show',head+':scripts/optimized_translation/combined_adjudication.py')
proposed = (c/'combined_adjudication.py').read_bytes()
old = "b.need(set(change) == required and change['pointer'] == '/chapter_title_en', 'exact observed title fields; no segment or source mutation')"
new = "b.need(required <= set(change) <= required | {'patch_ids'} and change['pointer'] == '/chapter_title_en', 'exact observed title fields; no segment or source mutation')"
addition = """    if 'patch_ids' in change:
        # SourceUnit.patch_ids is heading_record.patch_ids, not the union of
        # body paragraph patches in source-unit evidence summaries.
        for patch_ids in (change['patch_ids'], source_unit.get('patch_ids')):
            b.need(type(patch_ids) is list and all(type(value) is str and value for value in patch_ids) and len(set(patch_ids)) == len(patch_ids), 'title heading patch IDs require unique nonempty strings in a list')
        b.need(change['patch_ids'] == source_unit['patch_ids'], 'title heading patch identity mismatch')
"""
text = proposed.decode()
assert text.count(new) == text.count(addition) == 1
assert text.replace(new,old).replace(addition,'').encode() == original
expected_patch = ''.join(difflib.unified_diff(original.decode().splitlines(keepends=True),text.splitlines(keepends=True),fromfile='a/scripts/optimized_translation/combined_adjudication.py',tofile='b/scripts/optimized_translation/combined_adjudication.py')).encode()
assert expected_patch == (c/'MINIMAL.patch').read_bytes()
old_ast = ast.parse(original)
new_ast = ast.parse(proposed)
changed = []
for old_node,new_node in zip(old_ast.body,new_ast.body,strict=True):
    if ast.dump(old_node) != ast.dump(new_node):
        assert isinstance(old_node,ast.FunctionDef)
        changed.append(old_node.name)
assert changed == ['_title_delta','_title_operation']
index_path = r.parent/'pinned-source-index-v2.json'
index_raw = index_path.read_bytes()
assert identity(index_raw) == {k:pins['external_source_index'][k] for k in ('bytes','sha256')}
index = json.loads(index_raw)
unit_file = index['files']['units']
assert blob(unit_file['path']) == unit_file['git_blob'] == pins['authenticated_source_metadata']['file']['git_blob']
unit_range = unit_file['ranges']['SU-000912']
assert unit_range == pins['authenticated_source_metadata']['SU-000912_range']
with (r/unit_file['path']).open('rb') as f:
    f.seek(unit_range['offset']); unit_raw = f.read(unit_range['bytes'])
assert sha(unit_raw) == unit_range['sha256']
unit = json.loads(unit_raw)
assert unit['source_unit_id'] == 'SU-000912' and unit['patch_ids'] == []
obs = json.loads((c/'REAL_A_READER_OBSERVATION.json').read_bytes())
assert obs['head'] == head
assert {k:unit[k] for k in obs['heading_source']} == obs['heading_source']
assert obs['candidate_modules_sha256'] == sha(proposed)
assert obs['adjudication']['git_blob'] == blob(obs['adjudication']['path'])
assert obs['title_delta']['git_blob'] == blob(obs['title_delta']['path'])
assert obs['operations'] == 15 and obs['field_counts'] == {'en':13,'notes':1,'chapter_title_en':1}
assert obs['scope_units'] == 16 and obs['paragraphs'] == 908
assert obs['pipeline_qa_calls'] == 0
for key in ('formal_prepare_called','tree_construction_called','git_object_write_called','formal_installation','new_literary_approval','payloads_persisted','plan_persisted'):
    assert obs[key] is False
# Inspect source assembly AST rather than import/execute the 1.38MB pipeline.
pipeline_raw = git('show',head+':scripts/novel_pipeline.py')
pipeline_ast = ast.parse(pipeline_raw)
unit_calls = [node for node in ast.walk(pipeline_ast) if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='SourceUnit']
heading_calls = []
for node in unit_calls:
    for kw in node.keywords:
        if kw.arg == 'patch_ids' and ast.unparse(kw.value) == 'list(heading_record.patch_ids)':
            heading_calls.append(node.lineno)
assert heading_calls == [3114]
result = {
    'result':'PASS: exact pins and only the two scoped changes; heading source metadata authenticated',
    'fixed_head':head, 'observed_head':git('rev-parse','HEAD').strip().decode(),
    'fixed_scripts_tree':git('rev-parse',head+':scripts').strip().decode(),
    'observed_scripts_tree':git('rev-parse','HEAD:scripts').strip().decode(),
    'proposal_pin':identity(pins_raw), 'proposal_outputs_verified':verified_outputs,
    'fixed_and_worktree_inputs_verified':verified_inputs,
    'minimal_diff':{'functions_changed':changed,'exact_reverse_restores_original':True,'exact_unified_patch_verified':True,'all_other_AST_nodes_identical':True},
    'authenticated_heading':{'source_file':unit_file['path'],'git_blob':unit_file['git_blob'],'range':unit_range,'selected_bytes_read':len(unit_raw),'row':{k:unit[k] for k in obs['heading_source']},'SourceUnit_constructor_line':heading_calls[0]},
    'author_evidence_read':{'synthetic_tests':20,'real_A_operations':15,'field_counts':obs['field_counts'],'units':16,'paragraphs':908,'observation_replayed':False,'pin_verified':identity((c/'REAL_A_READER_OBSERVATION.json').read_bytes())},
    'project_imports':0,'formal_QA':0,'formal_prepare':0,'tree_or_install':0,
}
out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ('result','fixed_head','observed_head','minimal_diff')},ensure_ascii=False))
