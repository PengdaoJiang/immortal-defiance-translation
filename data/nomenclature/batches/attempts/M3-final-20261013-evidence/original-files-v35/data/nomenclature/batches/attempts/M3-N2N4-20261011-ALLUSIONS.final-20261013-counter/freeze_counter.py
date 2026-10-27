import pathlib,json,hashlib,re
J=pathlib.Path(__file__).resolve().parent
R=pathlib.Path('.')
OUT=J/'output-locks.json'
if OUT.exists():raise SystemExit('Already frozen; no rewrite permitted')
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def dump(o):return json.dumps(o,ensure_ascii=False,indent=2)+'\n'
for r in json.loads((J/'input-locks.json').read_text(encoding='utf-8'))['files']:
 assert sha((R/r['path']).read_bytes())==r['sha256'],r['path']
c=json.loads((J/'counter-review.json').read_text(encoding='utf-8'))
assert c['producer_output_sha256']=='67711EDED337A9741A81C05CB1536DF44A24E10C262DF9CADC92BDF03E1C0599'
assert len(c['item_reviews'])==len({r['item_id'] for r in c['item_reviews']})==174
assert c['recommendation_summary']=={'accepted':160,'rework-required':14,'unresolved':0}
q=json.loads((J/'format-qa.json').read_text(encoding='utf-8'));assert q['passed'] and all(x['pass'] for x in q['checks'])
f=json.loads((J/'current-field-findings.json').read_text(encoding='utf-8'))
assert len(f['findings'])==14 and sum(len(x['targets']) for x in f['findings'])==17
for x in f['findings']:
 for t in x['targets']:
  v=json.loads((R/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ALLUSIONS.final-20261013.producer.json').read_text(encoding='utf-8'))
  for part in t['json_pointer'].strip('/').split('/'):v=v[int(part)] if isinstance(v,list) else v[part]
  assert v==t['exact_current_ENPR']
for name in ['review.md','reading-scope.md']:
 text=(J/name).read_text(encoding='utf-8')
 for path in re.findall(r'\]\(([^)]+)\)',text):
  if not path.startswith(('http:','https:')):assert (J/path).is_file(),path
handoff=f'''# ALLUSIONS 独立C锁稿交接

真实C：{c['reviewer_task_id']}。范围：{c['batch_id']}，174项。

完成：160项建议采用，14项局部返修，0项未决。返修涉及17条当前ENPR证据资格与所指书目，具体字段和最小范围见current-field-findings.json；174项主选及已裁用法可保留。新669 Elements、671 hybrid、3284工作读音/异读及全部当前用法均已实质处理。

准确P SHA：{c['producer_output_sha256']}。
本C counter-review.json SHA：{sha((J/'counter-review.json').read_bytes())}。
M3 subject：{c['subject_sha256']}。

入口：review.md、counter-review.json、item-opinions.md、reading-scope.md、identity.json、input-locks.json、format-qa.json。完整输入74锁与输出锁可复核；516项适用检查通过。阅读重复映射与原始逐项手写意见同时封存，非用计数替文学审理。

RCP-20261013-6014仅为预留，本C未写正式registry。6015留给另一真实A。没有A或M3接受，也没有M4/试译/全文翻译。原P和他人稿未改，未来返修字节不受本C预签。

本job交付由output-locks.json统一冻结；冻结后停止写入。
'''
(J/'handoff.md').write_text(handoff,encoding='utf-8')
excluded={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md','output-locks.json'}
files=[]
for p in sorted(J.rglob('*')):
 if not p.is_file() or p.name in excluded or '__pycache__' in p.parts:continue
 b=p.read_bytes();files.append({'path':p.relative_to(J).as_posix(),'sha256':sha(b),'bytes':len(b)})
payload={'task_id':c['reviewer_task_id'],'role':'counter-reviewer','stage':'M3','scope_id':c['batch_id'],'producer_output_sha256':c['producer_output_sha256'],'subject_sha256':c['subject_sha256'],'status':'completed independent counter-review; frozen; recommendations only; no adjudication or formal acceptance','files':files}
OUT.write_text(dump(payload),encoding='utf-8')
for r in files:assert sha((J/r['path']).read_bytes())==r['sha256']
print(dump({'output_files':len(files),'output_lock_sha256':sha(OUT.read_bytes()),'counter_review_sha256':sha((J/'counter-review.json').read_bytes()),'input_recheck':74,'status':'frozen; all delivered bytes verified'}))
