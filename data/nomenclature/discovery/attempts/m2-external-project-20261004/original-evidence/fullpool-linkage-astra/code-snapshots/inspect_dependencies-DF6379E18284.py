"""Read-only structural audit. No old research prose or English output is emitted."""
import collections
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path('.')
DRAFT = ROOT / 'build/cli-construction/root-m2-combined-20261004-m'
OLD = ROOT / 'build/cli-construction/root-m2-combined-20261004-l'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def table(path):
    return list(csv.DictReader(path.open(encoding='utf-8-sig'), delimiter='\t'))

def rel(path):
    return path.relative_to(ROOT).as_posix()

def audit():
    report = read(DRAFT / 'validation.json')
    names = table(DRAFT / 'nomenclature/name-analysis.tsv')
    items = {r['item_id']: r for r in table(DRAFT / 'nomenclature/items.tsv')}
    dossiers = table(DRAFT / 'nomenclature/dossiers.tsv')
    receipts = table(ROOT / 'data/governance/task-receipts.tsv')
    by_receipt = {r['receipt_id']: r for r in receipts}
    groups = report['external_screening']['groups']
    errors = [e for e in report['errors'] if 'name review receipt is not the inherited' in e]
    records, batches = [], {}
    for error in errors:
        line = int(error.split(':')[1])
        n = names[line - 2]
        ds = [r for r in dossiers if r['stage'] == 'M2' and r['item_id'] == n['item_id'] and r['review_receipt_id'] == n['review_receipt_id']]
        assert len(ds) == 1
        d = ds[0]; batch = d['research_batch_id']
        p = ROOT / d['dossier_path']; c = p.with_name(p.name.replace('.producer.', '.counter-review.'))
        pd, cd = read(p), read(c)
        if batch not in batches:
            batches[batch] = dict(batch_id=batch, producer_path=rel(p), producer_sha256=sha(p), counter_path=rel(c), counter_sha256=sha(c), subject_sha256=pd['subject_sha256'], producer_receipt_id=d['producer_receipt_id'], counter_receipt_id=d['review_receipt_id'], adjudication_receipt_id=d['adjudication_receipt_id'], counter_locks_producer=cd['producer_output_sha256'] == sha(p), counter_subject_matches=cd['subject_sha256'] == pd['subject_sha256'], formal_receipts_found=[k for k in (d['producer_receipt_id'], d['review_receipt_id'], d['adjudication_receipt_id']) if k in by_receipt], candidate_adjudications=[])
        pr = [r for r in pd['item_records'] if r['item_id'] == n['item_id']]
        cr = [r for r in cd['item_reviews'] if r['item_id'] == n['item_id']]
        assert len(pr) == len(cr) == 1
        # The current local anchor is sufficient for a later focused Chinese read;
        # no historical dossier body is promoted into that reading packet.
        records.append(dict(line=line, name={k:v for k,v in n.items() if k not in {'pinyin_form','recommended_strategy'}}, item={k:items[n['item_id']][k] for k in ('item_id','zh_form','kind','context_anchor','first_source_unit')}, dossier_id=d['dossier_id'], old_batch=batch, producer_has_item=True, counter_has_item=True, item_subject_matches=pr[0]['item_subject_sha256']==cr[0]['item_subject_sha256'], current_group_ids=[g['group_id'] for g in groups if n['item_id'] in g['item_ids']]))
    # Search by exact C bytes and receipt references, NOT by guessed file stem.
    # Only adjudication-named artifacts are candidates; additionally inspect all
    # registered A outputs irrespective of their filenames.
    patterns = sorted({b[k] for b in batches.values() for k in ('counter_sha256','counter_receipt_id','adjudication_receipt_id')})
    command = ['rg','-l','-F','--glob','*adjudicat*','--glob','!*.py','--glob','!*.tsv']
    for pattern in patterns: command += ['-e',pattern]
    proc = subprocess.run(command + ['data','docs','build'], cwd=ROOT, capture_output=True, encoding='utf-8')
    assert proc.returncode in (0,1), proc.stderr
    candidates = {ROOT / p for p in proc.stdout.splitlines()}
    candidates.update(ROOT / r['output_path'] for r in receipts if r['stage']=='M2' and r['role']=='adjudicator' and (r['scope_id'] in batches or r['review_of_receipt_id'] in patterns))
    for path in sorted(candidates):
        if not path.is_file(): continue
        text = path.read_text(encoding='utf-8-sig')
        try: doc = json.loads(text)
        except ValueError: doc = {}
        if not isinstance(doc,dict): doc = {}
        for b in batches.values():
            if not any(b[k] in text for k in ('counter_sha256','counter_receipt_id','adjudication_receipt_id')): continue
            b['candidate_adjudications'].append(dict(path=rel(path),sha256=sha(path),review_output_sha256=doc.get('review_output_sha256'),subject_sha256=doc.get('subject_sha256'),review_receipt_id=doc.get('review_receipt_id'),disposition=doc.get('disposition'),locks_actual_counter=doc.get('review_output_sha256')==b['counter_sha256'],subject_matches=doc.get('subject_sha256')==b['subject_sha256']))
    # Report same-stem files even when they do not mention the current chain.
    for b in batches.values():
        a=(ROOT/b['producer_path']).with_name(Path(b['producer_path']).name.replace('.producer.','.adjudication.'))
        b['same_stem_A_exists']=a.exists()
        if a.exists():
            ad=read(a)
            b['same_stem_A']={k:ad.get(k) for k in ('producer_receipt_id','review_receipt_id','review_output_sha256','subject_sha256','disposition')}
            b['same_stem_A']['path']=rel(a)
            b['same_stem_A']['sha256']=sha(a)
    claims = table(DRAFT/'nomenclature/chinese-origins.tsv')
    selected = [r for r in claims if 19252 <= int(r['claim_id'].split('-')[1]) <= 19263 or r['claim_id']=='ZHOR-019266']
    tp=[]
    for claim in selected:
        gs=[g for g in groups if claim['claim_id'] in g['required_claim_ids']]
        assert len(gs)==1
        g=gs[0]
        tp.append(dict(claim=claim,group={k:g[k] for k in ('group_id','mode','input_ids','item_ids','required_claim_ids','evidence')},item_matches=claim['item_id'] in g['item_ids']))
    relevant_group_ids={r['group']['group_id'] for r in tp}|{g['group_id'] for g in groups if g['group_id']=='M2-SCREEN-M391-0341'}
    old_report=read(OLD/'validation.json'); old_groups={g['group_id']:g for g in old_report['external_screening']['groups']}
    return dict(pipeline_sha256=sha(ROOT/'scripts/novel_pipeline.py'),draft=rel(DRAFT),errors=len(report['errors']),locks={rel(DRAFT/'nomenclature'/name):sha(DRAFT/'nomenclature'/name) for name in ('items.tsv','name-analysis.tsv','dossiers.tsv','chinese-origins.tsv','manifest.json','input-dispositions.json')},unchanged_l_to_m={name:sha(DRAFT/'nomenclature'/name)==sha(OLD/'nomenclature'/name) for name in ('name-analysis.tsv','dossiers.tsv')},relevant_groups_unchanged=all(g==old_groups[g['group_id']] for g in groups if g['group_id'] in relevant_group_ids),name_rows=records,batches=list(batches.values()),adjudication_search=dict(method='exact C SHA/receipt tokens in adjudication-named artifacts under data/docs/build plus all relevant registered M2 A output paths',candidate_paths=[rel(p) for p in sorted(candidates)]),tp_claims=tp,project_receipts=[{k:r[k] for k in ('receipt_id','role','status','output_path')} for r in receipts if r['stage']=='M2' and r['scope_id']=='PROJECT'],attachment_group=next(g for g in groups if g['group_id']=='M2-SCREEN-M391-0341'))

if __name__ == '__main__':
    import sys
    result = audit()
    if len(sys.argv) > 1:
        part = sys.argv[1]
        result = result[part] if part != 'summary' else {k:v for k,v in result.items() if k not in {'name_rows','batches','tp_claims','attachment_group'}}
        if len(sys.argv) > 2:
            result = result[int(sys.argv[2]):int(sys.argv[3])]
    print(json.dumps(result,ensure_ascii=False,separators=(',',':')))
