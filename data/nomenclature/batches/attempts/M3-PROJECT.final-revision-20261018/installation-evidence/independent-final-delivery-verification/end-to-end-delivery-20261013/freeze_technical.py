"""Freeze the actual independent technical results, not any acceptance state."""
import hashlib
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
TASK='/root/m3_final_delivery_verification_sol'


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def entry(path): return {'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path),'bytes':path.stat().st_size}


def save(path,obj):
    data=(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode('utf-8')
    if path.exists(): assert path.read_bytes()==data,path
    else: path.write_bytes(data)


def main():
    source=ROOT/'build/cli-construction/m3-m2-view-boundary-technical-20261013/job-01'
    source_lock=source/'output-locks.json'
    assert sha(source_lock)=='0067B002138A548698A7BEE253B748B9054F2F91EB05228E42F640578C2FAA8C'
    source_out=json.loads(source_lock.read_text(encoding='utf-8'))
    source_in=json.loads((source/'input-locks.json').read_text(encoding='utf-8'))
    inputs={}
    for record in source_in['files']:
        path=ROOT/record['path']; assert sha(path)==record['sha256'],path
        inputs[entry(path)['path']]=entry(path)
    for record in source_out['files']:
        path=source/record['path']; assert sha(path)==record['sha256'],path
        inputs[entry(path)['path']]=entry(path)
    inputs[entry(source_lock)['path']]=entry(source_lock)
    m2=OUT/'m2-view-technical-v1'
    for label in ('original-formal-guard','patched-formal-guard','installed-NAME-real-guard','installed-full-v4-real-guard'):
        summary=json.loads((m2/'reproduction'/(label+'-summary.json')).read_text(encoding='utf-8'))
        assert summary['valid'] and summary['error_count']==0
        readset=json.loads((m2/'reproduction'/(label+'-read-set.json')).read_text(encoding='utf-8'))
        for record in readset['dependencies']:
            if 'sha256' not in record: continue
            path=Path(record['path']); assert sha(path)==record['sha256'],path
            if not path.is_relative_to(m2): inputs[entry(path)['path']]=entry(path)
    assert (m2/'reproduction/installed-notes-rejection.json').exists()
    for name in ('continued-tests-results.json','installed-full-tests-results.json','english-fields-tests-results.json'):
        result=json.loads((m2/'reproduction'/name).read_text(encoding='utf-8'))
        assert result['failed']==0
    save(m2/'input-locks.json',{'canonical_task_id':TASK,'files':[inputs[key] for key in sorted(inputs)],
        'boundaries':'Source author locks and actual independent read inputs; local fixture stat changes are not guard reuse proofs.'})
    combined=OUT/'technical-combined-v1'
    root_combined=ROOT/'build/native-construction/root-m3-technical-combined-review-20261013'
    root_lock=root_combined/'output-locks.json'
    assert sha(root_lock)=='299530C57FA2EFD950A1B9056B9897775FA336F054A18D385FBADB5AF332E97F'
    combined_inputs={}
    for record in json.loads(root_lock.read_text(encoding='utf-8'))['files']:
        path=ROOT/record['path']; assert sha(path)==record['sha256'],path
        combined_inputs[entry(path)['path']]=entry(path)
    combined_inputs[entry(root_lock)['path']]=entry(root_lock)
    for directory,expected in [('m3-literary-carrier-compatibility-technical-20261013','1072347A3095B3A4444B5D62C0A58A06518797C53F57357EF969719A9B1A4DE3'),('m3-m2-view-boundary-technical-20261013','0067B002138A548698A7BEE253B748B9054F2F91EB05228E42F640578C2FAA8C')]:
        job=ROOT/'build/cli-construction'/directory/'job-01'
        assert sha(job/'output-locks.json')==expected
        manifest=json.loads((job/'input-locks.json').read_text(encoding='utf-8'))
        for record in manifest['files']:
            path=ROOT/record['path']; assert sha(path)==record['sha256'],path
            combined_inputs[entry(path)['path']]=entry(path)
        for record in json.loads((job/'output-locks.json').read_text(encoding='utf-8'))['files']:
            path=job/record['path']; assert sha(path)==record['sha256'],path
            combined_inputs[entry(path)['path']]=entry(path)
        combined_inputs[entry(job/'output-locks.json')['path']]=entry(job/'output-locks.json')
    assert (combined/'merge-reconstruction/scripts/novel_pipeline.py').read_bytes()==(root_combined/'candidate/scripts/novel_pipeline.py').read_bytes()
    observed=json.loads((combined/'unit-test-observation.json').read_text(encoding='utf-8'))
    assert observed['tests_run']==31 and observed['exit_code']==observed['failures']==observed['errors']==0
    merged=json.loads((combined/'reproduction/merged-current-formal-real-guard-summary.json').read_text(encoding='utf-8'))
    assert merged['valid'] and merged['error_count']==merged['accepted_m3_batches']==0
    for record in json.loads((combined/'reproduction/merged-current-formal-real-guard-read-set.json').read_text(encoding='utf-8'))['dependencies']:
        if 'sha256' not in record: continue
        path=Path(record['path']); assert sha(path)==record['sha256'],path
        if not path.is_relative_to(combined): combined_inputs[entry(path)['path']]=entry(path)
    for record in json.loads((combined/'actual-interface-input-locks.json').read_text(encoding='utf-8'))['files']:
        path=ROOT/record['path']; assert sha(path)==record['sha256'],path
        combined_inputs[entry(path)['path']]=entry(path)
    # Freeze M2 first so its exact independent result becomes a combined input.
    def freeze(directory):
        files=[]
        for path in sorted(directory.rglob('*')):
            relative=path.relative_to(directory)
            if not path.is_file() or '.git' in relative.parts or path.name in {'output-locks.json','stdout.jsonl'}: continue
            files.append(entry(path))
        save(directory/'output-locks.json',{'canonical_task_id':TASK,'status':'independent technical verification only; not installed or literary acceptance','files':files})
    freeze(m2)
    combined_inputs[entry(m2/'output-locks.json')['path']]=entry(m2/'output-locks.json')
    save(combined/'input-locks.json',{'canonical_task_id':TASK,'files':[combined_inputs[key] for key in sorted(combined_inputs)],
        'boundaries':'Exact combined/source/code/policy and actual independent read inputs; failed source host status not rewritten.'})
    freeze(combined)
    for directory in (m2,combined):
        print(directory.name,'REPORT',sha(directory/'REPORT.md'),'OUTPUT',sha(directory/'output-locks.json'),flush=True)


if __name__=='__main__': main()
