import importlib.util,json,hashlib,csv,io,sys
from pathlib import Path
import argparse
cli = argparse.ArgumentParser(description="Replay the historical independent accepted-backup check")
cli.add_argument('--backup-module', type=Path, required=True, help='Exact original next.py recorded in RESULT.json')
args = cli.parse_args()
if hashlib.sha256(args.backup_module.read_bytes()).hexdigest() != '59ce9b41f08f4cf462e91b5620144f3171d7e4bfc7cdcf814776fa9c92a04def':
    cli.error("backup module does not match the recorded historical digest")
R=Path.cwd();D=R/'data/editorial/m6/project-20261114/reception/independent-accepted-backup'
spec=importlib.util.spec_from_file_location('actual_backup', args.backup_module);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
C='fabd0bc67b5e00042d066e42b94c98fc8aaf0a12';assert m.BASE=='b8fbc3325faef25ece77fa85287712eace1bf408' and m.PREV=='private-drive-819f09fd4b4d23481a' and m.PREVSHA=='2b4d560e2515df2601a19673f47f473961e80d1ec240dc47d8a828957a61352f'
assert m.git(R,'rev-parse','HEAD').decode().strip()==C
read=lambda p,cut=C:m.project_read(R,cut,p)
sidepath='data/editorial/m6/project-20261114/status-attempt-1-20261114.json';side=json.loads(read(sidepath));reportpath='data/editorial/m6/project-20261114/reception/actual-bounded-accepted-report.json';rawreport=read(reportpath);assert rawreport==side['stdout'].encode('utf-8');assert side['exit_status']==0 and side['exception'] is None and side['stderr']==''
report=json.loads(rawreport);assert report['milestone']['state']=='accepted' and report['snapshot_complete'] is True and report['approval_complete'] is True
requestpath='data/editorial/m6/project-20261114/reception/actual-request.json';rawreq=read(requestpath);request=json.loads(rawreq);assert hashlib.sha256(rawreq).hexdigest().upper()==side['request_sha256']=='E4D52D553A0E69D7E1A67B1DFE2B8CE1F30A3095746CB4D112900A60E00E65CC'
assert request['expected_head']==side['expected_head']=='e55cace768be60bd2dbad9b6198705a13a7461b4'
writer=json.loads(read('data/editorial/m6/project-20261114/reception/actual-writer-result.json'));assert writer==dict(report,request_sha256=side['request_sha256'])
assert read(m.PROJECT_APPROVAL)==read(request['approval_candidate']['path'])
for p in [m.PROJECT_ARCHIVE,m.PROJECT_SNAPSHOT]:assert read(p)==read(p,'cbd3915a49211afb695430ef3a9e68bd1eb9f1c9')
# Exact original native merge serialization, no selected status/prepare/capture.
sys.path.insert(0,str(R));from scripts import novel_pipeline as p
old=m.git(R,'show',request['expected_head']+':'+m.PROJECT_RECEIPTS).decode();candidate=read(request['receipt_candidate']['path']).decode();oldrows=list(csv.DictReader(io.StringIO(old),delimiter='\t'));newrows=list(csv.DictReader(io.StringIO(candidate),delimiter='\t'))
expected=p._tsv_rows_text(p.TASK_RECEIPT_HEADER,oldrows+newrows).encode();assert read(m.PROJECT_RECEIPTS)==expected
oldgate=json.loads(read(m.PROJECT_GATE,request['expected_head']));gate=json.loads(read(m.PROJECT_GATE));expectedgate=json.loads(json.dumps(oldgate));expectedgate['editorial_decisions']['bilingual_edit_approved']=True;expectedgate['artifact_locks']['bilingual_edit_approved']=[{'path':path,'sha256':m.sha(read(path)).upper()} for path in (m.PROJECT_APPROVAL,m.PROJECT_SNAPSHOT,m.PROJECT_ARCHIVE)];assert gate==expectedgate
cuts={C}
for c in m.git(R,'rev-list',m.BASE+'..'+C).decode().splitlines():
 parents=m.git(R,'show','-s','--format=%P',c).decode().split();assert len(parents)==1
 if any(path in m.PROJECT_PATHS for status,path in m.changes(R,parents[0],c)):cuts.add(c)
assert cuts=={C}
def ref(path):
 raw=read(path);return {'path':path,'bytes':len(raw),'sha256':m.sha(raw)}
cut={'phase':'true-accepted','files':{path:ref(path) for path in sorted(m.PROJECT_PATHS)},'accepted_run':{'report':ref(reportpath),'receipt_registry':ref(m.PROJECT_RECEIPTS),'exit_code':0,'scope':'M6-current-bounded-reuse'}}
observed=m.project_state(lambda path:read(path),cut,m.committed_json(R,C,'data/editorial/translation-work-packages.json')['packages'],m.committed_json(R,m.BASE,m.PROJECT_GATE));assert observed['accepted'] is True
admission={'format':'reviewed-project-backup-admission/v1','base':m.BASE,'previous_drive_id':m.PREV,'previous_zip_sha256':m.PREVSHA,'head':C,'cuts':{C:cut}};f=D/'ADMISSION.json';f.write_bytes(m.js(admission));assert m.load_project_admission(f,m.sha(f.read_bytes()))==admission
for path in (m.PROJECT_RECEIPTS,*m.PROJECT_PATHS):assert (R/path).read_bytes()==read(path)
result={'cut':C,'actual_stdout_byte_exact':True,'writer_result_exact':True,'three_formal_outputs_exact':True,'snapshot_archive_unchanged':True,'PROJECT_accepted':True,'M7_accepted':gate['editorial_decisions']['local_master_accepted'],'helper_sha256':m.sha(Path(m.__file__).read_bytes()),'observed_phase':observed,'admission_bytes':f.stat().st_size,'admission_sha256':m.sha(f.read_bytes()),'new_status_capture_QA_calls':0,'backup_build_calls':0}
(D/'RESULT.json').write_bytes(m.js(result));print(json.dumps(result,indent=2))
