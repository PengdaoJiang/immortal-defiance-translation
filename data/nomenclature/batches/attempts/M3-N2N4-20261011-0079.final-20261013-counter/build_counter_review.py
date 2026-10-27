"""Assemble only this C's manually written judgments and exact evidence pointers.
No producer/corpus/table changes; no literary disposition is inferred by code.
"""
import sys
sys.dont_write_bytecode=True
import ast, csv, hashlib, json, collections
from pathlib import Path
from datetime import datetime, timezone
from typing import Any, Sequence
sys.argv=['review_tools.py','noop']
from review_tools import ROOT, JOB, PP, P, read, att, sha

def dump(name,value):
    (JOB/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def ref(path):
    b=(ROOT/path).read_bytes()
    return {'path':path,'sha256':sha(b),'bytes':len(b)}
identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
assert identity['type']=='thread.started'
TASK=identity['thread_id']
assert TASK=='01a1341e-95e7-7d73-ab26-5e47f4e044dc'
assert TASK!=P['producer_task_id'] and TASK!='01a1340b-3d84-7412-837a-3d19de98582f'
created=datetime.now(timezone.utc).isoformat(timespec='seconds')
dump('identity.json',{'task_id':TASK,'identity_source':'stdout.jsonl first thread.started.thread_id','identity_source_record':identity,'role':'counter-reviewer','context_policy':'isolated-context','actual_producer_task_id':P['producer_task_id'],'interrupted_counter_task_id_not_reused':'01a1340b-3d84-7412-837a-3d19de98582f','model_requirement':'GPT-6 Astra/xhigh; no model-switch action by this task','scope':P['batch_id'],'formal_acceptance':False})

# These sets are the C's explicit literary decisions, not a detector's decisions.
F01={502,503,504,505,506,507,1051,1055}
F02={96,177,193,1009,1051,1054,1055,1056}
F03={29}
reasons=json.loads((JOB/'item-reasoning.json').read_text('utf-8'))
assert set(map(int,reasons))=={int(x['item_id'].split('-')[1]) for x in P['item_records']}
reviews=[]
for x in P['item_records']:
    number=int(x['item_id'].split('-')[1]); f=[k for k,s in [('F01',F01),('F02',F02),('F03',F03)] if number in s]
    reviews.append({'item_id':x['item_id'],'item_subject_sha256':x['item_subject_sha256'],'selected_rendering_id':x['selected_rendering_id'],'selected_english_form':x['exact_current_projection']['selection']['english_main'],'recommendation':'rework-required' if f else 'accepted','reasoning':reasons[str(number)],'finding_ids':f,'conditions':'完整有效P/C/A及本C说明的当地声源、形式、消费和来源限度继续适用；accepted仅为本C建议，非A或正式接受。'})
counts=dict(collections.Counter(x['recommendation'] for x in reviews))
assert counts=={'rework-required':15,'accepted':79}

ba='data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining/'
bj='build/cli-construction/m3-owner-and-0079-closeout-20261007-bj/job-02/'
delta=json.loads(read(ba+'P-BA-literary-delta.json'))
route_delta=json.loads(read(bj+'precise-delta.json'))
raw_locs=json.loads((JOB/'finding-locations.json').read_text('utf-8'))
rows=[json.loads(s) for s in att('actual-use-current.jsonl').splitlines()]
locs01=[x for x in raw_locs if x['finding']=='F01']
locs02=[x for x in raw_locs if x['finding']=='F02']
for x in locs02:
    if x['overlay_id'].startswith('M1-'):
        z=next(z for z in delta['current_route_replacements'] if z['selector']['overlay_id']==x['overlay_id'])
        x['locked_successor']=z
        x['authority']=ref(ba+'P-BA-literary-delta.json')
        x['implementation_limit']='Use the already-adjudicated exact span, English and voice/condition. All three paragraph hashes and corrected spans match the dispatched D9A4/EBE434 source. B571 remains the historical A whole-text witness, not a forged current D9A4 whole-text digest. Preserve D758 original bytes as history only.'
    else:
        z=next(z for z in route_delta['route_overrides'] if z['selector']['overlay_id']==x['overlay_id'])
        x['locked_successor']=z
        x['authority']=ref(bj+'precise-delta.json')
        x['implementation_limit']='Materialize the exact new record AND consumption/priority restrictions. Do not apply only the English string or delete old raw provenance.'
    # Record every actual field/value delta, not just a broad warning.
    after=x['locked_successor'].get('replacement',x['locked_successor'].get('new'))
    before=x['current_payload']
    x['payload_field_changes']=[{'field':k,'before_present':k in before,'before':before.get(k),'locked_after_present':k in after,'locked_after':after.get(k)} for k in sorted(set(before)|set(after)) if before.get(k)!=after.get(k) or (k in before)!=(k in after)]
    x['current_source_key_sha256']=rows[x['attachment_line_1_based']-1]['association']['source_key_sha256']

owner=P['item_records'][0]['exact_current_projection']['promotion']['owner_rows'][0]
g5=json.loads((JOB/'reading-views/group-5.json').read_text('utf-8'))
q29=next(x for x in g5 if x['payload']['item_id']=='NOM-000029')
findings={
 'scope':P['batch_id'], 'exact_producer_sha256':sha((ROOT/PP).read_bytes()),
 'findings':[
  {'finding_id':'F01','recommendation':'rework-required','title':'八项当前N2适用说明未接有效BA覆盖','affected_item_ids':[f'NOM-{n:06d}' for n in sorted(F01)],'current_asset':P['attachments'][0],
   'reason':'BA明令替换current n2.correspondence，BF逐项审过且remaining A采用。两处内层仍把DILA当character-root背景，遗漏full-word nirvana负面对照及Nie未证独立义的限定。源ID虽已规范，来源适用范围没有随之完整传递。没有发现后继重开或撤销这八覆盖。',
   'authority':[ref(ba+'P-BA-source-mapping.json'),ref(ba+'P-BA-effective-representation.json'),ref(ba+'C-BF-counter-review.md'),ref(ba+'adjudication.md')],
   'locations':locs01,'minimal_repair':'仅把8项各2处correspondence接为BA确切值，合16字段；保英语主选、中文、M2结论、旧记录与实际外访日期，不新研来源。若同一字段还被镜像到未来当前载体，应从该确切后继派生；本C不预签未来字节。'},
  {'finding_id':'F02','recommendation':'rework-required','title':'六条当前路由漏接已裁替换及整句消费','affected_item_ids':[f'NOM-{n:06d}' for n in sorted(F02)],'current_asset':P['attachments'][0],
   'reason':'前三条M1旧D758记录虽自带until_patch限制，却占据当前路由且没有BA已裁current_source_binding；另外两条气息仍是旧the aura of以及狭窄空涅跨度，四境仍只有玄劫子串排除/null。完整后继在归档可达，不等于当前投影已执行；七附件内没有另一份当前六条after来消除此缺口。',
   'authority':[ref(ba+'P-BA-literary-delta.json'),ref(ba+'C-BF-counter-review.md'),ref(ba+'adjudication.md'),ref(bj+'producer.md'),ref(bj+'precise-delta.json'),ref('build/cli-construction/m3-local-representation-counters-20261007-bo/job-01/counter-review.md'),ref('data/nomenclature/batches/attempts/M3-N2N4-0079-20261007-three-route-final/adjudication.md')],
   'locations':locs02,'minimal_repair':'按附带六个完整锁定successor接当前对象，包括source span/hash/surface、English、targets、record状态、声源及消费优先；M1三段同hash可绑定指定当前定本，保旧整书hash为当时见证。两气息含一股的消费span和外围谓语、铁剑比较不丢；四境一次发整句并消费同锚FORM190、排除1981，保较早[69,71)空涅独立。raw和旧审稿不改；无新对象或新选名。'},
  {'finding_id':'F03','recommendation':'rework-required','title':'元婴owner定义仍引入已排除的soul本体','affected_item_ids':['NOM-000029'],
   'locations':[{'artifact':PP,'pointer':'/item_records/0/exact_current_projection/promotion/owner_rows/0/definition_or_scope','owner_id':owner['term_id'],'current':owner['definition_or_scope'],'conflicting_current_literary_pointer':'actual-use-current.jsonl:'+str(q29['attachment_lines'][0])+'/current_projection/payload/current_literary_record','exact_inherited_n3':q29['payload']['current_literary_record']['n3_local_function'],'exact_inherited_use_policy':q29['payload']['current_literary_record']['use_policy']}],
   'authority':[ref(ba+'adjudication.md'),ref(ba+'C-BF-counter-review.md')],
   'reason':'现行可行动婴形及可转指修为，不等于cultivated soul-form。此字符串是P当前promotion owner字段而非历史old；它会把被明确否定的Soul语义重新交付给使用者。未见有效后继批准其作为独立例外。',
   'minimal_repair':'由同一P以本稿已锁定n3_local_function/use_policy同步TERM-0008当前英文definition_or_scope，保持婴形修炼实体及境程转喻、非generic soul的边界。只修这个定义，不改Primordial Infant、不改中文或M2事实，不新造本体研究。C未生产替换译名或自行改P。'}
 ]}
dump('findings.json',findings)

review={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':P['batch_id'],'producer_receipt_id':'RCP-20261013-6004','producer_output_sha256':sha((ROOT/PP).read_bytes()),'subject_sha256':P['subject_sha256'],'counter_reviewer_task_id':TASK,'context_policy':'isolated-context','reserved_review_receipt_id':'RCP-20261013-6005','review_status':'completed','overall_recommendation':'rework-required','recommendation_counts':counts,'item_reviews':reviews,'findings_path':'findings.json','readable_review_path':'review.md','reading_scope_path':'reading-scope.md','limits':'Only exact DC8C P and attached exact current bytes. Item accepted means independent C recommendation with inherited conditions, not adjudication or M3 acceptance. No future repair is accepted by this C; no registry write or A6006 created.'}
dump('counter-review.json',review)
md=['# 0079 全94项独立双语C意见','',f'实际C `{TASK}`；准确P `{review["producer_output_sha256"]}`。以下accepted是采用建议，非接受状态。','', '| item | 当前主选／REND | C建议 | 实质意见 |','|---|---|---|---|']
for i in reviews:md.append('| '+i['item_id']+' | '+i['selected_english_form']+' / '+i['selected_rendering_id']+' | '+i['recommendation']+('（'+','.join(i['finding_ids'])+'）' if i['finding_ids'] else '')+' | '+i['reasoning'].replace('|','\\|')+' |')
(JOB/'item-opinions.md').write_text('\n'.join(md)+'\n',encoding='utf-8')

support_root='data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-20261013-counter/'
support_names=['review.md','item-opinions.md','reading-scope.md','findings.json','identity.json','targeted-source-reading.json']
review['supporting_artifacts']=[{'formal_target_path':support_root+n,'candidate_local_path':(JOB/n).relative_to(ROOT).as_posix(),'sha256':sha((JOB/n).read_bytes()),'bytes':(JOB/n).stat().st_size} for n in support_names]
review['findings_path']=support_root+'findings.json'
review['readable_review_path']=support_root+'review.md'
review['reading_scope_path']=support_root+'reading-scope.md'
dump('counter-review.json',review)

# Execute only the existing pipeline's pure JSON-format/hash helpers, unchanged.
# This is bounded format QA, not a substitute M2 guard or formal acceptance chain.
pipeline=read('scripts/novel_pipeline.py');tree=ast.parse(pipeline)
names={'sha256_bytes','sha256_text','canonical_payload_sha256','_required_object_keys','_records_by_declared_item_set'}
constants={'M3_N2N4_REVIEW_REQUIRED_KEYS','M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS'}
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names or isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in constants for t in n.targets)]
ns={'hashlib':hashlib,'json':json,'Any':Any,'Sequence':Sequence}
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(ROOT/'scripts/novel_pipeline.py'),'exec'),ns)
errors=ns['_required_object_keys'](review,ns['M3_N2N4_REVIEW_REQUIRED_KEYS'],label='C')
indexed=ns['_records_by_declared_item_set'](reviews,[x['item_id'] for x in P['item_records']],label='C.item_reviews',errors=errors)
for p in P['item_records']:
    _,c=indexed[p['item_id']]
    errors+=ns['_required_object_keys'](c,ns['M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS'],label=p['item_id'])
    for k in ('item_subject_sha256','selected_rendering_id'):
        if c[k]!=p[k]:errors.append(p['item_id']+' '+k+' mismatch')
    if c['recommendation'] not in {'accepted','rework-required','unresolved'}:errors.append(p['item_id']+' recommendation invalid')
    if c['selected_english_form']!=p['exact_current_projection']['selection']['english_main']:errors.append(p['item_id']+' selected English mismatch')
    if c['reasoning']!=reasons[str(int(p['item_id'].split('-')[1]))]:errors.append(p['item_id']+' manual reasoning mismatch')
manifest=json.loads(att('input-manifest.json'))
canonical_manifest=ns['canonical_payload_sha256'](manifest)
if canonical_manifest!=P['input_manifest_sha256']:errors.append('canonical manifest mismatch')
keys={r['association']['source_key_sha256'] for r in rows}
missing_keys=[]
for p in P['item_records']:
    for k in p['actual_uses']['source_key_sha256s']:
        if k not in keys:missing_keys.append([p['item_id'],k])
if missing_keys:errors.append('P actual-use source keys missing')
source={q['paragraph_id']:q for q in json.loads((JOB/'targeted-source-reading.json').read_text('utf-8'))}
anchor_checks=[]
for x in locs02:
    after=x['locked_successor'].get('replacement',x['locked_successor'].get('new'))
    q=source[after['source_anchor']];a,b=after['source_span']
    # Locked offsets count the two leading full-width indentation characters.
    s=q['zh_critical'];ok=s[a:b]==after['source_surface'] and q['critical_sha256']==after['source_paragraph_sha256']
    anchor_checks.append({'overlay_id':after['overlay_id'],'source_anchor':after['source_anchor'],'span':after['source_span'],'actual_surface':s[a:b],'expected_surface':after['source_surface'],'paragraph_sha256_matches':q['critical_sha256']==after['source_paragraph_sha256'],'ok':ok})
    if not ok:errors.append('target anchor '+after['overlay_id'])
byteqa=json.loads((JOB/'input-byte-qa.json').read_text('utf-8'))
if byteqa['failure_count']:errors.append('input byte QA failure')
dump('qa.json',{'status':'pass' if not errors else 'fail','scope':'Existing pipeline pure required-key/exact-set helpers plus exact C/P/hash/anchor checks. No M2 guard, formal registry validation, whole-project QA or literary acceptance was run.','pipeline':ref('scripts/novel_pipeline.py'),'exact_P':ref(PP),'item_count':len(reviews),'recommendations':counts,'errors':errors,'canonical_input_manifest_sha256':canonical_manifest,'input_byte_check_count':len(byteqa['checks']),'input_byte_failures':byteqa['failure_count'],'source_key_missing_count':len(missing_keys),'anchor_checks':anchor_checks,'mechanical_checks_do_not_make_literary_judgments':True})
print('C assembled',counts,'format errors',errors)
assert not errors,errors

# Candidate receipt only. Its formal output path must be installed byte-for-byte by
# the sole writer before this candidate can be registered; this script does not do it.
headers=['receipt_id','task_id','role','stage','scope_id','input_sha256','output_path','output_sha256','review_of_receipt_id','context_policy','status','created_at','notes']
formal='data/nomenclature/batches/attempts/M3-N2N4-20261011-0079.final-20261013.counter-review.json'
receipt=['RCP-20261013-6005',TASK,'counter-reviewer','M3',P['batch_id'],review['producer_output_sha256'],formal,sha((JOB/'counter-review.json').read_bytes()),'RCP-20261013-6004','isolated-context','completed',created,'Candidate only; sole writer must archive exact C and attachments before registering. 79 recommend adoption; 15 bounded rework; no A or M3 acceptance.']
with (JOB/'receipt-candidate.tsv').open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(headers);w.writerow(receipt)
dump('receipt-candidate-status.json',{'reserved_receipt_id':'RCP-20261013-6005','status':'candidate-not-registered','actual_C_completed':True,'local_output':'counter-review.json','intended_formal_output_path':formal,'current_C_output_sha256':receipt[7],'formal_target_written_by_this_task':False,'registry_modified':False,'adjudication_receipt_6006_created':False})
