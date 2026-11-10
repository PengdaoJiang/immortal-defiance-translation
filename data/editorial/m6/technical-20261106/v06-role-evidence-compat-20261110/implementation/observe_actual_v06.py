"""One actual V06 A pure in-memory reader call; never entry, QA, tree or install."""
import argparse
from collections import Counter
import copy
import hashlib
import json
import pathlib
import subprocess
import sys
from unittest import mock

parser = argparse.ArgumentParser()
parser.add_argument('--repository', required=True)
parser.add_argument('--candidate-modules', required=True)
parser.add_argument('--source-index', required=True)
parser.add_argument('--output', required=True)
args = parser.parse_args()
repo = pathlib.Path(args.repository).resolve()
modules = pathlib.Path(args.candidate_modules).resolve()
index = pathlib.Path(args.source_index).resolve()
output = pathlib.Path(args.output).resolve()
assert not output.exists() and not output.is_symlink() and not output.is_relative_to(repo)
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
sys.path[:0] = [str(modules), str(repo / 'scripts/optimized_translation')]
import mainline_bridge as b
import combined_adjudication as c
assert pathlib.Path(c.__file__).resolve() == modules / 'combined_adjudication.py'
assert pathlib.Path(b.__file__).resolve() == repo / 'scripts/optimized_translation/mainline_bridge.py'
HEAD = '28f42ddb54a393a685d18bd22b137ce43982ad97'
INDEX_SHA = c.PINNED_SOURCE_INDEX_SHA256
A = 'data/editorial/m6/v06/adjudication-538-553-continuation-20261110/'
P = 'data/editorial/m6/v06/read-538-553-continuation-20261110/'
C = 'data/editorial/m6/v06/counter-538-553-continuation-20261110/'
assert index.stat().st_size == 539241 and b.sha(index.read_bytes()) == INDEX_SHA
before = {str(path.relative_to(repo)): path.read_bytes() for prefix_path in (A, P, C) for path in (repo / prefix_path).iterdir() if path.is_file()}
assert (len(before[A+'output-locks.json']),b.sha(before[A+'output-locks.json'])) == (10296,'67ab010d3bfe652e8dcf0109b16491f3b3a6875a2eaa7d72b7c058d5e2db4b9b')
for unit in range(538,554):
    path='translation/en/units/SU-%06d.json'%unit; before[path]=(repo/path).read_bytes()
for path in ('AGENTS.md','scripts/optimized_translation/combined_adjudication.py','scripts/optimized_translation/mainline_bridge.py','scripts/optimized_translation/scoped_source.py','.git/index'):
    before[path]=(repo/path).read_bytes()

class ReadOnlySnapshot(b.Snapshot):
    def __init__(self,*args,**kwargs):
        self.git_counts=Counter(); self.paths=[]; super().__init__(*args,**kwargs)
    def git(self,*arguments):
        assert arguments[0] in {'cat-file','ls-tree','rev-parse'}, arguments
        if arguments[0]=='ls-tree': assert arguments[2]==HEAD, 'old-tree reader forbidden'
        self.git_counts[arguments[0]]+=1
        return super().git(*arguments)
    def read(self,path):
        assert path not in self.admitted, 'whole admitted source payload read forbidden'
        self.paths.append(path); return super().read(path)

snapshot=ReadOnlySnapshot(repo,HEAD,index,INDEX_SHA)
snapshot.unchanged_head()
selected={}; source_read=c.source.read

def capture_source(*args):
    result=source_read(*args); selected.update(result); return result

with mock.patch.object(c.source,'read',side_effect=capture_source) as reader, mock.patch.object(c.source,'qa',side_effect=AssertionError('QA forbidden')) as qa:
    plan,payloads=c.prepare_combined_adjudication(snapshot,A+'output-locks.json',index,INDEX_SHA)
    assert reader.call_count==1 and qa.call_count==0
assert len(plan['changes'])==10 and len(plan['components'])==1
assert Counter(row['field_kind'] for row in plan['changes'])==Counter(en=10)
assert len(plan['scope_units'])==16 and len(selected['units'])==16 and len(selected['paragraphs'])==1020
assert plan['role_ids']==['/root/continue_m6_reading/adjudicate_v06_538_553','/root/continue_m6_reading/produce_v06_538_553','/root/continue_m6_reading/review_v06_538_553']
assert not any(plan[field] for field in ('formal_installation','new_approval','native_pending_resolution','recursive_history_revalidation'))
pinput=snapshot.doc(P+'input-locks.json')
current={row['path'] for row in pinput['current_direct_inputs']}
assert len(current)==59 and current <= {row['path'] for row in plan['direct_inputs']}
assert not ({row['path'] for row in pinput['historical_selected_originals']} & set(snapshot.paths))
delta=snapshot.doc(P+'changes.json')['changes']
expected={path:copy.deepcopy(b.strict_json(before[path])) for path in plan['scope_units']}
for change in delta:
    parts=change['pointer'].split('/'); assert parts[1]=='segments' and parts[3]=='en'
    expected[change['path']]['segments'][int(parts[2])]['en']=change['after']
for path in plan['scope_units']:
    actual=b.strict_json(payloads.get(path,before[path])); assert actual==expected[path],path
for path,raw in before.items(): assert (repo/path).read_bytes()==raw,path
snapshot.unchanged_head()
assert not any(name in sys.modules for name in ('entry','git_install','novel_pipeline','scripts.novel_pipeline'))
result={
    'head':HEAD,'actual_A':snapshot.evidence(A+'output-locks.json'),
    'candidate_module_bytes':(modules/'combined_adjudication.py').stat().st_size,
    'candidate_module_sha256':b.sha((modules/'combined_adjudication.py').read_bytes()),
    'components':len(plan['components']),'roles':plan['role_ids'],
    'units':len(plan['scope_units']),'paragraphs':len(selected['paragraphs']),
    'operations':len(plan['changes']),'field_counts':dict(Counter(row['field_kind'] for row in plan['changes'])),
    'payload_file_count':len(payloads),'source_selected_bytes':selected['read_bytes'],
    'selected_current_dependency_count':59,'explicit_historical_descriptor_count':4,
    'selected_current_dependencies_in_plan':True,'historical_original_payloads_reopened':False,
    'historical_reader_routes_bound_to_selected_current_views':True,
    'exact_original_P_after_values_and_every_other_target_field_preserved':True,
    'all_P_C_A_files_16_targets_and_index_unchanged':True,
    'read_bytes':snapshot.read_bytes,'git_read_command_counts':dict(snapshot.git_counts),
    'source_read_calls':reader.call_count,'pipeline_QA_calls':qa.call_count,
    'formal_entry_called':False,'formal_prepare_pass_claimed':False,
    'tree_construction_called':False,'git_object_write_called':False,'formal_installation':False,
    'plan_persisted':False,'payloads_persisted':False,
}
with output.open('x') as handle: json.dump(result,handle,ensure_ascii=False,indent=2); handle.write('\n')
print(json.dumps(result,ensure_ascii=False,indent=2))
