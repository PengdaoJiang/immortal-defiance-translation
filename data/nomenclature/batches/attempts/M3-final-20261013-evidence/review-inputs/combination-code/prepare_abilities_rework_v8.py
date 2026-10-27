"""Exact original-P/actual-A bounded ABILITIES successor; no formal writes."""
import copy,json,shutil,sys
from pathlib import Path
from prepare_use_association import sha,sha_bytes,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import load_table,write_tsv
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
TASK='/root/m3_final_combination_astra';P=ROOT/'build/native-construction/m3-p-species-artifacts-20261013/abilities-adjudication-rework-20261013'
PRE=WORK/'all-scopes-v7';OUT=WORK/'all-scopes-v8';AR=WORK/'evidence-archive-v11'
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
BATCH='M3-N2N4-20261011-ABILITIES';BASE='data/nomenclature/batches/attempts/'+BATCH+'.rework-01-20261013'
OLDP=ROOT/('data/nomenclature/batches/attempts/'+BATCH+'.final-20261013.producer.json')
PHASH='E3970E9CAB0DC5AE655DD35799744412AE0E53E72760122D9403EE966139E161'
LOCK='EE0EE4FBF83D4DDC63C14FF98B334D0B3B4D0FCE4A0F9951A76B48E1713730E5'
IDS={'NOM-000036','NOM-000066','NOM-002695'}

def files_lock(folder):
 save(folder/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.rglob('*')) if p.is_file()]})

def main():
 assert not OUT.exists() and not AR.exists()
 prior=verify(PRE/'output-locks.json','79DA83C93F0F350B12BBB9337A3D1807AA0D8E1D1759F9F6FF9E08C58E116E3E')
 plock=verify(P/'output-locks.json',LOCK);ilock=verify(P/'input-locks.json',sha(P/'input-locks.json'))
 assert sha(OLDP)==PHASH
 old=js(OLDP);delta=jl(P/'owner-field-delta.jsonl');binding=jl(P/'producer-binding-delta.jsonl');conditions=jl(P/'conditional-carrier-additions.jsonl');uses=jl(P/'current-use-additions.jsonl');inherit=js(P/'unchanged-168-inheritance.json')
 assert (len(delta),len(binding),len(conditions),len(uses))==(4,6,3,3)
 assert {r['item_id'] for r in uses}=={r['item_id'] for r in conditions}==IDS
 assert inherit['inherited_item_count']==len(inherit['items'])==168
 # A historical signature is evidence, never copied as a current signature.
 checkdoc=copy.deepcopy(old)
 for d in delta:
  obj,key=pointer(checkdoc,d['producer_json_pointer']);assert obj[key]==d['before'];obj[key]=d['after']
 for d in binding:
  assert old['item_records'][int(d['json_pointer'].split('/')[2])]['item_id']==d['item_id']
  obj,key=pointer(checkdoc,d['json_pointer']);assert obj[key]==d['before'];obj[key]=copy.deepcopy(d['after'])
 byid={r['item_id']:r for r in checkdoc['item_records']}
 for r in uses:
  i=r['item_id'];assert r['associated_item_ids']==[i]
  assert r['standard_rendering_id']==byid[i]['selected_rendering_id']
  assert r['payload']['after']['current_use_scope']==byid[i]['n3_rendering_design']['current_use_scope']
  assert r['payload']['after']['conditional_carrier']==byid[i]['actual_uses']['conditional_carrier']==next(c for c in conditions if c['item_id']==i)
  for f in r['payload']['after']['current_owner_fields']:
   assert byid[i]['exact_current_projection']['promotion']['owner_rows'][0][f['field']]==f['value']
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for f in ('receipt-id-reservations.tsv','inherited-id-allocation-candidate.tsv','successor-id-allocation.jsonl'):shutil.copyfile(PRE/f,OUT/f)
 cols,terms=load_table(dest/'termbase/terms.tsv');owners={r['term_id']:r for r in terms}
 for d in delta:
  owner=owners[d['owner_key']['term_id']];assert owner[d['field']]==d['before'];owner[d['field']]=d['after']
 write_tsv(dest/'termbase/terms.tsv',cols,terms)
 # Preserve all historical aggregate and additional records byte-for-byte.
 mat=dest/'materialization';oldconditions=jl(mat/'conditional-forms-and-local-limits.jsonl')
 assert not IDS&{r['item_id'] for r in oldconditions}
 for fname,newrows in [('conditional-forms-and-local-limits.jsonl',conditions)]:
  p=mat/fname;raw=p.read_bytes();assert raw.endswith(b'\n');p.write_bytes(raw+b''.join((json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8') for r in newrows))
 newextra=[];rawlines=(P/'current-use-additions.jsonl').read_bytes().splitlines()
 for n,r in enumerate(uses,1):
  tup=[r['route'],rel(P/'current-use-additions.jsonl'),sha(P/'current-use-additions.jsonl'),n]
  sk=sha_bytes(json.dumps(tup,ensure_ascii=False,separators=(',',':')).encode('utf-8'))
  newextra.append({'source_key_sha256':sk,'source_tuple':tup,'original_source':{'path':tup[1],'sha256':tup[2],'line_1_based':n},'raw_record_sha256':sha_bytes(rawlines[n-1]),'linked_item_ids':[r['item_id']],'packages':['abilities'],'current_projection':copy.deepcopy(r),'full_locked_handoff_record':copy.deepcopy(r),'effective_author_task_id':r['payload']['producer_task_id'],'aggregate_correspondences':[],'scope':'Exact same-P current-use carrier after actual-A required rework. New direct source record, not a unique-usage count; raw aggregate and old P/C/A untouched.'})
 extras=mat/'additional-current-use-projections.jsonl';raw=extras.read_bytes();assert raw.endswith(b'\n') and len(jl(extras))==332
 extras.write_bytes(raw+b''.join((json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8') for r in newextra))
 for name in ('owner-field-delta.jsonl','producer-binding-delta.jsonl','conditional-carrier-additions.jsonl','current-use-additions.jsonl','unchanged-168-inheritance.json'):shutil.copyfile(P/name,mat/('abilities-rework-'+name))
 savejl(mat/'abilities-rework-current-source-index.jsonl',newextra)
 # Dedicated new-attempt reservation; no future PROJECT number or old receipt is consumed.
 reserved=[]
 for number,role,suffix in [(6101,'producer','.producer.json'),(6102,'counter-reviewer','-counter/counter-review.json'),(6103,'adjudicator','-adjudication/adjudication.json')]:
  rid=f'RCP-20261013-{number}';assert not any(r['receipt_id']==rid for r in tsv(ROOT/'data/governance/task-receipts.tsv'))
  assert not any(r['reserved_receipt_id']==rid for r in tsv(PRE/'receipt-id-reservations.tsv'))
  reserved.append({'batch_id':BATCH,'role':role,'reserved_receipt_id':rid,'future_output_path':BASE+suffix,'reservation_only':'true'})
 write_tsv(OUT/'receipt-id-reservations-abilities-rework-01.tsv',list(reserved[0]),reserved)
 sys.path.insert(0,str(ROOT/'scripts'));import novel_pipeline as np
 assert sha(ROOT/'scripts/novel_pipeline.py')=='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
 tables={n:tsv(dest/'nomenclature'/f'{n}.tsv') for n in np.NOMENCLATURE_TABLE_SCHEMAS};items={r['item_id']:r for r in tables['items']}
 tb={n:tsv(dest/'termbase'/f'{n}.tsv') for n in np.TERMBASE_TABLE_SCHEMAS};oldtb=copy.deepcopy(tb);oldtb['terms']=tsv(PRE/'candidate-root/termbase/terms.tsv')
 sources={r['source_id']:r for r in tsv(dest/'research/sources.tsv')}
 formal={n:tsv(ROOT/'data/nomenclature'/f'{n}.tsv') for n in ('items','forms','chinese-origins','name-analysis')};formalitems={r['item_id']:r for r in formal['items']}
 changed=[]
 for i in items:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=items,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=formalitems,tables=formal)
  before=np.nomenclature_item_subject_sha256(i,'M3',item_owners=items,tables=tables,research_source_metadata=sources,termbase_tables=oldtb)
  after=np.nomenclature_item_subject_sha256(i,'M3',item_owners=items,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if before!=after:changed.append({'item_id':i,'before':before,'after':after})
 assert {r['item_id'] for r in changed}==IDS
 for r in inherit['items']:
  item=byid[r['item_id']];assert item['item_subject_sha256']==r['item_subject_sha256'] and item['selected_rendering_id']==r['selected_rendering_id']
  assert item==next(x for x in old['item_records'] if x['item_id']==r['item_id'])
 for prefix in ('nomenclature','research','materialization/raw-use'):
  for p in (dest/prefix).rglob('*'):
   if p.is_file():assert sha(p)==sha(PRE/'candidate-root'/p.relative_to(dest))
 for name in ('current-use-payloads.jsonl','source-association-index.jsonl'):
  assert sha(mat/name)==sha(PRE/'candidate-root/materialization'/name)
 save(OUT/'input-locks.json',{'locks':[prior,plock,ilock],'actual_predecessor_producer':{'path':rel(OLDP),'sha256':PHASH},'script_sha256':sha(Path(__file__))})
 save(OUT/'qa.json',{'mechanical_task_id':TASK,'changed_M3_items':changed,'unchanged_M2_item_count':len(items),'unchanged_old_A_adopted_items':168,'owner_field_changes':4,'exact_P_bindings_to_apply':6,'new_current_direct_sources':newextra,'old_43723_aggregate_current_and_raw_unchanged':True,'old_332_additional_records_unchanged':True,'new_additional_count':335,'new_conditional_carriers':3,'no_guard_claimed_yet':True,'no_literary_acceptance':True})
 files_lock(OUT)
 print(json.dumps({'candidate_lock':sha(OUT/'output-locks.json'),'changed_M3_items':changed}),flush=True)
 # Bounded archive: actual closed P/C/A, exact new P packet and named old literary sources.
 previous=WORK/'evidence-archive-v10/installation-root'/TARGET/'archive-index-v9.json';assert sha(previous)=='9320A8DE35906347F083D75333DCA62BB7C4464CA02CA2AD6F38DC1319483169'
 idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[];source_only=[]
 def add(path,digest,role):
  assert sha(path)==digest
  if (rel(path),digest) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v10'/rel(path);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dst)
  row={'original_path':rel(path),'sha256':digest,'bytes':path.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':role,'installed':False};idx['files'].append(row);known.add((rel(path),digest));added.append(row)
 for locked in (ilock,plock):
  add(ROOT/locked['path'],locked['sha256'],'Exact same-P rework input/output lock; historical responsibility unchanged')
  for r in locked['files']:
   if r['path']=='build/manifests/paragraphs.jsonl':
    source_only.append({**r,'archive_disposition':'Generated immutable-source dependency version lock retained; exact44 literary source paragraphs are fully archived in actual A source-2695-current.jsonl. Not full-book reading or duplicate corpus archive.'});continue
   add(ROOT/r['path'],r['sha256'],'Exact P-named ABILITIES A/C/P dependency or full same-P rework payload; original author/bytes retained, no current acceptance')
 # Verify every bounded substantive/input component is either byte-archived or explicitly the corpus-version lock.
 assert all((r['path'],r['sha256']) in known or r['path']=='build/manifests/paragraphs.jsonl' for r in ilock['files']+plock['files'])
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)}
 idx['abilities_rework_bounded_archive']={'original_P_lock_sha256':LOCK,'actual_closed_A_sha256':inherit['effective_A_sha256'],'added_files':len(added),'corpus_version_locks_not_duplicated':source_only,'boundary':'Only actual P/C/A bundle and exact dependencies enumerated in the original P rework input lock, plus new P outputs. All original bytes/identities/limits preserved; no claim of rereading all literature or current acceptance.'}
 archive=AR/'installation-root'/TARGET/'archive-index-v10.json';save(archive,idx)
 save(AR/'qa.json',{'mechanical_task_id':TASK,'input_locks':[plock,ilock],'added_files':added,'corpus_version_locks_not_duplicated':source_only,'all_catalogue_hashes_checked':len(idx['files']),'script_sha256':sha(Path(__file__))});files_lock(AR)
 print(json.dumps({'archive_lock':sha(AR/'output-locks.json'),'index_sha256':sha(archive),'new_archived_files':len(added)}),flush=True)

if __name__=='__main__':main()
