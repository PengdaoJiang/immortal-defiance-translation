import pathlib,sys,json,copy,hashlib,subprocess
sys.path.insert(0,str(pathlib.Path('scripts/optimized_translation').resolve()))
from mainline_bridge import Snapshot,sha
from scoped_source import read
O=pathlib.Path('data/editorial/m6/v08/read-939-954-continuation-20261110');BASE='73b468c49935d34c5fa9284f6c922270134b7390';T='/root/advance_translation_m6/produce_v08_939_954';I='../pinned-source-index-v2.json';H='9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca';s=Snapshot('.',BASE,I,H);idx=json.load(open(I));source=read(s,I,H,[f'SU-{n:06d}' for n in range(938,956)]);U={v['source_unit_id']:v for v in source['units']}
def lock(p):
 b=pathlib.Path(p).read_bytes();return dict(path=str(p),bytes=len(b),sha256=sha(b))
full=['AGENTS.md','docs/workflow/optimized-translation.md','docs/workflow/translation-production.md','docs/editorial/translation-style-guide.md','data/editorial/m6/v08/adjudication-923-938-continuation-20261110/output-locks.json','data/editorial/m6/v08/adjudication-923-938-continuation-20261110/adjudication.md','data/editorial/m6/v08/installation-923-938-continuation-20261110.md','data/editorial/m5/local-20261030/v08-939-946/production-notes.md','data/editorial/m5/local-20261030/v08-947-954/production-notes.md']
for domain in ['data/editorial/m5/local-20261030/v08-939-946/local-issues-01','data/editorial/m5/local-20261030/v08-947-954/local-issues']:full+=sorted(str(p) for p in pathlib.Path(domain).rglob('*') if p.is_file())
N='data/nomenclature/batches/attempts/'
full += [N+'M3-places-20261011-delegated-final/adjudication.md']+[N+'M3-cultural-transfer-20261022-evidence/'+role+'/'+family+'/'+file for role,file in [('P-self','producer.md'),('A','adjudication.md')] for family in ['emptiness-family','nirvana-three-realms']]
sections={
'M3-places-20261007-local-issues/original-evidence/01a1146c-1b1a-74d2-b4c8-9b0d8c312534/producer.md':list(range(330,343)),
'M3-places-20261011-delegated-final/additional-adjudication.tsv':[31,65],
'M3-species-20261007-complete/decisions-inherited.md':[11,16,39,100],
'M3-cultural-20261011-complete/P-BL-producer.md':[45,46,47,120,182,253,297],
'M3-cultural-20261011-complete/P-BL-use-decisions.md':[39,52,53,54,55,56,57,58],
'M3-cultural-20261011-complete/P-BZ-producer.md':[29,32,83],
'M3-cultural-20261011-complete/P-BZ-use-decisions.md':[137,219,273,427,428,429],
'M3-abilities-20261007-complete/producer-inherited.md':[96,97,98,99,125,237,251,253,255,263,271,405,415,433,469,720],
'M3-abilities-20261007-complete/counter-item-review.md':[11,19,29,47,83,109,110,146],
'M3-techniques-20261011-delegated-final/dispositions.tsv':[57,58,78,178,221,222,313,314,546],
'M3-techniques-20261011-delegated-final/original-evidence/01a11600-c1a8-7021-beb5-2532c12b1479/selections.tsv':[57,58,78,178,221,222,313,314],
'M3-techniques-20261011-delegated-final/adjudication.md':[112,113,114,115,116,117,138],
'M3-materials-20261007-complete/producer-choices.md':[120,121,122,123],
'M3-places-20261007-local-issues/original-evidence/01a1154b-0615-7310-a33f-60e1ccc150a7/producer.md':[19,20,21,22,23],
'm3-artifact-naming-20261007/resumed-natural-producers/artifact-naming.md':[136,250],
'm3-artifact-naming-20261007/three-natural-packages/artifact-naming.md':[143],
'M3-formations-20261007-complete/original-evidence/01a11487-b554-7472-adff-ac8376b8e09c/formation-renderings.tsv':[14,59,60,61],
'M3-other-20261007-complete/original-evidence/01a115a4-fd20-7ed3-adef-4851dc6fbba5/literary.md':[49],
'M3-N2N4-0080-20261007-bounded/original-evidence/01a11438-38e4-70f3-97a4-b78922e15bee/remaining-originals/item-decisions-53F5ED65DA6B.jsonl':[39,40,42,73,74]}
sel={'PLACES.m5-three-existing-20261022':[40,56,57,103,109,110,214,271,274,295,296,334],'SPECIES.cultural-20261022':[0,5,28,79],'CULTURE.cultural-20261022':[15,25,57,71,76,80,123,184],'ABILITIES.cultural-20261022':[4,12,22,40,76,102,103,139],'TECHNIQUES.m5-eight-source-20261023':[55,56,76,176,219,220,311,312],'0080.next-locals-20261025':[39,40,42,74,75],'MATERIALS.cultural-20261022':[111,112,113,114],'ARTIFACTS.m5-eight-source-20261023':[75,207,266],'FORMATIONS.cultural-20261022':[12,57,58,59],'ORGANIZATIONS.cultural-20261022':[7,29,30,37,52,178],'OTHER.cultural-20261022':[14,83],'TITLES.cultural-20261022':[60,138,241]}
names=[]
for stem,ii in sel.items():
 p=N+'M3-N2N4-20261011-'+stem+'.producer.reading.json';v=json.load(open(p));a=N+'M3-N2N4-20261011-'+stem+'-adjudication/adjudication.json'
 if stem.startswith('0080.'):a=N+'M3-N2N4-20261011-0080.next-locals-20261025/adjudication/dot-20261028/adjudication.json'
 names.append(dict(category=stem.split('.')[0],reader=lock(p),expanded_original=v['original'],reader_source_git_commit=v['source_git_commit'],current_adjudication=lock(a),indices_0_based=ii,read_fields=['exact_current_projection/item/zh_form','exact_current_projection/selection (complete)','current A item_adjudications[index] (complete)']))
units=[];notes=[];missing=0
for n in range(939,955):
 uid=f'SU-{n:06d}';u=U[uid];path=f'translation/en/units/{uid}.json';d=s.doc(path)
 assert len(d['segments'])==u['paragraph_count']
 units.append(dict(source_unit_id=uid,paragraph_count=u['paragraph_count'],source_unit_critical_sha256=u['critical_sha256'],source_heading_anchor_sha256=u['source_anchor_sha256'],source_lines=[u['source_line_start'],u['source_line_end']],target=s.evidence(path),source_title_zh=u['title_zh'],target_title_en=d['chapter_title_en'],unit_notes=d['notes']))
 for t in d['segments']:
  if 'notes'in t:notes.append(dict(target_segment_id=t['target_segment_id'],source_paragraph_ids=t['source_paragraph_ids'],notes_bytes=len(t['notes'].encode()),notes_sha256=sha(t['notes'].encode())))
  else:missing+=1
interfaces=[]
for n,a,b in [(938,45,54),(955,1,10)]:
 uid=f'SU-{n:06d}';u=U[uid];interfaces.append(dict(source_unit_id=uid,first_paragraph=f'{uid}-P{a:04d}',last_paragraph=f'{uid}-P{b:04d}',paragraphs=b-a+1,complete_metadata_read=True,source_unit_critical_sha256=u['critical_sha256'],target=s.evidence(f'translation/en/units/{uid}.json'),limit='Only these ten paragraphs read bilingually; no whole adjacent-unit literary approval.'))
changes=json.load(open(O/'changes.json')); previews=[]
for c in changes['changes']:
 d=copy.deepcopy(s.doc(c['path']));k=int(c['pointer'].split('/')[2]);assert d['segments'][k]['en']==c['before'];d['segments'][k]['en']=c['after'];raw=(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode();previews.append(dict(target=c['path'],changed_segment=c['target_segment_id'],memory_only_candidate_bytes=len(raw),memory_only_candidate_sha256=sha(raw)))
# Bounded direct-input identity check, not literary or formal QA.
paths=set(full)|{N+x for x in sections}|{r[k]['path'] for r in names for k in ['reader','current_adjudication']}|{r['target']['path'] for r in units+interfaces}
head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
for p in paths:
 assert pathlib.Path(p).read_bytes()==s.read(p),p
 assert subprocess.check_output(['git','rev-parse',head+':'+p],text=True).strip()==s.ref(p),p
assert missing==921 and len(notes)==4
out=dict(schema_version=1,role='producer',producer_task_id=T,base_git_revision=BASE,observed_head=head,source=dict(api='Snapshot + scoped_source.read',index=lock(I),selected_unit_scope=[f'SU-{n:06d}' for n in range(938,956)],selected_read_bytes=source['read_bytes'],index_bytes=source['index_bytes'],files={k:{f:v[f] for f in ['path','bytes','sha256','git_blob']} for k,v in idx['files'].items()},guards=idx['guards'],import_policy='Every project import used -B and a unique [historical staging path omitted]* prefix checked nonexistent before launch; no cache deletion.',limit='16 full source units 939–954 plus only two ten-paragraph interfaces. Whole source identities are not whole-source reading claims.'),full_read_units=units,interfaces=interfaces,reading=dict(bilingual='Complete 925 paragraphs, all source-unit metadata, all target metadata, all 16 titles and unit.notes, all four full segment notes and all missing keys.',candidate_english='Separate continuous pass from939 through954, 925 candidate paragraphs, all16titles and four complete notes, completed before final report/lock. Candidate prose unchanged thereafter.',linked_M5_production_notes_full=2,local_M5_originals_full=21),notes_states=dict(present=4,missing=missing,existing_full_note_locks=notes,policy='Preserve all four entire notes and all921 missing keys; no note operations.'),title_scope=dict(full_read=16,changed=0,policy='All sixteen exact title strings and unit.notes retained.'),full_read_files=[lock(p) for p in full],exact_original_file_sections=[dict(**lock(N+p),lines_1_based=ls) for p,ls in sections.items()],selected_current_naming=names,candidate_target_previews=previews,mechanical_scope=dict(direct_inputs_checked=len(paths),all_match_base_head_and_worktree=True,source_target_paragraph_count=925,paragraph_carriers=6,en_changes=6,notes_changes=0,title_changes=0,not_formal_QA=True),scope_limits=['No full naming-category, whole historical actual-use, whole18unit or whole-book literary reading claim. Selected current fields and separately listed exact original sections only.','Naming original expansion authenticates equality; it is not itself literary reading. Unchanged complete effective P/C/A responsibilities, uses, exclusions and remaining uncertainty are inherited, not newly signed.','No source repair; no dictionary/web visit in this pass. Historical professional-source readings remain their original authors responsibility.','Prior V08 A and installation through938 inherited; no re-review of old927. Old930 elder/youth and hand/bead causal misstatements and931 living-timbers report misstatement are not inherited.','Only this newP directory written. Parent is sole formal outlet. Independent C/A required; M6 then stop.'])
(O/'input-locks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print('bytes',len((O/'input-locks.json').read_bytes()),'sourcebytes',source['read_bytes'],'current_items',sum(map(len,sel.values())),'full_files',len(full),'exact_sections',len(sections),'direct',len(paths),'head',head)
