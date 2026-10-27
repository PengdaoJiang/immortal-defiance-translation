import json,collections
import review_tools as t
import inspect_current as c
checks=[];fail=[]
def check(name,ok,detail=None):
 checks.append({'check':name,'passed':bool(ok),'detail':detail})
 if not ok:fail.append({'check':name,'detail':detail})
items={r['item_id']:r for r in t.P['item_records']}
delta_path='build/native-construction/m3-p-names-titles-20261013/organizations-local-successor-20261013/exact-field-deltas.jsonl'
dd=[json.loads(s) for s in t.resolve(delta_path).read_text(encoding='utf8').splitlines()]
for n,d in enumerate(dd):
 p=items[d['item_id']]['exact_current_projection'];tbl=d['table'].split('/')[-1]
 source={'rendering-candidates.tsv':p['rendering_candidates'],'english-precedents.tsv':p['english_precedents'],'english-main-selections.tsv':[p['selection']],'entities.tsv':p['promotion']['owner_rows']}[tbl]
 rr=[r for r in source if all(r.get(k)==v for k,v in d['row_key'].items())]
 check('27-field-successor/'+str(n+1),len(rr)==1 and rr[0].get(d['field'])==d['after'],{'item_id':d['item_id'],'table':tbl,'field':d['field'],'row_key':d['row_key']})
use=c.rows('additional-current-use-projections.jsonl')
anchors={r['current_projection']['anchor'] for r in use[:99]}
ps={}
for s in (t.ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf8'):
 r=json.loads(s)
 if r['paragraph_id'] in anchors:ps[r['paragraph_id']]=r
for n,r in enumerate(use[:99]):
 p=r['current_projection'];a=ps[p['anchor']];s,e=p['span_0_based']
 check('CE-or-Elements-source-span/'+str(n+1),a['zh_critical'][s:e]==p['surface'] and a['critical_sha256']==p['source_sha256'],{'anchor':p['anchor'],'span':[s,e],'surface':p['surface']})
check('93-CE-6-new-P-37-root-components',len(use)==136 and all(r['current_projection']['item_ids'][0]=='NOM-000831' for r in use[:93]) and all(r['current_projection']['item_id']=='NOM-001897' for r in use[93:99]))
check('1195P3-later-old-man-final',use[112]['current_projection']['actual_english_name_or_construction']=='an elderly man of the Devouring Moon Clan')
check('1353P50-full-span',use[11]['current_projection']['surface']=='长尊会的云落大司' and use[11]['current_projection']['new']=='Grand Diviner Yunluo of the Changzun Council')
check('1389P37-full-span',use[39]['current_projection']['surface']=='长尊会的云落大司' and use[39]['current_projection']['new']=='Grand Diviner Yunluo of the Changzun Council')
check('1393P23-interruption-not-completed',use[42]['current_projection']['new']=='Changzun—' and 'our Changzun—' in use[42]['current_projection']['limit'])
q=items['NOM-001011']['exact_current_projection']
check('Yueshizu-control-remains-rejected',any(r['rendering_id']=='REND-002304' and r['english_form']=='Yueshizu' and r['status']=='rejected' for r in q['rendering_candidates']))
check('1011-ENPR-remains-excluded',q['english_precedents'][0]['status']=='excluded')
check('873-1011-3029-remain-distinct',len({items[x]['exact_current_projection']['promotion']['owner_id'] for x in ['NOM-000873','NOM-001011','NOM-003029']})==3)
strategy=collections.Counter()
for item in items.values():
 p=item['exact_current_projection'];s=p['selection'];r=next(r for r in p['rendering_candidates'] if r['rendering_id']==s['rendering_id']);strategy[r['strategy']]+=1
out={'scope':'Precise supporting mechanical checks, not literary adjudication or exhaustive delivery validation','checks':checks,'errors':fail,'selected_strategy_distribution':dict(strategy),'delta_file_sha256':t.sha(t.resolve(delta_path)),'current_use_sha256':t.sha(t.resolve(c.assets['additional-current-use-projections.jsonl']['candidate_local_path']))}
(t.JOB/'scope-qa.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'checks':len(checks),'errors':fail,'strategy_distribution':dict(strategy)},ensure_ascii=False,indent=2))
