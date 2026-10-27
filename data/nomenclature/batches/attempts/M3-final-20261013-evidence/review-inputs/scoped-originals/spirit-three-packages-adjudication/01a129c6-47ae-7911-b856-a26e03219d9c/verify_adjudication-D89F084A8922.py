"""Finite byte/anchor/identity checks only; --write writes QA in this job only."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT=Path('.')
JOB=Path(__file__).resolve().parent
P=ROOT/'build/cli-construction/m3-realm-counter-spirit-interfaces-20261011-du/job-02'
C=ROOT/'build/cli-construction/m3-five-ready-adjudications-spirit-counter-20261011-dz/job-06'
AID='01a129c6-47ae-7911-b856-a26e03219d9c'
PID='01a129a3-ce10-7cb3-948a-9fa53f9308f3'
CID='01a129b9-00ad-7991-bf02-e00e8fc263bb'

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def obj(p): return json.loads(p.read_text(encoding='utf-8'))

def verify():
    checks=[]
    def check(name, yes):
        checks.append({'check':name,'pass':bool(yes)})
        if not yes: raise AssertionError(name)
    check('P/C/A pairwise distinct',len({PID,CID,AID})==3)
    for folder,tid in [(P,PID),(C,CID),(JOB,AID)]:
        with (folder/'stdout.jsonl').open(encoding='utf-8') as f: first=json.loads(f.readline())
        check('first thread.started '+tid,first=={'type':'thread.started','thread_id':tid})
    for path,expected in [
        (P/'handoff-locks.json','3CDCD27A3B8BEDC83252539A268270FF0BB9C96679EB3CBA198BEE997D12573B'),
        (P/'producer.md','56E921281C930EF600960450FCD71FA2E2C5597FBF5D27823054E8DFC70A1443'),
        (P/'precise-deltas.json','2575BC22A9DADA5E0867787AE029AA49F00964F754F25EF7F174D052285375B0'),
        (C/'handoff-locks.json','53FA12C89AE8A7B7AE91900FB90924A45DBD52882945E3E2D633F017FBA8654F'),
        (C/'review.md','8E20876B413221B538E2E1C6FA5762AAC4372F11AF9914F0DFF95E57B4E3637D'),
        (C/'operation-dispositions.json','395F86EA1508B63CAF140FE2BE4CC5968F38E77726AD8135424A008B7D091E7F'),
        (ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md','0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3')]:
        check('dispatch lock '+path.relative_to(ROOT).as_posix(),sha(path)==expected)
    for folder in [P,C]:
        h=obj(folder/'handoff-locks.json')
        for r in h['outputs']:
            p=ROOT/r['path']
            check('upstream frozen output '+r['path'],sha(p)==r['sha256'] and p.stat().st_size==r['bytes'])
    c_h=obj(C/'handoff-locks.json')
    check('C output manifest',sha(ROOT/c_h['outputs_manifest']['path'])==c_h['outputs_manifest']['sha256'])
    m=obj(JOB/'input-locks.json')
    check('A direct C binding',m['immediate_C_review_sha256']==sha(C/'review.md'))
    for r in m['inputs']:
        p=ROOT/r['path']
        check('A input '+r['key'],sha(p)==r['sha256'] and p.stat().st_size==r['bytes'])
    # Existing verifier was inspected as read-only without --write; no upstream writes.
    result=subprocess.run([sys.executable,'-B',str(C/'verify_review.py')],capture_output=True,text=True,encoding='utf-8')
    check('existing C read-only verifier succeeds',result.returncode==0)
    inherited_qa=json.loads(result.stdout)
    check('existing C verifier exact coverage',inherited_qa['operations']==7 and inherited_qa['inheritance_records']==10 and inherited_qa['source_paragraphs']==642)
    index=obj(JOB/'adoption-index.json'); payload=obj(P/'precise-deltas.json'); opinions=obj(C/'operation-dispositions.json')
    check('A has exact P seven records',[x['exact_P_operation'] for x in index['operations']]==payload['operations'])
    check('C reviewed exact P seven records',[x['reviewed_operation'] for x in opinions['operations']]==payload['operations'])
    check('A has exact ten inheritances',[x['exact_P_record'] for x in index['inheritance']]==payload['same_byte_or_structural_inheritance'])
    check('no A new operations',index['new_operations']==[])
    for r in index['outside_scope_interface_locations']:
        p=ROOT/r['source_path']; line=p.read_text(encoding='utf-8').splitlines()[r['line_1based']-1]
        check('outside-scope exact location '+r['chapter_reference'],sha(p)==r['source_sha256'] and line==r['source_line_exact'] and r['exact_phrase'] in line and hashlib.sha256(line.encode()).hexdigest().upper()==r['source_line_sha256_utf8_no_eol'])
    anchors=obj(JOB/'read-anchors.json')
    rows=[json.loads(s) for s in (P/'source-windows.jsonl').read_text(encoding='utf-8').splitlines()]
    check('exact 642 reading anchors',anchors['paragraphs']==[{'paragraph_id':x['paragraph_id'],'source_line':x['source_line'],'critical_sha256':x['critical_sha256']} for x in rows] and len(rows)==len({x['paragraph_id'] for x in rows})==642)
    for name in ['adjudication.md','use-adjudication.md','reading-scope.md']:
        check('readable A artifact '+name,(JOB/name).stat().st_size>0 and AID in (JOB/name).read_text(encoding='utf-8'))
    return {'status':'passed-limited-mechanical-checks','adjudicator_task_id':AID,'check_count':len(checks),'checks':checks,'reused_C_readonly_QA':inherited_qa,'operations':7,'inheritance_records':10,'source_paragraphs':642,'limits':'Bytes, anchors, identities and exact indexed coverage only. No literary inference, official-table QA, receipt generation, future subject or milestone certification.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--write',action='store_true'); args=parser.parse_args()
    report=verify()
    if args.write:
        assert not (JOB/'handoff-locks.json').exists(), 'Already frozen'
        (JOB/'qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ['checks','reused_C_readonly_QA']},ensure_ascii=False))
