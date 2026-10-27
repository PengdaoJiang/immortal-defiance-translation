"""Project the completed readable adjudication into the existing M1 contract."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT/'build/cli-construction/resume-m1-final-thirty-producer-20261003-a/job-01'
C = ROOT/'build/cli-construction/resume-m1-final-thirty-counter-20261003-a/job-01'
PKG = P/'package'
VERSION = 'r1-source-merge-30-20261003'
CARRY = f'data/alignment/carryover/{VERSION}'
MD_PATH = f'{CARRY}/adjudication.md'
PIPELINE_SHA = 'E595B2597F182D6238DCBD3DA540C9103BD518CED93F0D488A37FCCCA046BAD3'

def load(path):
    return json.loads(path.read_bytes())

def digest(data):
    return hashlib.sha256(data).hexdigest().upper()

def sha(path):
    return digest(path.read_bytes())

def write(path, data):
    assert path.resolve().is_relative_to(JOB)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(data)

def put(path, obj):
    write(path, (json.dumps(obj, ensure_ascii=False, indent=2)+'\n').encode())

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', default='.')
    parser.add_argument('--created-at')
    args = parser.parse_args()
    out = (JOB/args.output_dir).resolve()
    assert out.is_relative_to(JOB)
    assert not (JOB/'frozen-files.json').exists(), 'This job is frozen'
    assert not (out/'delivery').exists(), 'Do not overwrite a delivery'
    audit = load(JOB/'input-audit.json')
    assert audit['state'] == 'passed-input-contract-audit'
    pi, ci = load(PKG/'batch-index.json'), load(C/'delivery-index.json')
    assert sha(C/'delivery-index.json') == '0FF41530DA6F8C6484573F0A10CF47BC4194362F7AA097B27A117ED2C27A38B2'
    md = (JOB/'adjudication.md').read_bytes()
    md_sha = digest(md)
    write(out/'delivery'/MD_PATH, md)
    created_at = args.created_at or datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    batches, receipts, counts = [], [], Counter()
    for i, (pb, cb) in enumerate(zip(pi, ci['batches'], strict=True)):
        pd, cd = load(PKG/'delivery'/pb['producer_path']), load(C/'delivery'/cb['counter_review_path'])
        bid = pb['batch_id']
        assert sha(PKG/'delivery'/pb['producer_path']) == cd['producer_output_sha256']
        assert sha(C/'delivery'/cb['counter_review_path']) == cb['counter_review_sha256']
        assert bid == cb['batch_id'] == pd['batch_id'] == cd['batch_id']
        assert pd['subject_sha256'] == cd['subject_sha256']
        aid, prid, crid = (f'RCP-20261003-{base+i}' for base in [6000,4000,5000])
        assert cd['producer_receipt_id'] == prid
        assert cb['counter_review_receipt_id_reserved'] == crid
        scopes = []
        for ps, cs in zip(pd['scope_records'], cd['scope_reviews'], strict=True):
            assert ps['scope_id'] == cs['scope_id']
            assert ps['scope_subject_sha256'] == cs['scope_subject_sha256']
            assert ps['review_status'] == cs['recommendation'] in ['approved','unresolvable']
            # All scopes were expressly adjudicated in the readable dossier.
            scopes.append({'scope_id':ps['scope_id'], 'scope_subject_sha256':ps['scope_subject_sha256'], 'disposition':ps['review_status']})
            counts[ps['review_status']] += 1
        path = f'data/alignment/batches/{bid}.{VERSION}.adjudication.json'
        doc = {'schema_version':1, 'dossier_type':'m1-alignment-batch-adjudication', 'stage':'M1',
               'batch_id':bid, 'producer_receipt_id':prid, 'review_receipt_id':crid,
               'producer_output_sha256':cd['producer_output_sha256'], 'review_output_sha256':cb['counter_review_sha256'],
               'subject_sha256':pd['subject_sha256'], 'disposition':'accepted', 'scope_adjudications':scopes,
               'readable_adjudication':{'path':MD_PATH, 'sha256':md_sha,
                   'responsibility':'30-paragraph implementation and all 182 batches / 2093 scopes; unchanged literary findings inherited with original identities and limits'},
               'identity_binding':'host binds only this invocation thread.started; never owner or inherited environment identity',
               'formal_acceptance':False}
        put(out/'delivery'/path, doc)
        output_sha = sha(out/'delivery'/path)
        batches.append({'batch_id':bid, 'receipt_id_reserved':aid, 'output_path':path, 'output_sha256':output_sha,
                        'review_receipt_id':crid, 'review_output_sha256':cb['counter_review_sha256'], 'scope_count':len(scopes)})
        receipts.append({'receipt_id':aid, 'task_id':'', 'role':'adjudicator', 'stage':'M1', 'scope_id':bid,
                         'input_sha256':cb['counter_review_sha256'], 'output_path':path, 'output_sha256':output_sha,
                         'review_of_receipt_id':crid, 'context_policy':'full-context', 'status':'accepted', 'created_at':created_at,
                         'notes':'Unbound A template; host must bind this invocation thread.started and archive exact bytes; formal acceptance requires standard QA and stated assembly conditions.'})
    assert len(batches) == 182 and counts == {'approved':2036,'unresolvable':57}
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(receipts[0]), delimiter='\t', lineterminator='\n')
    writer.writeheader()
    writer.writerows(receipts)
    receipt_path = f'{CARRY}/adjudicator-receipts.unbound.tsv'
    receipt_bytes = stream.getvalue().encode()
    write(out/'delivery'/receipt_path, receipt_bytes)
    addition = load(C/'audit-verified/volume-plan-addition.json')
    volume = PKG/'isolated/data/editorial/translation-volume-plan.tsv'
    assert sha(volume) == addition['after']['sha256']
    assert sha(PKG/'isolated/scripts/novel_pipeline.py') == PIPELINE_SHA
    addendum = {
        'schema_version':1, 'stage':'M1', 'formal_acceptance':False,
        'disposition':'adopt both C mechanical assembly conditions; no literary rework',
        'producer_merge_file_set':{'path':(PKG/'merge-file-set.json').relative_to(ROOT).as_posix(), 'sha256':sha(PKG/'merge-file-set.json'), 'preserve_original':True},
        'append_ready_bytes':[{'path':'data/editorial/translation-volume-plan.tsv',
                              'source':volume.relative_to(ROOT).as_posix(), 'before':addition['before'], 'after':addition['after'],
                              'change':'V12 zh_characters_reference 635602 -> 635601 only; approved deletion at SU-001887-P0022'}],
        'required_code':{'path':'scripts/novel_pipeline.py', 'source':(PKG/'isolated/scripts/novel_pipeline.py').relative_to(ROOT).as_posix(), 'sha256':PIPELINE_SHA,
                         'condition':'Before formal assembler/build use these exact reviewed bytes and their already-reviewed support files; no new M0 approval'},
        'historical_main_code_observed_by_C':'1D2987A0578453B521A06812525E2A1A542F268A9EE82D823197FA08864000C6',
        'host_prepared_conditions_in_isolated_copy':True, 'formal_main_write_claimed':False,
        'readable_adjudication':{'path':MD_PATH,'sha256':md_sha}}
    addendum_path = f'{CARRY}/assembly-addendum.json'
    put(out/'delivery'/addendum_path,addendum)
    index = {'schema_version':1,'stage':'M1','role':'adjudicator','task_id':None,
             'identity_binding':'host must record this invocation thread.started; no owner or inherited identity',
             'state':'completed-A-awaiting-host-identity-binding-and-controlled-formal-assembly','formal_acceptance':False,
             'adjudication_count':182,'scope_count':2093,'scope_dispositions':dict(counts),'created_at':created_at,
             'producer_task_id':audit['identity_checks']['P']['thread_started'], 'counter_task_id':audit['identity_checks']['C']['thread_started'],
             'producer_frozen_list_sha256':sha(P/'frozen-files.json'),'counter_frozen_list_sha256':sha(C/'frozen-files.json'),
             'counter_delivery_index_sha256':sha(C/'delivery-index.json'),
             'readable_adjudication':{'path':MD_PATH,'sha256':md_sha},
             'adjudicator_receipts':{'path':receipt_path,'sha256':digest(receipt_bytes),'range':'RCP-20261003-6000..6181','task_id_unbound':True},
             'assembly_addendum':{'path':addendum_path,'sha256':sha(out/'delivery'/addendum_path)},
             'batches':batches}
    put(out/'delivery-index.json',index)
    print(json.dumps({'A_count':182,'scope_count':2093,'scope_dispositions':dict(counts),'readable_sha256':md_sha,'index_sha256':sha(out/'delivery-index.json'),'created_at':created_at},ensure_ascii=False))

if __name__ == '__main__':
    main()
