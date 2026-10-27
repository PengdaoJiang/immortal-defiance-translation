"""Append exact already-consumed interface inputs to this job's unfrozen manifest."""
from inspect_inputs import *
assert not (JOB/'handoff-locks.json').exists(), 'Frozen outputs must not be rewritten.'
lock=readj(JOB/'input-locks.json')
existing={x['path'] for x in lock['inputs']}
for x in lock['inputs']: assert sha(ROOT/x['path'])==x['sha256'], x['path']
DL='build/cli-construction/m3-four-package-adjudicators-brush-counter-20261011-dl'
paths={
 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/source-units.jsonl':'Scoped full-name and reported short-form search across all source headings; actual five candidate headings read; SU-000647 heading checked.',
 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01/build/inputs/paratext.jsonl':'Scoped name search and first two paratext records; no literary claim about all paratext.',
 DL+'/job-02/handoff-locks.json':'Frozen A identity, scope, bindings and selected output hashes; not new whole-package literary review.',
 DL+'/job-02/adjudication.md':'Read effective adoption/priority clauses and relevant place-name boundaries; no new review of 369.',
 DL+'/job-02/item-form-adjudication.tsv':'Relevant Donglin, Ranyun, Thousand Illusions, Cloud Sea rows and disposition/producer references.',
 DL+'/job-03/handoff-locks.json':'Frozen A identity, scope, D01/D04 and final output locks; not new whole-package review.',
 DL+'/job-03/adjudication.md':'Relevant AH07, AH12, D01/D04 and retained Song/Grand Diviner interfaces.',
 DL+'/job-03/delta-adjudication.json':'D01 index and operation3 accepted Great Heavenly Venerable correspondence.',
 DL+'/job-03/item-adjudication.tsv':'NOM-001269 Nine Sects and Thirteen Schools row; not all item rows reread.',
 DL+'/job-03/interface-dispositions.md':'Searched relevant shared class/Song expressions; A paragraph remains authority.',
 'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-02/producer.md':'Rows 403/406/407/436: four adopted place names; original W author retained.',
 'build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-02/use-review.md':'Related place-name actual uses only; no full use-map reread.',
 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-02/use-review.md':'Related place-name uses and limited Xunling/Yundong search; no claim of accepted extra place entries.',
 'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02/precise-delta.json':'Operation3 and selected corresponding inherited title interface; no changes to other operations.',
 'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02/producer.md':'NOM-001269 row249 and adjacent actual-use discussion; source inherited into titles AY and A.',
 'data/nomenclature/batches/attempts/M3-titles-20261007-explanation-final/adjudication.md':'Complete local A; D04 prior scope inherited without re-signing.'
}
for rel,scope in paths.items():
 p=ROOT/rel
 if rel not in existing:lock['inputs'].append({'path':rel,'sha256':sha(p),'bytes':p.stat().st_size,'consumed_scope':scope})
expected={
 DL+'/job-02/adjudication.md':'4FA65140CA996F25B771BA44551C5B224F95D1CCE9DD1A10AA73ABB421EB9A93',
 DL+'/job-03/adjudication.md':'7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6',
 'build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02/precise-delta.json':'1DE78D613E46B9AD2B5E2378BA31BCFD54615331EC2D6605BACA1B1B1A45B81A',
 'data/nomenclature/batches/attempts/M3-organizations-additions-20261011-chinese-final/adjudication.md':'9401730D18118DF5B6C1B0DFC54B86E11D112503F75D2D3E491A59A6E0D733E3',
 'data/nomenclature/batches/attempts/M3-organizations-additions-20261011-seven-final/adjudication.md':'C5D174117369B7CB958AC37AA9E7CBE105937430077322FD5E4588D4B001A427',
 'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/adjudication.md':'0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3'
}
for rel,h in expected.items():assert sha(ROOT/rel)==h,rel
def pairs(obj):
 if isinstance(obj,dict):
  if 'path' in obj and 'sha256' in obj:yield obj['path'],obj['sha256']
  for v in obj.values():yield from pairs(v)
 elif isinstance(obj,list):
  for v in obj:yield from pairs(v)
for j in ['job-02','job-03']:
 hand=readj(ROOT/DL/j/'handoff-locks.json')
 declared=dict(pairs(hand))
 for x in lock['inputs']:
  if x['path'].startswith(DL+'/'+j+'/') and not x['path'].endswith('handoff-locks.json'):
   key=x['path'] if x['path'] in declared else Path(x['path']).name
   assert key in declared,(j,key)
   assert declared[key].upper()==x['sha256'],x['path']
lock['consumption_policy']='Hashes freeze exact consumed input bytes; entry presence is not a claim of whole-file literary rereading. producer/use-review/n2-sources and consumed_scope state actual inheritance.'
(JOB/'input-locks.json').write_text(json.dumps(lock,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Bound',len(lock['inputs']),'exact inputs; frozen DL output references match.')
