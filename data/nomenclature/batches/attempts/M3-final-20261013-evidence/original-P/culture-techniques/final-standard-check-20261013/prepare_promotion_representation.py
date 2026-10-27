"""Serialize explicitly enumerated same-P relationships; never mutate candidate tables."""
import hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent
P=OUT.parent
ROOT=OUT.parents[3]
F=P/'final-candidate-check-20261013'
M=ROOT/'build/native-construction/m3-final-combination-astra-20261013'
STD=M/'standard-packages-culture-species-v2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def jl(p):return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def j(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def rel(p):return p.relative_to(ROOT).as_posix()
def save(n,b):
 p=OUT/n
 if p.exists():assert p.read_bytes()==b,n
 else:p.write_bytes(b)
def jb(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
def ids(s):return {f'NOM-{int(n):06d}' for n in s.split()}
choices=j(F/'owner-carrier-decisions.json')
case=ids(choices['case_only_keep_items'])
lemmas={r['item_id']:r for r in choices['shared_lemma_keep']}
over=choices['preferred_head_overrides']
special={'NOM-001194','NOM-001195'}
scope={r['item_id']:r for r in jl(P/'scope-inheritance.jsonl')}
screen=M/'promotion-representation-screen-v1/exact-predicate-false-records.jsonl'
rows=[r for r in jl(screen) if r['item_id'] in scope]
assert {r['item_id'] for r in rows}==case|set(lemmas)|set(over)|special
inputs=[screen,M/'promotion-representation-screen-v1/output-locks.json',F/'output-locks.json',F/'owner-carrier-decisions.json',P/'scope-inheritance.jsonl',STD/'output-locks.json',OUT/'promotion-representation-proposal.md',Path(__file__)]
records=[]
for r in rows:
 iid=r['item_id'];o=r['promotion_projection']['owner_rows'][0]
 kind='';why='';limits='不得扩大到未列对象；正文、标题、声源、局部语义及披露限制沿完整有效P/A。'
 if iid in case:
  kind='explicit-heading-versus-running-case';why=choices['case_only_reason']
 elif iid in lemmas:
  kind='explicit-shared-lemma-and-grammatical-realization';why=lemmas[iid]['reason']
 elif iid in over:
  kind='explicit-noun-head-and-verb-constructions';why=over[iid]['reason']
 elif iid=='NOM-001194':
  kind='inherited-Chinese-full-name-and-short-form-owner';why='同一术的九生血葵术全名与血葵术短式；主译保Nine-Lives，短称只在源文短式/已确指时Blood-Sunflower Art。'
  limits='不得将Nine-Lives解释为九次复活；Sunflower为1475金瓣黑心人头种子的葵花画面而非科学定种；保法宝—神通合一、万人自献实效及传闻声源。'
 else:
  kind='inherited-Chinese-aura-label-and-recorded-owner';why='既有道古气owner承道古气息这一传承气息，英语相同；不把气/气息的一般字面相近当新合并规则。'
  limits='Daogu为专指，不拆作普通道家/古代；SU1474古神气息→道古气息自纠保or, rather；SU1564左眼推断不可倒填1566箭端干血的后来发现。'
 evidence=[{'path':rel(F/'owner-carrier-decisions.json'),'sha256':sha(F/'owner-carrier-decisions.json')}]
 if iid=='NOM-001194':
  evidence.append({'path':'data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/dispositions.tsv','locators':['115','488'],'sha256':sha(ROOT/'data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/dispositions.tsv')})
 if iid=='NOM-001195':
  for path,line in [('build/cli-construction/m3-final-natural-producers-20261007-bp/job-02/literary.md','198'),('data/nomenclature/batches/attempts/M3-other-20261007-complete/adjudication.md','43')]:
   evidence.append({'path':path,'locators':[line],'sha256':sha(ROOT/path)})
 relation={'producer_task_id':'/root/m3_p_culture_techniques','item_id':iid,'selected_rendering_id':scope[iid]['existing_rendering_id'],'canonical_owner_id':o['term_id'],'item_zh_form':r['item_zh'],'owner_zh_form':o['zh'],'owner_english_preferred':o['en_preferred'],'selected_english_form':r['selected_english_main'],'relation':kind,'literary_reason':why,'conditions_and_limits':limits,'evidence':evidence}
 records.append({'item_id':iid,'package':r['package'],'proposed_existing_carrier':'item_records[].n4_system_review.promotion_representation','before':None,'after':relation,'table_changes':[],'status':'same-P exact representation proposal; not materialized or accepted'})
assert len(records)==45
save('promotion-representation-deltas.jsonl',''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in records).encode())
save('promotion-representation-input-locks.json',jb({'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in inputs]}))
outs=[OUT/n for n in ['promotion-representation-proposal.md','promotion-representation-deltas.jsonl','promotion-representation-input-locks.json','prepare_promotion_representation.py']]
save('promotion-representation-output-locks.json',jb({'producer_task_id':'/root/m3_p_culture_techniques','status':'exact carrier proposal only; not final freeze or acceptance','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in outs]}))
print(json.dumps({'records':len(records),'packages':{g:sum(r['package']==g for r in records) for g in ['allusions','culture','other','techniques']},'output_lock_sha256':sha(OUT/'promotion-representation-output-locks.json')},ensure_ascii=False))
