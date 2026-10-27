"""Extract this place package's Chinese inputs and literal reading navigation only."""
import csv, hashlib, json, pathlib, shutil

ROOT = pathlib.Path(r'.')
JOB = pathlib.Path(__file__).resolve().parent
FIX = JOB / 'inputs'
FIX.mkdir(exist_ok=True)
locks = []
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def dump(p, d): p.write_text(json.dumps(d, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')
def copy(rel, name=None, expected=None):
    p=ROOT/rel; h=sha(p)
    if expected: assert h==expected,(rel,h)
    dst=FIX/(name or p.name)
    assert not dst.exists(),dst
    shutil.copyfile(p,dst)
    locks.append({'source_path':str(p),'source_sha256':h,'fixed_path':str(dst),'sha256':sha(dst)})
    return dst
def select_tsv(rel, name, select):
    p=ROOT/rel
    with p.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f,delimiter='\t'); fields=reader.fieldnames; rows=[x for x in reader if select(x)]
    dst=FIX/name
    assert not dst.exists()
    with dst.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields,delimiter='\t');writer.writeheader();writer.writerows(rows)
    locks.append({'source_path':str(p),'source_sha256':sha(p),'selection':name,'fixed_path':str(dst),'sha256':sha(dst),'rows':len(rows)})
    return rows

gate=readj(ROOT/'data/editorial/gate.json')
assert all(gate['editorial_decisions'][k] for k in ['full_text_alignment_completed','chinese_nomenclature_research_completed'])
for key in ['full_text_alignment_completed','chinese_nomenclature_research_completed']:
    for lk in gate['artifact_locks'][key]: assert sha(ROOT/lk['path'])==lk['sha256'],lk
copy('data/editorial/gate.json')
snap=readj(copy('data/editorial/m2-chinese-nomenclature-snapshot.json'))
assert snap['status']=='captured'
assert snap['source_critical_sha256']=='B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
assert snap['chinese_projection_sha256']=='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
copy('build/zh-critical.txt',expected=snap['source_critical_sha256'])
copy('build/manifests/paragraphs.jsonl',expected='4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD')
for p in ['source-units.jsonl','paratext.jsonl','volumes.jsonl']: copy('build/manifests/'+p)
for rel,name in [('AGENTS.md','AGENTS.md'),('docs/workflow/nomenclature-research.md','nomenclature-research.md'),('data/nomenclature/schema.md','schema.md')]:copy(rel,name)
manifest=readj(copy('data/nomenclature/manifest.json'))
items=select_tsv('data/nomenclature/items.tsv','place-items.tsv',lambda x:x['kind']=='place' and x['research_status']!='deprecated')
ids={x['item_id'] for x in items}; assert len(ids)==369
idxp=ROOT/'build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl'
assert sha(idxp)=='31DE4F3324EB534FB247B7DAB32F3F09AE9C8490D48DE76B6123B56AAB186131'
index=[json.loads(l) for l in idxp.read_text(encoding='utf-8-sig').splitlines() if l]
assert {x['item_id'] for x in index if x['current_kind']=='place'}==ids
index=[x for x in index if x['item_id'] in ids]
dump(FIX/'place-navigation.json',index)
locks.append({'source_path':str(idxp),'source_sha256':sha(idxp),'selection':'369 place items','fixed_path':str(FIX/'place-navigation.json'),'sha256':sha(FIX/'place-navigation.json')})
forms=select_tsv('data/nomenclature/forms.tsv','place-forms.tsv',lambda x:x['item_id'] in ids)
sp=ROOT/manifest['screening_evidence']['path']; assert sha(sp)==manifest['screening_evidence']['sha256']
screen=readj(sp)
groups=[g for g in screen['dispositions'] if ids.intersection(g['item_ids']) or any('item:'+i in g['input_ids'] for i in ids)]
dump(FIX/'selected-dispositions.json',{'source_critical_sha256':screen['source_critical_sha256'],'dispositions':groups})
locks.append({'source_path':str(sp),'source_sha256':sha(sp),'selection':'groups attaching package items; shared groups retain original full membership','fixed_path':str(FIX/'selected-dispositions.json'),'sha256':sha(FIX/'selected-dispositions.json')})
required={c for g in groups for c in g['required_claim_ids']}
claims=select_tsv('data/nomenclature/chinese-origins.tsv','place-chinese-origins.tsv',lambda x:x['status']=='supported' and (x['item_id'] in ids or x['claim_id'] in required))
source_ids={x['source_id'] for x in claims}
select_tsv('data/research/sources.tsv','chinese-sources.tsv',lambda x:x['source_id'] in source_ids)
select_tsv('data/nomenclature/dossiers.tsv','place-m2-dossiers.tsv',lambda x:x['item_id'] in ids and x['stage']=='M2' and x['status']!='superseded')
receipts={snap[k] for k in ['producer_receipt_id','review_receipt_id','adjudication_receipt_id']}
select_tsv('data/governance/task-receipts.tsv','m2-project-receipts.tsv',lambda x:x['receipt_id'] in receipts)
report=readj(ROOT/'build/cli-construction/root-m2-install-20261007-q/installation-result.json')
assert report['valid'] and report['formal_acceptance'] and report['snapshot_complete'] and report['chinese_projection_sha256']==snap['chinese_projection_sha256']
dump(FIX/'installation-result-extract.json',{k:report[k] for k in ['valid','formal_acceptance','snapshot_complete','chinese_projection_sha256','active_item_count','chinese_research_complete','errors','dry_run']})
locks.append({'source_path':str(ROOT/'build/cli-construction/root-m2-install-20261007-q/installation-result.json'),'source_sha256':sha(ROOT/'build/cli-construction/root-m2-install-20261007-q/installation-result.json'),'fixed_path':str(FIX/'installation-result-extract.json'),'sha256':sha(FIX/'installation-result-extract.json'),'selection':'formal installation result fields only'})
dump(JOB/'input-locks.json',{'task_id':'01a1146c-1b1a-74d2-b4c8-9b0d8c312534','identity_source':'stdout.jsonl first thread.started (host maintained)','inputs':locks})
print(json.dumps({'items':len(items),'forms':len(forms),'disposition_groups':len(groups),'required_claims':len(required),'supported_claims':len(claims)},ensure_ascii=False))
