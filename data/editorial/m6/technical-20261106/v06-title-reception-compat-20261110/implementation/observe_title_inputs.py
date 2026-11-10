"""Bounded read-only observation, not final A, preparation, QA or installation."""
import hashlib
import json
import pathlib
import sys
import subprocess

D=pathlib.Path(__file__).resolve().parent;H=D.parent;R=H/'latest-main'
prefix=sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
sys.path.insert(0,str(R/'scripts/optimized_translation'))
from mainline_bridge import Snapshot,sha
import scoped_source as source
base='b05eb1c1b5a89ba8050f4757d416672b4e4f49bc'
fixed='7aa0bb65f799f4a74b5d0f109d208c74d17eb7b1'
ix=H/'pinned-source-index-v2.json';digest='9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
snap=Snapshot(R,fixed,ix,digest);initial=Snapshot(R,base,ix,digest)
observed_before=snap.git('rev-parse','HEAD').strip().decode()
p='data/editorial/m6/v06/read-522-537-continuation-20261110/'
paths=[p+'output-locks.json',p+'producer-reading.md',p+'changes.json',p+'input-locks.json',p+'title-change.json',p+'SU522P66-SU523P49-P58-successor-20261110/output-locks.json','translation/en/units/SU-000531.json','scripts/optimized_translation/combined_adjudication.py','scripts/optimized_translation/scoped_source.py','scripts/optimized_translation/mainline_bridge.py','scripts/optimized_translation/entry.py',*source.KNOWN_BASIS]
assert all(initial.ref(path)==snap.ref(path) for path in paths)
selected=source.read(snap,ix,digest,['SU-000531']);unit=selected['units'][0]
title=snap.doc(p+'title-change.json');change=title['changes'][0];target_path=change['path'];target=snap.doc(target_path);target_evidence=snap.evidence(target_path)
assert sha(snap.read(p+'title-change.json'))=='a478913e0134acfd93918f3864e8ae9e95c97e1e09d808b1f00ce82069470769'
assert sha(snap.read(p+'output-locks.json'))=='00dbf2f2e0189c4e1307992b860777eb50ff50ba68e80edc5a776df8a24be247'
assert sha(snap.read(p+'SU522P66-SU523P49-P58-successor-20261110/output-locks.json'))=='97fbcdb8d79c8de2e7f2b73f9440fa296cacc03f66e17683face95e354430deb'
for row in snap.doc(p+'output-locks.json')['outputs']:snap.verify(row)
assert change['source_unit_id']==unit['source_unit_id']=='SU-000531'
assert change['source_heading_anchor']==unit['source_unit_id']+'#heading'
assert change['source_line']==unit['source_line_start']==34238
assert change['source_title_zh']==unit['title_zh']=='妖兵'
assert change['heading_critical']==unit['heading_critical']=='第546章 妖兵'
assert change['source_anchor_sha256'].lower()==unit['source_anchor_sha256'].lower()==sha(unit['heading_critical'].encode())
assert change['source_unit_critical_sha256']==unit['critical_sha256']==target['source_critical_sha256']
assert change['base_file_bytes']==target_evidence['bytes'] and change['base_file_sha256']==target_evidence['sha256'] and change['base_git_blob']==target_evidence['git_blob']
assert change['before']==target['chapter_title_en']=='Yao Soldiers' and change['after']=='Demon Soldiers'
for name in ('before','after'):assert sha(change[name].encode())==change[name+'_utf8_sha256']
assert (R/target_path).read_bytes()==snap.read(target_path)
observed_after=snap.git('rev-parse','HEAD').strip().decode();current=Snapshot(R,observed_after,ix,digest)
assert all(current.ref(path)==snap.ref(path) for path in paths)
evidence={'format':'read-only-title-input-observation/v1','technical_code_base':base,'fixed_observation_commit':fixed,'observed_HEAD_before':observed_before,'observed_HEAD_after':observed_after,'relevant_originals_source_target_code_unchanged_across_commits':True,'relevant_git_blobs':{path:snap.ref(path) for path in paths},'title_evidence':snap.evidence(p+'title-change.json'),'original_P_root':snap.evidence(p+'output-locks.json'),'original_P_four_children_exact':snap.doc(p+'output-locks.json')['outputs'],'successor_P_root':snap.evidence(p+'SU522P66-SU523P49-P58-successor-20261110/output-locks.json'),'current_target':target_evidence,'current_before':change['before'],'P_proposed_full_after':change['after'],'authenticated_source_unit':unit,'source_index_sha256':digest,'selected_scope':['SU-000531'],'selected_source_bytes':selected['read_bytes'],'selected_paragraph_rows':len(selected['paragraphs']),'no_full_source_blob_read':not any(snap.ref(path) in snap.cache for path in source.SOURCE_FILES.values()),'initial_observation_failure':{'expected_HEAD':base,'action':'Snapshot.unchanged_head after successful bounded read','result':'Rejected: checkout advanced; prepare from current exact Git commit','actual_HEAD_at_failure':'not captured; later observed 7aa0bb65f799f4a74b5d0f109d208c74d17eb7b1','interpretation':'no PASS or final QA claim from failed freshness check; subsequent authorized fixed-scope read compares relevant identities only'},'formal_A_read':False,'formal_prepare_QA_or_install':False,'cache_prefix_never_created':not pathlib.Path(prefix).exists()}
(D/'INPUT_OBSERVATION.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'status':'PASS_BOUNDED_MECHANICAL_P_TITLE_INPUT_OBSERVATION_ONLY','source_selected_bytes':selected['read_bytes'],'source_scope':['SU-000531'],'formal_A_or_QA':False,'observed_HEAD_after':observed_after}))
