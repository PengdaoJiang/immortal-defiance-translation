"""Serialize this A's explicit literary decisions; verify with existing pipeline functions.
No input mutation, no inference of literary verdicts, no formal receipt validator.
"""
import sys
sys.dont_write_bytecode = True
import json, pathlib, hashlib, csv, collections, datetime
ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent
P = 'data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-20261013.producer.json'
C = ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-20261013-counter'
TASK = '01a13477-c493-79e3-831f-ff05471fbc8c'
PH = '123F900C4AFB6DCA6D6B8DCD6C7C907D00C590BD8C64A37463A3452A6B2EB84C'
CH = 'C27A0C617731D5B8CF702605B1A4531993611693EA5921897F090634A0F2140F'
sys.path.insert(0, str(ROOT/'scripts'))
import novel_pipeline as pipeline

def read(p): return json.loads(pathlib.Path(p).read_text('utf-8-sig'))
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest().upper()
def canon(v): return pipeline.canonical_payload_sha256(v)
def write(n,v):
    p=JOB/n
    assert p.resolve().is_relative_to(JOB)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def jl(n,rows):
    (JOB/n).write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in rows),encoding='utf-8')
def pointer(v, p):
    for t in p.strip('/').split('/'):
        t=t.replace('~1','/').replace('~0','~')
        v=v[int(t)] if isinstance(v,list) else v[t]
    return v

assert not (JOB/'output-locks.json').exists(), 'Frozen A must not be rewritten'
d=read(ROOT/P); c=read(C/'counter-review.json'); cf=read(C/'findings.json')
atts={pathlib.Path(a['formal_target_path']).name:a for a in d['attachments']}
def asset(n):return [json.loads(s) for s in (ROOT/atts[n]['candidate_local_path']).read_text('utf-8-sig').splitlines() if s.strip()]
reasons={f"NOM-{int(r['item_number']):06}":r['reason'] for r in csv.DictReader((JOB/'adjudication-reasons.tsv').open(encoding='utf-8'),delimiter='\t')}
items={v['item_id']:v for v in d['item_records']}
cr={v['item_id']:v for v in c['item_reviews']}
assert set(reasons)==set(items) and len(reasons)==206

# These are explicit A judgments, written before serialization.
finding_reasons={
'C01':'采用九项返修：主选或明确合法构式遭当前禁用，不是单纯拼写近似；只修冲突范围，485数量未知的有限禁例独立保留。',
'C02':'采用420返修：CU已明确撤旧且DD/A有效，本P无反向新文学选择，当前头却未接Heavenly Dao；源声、鼎数和问/估/实开时点不变。',
'C03':'采用SEP资格返修：所查页面未检出不支持逐词attested，不能升级成全网否定；original spirit主根及Golden Elixir依据保持。',
'C04':'采用IEP资格返修：flood-like qi与vast righteous qi不是同字证据；vast upright qi是文学改造，不能换字后继续称attested。',
'C05':'采用84000失配返修：Toh19两窗口是彼岸比较后继，DD壳页仍壳页；112的the springs below失效比较不能移植为Yellow Springs正证。',
'C06':'采用书目返修并按五个消费者扩充资格处分：141可保有限soul正面词汇支持，94/221撤无锁定依据的逐词attested，112/296仅有界分析/排歧比较。不同消费者不得被全源一刀切。',
'C07':'采用当前TERM读音返修：佛面/佛像为Buddha义，fu误引另一读音，只改M3 TERM的无声调fo，不改NAME/M2。'}
findings=[]
for f in cf['findings']:
    findings.append({'finding_id':f['finding_id'],'origin':'locked C finding explicitly disposed by this A',
      'item_ids':f['item_ids'],'disposition':'adopt-with-consumer-specific-qualification' if f['finding_id']=='C06' else 'adopt',
      'title':f['title'],'adjudicator_reason':finding_reasons[f['finding_id']],
      'required_repair':f['minimal_repair'],'exact_current_locations':f['locations'],
      'historical_bytes_preserved':True})

hau_specs=[
 (10,0,'withdraw-unsupported-exact-attestation','hun and po souls没有锁定HAU逐词依据；仅保soul/spirit边界比较，hun/po历史证据另有SEP等有效链。'),
 (12,1,'retain-bounded-analytical-comparison','the netherworld是分析替代/丧祭背景比较，verified不得解释为HAU逐词黄泉出处；Yellow Springs主名据Nickerson原预览。'),
 (16,0,'retain-limited-positive-vocabulary-support','锁定读段明确linghun常译soul，可保该词汇比较及真实定位，不认证小说魂神分类。'),
 (25,2,'withdraw-unsupported-exact-attestation','origin spirit当前仍attested/verified而无锁定逐词依据；仅留spirit/soul比较，original spirit正证归Golden Elixir。'),
 (26,1,'retain-bounded-analytical-or-negative-comparison','miasma of resentment不获HAU整词或小说能量正证；Qi is attested若保须明确归已有有效qi源，不冒作该读段的发现。')]
consumers=[]
for idx,ep,verdict,reason in hau_specs:
    ptr=f'/item_records/{idx}/exact_current_projection/english_precedents/{ep}'
    consumers.append({'item_id':d['item_records'][idx]['item_id'],'path':P,'json_pointer':ptr,
      'exact_current_record':pointer(d,ptr),'adjudication':verdict,'reason':reason,
      'access_limit':'BZ 2026-10-07 abs50–58; full59–99,165–186,215–222; old2026-08-26 and DD limited inherited scope unchanged; no new A web visit'})
findings[5]['consumer_adjudications']=consumers
findings[5]['required_repair']+=' 并执行consumer_adjudications；仅正名不能令94或221继续当逐词attested。'
findings[5]['shared_source_requirement']={
 'source_id':'SRC-M3-HAU-SOUL','author':'Andrew B. Kipnis',
 'title':'Governing the souls of Chinese modernity','publication':'HAU 7(2), 2017, 217–238',
 'doi':'10.14318/hau7.2.023','url':'https://www.journals.uchicago.edu/doi/abs/10.14318/hau7.2.023',
 'full_page_url':'https://www.journals.uchicago.edu/doi/full/10.14318/hau7.2.023',
 'history':'Retain2026-08-26 original record; attach BZ2026-10-07 abs50–58/full59–99,165–186,215–222 and DD inherited limited reading without changing their authorship. No A new visit.',
 'consumer_rule':'Per-consumer exact/analytical/negative scope above; no whole-source invalidation or whole-source automatic attestation.'}
findings[4]['effective_source_successor']={
 'title':'The Perfection of Wisdom “Kauśika”','identifier':'Toh19',
 'url':'https://84000.co/data/toh19_84000-the-perfection-of-wisdom-kausika-.pdf',
 'producer_visit':'CU2026-10-07: ap1.22/p17 (zero-based16), lines340–350; note54/p26 (zero-based25), lines646–647 only',
 'counter_visit':'DD2026-10-11: shell only, no paragraph reread',
 'limits':'other shore as English metaphor only; not novel borrowing, literal world or promised salvation. Toh263 failed title/URL history remains. Allocation belongs to unique outlet, not this A.'}
ptr112='/item_records/12/exact_current_projection/english_precedents/2'
findings[4]['Yellow_Springs_consumer']={'path':P,'json_pointer':ptr112,'exact_current_record':pointer(d,ptr112),
 'disposition':'withdraw or explicitly bound the invalid source comparison; never transfer Toh19 into a Yellow Springs exact-attestation claim'}
newloc=[]
for idx in [28,53]:
    v=d['item_records'][idx];p=f'/item_records/{idx}/exact_current_projection/promotion/owner_rows/0/en_forbidden'
    newloc.append({'path':P,'json_pointer':p,'item_id':v['item_id'],
      'owner_id':v['n4_system_review']['canonical_owner_id'],'current':pointer(d,p),
      'valid_uses':'the cosmos has no soul of its own; context-specific cosmos / a world within' if idx==28 else "the age of knowing Heaven's mandate",
      'effective_evidence':'P-BL-producer.md:L335,L341; DD item309 + complete A' if idx==28 else 'P-BL-producer.md:L243; DD item465 + complete A'})
findings.append({'finding_id':'A08','origin':'new issue found by this A in the full locked effective chain',
 'item_ids':['NOM-000309','NOM-000465'],'disposition':'rework-required',
 'title':'两个当前禁用栏误伤已裁分支',
 'adjudicator_reason':'309的cosmos用于合称/内藏世界及1003完整句；465的Heaven’s mandate用于836/1738年龄典故。两者均已在有效BL/DD/A中采用，不能被当前无范围禁项阻断。不是重选主名或按子串全局查禁。',
 'required_repair':'仅在新当前禁用表示撤除/明确限定这两冲突禁项，保不适合作总主头或王权误读的禁用理由，同时明确允许已裁完整构式。主选、N4、正确use及所有历史不改；485独立数量限制仍保。',
 'exact_current_locations':newloc,'historical_bytes_preserved':True})
rework=set().union(*(set(f['item_ids']) for f in findings))
assert len(rework)==19
fby={key:[f['finding_id'] for f in findings if key in f['item_ids']] for key in items}
write('findings-dispositions.json',{'task_id':TASK,'producer_output_sha256':PH,'review_output_sha256':CH,
 'findings':findings,'unique_rework_items':sorted(rework),
 'shared_source_handoff':'Only CULTURE five consumers adjudicated here; SPECIES106/NOM190 true A remains independent. Existing main/unique outlet reconciles12 consumers without an additional gate.'})

itemrows=[]
for n,v in enumerate(d['item_records']):
    k=v['item_id']; x=v['exact_current_projection']
    itemrows.append({'item_id':k,'item_subject_sha256':v['item_subject_sha256'],
      'disposition':'rework-required' if k in rework else 'accepted',
      'selected_rendering_id':v['selected_rendering_id'],
      'canonical_owner_id':v['n4_system_review']['canonical_owner_id'],
      'adjudicator_reason':reasons[k], 'finding_ids':fby[k],
      'producer_item_pointer':f'/item_records/{n}',
      'counter_item_pointer':f"/item_reviews/{next(i for i,z in enumerate(c['item_reviews']) if z['item_id']==k)}",
      'counter_recommendation':cr[k]['recommendation'],
      'counter_disposition':'overrule-acceptance-for-bounded-carrier-repair' if k in {'NOM-000309','NOM-000465'} else 'adopt-with-consumer-specific-HAU-qualification' if k in {z['item_id'] for z in consumers} else 'adopt',
      'english_main_reviewed':x['selection']['english_main'],'zh_form':x['item']['zh_form'],
      'actual_use_record_numbers_1_based':cr[k]['actual_use_record_numbers_1_based'],
      'effective_use_adjudication':'use-adjudication.md',
      'limits':'This verdict binds exact reviewed bytes; retained selected_rendering_id identifies current subject even when rework-required. No approval of future repaired bytes.'})
write('adjudication.json',{'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3',
 'batch_id':d['batch_id'],'producer_receipt_id':'RCP-20261013-6019','review_receipt_id':'RCP-20261013-6020',
 'review_output_sha256':CH,'subject_sha256':d['subject_sha256'],'disposition':'rework-required',
 'adjudicator_task_id':TASK,'producer_task_id':d['producer_task_id'],'counter_reviewer_task_id':c['counter_reviewer_task_id'],
 'context_policy':'full-context','reserved_adjudication_receipt_id':'RCP-20261013-6021',
 'producer_output_sha256':PH,'input_manifest_sha256':d['input_manifest_sha256'],
 'attempt_disposition':'closed-rework-required; no signature on repaired/future bytes',
 'counts':dict(collections.Counter(v['disposition'] for v in itemrows)),
 'item_adjudications':itemrows,'readable_adjudication':'adjudication.md','use_adjudication':'use-adjudication.md',
 'finding_dispositions':'findings-dispositions.json','formal_registration':'main writer only; not performed by this A'})
lines=['# 全206项A意见','','A '+TASK+'；P '+PH+'；C '+CH+'。187采用、19返修，当前整包关闭为rework-required；不预签修后字节。','','| 项/所选REND | 中文/当前头 | A处分/问题 | 本A理由 |','|---|---|---|---|']
for v in itemrows:
    cells=[v['item_id']+' / '+v['selected_rendering_id'],v['zh_form']+' / '+v['english_main_reviewed'],v['disposition']+' '+','.join(v['finding_ids']),v['adjudicator_reason']]
    lines.append('| '+' | '.join(s.replace('|','\\|').replace('\n',' ') for s in cells)+' |')
(JOB/'item-adjudication.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

uses=asset('actual-use-current.jsonl')
cuses=[json.loads(x) for x in (C/'actual-use-dispositions.jsonl').read_text('utf-8').splitlines()]
urows=[]
for i,u in enumerate(uses,1):
    old=cuses[i-1]
    urows.append({'record_1_based':i,'aggregate_container_canonical_sha256':canon(u),
      'item_id':old['item_id'],'associated_item_ids':old['associated_item_ids'],
      'disposition':'rework-current-head-only-C02' if i in [54,260] else 'retain-exact-effective-use-and-limits',
      'reason_reference':'use-adjudication.md; '+('adjudication.md C02' if i in [54,260] else 'item-adjudication.md '+old['item_id']),
      'limit':'419 containers are not419 unique occurrences. Valid use retained independently of owner/N2 rework; historical before/raw stay unchanged; current420 heads alone follow C02.'})
jl('actual-use-adjudications.jsonl',urows)
n4=[]
for i,u in enumerate(asset('exact-P-promotion-representations.jsonl'),1):
    k=u['item_id'];n4.append({'record_1_based':i,'item_id':k,'container_canonical_sha256':canon(u),
      'disposition':'adopt-exact-representation-relationship','exact_relation_adjudicated':u['after'],
      'adjudicator_reason':reasons[k]+' 本N4只承所列两边及关系；与owner/N2返修分开，不全局统一拼写或删正文完整构式。'})
write('n4-relationship-adjudications.json',{'task_id':TASK,'relationship_adjudications':n4})
for name,out,why in [
 ('current-P-use-carrier-operations.jsonl','carrier-operation-adjudications.jsonl','采用四尾注的八个准确操作：主头与条件分载，491谱系/内容、2513觉醒难度、2997事后流传、3021无声叙评条件不丢。'),
 ('shared-package-bounded-records.jsonl','shared-use-adjudications.jsonl','采用本容器准确有效后继及use-adjudication.md的逐组限定；只替明确span，整行预览/历史保全，重复载体不算新发生。'),
 ('shared-additional-source-records.jsonl','additional-use-adjudications.jsonl','继承该准确CE/CG/A边界，非206新增成员；不重开排除或把未决组织表面变别名。')]:
    rows=[]
    for i,u in enumerate(asset(name),1):
        rows.append({'record_1_based':i,'input_asset':name,'container_canonical_sha256':canon(u),
          'disposition':'retain-bounded-effective-record','adjudicator_reason':why,
          'exact_record_pointer':f'/record{i}','reason_reference':'use-adjudication.md'})
    jl(out,rows)

eventline=(JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline().strip()
event=json.loads(eventline);request=read(JOB/'request.json')
write('identity.json',{'task_id':TASK,'role':'adjudicator','context_policy':'full-context',
 'thread_started_event':event,'event_text_sha256':hashlib.sha256(eventline.encode()).hexdigest().upper(),
 'identity_source':'This job stdout.jsonl first thread.started only; never owner/environment identity',
 'producer_task_id':d['producer_task_id'],'counter_reviewer_task_id':c['counter_reviewer_task_id'],
 'reserved_receipt_id':'RCP-20261013-6021','receipt_state':'not registered by helper',
 'model_evidence':{'source':'host request.json','requested_model':request['requested_model'],'requested_effort':request['requested_effort'],
 'args':request['args'],'limit':'Observed host invocation, not fabricated independent backend attestation'},
 'independence':'A did not produce/review the locked conclusions; final adjudication of this assigned CULTURE scope only.'})

checks=[];errors=[];inputs={}
def check(label,ok,detail=None):
    checks.append({'check':label,'passed':bool(ok),'detail':detail})
    if not ok:errors.append(label)
def lock(path,scope,expected=None):
    q=pathlib.Path(path)
    if not q.is_absolute():q=ROOT/q
    rel=q.relative_to(ROOT).as_posix();h=sha(q)
    if expected:check('input hash '+rel,h==expected,{'expected':expected,'actual':h})
    if rel not in inputs:inputs[rel]={'path':rel,'sha256':h,'bytes':q.stat().st_size,'scope':scope}
    elif scope not in inputs[rel]['scope']:inputs[rel]['scope']+='; '+scope
    return h

lock(P,'exact signed206-item P/full effective values read',PH)
lock(C/'counter-review.json','complete exact206 C judgments read',CH)
lock(C/'output-locks.json','C frozen45-file manifest','D25C9C89576820F0D2FD1590379CFA4C0A81558968AC20A1CEE3A7ABE9E561CA')
for v in read(C/'input-locks.json')['files']:lock(v['path'],'C-declared input hash check; A prose reading only per reading-scope',v['sha256'])
for v in read(JOB/'reading-source-locks.json'):lock(v['path'],'A full effective literary reading via exact deduplicated values; scope described in reading-scope',v['sha256'])
for v in read(C/'output-locks.json')['files']:lock(C/v['path'],'C frozen output hash check; not all mechanical views separately reread',v['sha256'])
for name in ['AGENTS.md','data/cli-construction/m3-final-remaining-adjudicators-common-20261013.txt','data/governance/schema.md','docs/editorial/codex-governance.md','scripts/novel_pipeline.py','scripts/pipeline_governance.py']:
    lock(name,'rules read / only applicable pipeline functions and constants inspected')
for a in d['actual_producer_confirmation']['confirmation_and_interpretation_artifacts']:
    lock(a['path'],'P confirmation/lineage prose read; large binding JSONL mechanical linkage check',a['sha256'])
lock(C/'input-locks.json','C exact inputs manifest')
lock(C/'output-locks.json','C exact outputs manifest')
check('A event identity',event.get('type')=='thread.started' and event.get('thread_id')==TASK)
check('three actual distinct identities',len({TASK,d['producer_task_id'],c['counter_reviewer_task_id']})==3)
check('requested Astra/xhigh',request['requested_model']=='gpt-6-astra' and request['requested_effort']=='xhigh')

aj=read(JOB/'adjudication.json')
se=pipeline._required_object_keys(aj,pipeline.M3_N2N4_ADJUDICATION_REQUIRED_KEYS,label='A')
records=pipeline._records_by_declared_item_set(aj['item_adjudications'],list(items),label='A item_adjudications',errors=se)
subjects=[]
for k,v in items.items():
    x=v['exact_current_projection'];prom=x['promotion']
    h=pipeline.nomenclature_item_subject_sha256(k,'M3',item_owners={k:x['item']},
      tables={'english-precedents':x['english_precedents'],'rendering-candidates':x['rendering_candidates'],'name-analysis':x['name_analysis']},
      research_source_metadata={s['source_id']:s for s in x['linked_sources']},
      termbase_tables={prom['owner_table']:prom['owner_rows'],'aliases':prom['matching_alias_rows'],'term-variants':prom['matching_variant_rows'],'relations':prom['entity_relation_rows']})
    subjects.append({'item_id':k,'item_subject_sha256':h})
    row=records[k][1]
    se+=pipeline._required_object_keys(row,pipeline.M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS,label=k)
    check('A exact subject/rendering/owner '+k,h==v['item_subject_sha256']==row['item_subject_sha256'] and row['selected_rendering_id']==v['selected_rendering_id'] and row['canonical_owner_id']==v['n4_system_review']['canonical_owner_id'])
    check('A explicit reason and disposition '+k,row['adjudicator_reason']==reasons[k] and row['disposition'] in {'accepted','rework-required','unresolved'})
check('A standard schema complete unique206',not se,se)
check('batch subject recomputation',canon(sorted(subjects,key=lambda v:v['item_id']))==d['subject_sha256']==aj['subject_sha256'])
manifest=read(ROOT/atts['input-manifest.json']['candidate_local_path'])
check('M2 manifest canonical hash',canon(manifest)==d['input_manifest_sha256']=='98EA855162114A3949B18A6D10EB1A821C98574ABC936B8047AD29DEFFBF0972')
check('A187/19 and whole attempt rework',collections.Counter(v['disposition'] for v in itemrows)=={'accepted':187,'rework-required':19} and aj['disposition']=='rework-required')
check('exactly two additional item reworks beyond C',rework-{k for k in cr if cr[k]['recommendation']=='rework-required'}=={'NOM-000309','NOM-000465'})
for f in findings:
    for z in f['exact_current_locations']:
        if z.get('path')==P:check('finding exact pointer '+f['finding_id']+z['json_pointer'],pointer(d,z['json_pointer'])==z['current'])
check('HAU five exact consumers',[z['item_id'] for z in consumers]==['NOM-000094','NOM-000112','NOM-000141','NOM-000221','NOM-000296'])
check('419 exact use bindings',len(urows)==419 and all(z['record_1_based']==i and z['aggregate_container_canonical_sha256']==canon(u) for i,(z,u) in enumerate(zip(urows,uses),1)))
check('only current420 use heads require repair',[u['record_1_based'] for u in urows if u['disposition'].startswith('rework')]==[54,260])
for an,out,expected in [('current-P-use-carrier-operations.jsonl','carrier-operation-adjudications.jsonl',8),('shared-package-bounded-records.jsonl','shared-use-adjudications.jsonl',47),('shared-additional-source-records.jsonl','additional-use-adjudications.jsonl',3)]:
    rows=[json.loads(s) for s in (JOB/out).read_text('utf-8').splitlines()];raw=asset(an)
    check('exact coverage '+an,len(rows)==len(raw)==expected and all(z['container_canonical_sha256']==canon(v) for z,v in zip(rows,raw)))
check('24 exact N4 relationships',len(n4)==24 and all(z['exact_relation_adjudicated']==v['after'] and z['container_canonical_sha256']==canon(v) for z,v in zip(n4,asset('exact-P-promotion-representations.jsonl'))))
for n in ['additional-current-use-projections.jsonl','conditional-forms-and-local-limits.jsonl','current-P-explicit-historical-noops.jsonl']:check('empty declared sidecar '+n,asset(n)==[])

# Verify local source17 and all206 current anchor payloads. This is not a claim
# that this A has reread every full novel occurrence in the manifest.
parmap={}
for name in ['paragraphs.jsonl','paratext.jsonl']:
    q=ROOT/'build/manifests'/name;lock(q,'whole-file lock; matched exact206 anchors and17 C source windows only')
    parmap.update({v['paragraph_id']:v for v in map(json.loads,q.read_text('utf-8-sig').splitlines())})
q=ROOT/'build/manifests/source-units.jsonl';lock(q,'heading anchors matched; not whole book prose reread')
for v in map(json.loads,q.read_text('utf-8-sig').splitlines()):parmap[v['source_unit_id']+'#heading']={'zh_critical':v['heading_critical']}
anchor_count=0
for u in uses:
    p=u['current_projection'].get('payload',{})
    if isinstance(p,dict) and 'zh_critical' in p:
        # Source anchor field varies by container; recover the explicit field,
        # never by substring searching the Chinese text.
        a=p.get('context_anchor',p.get('anchor',p.get('paragraph_id')))
        if not a:
            # Exact corresponding item anchors are carried by the associated item.
            k=u['current_projection'].get('item_id') or u.get('association',{}).get('item_id')
            if k in items:a=items[k]['exact_current_projection']['item']['context_anchor']
        check('source anchor '+str(a),a in parmap and parmap[a]['zh_critical']==p['zh_critical'])
        anchor_count+=1
check('all206 source anchor containers',anchor_count==206)
windows=[json.loads(s) for s in (C/'local-source-windows.jsonl').read_text('utf-8').splitlines()]
for v in windows:check('C17 source window '+v['paragraph_id'],v==parmap[v['paragraph_id']])

# Complete C readable206 opinions are the same decisions as fully read JSON.
md=(C/'item-review.md').read_text('utf-8');mdrows=[s for s in md.splitlines() if s.startswith('| NOM-')]
check('C206 readable reasons equivalent to full JSON',len(mdrows)==206 and all(z['independent_reason'] in line and z['item_id'] in line and z['recommendation'] in line for z,line in zip(c['item_reviews'],mdrows)))

bindings=[]
for b in read(C/'evidence-bindings.json'):
    if b.get('archive_copy','x') is not None:continue
    original=ROOT/b['original_path'];copy=C/b['supplemental_copy_in_this_C_bundle']
    check('EF/EI same-byte direct and C supplemental '+original.name,sha(original)==sha(copy)==b['sha256'])
    bindings.append({'original_path':b['original_path'],'sha256':b['sha256'],
      'C_archived_supplemental_path':copy.relative_to(ROOT).as_posix(),'archive_index_v9_copy':None,
      'A_reading':'full direct original literary contents read through exact-value view',
      'handoff':'Existing unique outlet/delivery to integrate final reachable archive entry; no claim already installed; not missing input for this A.'})
check('nine EF/EI direct source bindings',len(bindings)==9)
write('evidence-bindings.json',{'task_id':TASK,'supplemental_direct_chain':bindings,'complete_read_inputs':'reading-source-locks.json','all_locked_inputs':'input-locks.json'})
write('input-locks.json',{'task_id':TASK,'files':list(inputs.values()),'limits':'Hash checks do not imply whole-file literary reading; see reading-scope.md for actual scope. Own event first line only, host live logs not frozen here.'})
write('qa.json',{'task_id':TASK,'scope':'local A schema/exact identity/hash/subject/anchors/coverage only; no formal receipt-chain acceptance or fresh M2 guard',
 'checks':checks,'check_count':len(checks),'passed_count':sum(v['passed'] for v in checks),'errors':errors,
 'literary_disposition':'rework-required','literary_counts':{'accepted':187,'rework-required':19,'unresolved':0},
 'pipeline_sha256':sha(ROOT/'scripts/novel_pipeline.py'),'formal_acceptance':False})
print(json.dumps({'checks':len(checks),'passed':sum(v['passed'] for v in checks),'errors':errors,'inputs':len(inputs),'A_counts':aj['counts']},ensure_ascii=False))
sys.exit(bool(errors))
