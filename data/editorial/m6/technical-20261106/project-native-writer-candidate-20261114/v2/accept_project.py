"""Candidate only. Explicit real PROJECT evidence required. No heavy fallback."""
import contextlib
import io
import subprocess
import argparse
import copy
import hashlib
import json
from pathlib import Path
import re
import sys
from types import SimpleNamespace

REGISTRY='data/governance/task-receipts.tsv'
APPROVAL='data/editorial/bilingual-edit-approval.json'
GATE='data/editorial/delivery-gate.json'
SNAPSHOT='data/editorial/m6-bilingual-approved-snapshot.json'
ARCHIVE='data/editorial/history/M6-bilingual-approved.zip'
OUTPUTS=(REGISTRY,APPROVAL,GATE)
KEYS={'format','expected_head','reuse_input','receipt_candidate','approval_candidate','producer_manifest','snapshot','archive','before','subject_sha256','status_evidence_path'}

def need(ok,message):
    if not ok: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest().upper()
def document(raw):
    def unique_pairs(pairs):
        result={}
        for key,value in pairs:
            need(key not in result,'duplicate JSON key: '+key)
            result[key]=value
        return result
    def reject_constant(value):
        raise ValueError('non-finite JSON number: '+value)
    def finite_float(value):
        number=float(value)
        need(__import__('math').isfinite(number),'non-finite JSON number: '+value)
        return number
    value=json.loads(raw,object_pairs_hook=unique_pairs,parse_constant=reject_constant,parse_float=finite_float)
    need(type(value) is dict,'JSON object required')
    return value
def encode(value):return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode()
def check_request(r):
    need(set(r)==KEYS and r['format']=='m6-native-project-accept/v1','exact request schema required')
    need(bool(re.fullmatch('[0-9a-f]{40}',r['expected_head'])),'real HEAD required')
    need(bool(re.fullmatch('[A-F0-9]{64}',r['subject_sha256'])),'real uppercase subject required')
    need(type(r['before']) is list and len(r['before'])==3 and {x['path'] for x in r['before']}==set(OUTPUTS),'exact before guards required')
    for ref in [r[x] for x in ('reuse_input','receipt_candidate','approval_candidate','producer_manifest','snapshot','archive')]+r['before']:
        need(set(ref)=={'path','bytes','sha256'} and type(ref['bytes']) is int and ref['bytes']>=0 and bool(re.fullmatch('[A-F0-9]{64}',ref['sha256'])),'exact byte reference required')
    need(r['snapshot']['path']==SNAPSHOT and r['archive']['path']==ARCHIVE,'actual native frozen paths required')
    need(r['receipt_candidate']['path'] not in OUTPUTS and r['approval_candidate']['path'] not in OUTPUTS,'candidate cannot overwrite official controls')

def make_gate(old,approval_raw,snapshot_raw,archive_raw):
    need(old['editorial_decisions']['full_draft_accepted'] is True,'M5 must be accepted')
    need(old['editorial_decisions']['bilingual_edit_approved'] is False,'refuse repeated acceptance')
    need(old['editorial_decisions']['local_master_accepted'] is False,'no M7 admission')
    need(old['artifact_locks']['bilingual_edit_approved']==[],'unexpected existing M6 locks')
    out=copy.deepcopy(old)
    out['editorial_decisions']['bilingual_edit_approved']=True
    out['artifact_locks']['bilingual_edit_approved']=[{'path':p,'sha256':sha(b)} for p,b in ((APPROVAL,approval_raw),(SNAPSHOT,snapshot_raw),(ARCHIVE,archive_raw))]
    return out

def check_rows(rows,approval,manifest_sha):
    keys=('producer_receipt_id','review_receipt_id','adjudication_receipt_id')
    ids=[approval[k] for k in keys]
    need(len(rows)==3 and len(set(ids))==3 and {x['receipt_id'] for x in rows}==set(ids),'exact three real PROJECT receipts required')
    by={x['receipt_id']:x for x in rows}
    ordered=[by[i] for i in ids]
    need(len({r['task_id'] for r in ordered})==3,'three distinct actual authors required')
    for row,role in zip(ordered,('producer','counter-reviewer','adjudicator')):
        need(row['stage']=='M6' and row['scope_id']=='PROJECT' and row['role']==role,'native stage/scope/role mismatch')
    need(ordered[0]['input_sha256']==manifest_sha,'producer actual manifest hash mismatch')
    need(approval['status']=='approved','final approval status required')
    return ordered

FREEZE_COMMIT='cbd3915a49211afb695430ef3a9e68bd1eb9f1c9'
FREEZE_REFS={
 'data/editorial/m6/project-20261114/approval-subject-projection.json':'ED9425443CFCA5D8D18F8DC2329F15DFBEE1C4D7CB4D68EB8651CEB634C871F1',
 'data/editorial/m6/project-20261114/actual-freeze-input.json':'6CCD76D37F073022425596719D1AC199AD150BF750CF3ACBBDA9AC828FA4D43A',
 'data/editorial/m6/project-20261114/actual-freeze-result.json':'3E49EECB5CCA876268B6FAA3DF6942B1B19C30AEC2DE39DC136621EAB55CAA6B',
 SNAPSHOT:'4CFB85AA5A76C8BABC5CB4B79E8B001E9FC670FF87840C23D81B1187B59F6D0E',
 ARCHIVE:'4C584A967E52D7F3BADE1F1CC2CA8A9AABC3D20768B149261F7897C081DBD38A'}

def accept(p,reuse,request_path,request_sha):
    raw=Path(request_path).read_bytes();need(sha(raw)==request_sha,'request pin mismatch')
    r=document(raw);check_request(r)
    from scripts import m5_bounded_freeze as bounded
    guard=bounded.ReadGuard(p);guard.record_units()
    def git(*args):return subprocess.check_output(['git','-C',str(p.ROOT),*args])
    def head_check():need(git('rev-parse','HEAD').decode().strip()==r['expected_head'],'HEAD changed')
    head_check()
    subprocess.run(['git','-C',str(p.ROOT),'merge-base','--is-ancestor',FREEZE_COMMIT,r['expected_head']],check=True)
    # Exact observed genuine freeze, not an arbitrary caller-created JSON claim.
    for name,digest in FREEZE_REFS.items():
        need(sha(git('show',FREEZE_COMMIT+':'+name))==digest,'committed genuine freeze identity mismatch')
        guard.add(name,digest)
    locked={name:guard.add_ref(r[name]) for name in ('reuse_input','receipt_candidate','approval_candidate','producer_manifest','snapshot','archive')}
    before={ref['path']:guard.add_ref(ref) for ref in r['before']}
    evidence=guard._path(r['status_evidence_path'])
    need(r['status_evidence_path'].startswith('data/editorial/m6/project-20261114/status-attempt-') and evidence.suffix=='.json' and not evidence.exists(),'fresh dedicated status evidence path required')
    selection=document(locked['reuse_input'])
    need(selection['expected_head']==r['expected_head'],'reuse HEAD differs from request')
    frozen_selection=document(guard.add('data/editorial/m6/project-20261114/actual-freeze-input.json'))
    # Selection may advance HEAD for actual role commits, but not change the 13
    # certified receptions, source index or historical provenance authorization.
    need({k:v for k,v in selection.items() if k!='expected_head'}=={k:v for k,v in frozen_selection.items() if k!='expected_head'},'freeze evidence selection changed')
    need(selection['formal_writer_task_id']=='/root/resume_translation_work','sole formal writer')
    snapshot=document(locked['snapshot']);approval=document(locked['approval_candidate'])
    projection=document(guard.add('data/editorial/m6/project-20261114/approval-subject-projection.json'))
    need(p.governed_subject_sha256(approval)==r['subject_sha256']==p.governed_subject_sha256(projection),'frozen subject changed')
    need(snapshot['archive_sha256']==sha(locked['archive']) and snapshot['translation_snapshot_sha256']==approval['translation_snapshot_sha256'] and snapshot['source_critical_sha256']==approval['source_critical_sha256'],'frozen snapshot binding mismatch')
    need(snapshot['machine_facts'] and all(v is True for v in snapshot['machine_facts'].values()),'genuine frozen facts incomplete')
    # Pin running native code before use. The terminal status also enforces all
    # bounded helper code against selected HEAD and actual upstream evidence.
    for module in (p,reuse,bounded,p._pipeline_governance):
        name=Path(module.__file__).resolve().relative_to(Path(p.ROOT).resolve()).as_posix()
        need(guard.add(name)==git('show',r['expected_head']+':'+name),'running native helper differs from HEAD')
    gate_doc=document(before[GATE])
    for refs in gate_doc['artifact_locks'].values():
        for ref in refs:guard.add_ref(ref)
    delivery=p.validate_delivery_gate()
    need(delivery['decisions']['full_draft_accepted'] is True and delivery['artifact_locks']['verified']['full_draft_accepted'] is True,'current M5 three-lock gate invalid')
    combined,rows,registry_before=p._prepare_task_receipt_merge(guard._path(r['receipt_candidate']['path']),registry_path=p.TASK_RECEIPTS_PATH)
    check_rows(rows,approval,r['producer_manifest']['sha256'])
    need(registry_before==sha(before[REGISTRY]),'registry changed before merge')
    temporary=p._temporary_receipt_registry(combined,prefix='project-selected-')
    try:
        report=p._validate_document_receipts(rows,temporary)
        need(report['valid'],'selected real receipt outputs invalid: '+str(report.get('errors')))
        chain=p.validate_codex_artifact_receipts(approval,report,stage='M6',scope_id='PROJECT',producer_required=True,review_required=True,acceptance_required=True,subject_sha256=r['subject_sha256'])
        need(not chain['errors'] and chain['receipt_chain_accepted'],'real PROJECT chain not accepted')
        for rid in report['validated_output_receipt_ids']:
            row=report['by_id'][rid];guard.add(row['output_path'],row['output_sha256'])
    finally:temporary.unlink(missing_ok=True)
    new_gate=make_gate(gate_doc,locked['approval_candidate'],locked['snapshot'],locked['archive'])
    payloads={guard._path(REGISTRY):combined.encode('utf-8'),guard._path(APPROVAL):locked['approval_candidate'],guard._path(GATE):encode(new_gate)}
    handoff=p._prepare_install_evidence_handoff(payloads,None)
    guard.verify();head_check();need(Path(request_path).read_bytes()==raw,'request changed')
    for name in OUTPUTS:guard.files.pop(name,None)
    result={}
    def verify():
        for path,value in payloads.items():need(path.read_bytes()==value,'installed bytes differ')
        # Exactly ONE real current bounded capture/status. Never trust frozen
        # facts alone for present acceptance, never invoke generic QA/prepare.
        out=io.StringIO();err=io.StringIO()
        args=SimpleNamespace(m6_reuse_input=guard._path(r['reuse_input']['path']),m6_reuse_input_sha256=r['reuse_input']['sha256'])
        rc=None; failure=None
        try:
            with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):rc=reuse.command_status(p,args)
        except BaseException as exc:
            failure=type(exc).__name__+': '+str(exc)
            raise
        finally:
            evidence.parent.mkdir(parents=True,exist_ok=True)
            with evidence.open('x',encoding='utf-8') as handle:
                json.dump({'request_sha256':request_sha,'expected_head':r['expected_head'],'stdout':out.getvalue(),'stderr':err.getvalue(),'exit_status':rc,'exception':failure,'meaning':'Status observation only; transaction completion/rollback must be separately confirmed.'},handle,ensure_ascii=False,indent=2)
                handle.flush()
                __import__('os').fsync(handle.fileno())
        actual=document(out.getvalue())
        need(rc==0 and actual['scope']=='M6-current-bounded-reuse' and actual['milestone']['state']=='accepted' and actual['snapshot_complete'] is True and actual['approval_complete'] is True,'actual final bounded status not accepted')
        guard.verify();head_check()
        for path,value in payloads.items():need(path.read_bytes()==value,'post-validation output drift')
        result.update(actual,request_sha256=request_sha)
    with bounded.output_transaction(guard,tuple(payloads)):
        for name in OUTPUTS:need(guard._path(name).read_bytes()==before[name],'pre-install output drift')
        p._install_with_evidence_handoff(payloads,verify=verify,handoff=handoff)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',required=True,type=Path)
    parser.add_argument('--request',required=True,type=Path)
    parser.add_argument('--request-sha256',required=True)
    parser.add_argument('--writer-sha256',required=True)
    a=parser.parse_args()
    need(sha(Path(__file__).read_bytes())==a.writer_sha256,'candidate writer identity mismatch')
    sys.path.insert(0,str(a.repo.resolve()))
    from scripts import novel_pipeline as p,m6_final_reuse as reuse
    need(Path(p.ROOT).resolve()==a.repo.resolve(),'repo root mismatch')
    print(json.dumps(accept(p,reuse,a.request,a.request_sha256),ensure_ascii=False,sort_keys=True))
if __name__=='__main__':main()
