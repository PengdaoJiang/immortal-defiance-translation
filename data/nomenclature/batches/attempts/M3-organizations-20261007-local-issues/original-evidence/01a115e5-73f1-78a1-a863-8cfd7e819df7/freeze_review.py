"""Validate and freeze only this C job. Does not create an accepted subject."""
from pathlib import Path
from datetime import datetime, timezone, timedelta
import csv, hashlib, json

JOB=Path(__file__).resolve().parent

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def dump(p, value):
    p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    assert not (JOB/'handoff-locks.json').exists(), 'Already frozen; do not rewrite'
    locks=json.loads((JOB/'input-locks.json').read_text(encoding='utf-8'))
    first=(JOB/'stdout.jsonl').open('rb').readline()
    event=json.loads(first)
    assert event==locks['identity_event']
    assert hashlib.sha256(first).hexdigest().upper()==locks['first_record_bytes_sha256']
    for r in locks['inputs']:
        p=Path(r['path'])
        assert sha(p)==r['sha256'] and p.stat().st_size==r['bytes'],str(p)
    upstream=Path('./build/cli-construction/m3-organizations-local-producer-20261007-bu/job-01')
    source_use=list(csv.DictReader((upstream/'use-coverage.tsv').open(encoding='utf-8'),delimiter='\t'))
    opinions=list(csv.DictReader((JOB/'use-opinions.tsv').open(encoding='utf-8'),delimiter='\t'))
    assert len(opinions)==len(source_use)==40
    for i,(src,opinion) in enumerate(zip(source_use,opinions),2):
        assert all(opinion[k]==v for k,v in src.items())
        assert int(opinion['producer_physical_line'])==i
        assert opinion['counter_reason']
    rework=[r for r in opinions if r['counter_recommendation']=='precise-local-rework']
    assert len(rework)==1 and rework[0]['anchor']=='SU-001195-P0003'
    delta=json.loads((upstream/'exact-delta.json').read_text(encoding='utf-8'))['changes']
    dop=list(csv.DictReader((JOB/'delta-opinions.tsv').open(encoding='utf-8',newline=''),delimiter='\t'))
    assert len(dop)==len(delta)==17
    for src,opinion in zip(delta,dop):
        assert all(str(src[k])==opinion[k] for k in ['local_change','issue','file','line','old','new'])
        assert opinion['counter_reason']
    evidence=[]
    for fn in ['source-evidence.jsonl','supplemental-source-evidence.jsonl']:
        evidence.extend(json.loads(x) for x in (JOB/fn).read_text(encoding='utf-8').splitlines())
    assert len(evidence)==len({r['paragraph_id'] for r in evidence})==202
    source_by_id={r['paragraph_id']:r for r in evidence}
    base=Path('./build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01')
    matched={}
    for line in (base/'build/inputs/paragraphs.jsonl').open(encoding='utf-8'):
        row=json.loads(line)
        if row['paragraph_id'] in source_by_id: matched[row['paragraph_id']]=row
    assert source_by_id==matched
    assert {r['anchor'] for r in opinions}<=set(source_by_id)
    assert all(token in (JOB/'counter-review.md').read_text(encoding='utf-8') for token in [event['thread_id'],locks['reviewed_producer_task_id'],'C-R1-U15','39行','202'])
    host_files={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
    artifacts=[
        'counter-review.md','handoff.md','use-opinions.tsv','delta-opinions.tsv',
        'input-locks.json','source-context.md','source-evidence.jsonl',
        'supplemental-source-context.md','supplemental-source-evidence.jsonl',
        'source-window-index.json','old-field-context.md','inherited-context.md',
        'mechanical-qa.json','review_support.py','build_review_tables.py','freeze_review.py',
        'review-qa.json',
    ]
    assert not set(artifacts)&host_files
    dump(JOB/'review-qa.json',{'task_id':event['thread_id'],'status':'completed','accepted':False,'input_hashes_rechecked':len(locks['inputs']),'exact_P_use_rows_preserved_in_C':40,'exact_P_delta_pairs_preserved_in_C':17,'unique_source_records_checked_against_locked_paragraphs':202,'source_units':len({r['source_unit_id'] for r in evidence}),'retain_use_recommendations':39,'precise_local_rework_recommendations':1,'rework_anchor':'SU-001195-P0003','limits':'This checks byte identity, references and written opinion coverage; it does not decide English meaning or acceptance.'})
    entries=[]
    for name in artifacts:
        p=JOB/name
        assert p.is_file() and p.stat().st_size>0
        entries.append({'path':name,'sha256':sha(p),'bytes':p.stat().st_size})
    manifest={
        'task_id':event['thread_id'],
        'role':'counter-reviewer',
        'stage':'M3',
        'status':'completed',
        'lifecycle':'frozen-for-eligible-distinct-adjudicator',
        'accepted':False,
        'context_policy':'isolated-context',
        'frozen_at':datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds'),
        'identity_evidence':{'source':'own host-maintained stdout.jsonl first thread.started','event':event,'first_record_bytes_sha256':locks['first_record_bytes_sha256']},
        'reviewed_producer_task_id':locks['reviewed_producer_task_id'],
        'reviewed_producer_directory':upstream.as_posix(),
        'reviewed_producer_handoff_sha256':locks['reviewed_producer_handoff_sha256'],
        'fixed_versions':locks['fixed_versions'],
        'recommendation':{'summary':'Retain all 17 exact-delta changes and R1 main name; adopt R2-R4 with stated limits; precisely rework one of 40 use rows. Not unconditional adoption of the whole P package.','finding_id':'C-R1-U15','file':'use-coverage.tsv','physical_line':15,'anchor':'SU-001195-P0003','field':'actual_english_name_or_construction','reviewed_text':'an elder of the Devouring Moon Clan','reason':'In this package the construction reads as an institutional elder title, while this local source only gives an old male clan member; distinguish from explicit elders at 1307/874.','future_bytes_not_presigned':True},
        'reading_scope':{'direct_P_producer':'complete','direct_P_delta_pairs':17,'direct_P_actual_use_rows':40,'direct_A':'complete local four-issue adjudication','prior_C':'complete counter-review.md; not all its attachments','old_P':'27 located field rows plus stated related scope/name/title/source-record context; no full 211 rereview','source_paragraphs_directly_read':202,'source_units_directly_read':16,'primary_windows':172,'supplemental_window':'SU-001195-P0019 through P0048, 30 paragraphs','moon_hit_paragraphs':36,'moon_root_occurrences':48,'renxiandao_hit_paragraphs':2,'external':'No new external access or claims; inherited source records and original access responsibility retained.'},
        'inputs':locks['inputs'],
        'artifacts':entries,
        'limits':['No A or accepted signature, formal receipt, formal subject, or M3 completion claim.','No root/upstream/source/FORM/host-maintained file modifications.','F0CA inherited from locked snapshot; no full projection recomputation or uninstalled patch consumption.','No reassignment of old P/C reading or signatures; no new helper tasks.','No English novel/platform consultation, pilot/full translation, M4/TP5, publishing or pushing.','Freeze ends work; do not rewrite listed artifacts.'],
        'manifest_rule':'Manifest does not hash itself. Its actual outer SHA256 is emitted after writing.'
    }
    dump(JOB/'handoff-locks.json',manifest)
    print(json.dumps({'task_id':event['thread_id'],'frozen':True,'accepted':False,'artifact_count':len(entries),'handoff_sha256':sha(JOB/'handoff-locks.json'),'review_sha256':sha(JOB/'counter-review.md'),'recommendation':'one precise local use rework; retain 17 delta spans and 39 other use rows'},ensure_ascii=False))

if __name__=='__main__': main()
