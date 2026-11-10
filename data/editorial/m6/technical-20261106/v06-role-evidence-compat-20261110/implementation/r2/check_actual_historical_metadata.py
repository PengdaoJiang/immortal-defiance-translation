"""Four selected historical ls-tree records only. No actual A prepare/payload reads."""
import argparse
import json
import pathlib
import sys

parser=argparse.ArgumentParser()
parser.add_argument('--repository',required=True)
parser.add_argument('--output',required=True)
args=parser.parse_args()
repo=pathlib.Path(args.repository).resolve()
output=pathlib.Path(args.output).resolve()
assert not output.exists() and not output.is_relative_to(repo)
prefix=sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
sys.path.insert(0,str(repo/'scripts/optimized_translation'))
import mainline_bridge as b
P='data/editorial/m6/v06/read-538-553-continuation-20261110/input-locks.json'
A='data/editorial/m6/v06/adjudication-538-553-continuation-20261110/input-locks.json'
praw=(repo/P).read_bytes(); araw=(repo/A).read_bytes()
assert (len(praw),b.sha(praw))==(58076,'95d42fc212dfa68fdcbdc8a0ba4c8916c7db4173077418779bd513532df20d26')
assert (len(araw),b.sha(araw))==(29438,'1281253bbed16dab17916cce668faa2b7416149481cf3cc7d638be31aabbcd6a')
p=b.strict_json(praw); a=b.strict_json(araw)
dep=a['existing_exact_dependency_index']
assert dep['selected_current_indices']==list(range(59))
assert dep['selected_historical_indices']==list(range(4))
assert len(p['historical_selected_originals'])==4
assert 'git_blob' not in dep['locked_manifest'] and 'git_blob' not in a['authenticated_ranges_reference']['locked_manifest']
# Only the existing safe read wrapper is used, without Snapshot initialization.
snapshot=object.__new__(b.Snapshot); snapshot.repo=repo
records=[]
for index in dep['selected_historical_indices']:
    row=p['historical_selected_originals'][index]
    path=b.safe_path(row['path'])
    assert row['commit']=='340d9c4e502b9ae3a60f0f9593f50b4d82941674'
    assert b.OID.fullmatch(row['git_blob'])
    arguments=('ls-tree','-z',row['commit'],'--',path)
    metadata=snapshot.git(*arguments)
    expected=('100644 blob '+row['git_blob']+'\t'+path+'\0').encode()
    b.need(metadata==expected,'actual historical mode type path and blob mismatch')
    records.append({'selected_index':index,'git_arguments':list(arguments),'mode':'100644','type':'blob','path':path,'selected_commit':row['commit'],'declared_git_blob':row['git_blob'],'observed_git_blob':metadata.split(b'\t',1)[0].decode().split()[2],'exact_nul_terminated_record_match':True})
assert (repo/P).read_bytes()==praw and (repo/A).read_bytes()==araw
result={'scope':'Only four actual selected historical metadata records, not actual prepare','P_input':{'path':P,'bytes':len(praw),'sha256':b.sha(praw)},'A_input':{'path':A,'bytes':len(araw),'sha256':b.sha(araw)},'ls_tree_calls':4,'records':records,'two_actual_locked_manifest_optional_blob_fields_absent':True,'metadata_only':True,'history_payload_reads':0,'prepare_calls':0,'QA_calls':0,'tree_install_calls':0,'source_reads':0,'A_P_input_originals_unchanged':True}
with output.open('x') as handle: json.dump(result,handle,ensure_ascii=False,indent=2); handle.write('\n')
print(json.dumps(result,ensure_ascii=False,indent=2))
