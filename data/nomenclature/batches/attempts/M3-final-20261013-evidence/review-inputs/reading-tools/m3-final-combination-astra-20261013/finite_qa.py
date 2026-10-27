"""Independent bounded read checks. Writes only its own unfrozen job report."""
from review_tools import ROOT,JOB,P,read,sha,paras
import json,re,sys,hashlib
checks=[]
def check(label,ok,detail=None):checks.append({'check':label,'pass':bool(ok),**({'detail':detail} if detail is not None else {})})
def ptr(v,s):
 for k in s.strip('/').split('/'):
  k=k.replace('~1','/').replace('~0','~');v=v[int(k)] if isinstance(v,list) else v[k]
 return v
def value(r):
 p=ROOT/r['path'];s=r['selector'];ls=p.read_text(encoding='utf-8-sig').splitlines()
 if 'line_1_based' in s:return ls[s['line_1_based']-1]
 v=json.loads(ls[s['jsonl_line_1_based']-1]) if 'jsonl_line_1_based' in s else read(p)
 return ptr(v,s['json_pointer']) if 'json_pointer' in s else v
check('dispatch P handoff',sha(P/'handoff-locks.json')=='6B628AF414CD44A384987C46CD147063337470A17D6DBE0F351B73D62B504EE4')
check('dispatch P dossier',sha(P/'producer.md')=='633345809F23D26EF53CCFBF3AE845EB0D10A7A40DC5B4A379475071F050ABD1')
identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
check('own real event',identity=={'type':'thread.started','thread_id':'01a11607-50b7-7f92-8895-d5b36e00b858'})
h=read(P/'handoff-locks.json')
for r in h['outputs']:check('P output '+r['path'],sha(ROOT/r['path'])==r['sha256'])
for r in read(P/'input-locks.json')['inputs']:check('P input intact '+r['path'],sha(ROOT/r['path'])==r['sha256'])
d=read(P/'precise-delta.json')
for i,r in enumerate(d['operations']):
 check(f'operation {i} original field',value(r)==r['old'])
 if 'line_sha256' in r['selector']:check(f'operation {i} original line hash',hashlib.sha256(r['old'].encode()).hexdigest().upper()==r['selector']['line_sha256'])
for i,r in enumerate(d['retained_interfaces']):check(f'retained {i} exact equality',value(r)==r['old']==r['new'])
pp={r['paragraph_id']:r for r in paras()};uu={r['source_unit_id']:r for r in map(json.loads,(ROOT/'build/manifests/source-units.jsonl').read_text(encoding='utf-8-sig').splitlines())}
def source(a):return uu[a.split('#')[0]]['heading_critical'] if '#heading' in a else pp[a]['zh_critical']
for name,rows in [('priorities',d['exact_use_priorities']),('headings',read(P/'heading-heads.json')),('dasi',read(P/'dasi-use-bindings.json'))]:
 for i,r in enumerate(rows):
  s=source(r['anchor']);a,b=r['span_0_based'];check(f'{name} {i} span',s[a:b]==r['surface']);check(f'{name} {i} hash',hashlib.sha256(s.encode()).hexdigest().upper()==r['source_sha256'])
nie=read(P/'nie-use-bindings.json');nl=(ROOT/nie[0]['source_file']).read_text(encoding='utf-8-sig').splitlines()
for i,r in enumerate(nie):
 a,b=r['span'];check(f'nie {i} span',source(r['source_anchor'])[a:b]==r['surface'])
 original=json.loads(nl[r['line_1_based']-1]);check(f'nie {i} inherited source record',original.get('source_anchor')==r['source_anchor'] and [original.get('span_start'),original.get('span_end')]==r['span'] and original.get('surface')==r['surface'])
dasi=read(P/'dasi-use-bindings.json')
hits={(r['paragraph_id'],m.start(),m.end()) for r in pp.values() for m in re.finditer('大司',r['zh_critical'])}
mapped={(r['anchor'],r['span_0_based'][0]+m.start(),r['span_0_based'][0]+m.end()) for r in dasi for m in re.finditer('大司',r['surface'])}
check('dasi complete occurrence coverage',hits==mapped,{'corpus':len(hits),'bindings':len(mapped),'missing':sorted(hits-mapped),'extra':sorted(mapped-hits)})
for term in ['仙罡九阳','青龙圣尊','护派大长老']:
 found={(r['paragraph_id'],m.start(),m.end()) for r in pp.values() for m in re.finditer(term,r['zh_critical'])}
 bound={(r['anchor'],*r['span_0_based']) for r in d['exact_use_priorities'] if r['surface']==term}
 check('form complete occurrences '+term,found==bound,{'found':len(found),'bound':len(bound)})
for r in read(P/'source-read-log.json')['source_records']:check('P source record '+r['paragraph_id'],r==pp[r['paragraph_id']])
check('projection binding retained',d['source_binding']['chinese_projection_sha256'] in (ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json').read_text(encoding='utf-8-sig'))
check('bounded 0079 route operation',[(r['selector'].get('jsonl_line_1_based'),r['selector'].get('json_pointer')) for r in d['operations'] if r['path'].endswith('derived-use-routing.jsonl')]==[(1562,'/english_unit')])
report={'reviewer_task_id':identity['thread_id'],'literary_acceptance':False,'counts':{'checks':len(checks),'failures':sum(not x['pass'] for x in checks),'operations':len(d['operations']),'retained':len(d['retained_interfaces']),'priority_spans':len(d['exact_use_priorities']),'headings':len(read(P/'heading-heads.json')),'dasi_spans':len(dasi),'dasi_paragraphs':len({r['anchor'] for r in dasi}),'nie_bindings':len(nie),'nie_paragraphs':len({r['source_anchor'] for r in nie if '#heading' not in r['source_anchor']})},'checks':checks,'limits':'Only hashes, exact fields, anchors and bounded coverage. No novel pipeline, source write, formal candidate, global QA or future subject. Literary conclusions belong to counter-review.md.'}
if '--save' in sys.argv:
 assert not (JOB/'handoff-locks.json').exists(),'Frozen'
 (JOB/'qa-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report['counts']))
for c in checks:
 if not c['pass']:print(json.dumps(c,ensure_ascii=False))
