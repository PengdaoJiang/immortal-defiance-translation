"""Check actual P bytes and this bounded transaction; writes only this job."""
import copy
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from unittest import mock

import produce_carryover as helper

JOB=Path(__file__).resolve().parent
OUT=JOB/'package'
ISO=OUT/'isolated'


def put(path,value):
    helper.put(path,helper.jb(value))


def main():
    assert not (JOB/'frozen-files.json').exists()
    test=JOB/'test_m1_current_manifest_guard.py'
    copied=ISO/'tests'/test.name
    if copied.exists():
        assert copied.read_bytes()==test.read_bytes()
    else:helper.put(copied,test.read_bytes())
    p=helper.import_pipeline(ISO)
    _,_,_,_,corpus,critical=p._current_corpus_for_assembly()
    scopes=p.chinese_alignment_scopes(corpus)
    evidence=p.chinese_alignment_scope_evidence(corpus)
    batches=p.chinese_alignment_batches(corpus)
    index=helper.load(OUT/'batch-index.json')
    seen=[]
    for batch,entry in zip(batches,index,strict=True):
        assert batch['batch_id']==entry['batch_id']
        assert batch['scope_ids']==entry['scope_ids']
        mapping_path=OUT/'delivery'/entry['mapping_path']
        producer_path=OUT/'delivery'/entry['producer_path']
        assert helper.sha(mapping_path.read_bytes())==entry['mapping_sha256']
        assert helper.sha(producer_path.read_bytes())==entry['producer_sha256']
        doc=helper.load(producer_path);m=helper.load(mapping_path)
        assert (ISO/entry['producer_path']).read_bytes()==producer_path.read_bytes()
        with mock.patch.object(p,'chinese_alignment_scopes',return_value=scopes),mock.patch.object(p,'chinese_alignment_scope_evidence',return_value=evidence):
            manifest=p.chinese_alignment_batch_input_manifest(corpus,batch)
        assert p.canonical_payload_sha256(manifest)==doc['input_manifest_sha256']==entry['candidate_manifest_sha256']
        assert manifest==helper.load(OUT/'delivery'/m['candidate_29_manifest'])
        oldmanifest=helper.load(OUT/'delivery'/m['actual_formal_prestate_manifest'])
        assert p.canonical_payload_sha256(oldmanifest)==m['actual_formal_prestate_manifest_sha256']
        records={r['scope_id']:r for r in doc['scope_records']}
        assert set(records)==set(batch['scope_ids']) and len(records)==len(doc['scope_records'])
        rows={sid:{**next(s for s in scopes if s['scope_id']==sid),'review_status':r['review_status'],
                    'issue_ids':';'.join(r['issue_ids']),'notes':r['notes']} for sid,r in records.items()}
        assert p.chinese_alignment_batch_subject_sha256(batch['scope_ids'],rows)==doc['subject_sha256']
        for sid,r in records.items():
            assert p.governed_subject_sha256(rows[sid],exclude_status=False)==r['scope_subject_sha256']
        seen.extend(batch['scope_ids'])
    assert len(seen)==len(set(seen))==2093
    # Real negative input changes use a current P digest; corpus/scope payloads
    # remain unchanged. These calls require no invented C/A production chain.
    sample=index[0];batch=batches[0]
    with mock.patch.object(p,'chinese_alignment_scopes',return_value=scopes),mock.patch.object(p,'chinese_alignment_scope_evidence',return_value=evidence):
        original=p.chinese_alignment_batch_input_manifest(corpus,batch)
    actual_negative=[]
    for field in range(4):
        changed=copy.deepcopy(original);changed['locked_inputs'][field]['sha256']='F'*64
        assert p.canonical_payload_sha256(changed)!=sample['candidate_manifest_sha256']
        actual_negative.append(f"global:{original['locked_inputs'][field]['path']}")
    changed=copy.deepcopy(original);changed['scope_inputs'][0]['following_scope']['source_critical_sha256']='F'*64
    assert p.canonical_payload_sha256(changed)!=sample['candidate_manifest_sha256']
    actual_negative.append('neighbor:PT-000001 following V01')
    # Existing registry must fail the guarded assembler, before any ledger write.
    oldledger=(ISO/'data/alignment/zh-review.tsv').read_bytes()
    try:
        with mock.patch.object(p,'chinese_alignment_scopes',return_value=scopes),mock.patch.object(p,'chinese_alignment_scope_evidence',return_value=evidence):
            p.assemble_m1_alignment_ledger(corpus,output_path=ISO/'data/alignment/zh-review.tsv')
    except p.PipelineError as e:
        assembler_error=str(e)
        assert 'current M1 manifest' in assembler_error
    else:raise AssertionError('old chains unexpectedly assembled')
    assert (ISO/'data/alignment/zh-review.tsv').read_bytes()==oldledger
    raw=(OUT/'registry-with-P.unbound.tsv').read_bytes()
    transition=helper.load(OUT/'registry-transition-P-only.json')
    assert helper.restore_p_candidate(raw,transition)==(OUT/'prestate/registry.tsv').read_bytes()
    negatives=[]
    def reject(name, lines):
        data=b''.join(lines)
        updated=copy.deepcopy(transition)
        updated['after_sha256']=helper.sha(data)  # test structural guard, not just top-level digest
        try:helper.restore_p_candidate(data,updated)
        except AssertionError:negatives.append(name)
        else:raise AssertionError(name+' was accepted')
    lines=raw.splitlines(keepends=True)
    swapped=list(lines);swapped[-1],swapped[-2]=swapped[-2],swapped[-1]
    reject('append tail reorder',swapped)
    for column in range(13):
        changed=list(lines);values=changed[-1].decode('utf-8').rstrip('\r\n').split('\t')
        values[column]+='X';changed[-1]=('\t'.join(values)+'\n').encode('utf-8')
        reject(f'append column {column}',changed)
    target=transition['lifecycle_changes'][0]['line_index']
    for column in range(13):
        changed=list(lines);original=changed[target].decode('utf-8');ending=original[len(original.rstrip('\r\n')):]
        values=original.rstrip('\r\n').split('\t');values[column]+='X'
        changed[target]=('\t'.join(values)+ending).encode('utf-8')
        reject(f'lifecycle column {column}',changed)
    stale_rows=[(i,r) for i,r in enumerate(lines[1:1738],start=1)
                if r.decode('utf-8').split('\t')[10]=='stale' and r.decode('utf-8').split('\t')[3]=='M1'
                and i not in {v['line_index'] for v in transition['lifecycle_changes']}]
    assert len(stale_rows)==42
    changed=list(lines);i,line=stale_rows[0];values=line.decode('utf-8').rstrip('\r\n').split('\t');values[10]='completed'
    changed[i]=('\t'.join(values)+'\n').encode('utf-8');reject('original 42 stale resurrection',changed)
    changed=list(lines);changed.insert(1738,changed[-1]);reject('undeclared extra tail append',changed)
    test_patch=''.join(helper.difflib.unified_diff([],test.read_text(encoding='utf-8').splitlines(True),
          fromfile='/dev/null',tofile='b/tests/test_m1_current_manifest_guard.py'))
    helper.put(OUT/'guard-tests.patch',test_patch.encode('utf-8'))
    run=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s','tests','-v'],cwd=ISO,capture_output=True)
    helper.put(OUT/'test.stdout.log',run.stdout);helper.put(OUT/'test.stderr.log',run.stderr)
    put(OUT/'checks.json',{'P_payloads_read_and_verified':182,'scopes_exactly_once':2093,'subjects_manifests_output_locks':'all match',
        'candidate_critical_sha256':critical,'real_current_input_negative_cases':actual_negative,
        'guarded_old_chain_assembler_rejected':assembler_error,'old_ledger_bytes_preserved_on_failure':True,
        'registry_reversal_negative_cases':negatives,'exact_registry_reversal_sha256':helper.REGISTRY_SHA,
        'unit_tests_exit_code':run.returncode,'unit_test_log':'test.stderr.log','unit_test_fixture_identity':'synthetic temporary fixture only; no issued C/A artifacts',
        'formal_M1_acceptance':False})
    assert run.returncode==0,run.stderr.decode('utf-8',errors='replace')
    print(run.stderr.decode('utf-8',errors='replace')[-1500:],flush=True)


if __name__=='__main__':main()
