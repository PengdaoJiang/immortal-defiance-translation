import csv, hashlib, json
from pathlib import Path
import sys

R=Path(r'.')
J=R/'build/cli-construction/m3-0079-existing-fields-projection-20261007-ap/job-01'
V=R/'build/cli-construction/m3-reviewed-formal-projection-20261007-v/job-01'
N=R/'build/cli-construction/m3-reviewed-representation-20261007-n/job-02'
O=J/'packages/0079'
O.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(R))
from scripts import novel_pipeline as p
def h(x): return hashlib.sha256(Path(x).read_bytes()).hexdigest().upper()
def jread(x): return json.loads(Path(x).read_text(encoding='utf-8'))
def tread(x):
    with Path(x).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter='\t'))
def jwrite(x,v): Path(x).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def twrite(x,head,rows):
    with Path(x).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=head,delimiter='\t',lineterminator='\n',extrasaction='raise');w.writeheader();w.writerows(rows)

locks={V/'handoff-locks.json':'3DE1E12EF40940647AF251A1FEC4287914EFE284A67C15BFBB9A19ECEE4A65AD',V/'packages/0079/producer-candidate.json':'FFC3A0B9C24AD292A5D3635837F86BE54248D7E725720C490A101A072EDD7237',V/'projection-gaps.json':'B0A178A9DD8190F419A98250055110C4F3A3ABF0D937AFDB9905FC641AC3F1DD',N/'handoff-locks.json':'9C4649C5B98FC885D9B3721FCD313F25915CA0D2CA821736EEE26B359389F537',N/'item-choices.jsonl':'71385459C112CF883708F83C6C5E6683AED6961B753DCEB72BE1A851C96A4563',N/'derived-use-routing.jsonl':'2E037E112B5D7C761F751A795809E5DAA3213CFF703CC73169072462750004D9'}
for x,want in locks.items():
    if h(x)!=want: raise RuntimeError(f'locked hash mismatch {x}: {h(x)} != {want}')
vl=jread(V/'handoff-locks.json'); nl=jread(N/'handoff-locks.json')
gaps=jread(V/'projection-gaps.json')['gaps']; base=jread(V/'packages/0079/producer-candidate.json')
choices={}
for line in (N/'item-choices.jsonl').read_text(encoding='utf-8').splitlines():
    if line.strip():
        q=json.loads(line);choices[q['item_id']]=q
rr=tread(V/'candidate/nomenclature/rendering-candidates.tsv'); head=list(rr[0]); by={}
for x in rr: by.setdefault(x['item_id'],[]).append(x)
recs=base['item_records']; missing=[x for x in recs if x['n3_rendering_design']['selected_rendering_id'] is None]
if len(recs)!=94 or len(missing)!=85 or len(choices)!=94: raise RuntimeError('locked package coverage changed')
safe=[]; unresolved=[]
for rec in missing:
    exact=[x for x in by.get(rec['item_id'],[]) if x['english_form']==rec['selected_english']]
    strategies={x['strategy'] for x in exact if x['strategy']}
    if len(exact)==1 and len(strategies)==1 and exact[0]['strategy'] in p.NOMENCLATURE_RENDERING_STRATEGIES: safe.append((rec,exact[0]))
    else: unresolved.append((rec,exact))
if len(safe)!=1 or len(unresolved)!=84 or safe[0][0]['item_id']!='NOM-000053': raise RuntimeError('safe projection set changed')
rec53,old53=safe[0]
if (old53['rendering_id'],old53['strategy'],old53['status'])!=('REND-000135','literary-neologism','rejected'): raise RuntimeError('NOM-000053 history changed')

# Exact ID reservation check; REND 003601 is the first available 0079 ID.
def n_id(s):
    try:return int(s.rsplit('-',1)[1])
    except:return None
def occupied(path,field,lo,hi): return [x[field] for x in tread(path) if x.get(field) and n_id(x[field]) is not None and lo<=n_id(x[field])<=hi]
checks=[('ENPR',1801,2300,R/'data/nomenclature/english-precedents.tsv',V/'candidate/nomenclature/english-precedents.tsv','precedent_id'),('REND',3601,4100,R/'data/nomenclature/rendering-candidates.tsv',V/'candidate/nomenclature/rendering-candidates.tsv','rendering_id'),('TERM',801,1000,R/'data/termbase/terms.tsv',V/'candidate/termbase/terms.tsv','term_id'),('ENT',801,850,R/'data/termbase/entities.tsv',V/'candidate/termbase/entities.tsv','entity_id')]
id_ranges=[]
for name,lo,hi,formal,candidate,field in checks:
    a=occupied(formal,field,lo,hi);b=occupied(candidate,field,lo,hi)
    if a or b: raise RuntimeError(f'{name} range occupied: formal={a[:3]} candidate={b[:3]}')
    id_ranges.append({'prefix':name,'range':[lo,hi],'formal_occupied':0,'v_candidate_occupied':0})
dos=occupied(R/'data/nomenclature/dossiers.tsv','dossier_id',8101,8300)
if dos: raise RuntimeError(f'DOS range occupied: {dos[:3]}')
id_ranges.append({'prefix':'DOS','range':[8101,8300],'formal_occupied':0,'v_candidate_occupied':0})
newid='REND-003601'
if any(x['rendering_id']==newid for x in rr) or any(x['rendering_id']==newid for x in tread(R/'data/nomenclature/rendering-candidates.tsv')): raise RuntimeError('REND-003601 already occupied')

row={k:'' for k in head};row.update({'rendering_id':newid,'item_id':'NOM-000053','english_form':rec53['selected_english'],'strategy':old53['strategy'],'status':'proposed'})
if row['strategy'] not in p.NOMENCLATURE_RENDERING_STRATEGIES or any('\t' in v or '\n' in v or '\r' in v for v in row.values()): raise RuntimeError('invalid projected row')
projected=rr+[row]

# Use current frozen-v source tables with the standard subject functions.
def cand_or_formal(rel):
    q=V/'candidate'/rel
    return tread(q if q.exists() else R/'data'/rel)
owners={x['item_id']:x for x in tread(V/'candidate/nomenclature/items.tsv')}
tables={k:cand_or_formal(Path('nomenclature')/(k+'.tsv')) for k in ['forms','chinese-origins','name-analysis','english-precedents','dossiers']}
tables['rendering-candidates']=projected
tb={k:tread(V/'candidate/termbase'/(k+'.tsv')) for k in ['entities','terms','aliases','term-variants','relations']}
sources={x['source_id']:x for x in tread(V/'candidate/research/sources.tsv')}
ids=[x['item_id'] for x in recs]
oldsub=p.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables={**tables,'rendering-candidates':rr},research_source_metadata=sources,termbase_tables=tb)
if oldsub!=base['subject_sha256']: raise RuntimeError('frozen v M3 subject does not reproduce')
oldhash={x['item_id']:x['item_subject_sha256'] for x in recs}
newhash={i:p.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb) for i in ids}
newsub=p.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
changed=[i for i in ids if oldhash[i]!=newhash[i]]
if changed!=['NOM-000053']: raise RuntimeError(f'unexpected subject changes: {changed}')

candidate=json.loads(json.dumps(base,ensure_ascii=False)); cmap={x['item_id']:x for x in candidate['item_records']}
r=cmap['NOM-000053']; n3=r['n3_rendering_design']; n3['candidate_ids']=list(n3['candidate_ids'])+[newid]
n3['selected_rendering_id']=newid;n3['selected_candidate_english']=r['selected_english'];n3['selected_candidate_strategy']=row['strategy']
n3['projection_gap']={'field':'rendering-candidates.tsv individual N3 fields','selected_english':r['selected_english'],'historical_exact_row':{'rendering_id':old53['rendering_id'],'english_form':old53['english_form'],'strategy':old53['strategy'],'status':old53['status'],'preserved_unchanged':True},'new_proposed_row_id':newid,'projected_fields':['rendering_id','item_id','english_form','strategy','status'],'remaining_fields':['register','semantic_review','ecological_review','phonology_review','morphology_review','false_association_review','derivatives','review_receipt_id'],'reason':'Later locked P selects the exact same English string. A new proposed row preserves the old rejected row. Only the exact-match strategy is transcribed; group-level tests are not copied as item-specific text.'}
for x in candidate['item_records']: x['item_subject_sha256']=newhash[x['item_id']]
candidate['subject_sha256']=newsub

exact_rows=[]
for x in recs:
    rid=x['n3_rendering_design']['selected_rendering_id']
    if rid:
        hit=next((y for y in by[x['item_id']] if y['rendering_id']==rid),None)
        if not hit or hit['english_form']!=x['selected_english']: raise RuntimeError('existing selected REND drift')
        exact_rows.append({'item_id':x['item_id'],'rendering_id':rid,'english_form':hit['english_form'],'strategy':hit['strategy'],'status':hit['status']})
if len(exact_rows)!=9: raise RuntimeError('expected nine exact preexisting rows')

owner_blanks=[]
for x in recs:
    op=x['owner_projection']
    if not op.get('canonical_owner_id'):
        owner_blanks.append({'item_id':x['item_id'],'zh_form':x['locked_literary_record']['zh_form'],'canonical_owner_id':'','exact_zh_entity_candidates':op.get('exact_zh_entity_candidates',[]),'exact_zh_term_candidates':op.get('exact_zh_term_candidates',[]),'disposition':'keep blank; exact Chinese similarity is not identity authority; no TERM/ENT assignment or merge'})
if len(owner_blanks)!=28: raise RuntimeError('expected 28 owner blanks')

source_specs={
'N2E-DILA-NIRVANA':('https://glossaries.dila.edu.tw/search?commit=Search&locale=en&term=%E6%B6%85%E6%A7%83&utf8=%E2%9C%93','C-S06','DDB headword, Lotus Sutra glossary, and Soothill/Hodous entries were read; supports only full 涅槃/nirvana, not standalone 涅.'),
'N2E-DILA-KALPA':('https://glossaries.dila.edu.tw/search?commit=Search&locale=en&term=%E5%8A%AB&utf8=%E2%9C%93','C-S07','Time-unit/kalpa dictionary records were read as a negative control; does not drop 劫 or determine local count/order/mechanism.'),
'N2E-ZHUQUE-VANGOETHEM':('https://kyushu-u.elsevierpure.com/en/publications/the-four-directional-animals-in-east-asia-a-comparative-analysis/','C-S10','Kyushu University author/publication record and abstract only; supports Vermilion Bird parent name/south association, not the novel’s count, fire mechanism, or hierarchy.'),
'N2E-ZUO-LEGGE':('https://www2.iath.virginia.edu/saxon/servlet/SaxonServlet?chunk.id=d2.13&doc.lang=english&source=xwomen%2Ftexts%2Fchunqiu.xml&style=xwomen%2Fxsl%2Fdynaxml.xsl&toc.id=d2.13','C-S08','Legge Zuo Zhuan, Duke Xuan year 3, Book VII/III/third narrative was read; supports political image only, not direct borrowing or the coined stage name.'),
'N2E-ZUO-DURRANT-WILLIAMS':(['https://brill.com/display/book/9789004523562/BP000013.pdf','https://uwapress.uw.edu/book/9780295999159/zuo-tradition-zuozhuan/'],'C-S09','The alias combines two references. C did not read the cited Brill pages or Durrant et al. pp.601–603; no new positive claim is recorded.'),
}
source_gaps=[x for x in gaps if x.get('package')=='0079' and x.get('table')=='research/sources.tsv']
if {x['candidate_source_id'] for x in source_gaps}!=set(source_specs): raise RuntimeError('source alias set differs from locked gap list')
source_rows=[]
for g in source_gaps:
    loc,section,limit=source_specs[g['candidate_source_id']]
    source_rows.append({'source_id_alias':g['candidate_source_id'],'item_ids':g['item_ids'],'locator':loc,'accessed_at':'2026-10-06','reviewed_source_limit':limit,'source_limits_locator':{'path':'build/cli-construction/m3-bounded-literary-counters-20261007-i/job-01/source-limits.md','section':section},'missing_field':'canonical source registry row / SRC-* identifier mapping','disposition':'retain original alias; no source row created because N2E-* fails the standard SRC-[A-Z0-9-]+ contract and no canonical mapping is locked.'})
route_sha=h(N/'derived-use-routing.jsonl')
route_rows=len((N/'derived-use-routing.jsonl').read_text(encoding='utf-8').splitlines())

unresolved_rows=[]
for x,exact in unresolved:
    q=choices[x['item_id']]
    unresolved_rows.append({'item_id':x['item_id'],'zh_form':q['zh_form'],'selected_english':x['selected_english'],'projectable_fields':['english_form (exact locked P choice)'],'existing_candidate_rows':[{'rendering_id':z['rendering_id'],'english_form':z['english_form'],'strategy':z['strategy'],'status':z['status']} for z in by.get(x['item_id'],[])],'missing_fields':['new rendering_id','strategy','register','semantic_review','ecological_review','phonology_review','morphology_review','false_association_review','derivatives'],'available_locked_P_text':{k:q.get(k) for k in ['producer_choice','meaningful_alternative','n3_local_function','producer_reason','use_policy','n2','current_forms']},'locator':{'path':'build/cli-construction/m3-reviewed-representation-20261007-n/job-02/item-choices.jsonl','sha256':locks[N/'item-choices.jsonl'],'item_id':x['item_id']},'disposition':'Do not allocate a REND ID or construct a schema row without an explicitly supported strategy. The English choice is already recorded; this is not a request to redo 84 literary choices.'})
rem53={'item_id':'NOM-000053','zh_form':choices['NOM-000053']['zh_form'],'selected_english':rec53['selected_english'],'proposed_rendering_id':newid,'projected_fields':['rendering_id','item_id','english_form','strategy','status'],'strategy_source':{'rendering_id':old53['rendering_id'],'strategy':old53['strategy'],'historical_status':old53['status'],'old_row_changed':False},'missing_fields':['register','semantic_review','ecological_review','phonology_review','morphology_review','false_association_review','derivatives','review_receipt_id'],'available_locked_P_text':{k:choices['NOM-000053'].get(k) for k in ['producer_choice','meaningful_alternative','n3_local_function','producer_reason','use_policy','n2','current_forms']},'disposition':'New proposed row only; exact P phrase and exact-match strategy are projected. Historical rejected row remains unchanged; no per-item six-test values are invented.'}

rem={'schema_version':1,'scope':'M3-N2N4-0079 partial mechanical projection; accepted status unchanged.','status':'job-local candidate; not accepted; no receipt created','counts':{'items':94,'forms':14,'existing_exact_selected_rows':9,'initial_missing_rendering_rows':85,'new_proposed_rows':1,'English choices with no complete candidate row':84,'source_alias_gaps':5,'canonical_owner_blanks':28,'route_rows':route_rows,'route_sha256':route_sha},'preexisting_exact_selected_rows':exact_rows,'NOM-000053_remaining_fields':rem53,'selected_english_without_safe_row':unresolved_rows,'source_registry_gaps':source_rows,'canonical_owner_blanks':owner_blanks,'preserved_limits':{'all_14_forms':'unchanged as locked','usage_routes':'all rows and selectors unchanged','383P77':'bounded unresolved; no complete English unit or new term selected','M1_M2':'B571 / D82B / F0CA unchanged','other_packages':'0078 and 0080 untouched'}}

twrite(O/'row-diff.tsv',head,[row]);jwrite(O/'producer-candidate.json',candidate);jwrite(O/'remaining-fields.json',rem)

# Replace only the derivative 0079 gap descriptions; all other package gaps remain as in v.
gout=[]
for g in candidate.get('remaining_projection_gaps',[]):
    if g.get('package')!='0079': gout.append(g);continue
    if g.get('table')=='rendering-candidates.tsv' and g.get('item_id')=='NOM-000053':
        gout.append({'package':'0079','package_id':'M3-N2N4-0079','item_id':'NOM-000053','table':'rendering-candidates.tsv','field':'register, semantic_review, ecological_review, phonology_review, morphology_review, false_association_review, derivatives, review_receipt_id','candidate_id':newid,'selected_english':rec53['selected_english'],'disposition':'New proposed row binds exact later-P wording and directly matched strategy; old rejected row remains unchanged; listed fields still lack per-item evidence.','blocking':True})
    elif g.get('table')=='rendering-candidates.tsv':
        q=dict(g);q['field']='rendering_id, strategy, register, semantic_review, ecological_review, phonology_review, morphology_review, false_association_review, derivatives';q['disposition']='Exact later-P English is retained; no unique same-string row supplies strategy, so no candidate row is constructed.';gout.append(q)
    else:gout.append(g)
candidate['remaining_projection_gaps']=gout
jwrite(O/'producer-candidate.json',candidate)

# Recompute after the final candidate gap-list update (subject excludes this descriptive gap list).
projected_hash=h(O/'producer-candidate.json')
snapshot=R/'data/editorial/m2-chinese-nomenclature-snapshot.json'
if h(snapshot)!=vl['current_m2_snapshot_sha256'] or route_sha!=base['whole_book_use_summary']['route_sha256']: raise RuntimeError('M2 or route binding drift')
if vl['current_m2_chinese_projection_sha256']!='F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C': raise RuntimeError('M2 Chinese projection drift')

exact_md='\n'.join(f"| {x['item_id']} | {x['rendering_id']} | {x['english_form']} | {x['strategy']} | {x['status']} |" for x in exact_rows)
report=f'''# 0079 现有字段保义投影（job-local，未接受）

## 投影结果

- 范围仅为0079：94项、14个forms。0078与0080没有改动。
- 原85个REND缺口中，只有NOM-000053的现行P选择Qi Condensation Stage与一条旧英语完全相同，且该行有明确strategy。新增REND-003601，状态proposed；旧REND-000135保留rejected，不提升旧行状态。
- 其余84项的英语选择已在候选中逐项保留，但没有精确同词行提供strategy，因此不造完整REND行。逐项P选择、比较、理由、N2来源及实际用法限制见remaining-fields.json；这84项不是重做文学选择任务。
- 新行REND-003601仍缺register、五项逐行N3评语、derivatives及review receipt。组级六项测试没有被复制成逐项套话。
- 5个来源ID仍无正式source行；28个canonical_owner_id保持空。来源URL、2026-10-06访问日、实际审读范围和限制以及缺字段原因见remaining-fields.json。

## 保持不变的9个精确行

| Item | REND | English | Strategy | Existing status |
|---|---|---|---|---|
{exact_md}

## 标准检查与锁定边界

- 使用标准nomenclature_item_subject_sha256和m3_n2n4_batch_subject_sha256重算；仅NOM-000053的item subject变化。用m3_n2n4_batches核对0079正式成员仍与94项锁稿相同。
- D82B/F0CA/B571按v锁定proof复用，本job没有再次调用M2 gate；中文projection、14 forms、{route_rows}条实际路由及其条件保持原样，383P77仍未决。
- ID范围已核正式表与v候选均未占用；只用0079预留REND-003601。未分配ENPR、TERM、ENT、DOS，也未用0080段。
- 未跑全M3 QA或assemble；未写根表、receipt、accepted状态。需真正P确认后再由独立C/A审裁。当前调用不签receipt、不序列化task ID；本次身份以宿主thread.started为准。

交接锁及各文件哈希见handoff-locks.json与standard-checks.json。
'''
(J/'projection.md').write_text(report,encoding='utf-8')
print(json.dumps({'new_rendering_id':newid,'exact_rows':len(exact_rows),'unresolved_selected_english':len(unresolved_rows),'source_gaps':len(source_rows),'owner_blanks':len(owner_blanks),'projected_subject':newsub,'candidate_sha256':projected_hash},ensure_ascii=False,indent=2))
