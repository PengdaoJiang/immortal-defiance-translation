"""Read-only check of this frozen C delivery; never invokes a formal writer."""
import pathlib,json,hashlib,csv,collections,ast
JOB=pathlib.Path(__file__).resolve().parent
ROOT=pathlib.Path(r'.')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def j(p):return json.loads(p.read_text(encoding='utf-8-sig'))
review=j(JOB/'counter-review.json');p=j(ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.final-20261013.producer.json')
errors=[]
def check(ok,detail):
 if not ok:errors.append(detail)
check(review['producer_output_sha256']==sha(ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.final-20261013.producer.json'),'P file hash')
check(review['subject_sha256']==p['subject_sha256'],'P subject')
check(review['reviewer_task_id']==j(JOB/'identity.json')['task_id'],'identity')
check(review['reviewer_task_id']!=review['actual_producer_task_id'],'P/C distinct')
required={}
for st in ast.parse((ROOT/'scripts/novel_pipeline.py').read_text(encoding='utf-8-sig')).body:
 if isinstance(st,ast.Assign):
  for t in st.targets:
   if isinstance(t,ast.Name) and t.id in ('M3_N2N4_REVIEW_REQUIRED_KEYS','M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS'):required[t.id]=ast.literal_eval(st.value)
check(required['M3_N2N4_REVIEW_REQUIRED_KEYS']<=review.keys(),'root schema')
items=review['item_reviews'];check(len(items)==445 and len({r['item_id'] for r in items})==445,'445 coverage')
check([(r['item_id'],r['item_subject_sha256']) for r in items]==[(r['item_id'],r['item_subject_sha256']) for r in p['item_records']],'item subject exact pairing')
for r in items:
 check(required['M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS']<=r.keys(),r['item_id']+' schema')
 check(r['recommendation'] in ('accepted','rework-required','unresolved'),r['item_id']+' recommendation')
check({r['item_id'] for r in items if r['recommendation']=='rework-required'}=={'NOM-001361','NOM-001667'},'rework scope')
with (JOB/'item-review.tsv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f,delimiter='\t'))
check([(r['item_id'],r['independent_reason'],r['recommendation']) for r in rows]==[(r['item_id'],r['independent_reason'],r['recommendation']) for r in items],'TSV equals JSON')
for r in j(JOB/'input-locks.json')['files']:
 path=ROOT/r['readable_path'];check(path.is_file() and sha(path)==r['sha256'],'input changed '+r['path'])
locks=JOB/'output-locks.json'
if locks.exists():
 for r in j(locks)['files']:
  path=JOB/r['path'];check(path.is_file() and sha(path)==r['sha256'],'output changed '+r['path'])
for r in j(JOB/'findings.json')['findings']:
 x=review['findings'][0] if r['finding_id']=='F01' else review['findings'][1]
 check(r==x,'finding duplication '+r['finding_id'])
print(json.dumps({'status':'pass' if not errors else 'fail','errors':errors,'items':len(items),'counts':dict(collections.Counter(r['recommendation'] for r in items)),'scope':'format, exact linkage and locked bytes only; not formal validator or literary acceptance'},ensure_ascii=False))
raise SystemExit(bool(errors))
