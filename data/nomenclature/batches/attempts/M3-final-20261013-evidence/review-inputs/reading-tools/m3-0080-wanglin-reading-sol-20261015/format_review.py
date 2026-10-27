"""Small generic adapter of the existing standard-C formatter.

It only transfers explicit real-C opinions, never generates recommendations.
Future C runs it inside its own task and confirms exact bytes separately.
"""
import sys
sys.dont_write_bytecode=True
import argparse,ast,hashlib,json,re
from pathlib import Path
from task_scopes import ROOT,JOB,CONFIG
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as pipeline

SOURCE=ROOT/'build/cli-construction/m3-places-reading-titles-format-sol-20261015/job-01/prepare_titles_format.py'

def digest(b):return hashlib.sha256(b).hexdigest().upper()
def encode(v):return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf8')

def actual_identity(args):
    if args.c_log:
        with Path(args.c_log).open('rb') as f: ev=json.loads(f.readline())
        assert ev['type']=='thread.started'
        assert re.fullmatch(r'[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}',ev['thread_id'])
    else:
        assert re.fullmatch(r'/root/[A-Za-z0-9_.-]+',args.native_task_id)
        ev={'type':'explicit-actual-native-identity','thread_id':args.native_task_id,
            'limit':'Supplied by executing real native C; formatter cannot independently attest the runtime.'}
    return ev

def freeze_candidate(args):
    # Invoke only after the same real C has actually inspected the candidate.
    target=Path(args.freeze_candidate).resolve();work=Path.cwd().resolve()
    assert work.is_relative_to(ROOT/'build') and target.is_relative_to(work) and target!=work
    assert not (target/'output-locks.json').exists()
    ev=actual_identity(args);cp=target/'counter-review.candidate.json';raw=cp.read_bytes()
    assert digest(raw)==args.expected_sha256.upper()
    review=json.loads(raw);assert review['counter_reviewer_task_id']==ev['thread_id']
    assert review['producer_output_sha256']==CONFIG[args.scope]['sha256']
    assert ev['thread_id'] not in {CONFIG[args.scope]['producer'],json.loads((JOB/'identity-evidence.json').read_bytes())['mechanical_task_id']}
    qa=json.loads((target/'format-qa.json').read_bytes())
    assert qa['candidate_sha256']==digest(raw) and qa['actual_C_event']['thread_id']==ev['thread_id']
    note=Path(args.confirmation).resolve();assert note.is_file() and note.stat().st_size
    note_raw=note.read_bytes()
    # The executing C supplies its exact-byte approval text. No first-person
    # reading, adoption or confirmation is synthesized by this tool.
    approval={'actual_C_identity':ev,'candidate_sha256':digest(raw),
              'actual_C_authored_confirmation':{'path':note.as_posix(),'sha256':digest(note_raw),
                  'content_utf8':note_raw.decode('utf-8-sig')},
              'limit':'Same-C exact-byte confirmation supplied at invocation; no adjudication or receipt issuance.'}
    out=target/'actual-C-confirmation.json';assert not out.exists();out.write_bytes(encode(approval))
    refs=[]
    for q in [cp,target/'format-qa.json',out]:
        b=q.read_bytes();refs.append({'path':q.as_posix(),'sha256':digest(b),'bytes':len(b)})
    (target/'output-locks.json').write_bytes(encode({'counter_reviewer_task_id':ev['thread_id'],'files':refs}))
    print(json.dumps({'candidate_sha256':digest(raw),'frozen_directory':target.as_posix(),
                      'limit':'C candidate frozen on that C explicit confirmation; not accepted.'}))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--scope',choices=CONFIG,required=True)
    mode=ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--format-existing-review')
    mode.add_argument('--freeze-candidate')
    ap.add_argument('--signed-producer')
    identity=ap.add_mutually_exclusive_group(required=True)
    identity.add_argument('--c-log')
    identity.add_argument('--native-task-id')
    ap.add_argument('--report')
    ap.add_argument('--out-dir')
    ap.add_argument('--confirmation')
    ap.add_argument('--expected-sha256')
    a=ap.parse_args();c=CONFIG[a.scope]
    if a.freeze_candidate:
        assert a.confirmation and a.expected_sha256
        freeze_candidate(a);return
    assert a.signed_producer and a.report and a.out_dir
    # Keep existing standard schema/item-set validation through its formatter.
    source=SOURCE.read_text('utf-8-sig');tree=ast.parse(source)
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='format_review')
    text=ast.get_source_segment(source,node)
    start=text.index("    ev=json.loads(");end=text.index('    src=',start)
    text=text[:start]+"    ev=actual_identity\n    assert ev['thread_id'] not in {p['producer_task_id'], mechanical_identity}, 'producer or mechanical task cannot sign as this C'\n"+text[end:]
    start=text.index('    predecessor=');end=text.index('    target.mkdir',start)
    text=text[:start]+"""    assert r.get('input_manifest_sha256')==p['input_manifest_sha256']
    assert r.get('producer_receipt_id')==next(x['reserved_receipt_id'] for x in p['reserved_receipts_only'] if x['role']=='producer')
    assert r.get('recommendation') in {'accepted','rework-required','unresolved'}
    assert r.get('status')=='completed'
    for row in r['item_reviews']:
        assert isinstance(row.get('reason'),str) and row['reason'].strip(), ('missing actual C reason',row['item_id'])
    predecessor=json.loads((JOB/args.scope/'C-format-predecessor.json').read_bytes())
    for key in ['inherited_records_asset','reserved_receipts_only_exact']:
        if key in r: assert r[key]==predecessor[key], ('prepared historical binding changed',key)
        else:r[key]=predecessor[key]
    report_path=Path(args.report).resolve()
    assert report_path.is_file() and report_path.stat().st_size
    report_bytes=report_path.read_bytes()
    r['actual_C_readable_report']={'path':report_path.as_posix(),'sha256':digest(report_bytes),'content_utf8':report_bytes.decode('utf-8-sig')}
    r.pop('preparation_limit',None)
    r['mechanical_formatting_limit']='Explicit C opinions transferred only; same real C must inspect and confirm exact candidate bytes. No receipt, adjudication or acceptance issued.'
"""+text[end:]
    # A native path is an explicitly supplied actual identity, not a preset.
    ev=actual_identity(a)
    mechanical=json.loads((JOB/'identity-evidence.json').read_bytes())['mechanical_task_id']
    def checked_producer(path):
        q=Path(path).resolve();raw=q.read_bytes();assert digest(raw)==c['sha256']
        p=json.loads(raw);assert p['producer_task_id']==c['producer']
        assert p['subject_sha256']==c['subject'] and p['input_manifest_sha256']==c['manifest']
        return p,p
    def format_target(out_dir):
        q=Path(out_dir).resolve();work=Path.cwd().resolve()
        assert work.is_relative_to(ROOT/'build') and q.is_relative_to(work) and q!=work
        assert not q.exists(), 'Use a new child directory in the executing C task workspace.'
        assert not (q/'output-locks.json').exists()
        return q
    env=dict(globals(),SUBJECT=c['subject'],MANIFEST=c['manifest'],
             actual_identity=ev,mechanical_identity=mechanical,
             checked_producer=checked_producer,format_target=format_target)
    exec(compile(text,str(SOURCE)+'::generic-two-scope-adapter','exec'),env)
    env['format_review'](a)

if __name__=='__main__':main()
