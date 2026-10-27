"""Finite read-only validation; optional one-time freeze of this job only."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
TASK = '01a11647-9138-7592-b036-506a981d0130'
FILES = [
    'producer.md', 'handoff.md', 'exact-deltas.json', 'usage-map.json',
    'source-evidence.json', 'input-manifest.json', 'identity-evidence.json',
    'technique-counter-status.json', 'extract_evidence.py', 'prepare_inputs.py',
    'build_payload.py', 'verify_and_freeze.py', 'qa-report.json',
]

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def read(name): return json.loads((JOB/name).read_text(encoding='utf-8-sig'))
def write(name, data):
    assert not (JOB/'handoff-locks.json').exists(), 'Frozen; no rewriting'
    (JOB/name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def validate():
    manifest=read('input-manifest.json')
    for item in manifest['inputs']:
        assert sha(ROOT/item['path']) == item['sha256'], ('stale input',item['path'])
        if item['expected_sha256']:
            assert item['sha256'] == item['expected_sha256'], item['path']
    identity=read('identity-evidence.json')
    line=(JOB/'stdout.jsonl').read_bytes().splitlines()[0]
    assert json.loads(line)==identity['event']
    assert hashlib.sha256(line).hexdigest().upper()==identity['line_sha256_without_line_ending']
    assert identity['event']['thread_id']==TASK
    evidence=read('source-evidence.json'); selected={r['anchor']:r for r in evidence['paragraphs']}
    assert len(selected)==len(evidence['paragraphs'])==167
    hits=[]; matched=set()
    with (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as stream:
        for line in stream:
            r=json.loads(line); a=r['paragraph_id']
            if '逆行者' in r['zh_critical']: hits.append(a)
            if a in selected:
                e=selected[a]
                assert e['text']==r['zh_critical']
                assert e['critical_sha256']==r['critical_sha256']
                assert hashlib.sha256(e['text'].encode('utf-8')).hexdigest().upper()==r['critical_sha256']
                matched.add(a)
    assert matched==set(selected)
    assert hits==evidence['literal_hit_anchors'] and len(hits)==23
    use=read('usage-map.json'); uses=use['source_uses']
    assert {r['anchor'] for r in uses}==set(hits) and len(uses)==23
    assert use['choices']=={'NOM-003004':'Counterwalker bead','NOM-003003':'Counterwalking Art','NOM-002469':'the Counterwalkers'}
    for r in uses:
        assert r['source_sha256']==selected[r['anchor']]['critical_sha256']
        assert r['zh']==selected[r['anchor']]['text']
    for c in use['local_contexts']:
        assert set(c['anchors'])<=set(selected)
    manifest_hash={r['path']:r['sha256'] for r in manifest['inputs']}
    ds=read('exact-deltas.json')['deltas']; assert len(ds)==6
    checks=[]
    for d in ds:
        p=ROOT/d['input_path']; raw=p.read_bytes(); text=raw.decode('utf-8-sig')
        assert sha(p)==d['input_sha256']==manifest_hash[d['input_path']]
        assert text.splitlines()[d['line']-1]==d['before_line']
        assert text.count(d['before'])==1
        assert d['before_line'].replace(d['before'],d['after'],1)==d['after_line']
        assert set(d['anchors'])<=set(selected)
        pos=text.index(d['before']); simulated=text[:pos]+d['after']+text[pos+len(d['before']):]
        assert simulated[:pos]==text[:pos]
        assert simulated[pos+len(d['after']):]==text[pos+len(d['before']):]
        assert p.read_bytes()==raw
        if d['delta_id']=='D2':
            old=d['before_line'].split('\t'); new=d['after_line'].split('\t')
            assert len(old)==len(new)==7
            assert all(old[i]==new[i] for i in [0,1,2,4,5])
        checks.append({'delta_id':d['delta_id'],'unique_anchor_and_exact_before':True,
                       'only_authored_span_changed_in_memory':True,'upstream_unchanged':True})
    status=read('technique-counter-status.json')
    assert status['consumed'] and sha(ROOT/status['path'])==status['sha256']
    cg=json.loads((ROOT/status['path']).read_text(encoding='utf-8-sig'))
    assert cg['frozen'] and cg['status']=='completed'
    assert cg['reviewed_handoff_sha256']=='A54706D15CFACE098A2CD5255BB5C853B21D4B34C3B6C95CCAE94210B64D50A3'
    assert len({TASK,cg['counter_task_id'],cg['reviewed_producer_task_id']})==3
    return {'checked_at':datetime.now(timezone.utc).isoformat(),'status':'finite-mechanical-checks-passed',
        'input_files_unchanged':len(manifest['inputs']),
        'matched_declared_upstream_locks':sum(r['expected_sha256'] is not None for r in manifest['inputs']),
        'identity_first_thread_started_matches':True,'source_paragraphs_verified':len(selected),
        'literal_query':'逆行者','literal_source_hits':23,'use_map_rows':23,
        'context_rules':len(use['local_contexts']),'deltas':checks,
        'technique_C':'frozen exact BZ-binding checked; R3 read before production freeze',
        'formal_pipeline_run':False,'formal_subject_signed':False,'formal_receipt_written':False,
        'C_or_A_of_this_P_performed':False,'accepted':False,
        'limits':'Mechanical identity/hash/anchor/linkage checks only. No semantic approval, no claim of whole-book negative proof, no full-package re-review.'}

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--freeze',action='store_true');parser.add_argument('--verify',action='store_true');args=parser.parse_args()
    if args.verify:
        lock=read('handoff-locks.json')
        for out in lock['outputs']:
            assert sha(ROOT/out['path'])==out['sha256'],out['path']
        for item in lock['inputs']:
            assert sha(ROOT/item['path'])==item['sha256'],item['path']
        result=validate();print(json.dumps({'verification':'passed-read-only','outputs':len(lock['outputs']),'source_paragraphs':result['source_paragraphs_verified']},ensure_ascii=False));return
    assert not (JOB/'handoff-locks.json').exists(),'Frozen'
    report=validate();write('qa-report.json',report)
    if args.freeze:
        outputs=[{'path':(JOB/n).relative_to(ROOT).as_posix(),'sha256':sha(JOB/n),'bytes':(JOB/n).stat().st_size} for n in FILES]
        lock={'artifact_type':'bounded-bilingual-producer-handoff','producer_task_id':TASK,'role':'producer','stage':'M3',
            'status':'completed','frozen':True,'accepted':False,'frozen_at':datetime.now(timezone.utc).isoformat(),
            'scope_ids':['NOM-003004','NOM-003003','NOM-002469'],
            'scope':'New bead/technique interface P; person root inherited, actual use limits retained. No full-package acceptance.',
            'identity_evidence':read('identity-evidence.json'),
            'canonical_input_manifest':{'path':(JOB/'input-manifest.json').relative_to(ROOT).as_posix(),'sha256':sha(JOB/'input-manifest.json')},
            'inputs':[{'path':r['path'],'sha256':r['sha256']} for r in read('input-manifest.json')['inputs']],
            'outputs':outputs,'payload_files':['producer.md','exact-deltas.json','usage-map.json'],
            'technique_counter':read('technique-counter-status.json'),
            'source_binding':{'critical':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0','m2_snapshot':'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA','chinese_projection_inherited':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'},
            'formal_subject_signed':False,'formal_receipt_written':False,
            'required_next':'New real distinct independent bilingual C of these exact P bytes, then eligible independent A; main task alone installs actual accepted representation and project QA.',
            'self_hash':'Not embedded; final tool output reports it. No future bytes signed.'}
        write('handoff-locks.json',lock)
        # Read-only post-write integrity check; no further mutations after freeze.
        for out in outputs: assert sha(ROOT/out['path'])==out['sha256']
        print(json.dumps({'status':'frozen-new-P-not-accepted','task_id':TASK,'handoff_sha256':sha(JOB/'handoff-locks.json'),'outputs':len(outputs),'inputs':len(lock['inputs'])},ensure_ascii=False))
    else:
        print(json.dumps({'status':report['status'],'inputs':report['input_files_unchanged'],'anchors':report['source_paragraphs_verified'],'use_rows':report['use_map_rows'],'deltas':len(report['deltas'])}))

if __name__=='__main__':main()
