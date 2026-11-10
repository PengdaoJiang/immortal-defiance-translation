import pathlib,json,hashlib,subprocess,sys,copy,datetime,collections
R=pathlib.Path.cwd(); D=R/'data/editorial/m6/v07/counter-692-707-continuation-20261110'; P=R/'data/editorial/m6/v07/read-692-707-continuation-20261110'; H='b028aaaf61de9e72b38df2ffe7457e8a376a5292'; T='/root/continue_m6_reading/review_v07_692_707'
sha=lambda b:hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git',*args],cwd=R)
def identity(path,revision=None):
 b=git('show',revision+':'+path) if revision else (R/path).read_bytes()
 x={'path':path,'bytes':len(b),'sha256':sha(b)}
 if revision:x.update(commit=revision,git_blob=git('rev-parse',revision+':'+path).decode().strip())
 return x
pi=json.loads((P/'input-locks.json').read_text()); pr=json.loads((P/'output-locks.json').read_text()); pc=json.loads((P/'changes.json').read_text()); pt=json.loads((P/'title-change.json').read_text())
expected_root={'path':str((P/'output-locks.json').relative_to(R)),'bytes':8469,'sha256':'868a903aac9c46020a8254afe929ac6159bbd21bd0aea6745b7a430d0b4b0d42'}
producer_files=[expected_root]+pr['outputs'];
for r in producer_files:
 x=identity(r['path']);assert all(x[k]==r[k] for k in ['path','bytes','sha256']),r['path']
deps=[];changed_at_C=[]
for i,r in enumerate(pi['direct_dependencies']):
 x=identity(r['path'],r['commit']); assert all(x[k]==r[k] for k in x),r['path']
 now=identity(r['path'],H)
 if now['sha256']!=x['sha256']:changed_at_C.append({'producer_dependency_index':i,'path':r['path'],'producer_sha256':x['sha256'],'counter_snapshot_sha256':now['sha256']})
 if i in [0,1,2]:x=now
 else:assert now['sha256']==x['sha256'],r['path']
 x['actual_read_scope']=r['actual_read_scope']
 if i==19:x['actual_read_scope']='complete original C, actual lines1-106; requested1-110 ends at106'
 x['producer_input_dependency_index']=i
 deps.append(x)
hist=[]
for r in pi['historical_original_inputs']:
 x=identity(r['path'],r['commit']);assert all(x[k]==r[k] for k in x),r['path'];x['actual_literary_scope']=r['actual_literary_scope'];hist.append(x)
sys.path.insert(0,'scripts/optimized_translation')
from mainline_bridge import Snapshot
from scoped_source import read
S=Snapshot(R,H); ids=[r['source_unit_id'] for r in pi['english_unit_inputs']]; sx=read(S,pi['source_index']['path'],pi['source_index']['sha256'],ids); assert sx['read_bytes']==907236
su={r['source_unit_id']:r for r in sx['units']}; sp={r['paragraph_id']:r for r in sx['paragraphs']}; eng={};ei=[]
for r in pi['english_unit_inputs']:
 old=identity(r['path'],r['commit']);assert all(old[k]==r[k] for k in old)
 x=identity(r['path'],H);assert x['sha256']==old['sha256']; b=S.read(r['path']);e=json.loads(b);u=r['source_unit_id'];eng[u]=e
 assert e['source_unit_id']==u and e['source_critical_sha256']==su[u]['critical_sha256']
 assert len(e['segments'])==su[u]['paragraph_count'] and r['source_unit_critical_sha256']==su[u]['critical_sha256']
 assert r['heading_critical']==su[u]['heading_critical'] and r['heading_anchor_sha256']==su[u]['source_anchor_sha256'] and r['source_heading_line']==su[u]['source_line_start']
 x.update(source_unit_id=u,actual_literary_paragraphs=r['actual_literary_paragraphs'],title_and_unit_notes_read=True,segment_notes_read_state=r['segment_notes_read_state'])
 ei.append(x)
target=pc['scope'];candidate=copy.deepcopy(eng);counts={};seen=set()
for u in target:
 e=eng[u];counts[u]={'paragraphs':len(e['segments']),'changed_en':0,'retained_en':0}
 for n,s in enumerate(e['segments'],1):
  p=u+'-P'+str(n).zfill(4);assert s['source_paragraph_ids']==[p] and s['target_segment_id']==u+'-T'+str(n).zfill(4) and p in sp and 'notes' not in s
for c in pc['changes']:
 u=pathlib.Path(c['path']).stem;n=int(c['pointer'].split('/')[2]);e=eng[u]['segments'][n];z=sp[c['source_ids'][0]]
 assert c['pointer']==f'/segments/{n}/en' and c['target_segment_id']==e['target_segment_id'] and c['target_segment_id'] not in seen;seen.add(c['target_segment_id'])
 assert c['before']==e['en'] and c['after']!=c['before'] and c['source_paragraph_ids']==c['source_ids']==e['source_paragraph_ids']
 assert c['source_critical_sha256']==z['critical_sha256'] and c['source_unit_critical_sha256']==su[u]['critical_sha256'] and c['zh_critical']==z['zh_critical']
 assert c['source_anchors']==[{'source_line':z['source_line'],'critical_sha256':z['critical_sha256'],'patch_ids':z['patch_ids'],'source_paragraph_id':z['paragraph_id']}]
 assert c['before_utf8_sha256']==sha(c['before'].encode()) and c['after_utf8_sha256']==sha(c['after'].encode())
 fi=identity(c['path'],H);assert c['base_file_bytes']==fi['bytes'] and c['base_file_sha256']==fi['sha256'] and c['base_git_blob']==fi['git_blob']
 candidate[u]['segments'][n]['en']=c['after'];counts[u]['changed_en']+=1
assert len(seen)==37 and len(pt['changes'])==1
t=pt['changes'][0];u=t['source_unit_id'];z=su[u];assert u=='SU-000704' and t['path']=='translation/en/units/'+u+'.json' and t['pointer']=='/chapter_title_en'
assert t['before']==eng[u]['chapter_title_en']=='Forming a Fleshly Body' and t['after']=='Forming a New Body'
assert t['source_heading_anchor']==u+'#heading' and t['source_line']==z['source_line_start']==45362 and t['source_title_zh']==z['title_zh']=='凝聚肉身' and t['heading_critical']==z['heading_critical']=='第718章 凝聚肉身' and z['patch_ids']==[]
assert t['source_anchor_sha256']==z['source_anchor_sha256'] and t['source_unit_critical_sha256']==z['critical_sha256']
assert sha(z['heading_critical'].encode()).upper()==z['source_anchor_sha256'] and t['before_utf8_sha256']==sha(t['before'].encode()) and t['after_utf8_sha256']==sha(t['after'].encode())
fi=identity(t['path'],H);assert t['base_file_bytes']==fi['bytes'] and t['base_file_sha256']==fi['sha256'] and t['base_git_blob']==fi['git_blob']
candidate[u]['chapter_title_en']=t['after']
for u in target:
 counts[u]['retained_en']=counts[u]['paragraphs']-counts[u]['changed_en'];assert candidate[u]['notes']==eng[u]['notes']
 stripped=copy.deepcopy(candidate[u]);stripped['chapter_title_en']=eng[u]['chapter_title_en']
 for i,s in enumerate(stripped['segments']):s['en']=eng[u]['segments'][i]['en']
 assert stripped==eng[u]
assert sum(r['paragraphs'] for r in counts.values())==1010 and sum(r['retained_en'] for r in counts.values())==973
actual_extra=pi['actual_reading']['extra_source_scope']; assert sum(map(len,actual_extra.values()))==67
reading={'schema_version':1,'role':'counter-reading-scope','task_id':T,'fixed_git_revision':H,'scope_units':target,'per_unit_counts':counts,'target_bilingual_paragraphs_read_in_full':1010,'separate_continuous_candidate_english_pass':{'paragraphs':1010,'batches':[[692,693],[694,695],[696,697],[698,699],[700,701],[702,703],[704,705],[706,707]],'includes_title_candidate':True,'method':'A separate second complete English reading, not the first-pass bilingual display or programmatic coverage.'},'target_bilingual_titles_and_complete_unit_notes':16,'target_segment_notes_present':0,'target_segment_notes_missing_keys_read_and_preserved':1010,'complete_production_notes':['data/editorial/m5/local-20261029/v07-692-699/production-notes.md','data/editorial/m5/local-20261029/v07-700-707/production-notes.md'],'extra_bilingual_scope':actual_extra,'interface_paragraphs':40,'other_support_paragraphs':27,'total_distinct_bilingual_paragraphs':1077,'truncation_repairs':['First bilingual display:696P50-697P8 and702P61-703P3 reread explicitly.','Pchanges metadata reread all37 records in two bounded displays.','Original0079 A opening, historical0079 items8/9/10 and OTHER item8 reread after output truncation.'],'original_evidence_reading':'Exact necessary original prose, complete local P/C/A, selected historical records, current C/A dispositions and full P five-file chain read personally; input-locks lists own scopes. Full hashes authenticate files and do not claim whole-package reading.','inherited_only':'Predecessor676-691 A root/report read; its967 paragraphs and complete predecessor chain not reread or newly approved. No whole23-unit approval, no full nomenclature actual-use arrays, no new external source visit, no late source disclosure imported.','counter_disposition':{'support_exact_producer_en_changes':37,'support_retain_en':973,'support_title_changes':1,'mandatory_revisions':[],'new_holds':[],'notes_edits':0,'unit_notes_edits':0,'requires_new_independent_A':True,'installed':False}}
lock={'schema_version':1,'role':'counter-input-locks','task_id':T,'fixed_git_revision':H,'producer_base_git_revision':pi['base_git_revision'],'producer_task_id':pr['task_id'],'source_critical_sha256':pi['source_critical_sha256'],'producer_frozen_files':[dict(x,actual_read_scope='complete frozen file, personally read') for x in producer_files],'source_index':pi['source_index'],'source_access':'Snapshot + scoped_source.read; fresh never-existing /tmp pycache prefix asserted before every project import. Source original whole-file identities inherited from authenticated index; only selected ranges authenticated anew.','source_guards':pi['source_guards'],'source_files':pi['source_files'],'source_bytes_authenticated':sx['read_bytes'],'english_unit_inputs':ei,'selected_original_dependencies':deps,'historical_original_inputs':hist,'scope_document':str((D/'reading-scope.json').relative_to(R)),'bounds':'These are exact direct selected inputs and actual reading scopes, not copied upstream chain bodies. Current technical source-reader inputs are pinned to counter revision; literary originals remain their explicit unchanged pinned revision.'}
verification={'schema_version':1,'task_id':T,'kind':'bounded identity and in-memory candidate consistency only; not formal QA or preparation','fixed_git_revision':H,'observed_head':git('rev-parse','HEAD').decode().strip(),'producer_root_and_four_children_verified':True,'producer_direct_dependency_identities_verified':68,'selected_current_technical_changes':changed_at_C,'historical_original_identities_verified':6,'english_unit_inputs_unchanged_between_producer_base_and_counter_snapshot':23,'source_units_authenticated':23,'source_selected_bytes':sx['read_bytes'],'target_paragraphs':1010,'unique_en_changes':37,'retained_en':973,'title_changes':1,'source_paragraph_anchors_checked':37,'source_heading_anchors_checked':1,'source_title_heading':'第718章 凝聚肉身','source_title_line':45362,'source_heading_patch_ids':[],'complete_unit_notes_preserved':16,'segment_notes_missing_keys_preserved':1010,'noncandidate_fields_unchanged_in_memory':True,'formal_target_files_written':False,'formal_qa_prepare_native_rebuild_or_cold_admission_run':False,'valid':True}
for name,obj in [('reading-scope.json',reading),('input-locks.json',lock),('bounded-verification.json',verification)]:
 assert not (D/name).exists(),name
 (D/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(verification,ensure_ascii=False,indent=2));print('Created',[(n,(D/n).stat().st_size) for n in ['reading-scope.json','input-locks.json','bounded-verification.json']])
