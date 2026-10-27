"""Compile this A's declared dispositions and read-only mechanical evidence locally.

This is not a transformation of formal nomenclature or source text. Literary
decisions are stated in adjudication.md; this script only binds them to inputs.
"""
from read_locked import *
import csv, subprocess, io, contextlib, runpy, collections

assert not (JOB/'handoff-locks.json').exists(), 'Frozen delivery must not be rewritten'
A='01a12964-d550-7660-88e7-66f7479b1ea4'
def readj(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def jl(p):return [json.loads(l) for l in p.read_text(encoding='utf-8-sig').splitlines() if l.strip()]
def writej(name,obj):
 (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def writet(name,fields,rows):
 with (JOB/name).open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
def ptr(obj,s):
 for k in s.lstrip('/').split('/'):
  k=k.replace('~1','/').replace('~0','~');obj=obj[int(k)] if isinstance(obj,list) else obj[k]
 return obj
def hashtext(s):return hashlib.sha256(s.encode()).hexdigest().upper()

event=jl(JOB/'stdout.jsonl')[0]
assert event=={'type':'thread.started','thread_id':A}
pcs={k:jl(path(k,'stdout.jsonl'))[0]['thread_id'] for k in ['BS','CC','CR','CV']}
assert len({A,*pcs.values()})==5
writej('identity-evidence.json',{'task_id':A,'identity_event':event,'source':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'source_line_1_based':1,'event_sha256_utf8_without_eol':hashtext((JOB/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0]),'P_C_task_ids':pcs,'distinct':True,'host_log_is_live_not_frozen':True})

# Reuse the reviewed, read-only package QA and capture its real stdout locally.
buf=io.StringIO()
with contextlib.redirect_stdout(buf):runpy.run_path(str(path('BS','qa.py')),run_name='__main__')
bsqa=json.loads(buf.getvalue());writej('package-qa-reproduction.json',{'executed_by_task_id':A,'script':path('BS','qa.py').relative_to(ROOT).as_posix(),'script_sha256':digest(path('BS','qa.py')),'upstream_report_identity_is_not_A':True,'report':bsqa})

subprocess.run([sys.executable,str(JOB/'verify_inputs.py')],check=True,capture_output=True,text=True,encoding='utf-8')
iv=readj(JOB/'input-verification.json')
bad=[r for r in iv['checks'] if not r['matches']]
assert len(bad)==2 and all(r['path']=='AGENTS.md' for r in bad)

cr=readj(path('CR','precise-delta.json'));cv=readj(path('CV','delta-dispositions.json'))
uses=readj(path('CR','use-bindings.json'))['records']
tsv=list(csv.DictReader(path('CV','use-review.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
assert len(cr['operations'])==len(cv['operations'])==182 and len(uses)==len(tsv)==175
for i,(o,c) in enumerate(zip(cr['operations'],cv['operations'])):
 assert c['producer_operation_index_0_based']==i and c['reviewed_operation']==o
 p=ROOT/o['path'];assert digest(p)==o['file_sha256'];s=o['selector']
 if 'line_1_based' in s:
  line=p.read_text(encoding='utf-8-sig').splitlines()[s['line_1_based']-1]
  assert hashtext(line)==s['line_sha256_utf8_without_eol'] and line.count(o['old'])==1
 else:assert ptr(readj(p),s['json_pointer'])==o['old']
for key in ['retained_BX_actual_fields','heading_interface']:
 for o,c in zip(cr[key],cv[key]):
  assert c['reviewed_field']==o
  p=ROOT/o['path'];assert digest(p)==o['file_sha256']
  assert ptr(readj(p),o['json_pointer'])==o.get('value',o.get('old'))
assert [x['reviewed_unit'] for x in cv['R2_source_units']]==cr['R2_source_units']

pars={x['paragraph_id']:x for x in jl(ROOT/'build/manifests/paragraphs.jsonl')}
heads={x['source_unit_id']+'#heading':x['heading_critical'] for x in jl(ROOT/'build/manifests/source-units.jsonl')}
context=jl(path('CV','review-source-context.jsonl'));cx={r['anchor']:r for r in context}
assert len(cx)==len(context)==518
for r in context:
 text=pars[r['anchor']]['zh_critical'] if r['anchor'] in pars else heads[r['anchor']]
 assert r['text']==text and r['text_sha256']==hashtext(text)
crctx=jl(path('CR','source-context.jsonl'))
assert len(crctx)==137
for r in crctx:assert cx[r['anchor']]['text']==r['text'] and cx[r['anchor']]['text_sha256']==r['text_sha256']
ccctx=jl(path('CC','chinese-context-read.jsonl'));ccunique={r['paragraph_id']:r for r in ccctx}
for r in ccctx:assert pars[r['paragraph_id']]['zh_critical']==r['zh_critical'] and hashtext(r['zh_critical'])==r['critical_sha256']
assert len(ccunique)==385
for i,(u,t) in enumerate(zip(uses,tsv)):
 assert u['upstream_index_0_based']==i==int(t['use_index_0_based'])
 assert int(t['operation_index_0_based'])==i+7
 assert t['source_anchor']==u['source_anchor'] and t['source_text_sha256']==u['source_text_sha256']
 assert t['consumed_surface']==u['consumed_surface'] and t['full_noun_construction']==u['full_noun_construction'] and t['contextual_short_form']==u['contextual_short_form']
 r=cx[u['source_anchor']];assert u['source_text_sha256']==r['text_sha256']
 assert r['text'][slice(*u['consumed_span'])]==u['consumed_surface']
 assert r['text'][slice(*u['upstream_span'])]==u['upstream_surface']
 assert cr['operations'][i+7]['new']==u['new_consumption'] and cr['operations'][i+7]['old']==u['old_consumption']
 assert t['C_reason']==cv['operations'][i+7]['C_reason'] and t['reason_group']==cv['operations'][i+7]['reason_group']
for r in cr['R2_source_units']:
 p=pars[r['source_anchor']];assert p['critical_sha256']==r['current_text_sha256']
 assert p['zh_critical'][slice(*r['span'])]==r['current_surface']
assert not cr['R2_source_units'][0]['current_B571_consumable_proposal']

index=[]
for lineno,line in enumerate(path('CC','review-index.md').read_text(encoding='utf-8-sig').splitlines(),1):
 if not (line.startswith('| NOM-') or line.startswith('| FORM-')):continue
 row=[x.strip() for x in line.strip('|').split('|')];iid,zh,cop,loc=row
 a='采用锁定有效P选择与全部局部限制；见adjudication.md A01–A05/A10'
 section='A01–A05/A10'
 if iid=='NOM-001390':a='采用CR/CV后继；旧R1退回沿根原A，不重新裁旧退回';section='A06'
 if iid in ['NOM-001006','NOM-003054','FORM-000020']:a+='；1518P10条件设计不可装当前B571，1537按CR新片段';section+='；A07/A08'
 if iid=='NOM-000544':a+='；中文解释继承根east-sea-local-final完整字段及有效理由';section+='；A09'
 if iid in ['NOM-001980','NOM-001738','FORM-000241','FORM-000473','FORM-000474']:a+='；中文局部只继承chinese-partial原A，不重签';section+='；A09'
 index.append({'id':iid,'zh_and_parent':zh,'C_line':lineno,'C_opinion_locked':cop,'P_location_locked':loc,'A_disposition':a,'A_reason_section':section,'A_task_id':A})
assert len(index)==424 and len({r['id'] for r in index})==424
fixeditems=list(csv.DictReader(path('W','inputs/place-items.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
fixedforms=list(csv.DictReader(path('W','inputs/place-forms.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
assert {r['id'] for r in index if r['id'].startswith('NOM')}=={r['item_id'] for r in fixeditems}
assert {r['id'] for r in index if r['id'].startswith('FORM')}=={r['form_id'] for r in fixedforms}
writet('item-form-adjudication.tsv',list(index[0]),index)

additional=[]
for lineno,line in enumerate(path('CC','additional-uses.md').read_text(encoding='utf-8-sig').splitlines(),1):
 if lineno not in range(9,78):continue
 c=[x.strip() for x in line.strip('|').split('|')];assert len(c)==3
 disposition='采用该行有效P称名及具体限制；全稿声源/条件同时适用，新增称名需合法装配去向，不造正式ID'
 if lineno==74:disposition='旧R1退回继承根；采用CR/CV的A06后继，原Nirvana选择不可消费'
 if lineno==77:disposition+='；A07现行可用，A08仅条件设计，1518当前安装未决'
 if lineno==38:disposition+='；东海中文限定继承根末次终裁A09'
 additional.append({'C_line':lineno,'naming_or_instance':c[0],'locked_P_and_C_proposal':c[1],'locked_location_and_limits':c[2],'A_disposition':disposition,'A_task_id':A})
assert len(additional)==69
writet('additional-adjudication.tsv',list(additional[0]),additional)

blocks=[]
for alias in ['W','AY','BS']:
 p=path(alias,'use-review.md');lines=p.read_text(encoding='utf-8-sig').splitlines()
 starts=[i for i,l in enumerate(lines,1) if l.startswith('#')]
 if not starts or starts[0]!=1:starts.insert(0,1)
 for j,start in enumerate(starts):
  end=starts[j+1]-1 if j+1<len(starts) else len(lines)
  blocks.append({'layer':alias,'path':p.relative_to(ROOT).as_posix(),'file_sha256':digest(p),'start_line':start,'end_line':end,'heading':lines[start-1],'A_disposition':'采用该完整块的有效文学判断，含实际称名/排除/实例/声源/条件；后层明确覆盖及CR精确片段、A08条件、A09原裁定优先；过程中的下一位置由同稿完成段收束','A_reason':'adjudication.md A01–A10；不是将该块召回锚全部认作名称','A_task_id':A})
writet('use-adjudication-index.tsv',list(blocks[0]),blocks)

delta=[]
for i,(o,c) in enumerate(zip(cr['operations'],cv['operations'])):
 decision='adopt-current-bounded-successor';reason='A06：共同头/场所层及其逐项声源、条件限制可采用'
 if i==5:decision='adopt-withdrawal-and-conditional-design-current-installation-unresolved';reason='A08：保共同名字，中文A已继承但未安装；不预签新定本和未来英语绑定'
 elif i==6:reason='A07：我方/那些对方及同时各控一部，不给比例、不写合作；保似及原因，源字歧义仍在'
 elif i>=7:reason='A06 '+c['reason_group']+'；该条C具体声音/条件与CR新consumption一同采用'
 delta.append({'operation_index_0_based':i,'reviewed_P_operation':o,'reviewed_C_disposition':c['C_disposition'],'reviewed_C_reason':c['C_reason'],'A_disposition':decision,'A_reason':reason,'A_task_id':A,'current_B571_installation_eligible':i!=5})
writej('delta-adjudications.json',{'adjudicator_task_id':A,'producer_task_id':pcs['CR'],'counter_reviewer_task_id':pcs['CV'],'producer_delta_sha256':digest(path('CR','precise-delta.json')),'counter_dispositions_sha256':digest(path('CV','delta-dispositions.json')),'operations':delta,'retained_BX_actual_fields':[{'exact_P_field':r,'A_disposition':'retain-exact-local-interface-only; no re-adjudication of all BX/CB titles'} for r in cr['retained_BX_actual_fields']],'heading_interface':[{'exact_P_field':r,'A_disposition':'retain-head; adopt explicit outer span in use173/174 only'} for r in cr['heading_interface']],'R2_source_units':cr['R2_source_units'],'formal_acceptance_written':False,'M3_passed':False})
outuses=[]
for i,(u,c) in enumerate(zip(uses,tsv)):
 outuses.append({'use_index_0_based':i,'operation_index_0_based':i+7,'exact_P_binding':u,'C_reason_group':c['reason_group'],'C_reason':c['C_reason'],'A_disposition':'adopt-exact-bounded-consumption','A_reason_section':'A06/'+c['reason_group'],'A_task_id':A})
writej('use-adjudications.json',{'adjudicator_task_id':A,'P_use_bindings_sha256':digest(path('CR','use-bindings.json')),'C_use_review_sha256':digest(path('CV','use-review.tsv')),'count':175,'records':outuses})

allpaths={r['path']:ROOT/r['path'] for r in iv['checks']}
directextra=['AGENTS.md','data/governance/schema.md','docs/workflow/nomenclature-research.md','data/governance/task-receipts.tsv','data/nomenclature/batches/attempts/M3-places-20261007-local-issues/adjudication.md','data/nomenclature/batches/attempts/M3-east-sea-20261011-local-issues/adjudication.md']
inherit={}
expectedA={'M3-places-20261007-chinese-partial':'F790DEC8B10FB0231F4B544FE1921DB9465C021D921EA221B7CCFD752850A62B','M3-1518-camp-20261011-chinese-final':'D3A60A752E89DA5CCE8AD640848AB003A6DB0446E210A52FBB4FBFBAF43067EF','M3-east-sea-20261011-local-final':'83D69002BF42A05ED7021C99ED95F298D197A9DC2203738C5C19E9DC9833BB3B'}
for name,h in expectedA.items():
 folder=ROOT/'data/nomenclature/batches/attempts'/name
 assert digest(folder/'adjudication.md')==h
 inherit[name]={'A_task_id':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85','adjudication_sha256':h,'disposition':'inherit-exact-scope-not-a-second-A','archived_files':[]}
 for p in sorted(folder.iterdir()):
  if p.is_file():
   rel=p.relative_to(ROOT).as_posix();allpaths[rel]=p
   inherit[name]['archived_files'].append({'path':rel,'sha256':digest(p),'reading':'A正文完整读；已裁P/C不重审，仅核归档字节和继承定位'})
for rel in directextra:allpaths[rel]=ROOT/rel
for a,n in [('BS','qa.py'),('BS','handoff.md'),('CC','chinese-context-read.jsonl'),('CV','review-source-context.jsonl'),('CR','source-context.jsonl')]:
 p=path(a,n);allpaths[p.relative_to(ROOT).as_posix()]=p
for rel in ['build/cli-construction/m3-artifacts-titles-local-producers-20261007-bx/job-02/producer.md','build/cli-construction/m3-org-chinese-titles-local-counter-20261007-cb/job-02/counter-review.md']:
 allpaths[rel]=ROOT/rel
inputs=[{'path':rel,'sha256':digest(p),'bytes':p.stat().st_size} for rel,p in sorted(allpaths.items())]
writej('input-locks.json',{'adjudicator_task_id':A,'binding':cr['binding'],'inputs':inputs,'inherited_adjudications':inherit,'historical_declared_lock_exceptions':bad,'rule_changes':'AGENTS及nomenclature-research与W固定输入的差分仅为2026-10-11分包A/交付授权，已实读差分；不修改历史锁，不构成文学源字漂移','scope':'Byte inventory is not a claim that every auxiliary evidence file was reread; actual literary/source reading is in reading-scope.md'})

receipts=(ROOT/'data/governance/task-receipts.tsv').read_text(encoding='utf-8-sig')
existing=[l for l in receipts.splitlines() if pcs['CC'] in l or pcs['CV'] in l]
assert not existing
writej('qa-report.json',{'adjudicator_task_id':A,'status':'passed-with-explicit-rule-document-drift-and-one-installation-hold','identity_distinct':True,'declared_path_checks':len(iv['checks']),'unique_declared_paths':len({r['path'] for r in iv['checks']}),'declared_mismatches':bad,'literary_and_source_lock_mismatches':0,'active_places':369,'forms':55,'additional_table_rows_not_unique_objects':69,'use_review_blocks':len(blocks),'canonical_recall':{'total':16642,'body':16529,'headings':111,'paratext':2,'not_actual_naming_count':True},'BS_additional_recall_unique':6249,'delta_operations_exact_P_C_equal':182,'delta_old_values_match':182,'uses_exact_P_C_and_current_source':175,'use_surface_counts':dict(collections.Counter(u['consumed_surface'] for u in uses)),'explicit_outer_span_expansions':sum(u['upstream_span']!=u['consumed_span'] for u in uses),'CV_context_body':516,'CV_context_headings':2,'CR_context_subset':137,'CC_context_rows':len(ccctx),'CC_context_unique':len(ccunique),'CC_context_overlap_with_CV':len(set(ccunique)&set(cx)),'A_direct_Chinese_unique_body':len(set(ccunique)|{a for a in cx if '#heading' not in a}),'A_direct_Chinese_headings':2,'current_1518_surface':pars['SU-001518-P0010']['zh_critical'],'current_1518_installable':False,'root_inherited_A_hashes':expectedA,'receipt_check':{'sha256':digest(ROOT/'data/governance/task-receipts.tsv'),'queried_C_task_ids':[pcs['CC'],pcs['CV']],'matching_lines':len(existing),'limited_scope':True},'formal_files_written':False,'M3_passed':False,'limits':'No literary verdict inferred by code; no future-byte approval; no global projection recomputation; Chinese edits remain uninstalled.'})
print(json.dumps({'item_forms':len(index),'additional_rows':len(additional),'use_blocks':len(blocks),'operations':len(delta),'uses':len(outuses),'input_files':len(inputs),'direct_Chinese_body':len(set(ccunique)|{a for a in cx if '#heading' not in a}),'QA':'passed; historic rule drift retained; 1518 blocked on current source'},ensure_ascii=False))
