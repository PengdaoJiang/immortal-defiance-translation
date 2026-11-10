"""Only successor source and retained evidence checks, no Git or actual replay."""
import ast
import hashlib
import json
import pathlib
import sys
p=sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and p and not pathlib.Path(p).exists() and not pathlib.Path(p).is_symlink()
here=pathlib.Path(__file__).resolve().parent
prior=here.parent
author=prior.parent/'v06-role-evidence-compat-20261110'/'r2'
def digest(raw):return hashlib.sha256(raw).hexdigest()
def funcs(raw):
    text=raw.decode()
    return {x.name:ast.get_source_segment(text,x) for x in ast.parse(text).body if isinstance(x,ast.FunctionDef)}
r1=(prior/'candidate_combined_adjudication.py').read_bytes();r2=(here/'candidate_combined_adjudication.py').read_bytes()
assert (len(r1),digest(r1))==(47533,'7c92cb3bc9ef072da339c5042b2644bcc6be68895c8a16bbe6e3dc99d9ccd8c7')
assert (len(r2),digest(r2))==(47989,'aeee98bfde3a790a4776111de7f2686fb4bc4719d1c51b89b4fb60bd5daccba7')
assert r2==(author/'combined_adjudication.py').read_bytes()
f1,f2=funcs(r1),funcs(r2)
assert set(f1)==set(f2)
changed=[n for n in f1 if f1[n]!=f2[n]]
assert changed==['_role_group_edges']
# Removing exactly the two published repairs from r2 must recover r1 bytes.
repair1="""                and HEX64.fullmatch(row['sha256']) and _same(row, pmanifest)
                and ('git_blob' not in row or (type(row['git_blob']) is str
                     and b.OID.fullmatch(row['git_blob'])
                     and row['git_blob'] == snapshot.ref(pmanifest['path']))))"""
old1="""                and HEX64.fullmatch(row['sha256']) and _same(row, pmanifest))"""
repair2="""        metadata = snapshot.git('ls-tree', '-z', row['commit'], '--', path)
        b.need(metadata == ('100644 blob ' + row['git_blob'] + '\\t' + path + '\\0').encode(), 'historical original exact Git mode type path and blob identity mismatch')
"""
assert r2.count(repair1.encode())==1 and r2.count(repair2.encode())==1
assert r2.replace(repair1.encode(),old1.encode()).replace(repair2.encode(),b'')==r1
r1pins=json.loads((prior/'PINS.json').read_bytes())
for row in r1pins['artifacts']:
    raw=(prior/row['path']).read_bytes()
    assert (len(raw),digest(raw))==(row['bytes'],row['sha256']),row['path']
evidence=json.loads((prior/'ACTUAL_SELECTION_EVIDENCE.json').read_bytes())
meta_raw=(author/'ACTUAL_HISTORICAL_METADATA.json').read_bytes()
meta=json.loads(meta_raw)
assert meta_raw==(author/'ACTUAL_HISTORICAL_METADATA_OUTPUT.txt').read_bytes()
for row in json.loads((author/'PINS.json').read_bytes())['artifacts']:
    if row['path']=='ACTUAL_HISTORICAL_METADATA.json':assert (row['bytes'],row['sha256'])==(len(meta_raw),digest(meta_raw));break
else:raise AssertionError('author metadata pin missing')
for name in ('P_input','A_input'):
    actual=meta[name]
    matches=[r for r in evidence['read_scope']['metadata_or_current_views'] if r['path']==actual['path']]
    assert len(matches)==1 and all(matches[0][k]==actual[k] for k in ('bytes','sha256'))
assert meta['ls_tree_calls']==4 and len(meta['records'])==4
historical={r['historical_descriptor']['path']:r['historical_descriptor'] for r in evidence['historical_routes']}
assert set(historical)=={r['path'] for r in meta['records']}
for index,row in enumerate(meta['records']):
    h=historical[row['path']]
    assert row['selected_index']==index
    assert row['git_arguments']==['ls-tree','-z',h['commit'],'--',h['path']]
    assert row['selected_commit']==h['commit'] and row['declared_git_blob']==row['observed_git_blob']==h['git_blob']
    assert row['mode']=='100644' and row['type']=='blob' and row['exact_nul_terminated_record_match'] is True
assert meta['two_actual_locked_manifest_optional_blob_fields_absent'] is True
assert all(meta[k]==0 for k in ('history_payload_reads','prepare_calls','QA_calls','tree_install_calls','source_reads'))
result={'reviewed_candidate_bytes':len(r2),'reviewed_candidate_sha256':digest(r2),'r1_candidate_sha256':digest(r1),'complete_two_hunks_only':True,'changed_functions':changed,'all_other_functions_including_prepare_and_both_title_functions_source_exact':True,'r1_retained_artifacts_rechecked_unchanged':len(r1pins['artifacts']),'actual_selection_scope_commit_reused':evidence['fixed_commit'],'retained_author_actual_metadata_sha256':digest(meta_raw),'retained_author_actual_metadata_bytes':len(meta_raw),'retained_author_exact_selected_metadata_records':4,'retained_author_metadata_matches_independent_r1_historical_descriptors':True,'reviewer_new_actual_metadata_queries':0,'reviewer_new_actual_prepare_calls':0,'reviewer_replayed_prior_11_test_methods':False,'reviewer_source_or_historical_payload_reads':0}
(here/'SUCCESSOR_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
