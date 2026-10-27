"""Freeze this producer's direct inputs; no literary inference or official writes."""
import csv, hashlib, json, pathlib, shutil, stat

ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent
OUT = JOB / 'build/inputs'
OUT.mkdir(parents=True, exist_ok=True)
locks = []
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def record(src, dst, selection='byte-copy'):
    locks.append(dict(source_path=str(src), source_sha256=digest(src), path=str(dst.relative_to(JOB)), sha256=digest(dst), selection=selection))
    dst.chmod(stat.S_IREAD)
def copy(rel, name=None):
    src=ROOT/rel; dst=OUT/(name or src.name)
    if dst.exists(): raise RuntimeError(f'Already pinned: {dst}')
    shutil.copyfile(src,dst); record(src,dst)
def table(rel, pred, name=None):
    src=ROOT/rel
    with src.open(encoding='utf-8-sig',newline='') as f:
        rd=csv.DictReader(f,delimiter='\t'); header=rd.fieldnames; rows=[r for r in rd if pred(r)]
    dst=OUT/(name or src.name)
    with dst.open('w',encoding='utf-8',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=header,delimiter='\t',lineterminator='\n'); wr.writeheader(); wr.writerows(rows)
    record(src,dst,'selected complete rows, original order'); return rows
with (ROOT/'data/nomenclature/items.tsv').open(encoding='utf-8-sig') as f:
    org=[r for r in csv.DictReader(f,delimiter='\t') if r['kind']=='organization' and r['research_status']!='deprecated']
ids={r['item_id'] for r in org}
assert len(ids)==211
for rel in ['AGENTS.md','docs/workflow/nomenclature-research.md','data/nomenclature/schema.md','data/editorial/gate.json','data/editorial/m2-chinese-nomenclature-snapshot.json','data/nomenclature/manifest.json','build/zh-critical.txt','build/manifests/paragraphs.jsonl','build/manifests/source-units.jsonl','build/manifests/paratext.jsonl','build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl','build/cli-construction/m3-reviewed-representation-20261007-n/job-03/source-notes.md']:
    copy(rel)
manifest=json.loads((OUT/'manifest.json').read_text(encoding='utf-8-sig'))
src=ROOT/manifest['screening_evidence']['path']
assert digest(src)==manifest['screening_evidence']['sha256']
dis=json.loads(src.read_text(encoding='utf-8-sig'))
selected=[g for g in dis['dispositions'] if ids.intersection(g.get('item_ids',[])) or any('item:'+i in g['input_ids'] for i in ids)]
dst=OUT/'selected-dispositions.json'
dst.write_text(json.dumps(dict(source_critical_sha256=dis['source_critical_sha256'],tp_source_migration=dis['tp_source_migration'],dispositions=selected),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
record(src,dst,'complete relevant disposition groups; TP migration retained; not full 3765-input census copy')
req={c for g in selected for c in g.get('required_claim_ids',[])}
table('data/nomenclature/items.tsv',lambda r:r['item_id'] in ids)
table('data/nomenclature/forms.tsv',lambda r:r['item_id'] in ids)
table('data/nomenclature/name-analysis.tsv',lambda r:r['item_id'] in ids)
origins=table('data/nomenclature/chinese-origins.tsv',lambda r:(r['item_id'] in ids and r['status']=='supported') or r['claim_id'] in req)
source_ids={r['source_id'] for r in origins}
table('data/research/sources.tsv',lambda r:r['source_id'] in source_ids)
receipts=table('data/governance/task-receipts.tsv',lambda r:r['receipt_id'] in {'RCP-20261007-4001','RCP-20261007-4002','RCP-20261007-4003'})
for r in receipts:
    assert digest(ROOT/r['output_path'])==r['output_sha256']
    copy(r['output_path'])
gate=json.loads((OUT/'gate.json').read_text(encoding='utf-8-sig'))
checked=[]
for stage in ['full_text_alignment_completed','chinese_nomenclature_research_completed']:
    assert gate['editorial_decisions'][stage]
    for x in gate['artifact_locks'][stage]:
        assert digest(ROOT/x['path'])==x['sha256'], x['path']
        checked.append(dict(stage=stage,**x))
out=dict(task_id='01a1146c-1b1a-7370-b96d-711e435754fe',date='2026-10-07',inputs=locks,verified_gate_locks=checked,scope_count=len(ids),selected_disposition_groups=len(selected),required_claim_ids=sorted(req))
(JOB/'input-locks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(scope=len(ids),inputs=len(locks),groups=len(selected),required_claims=len(req),supported_origins=len(origins)),ensure_ascii=False))
