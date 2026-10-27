"""Twelve exact original-P HAU consumer repairs and attributed shared metadata."""
import copy,json,re,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
PRE=W/'all-scopes-v20';CL='F6F59C816354F04C0A9AF40AC3E358E09DB6976F3108A3048D53D732E72D6260';OUT=W/'all-scopes-v21'
CU=ROOT/'build/native-construction/m3-p-culture-techniques-20261013';SP=ROOT/'build/native-construction/m3-p-species-artifacts-20261013';MA=ROOT/'build/native-construction/m3-p-places-materials-20261013/materials-hau-current-return-20261013'
AUTHOR_C='/root/m3_p_culture_techniques';AUTHOR_S='/root/m3_p_species_artifacts';AUTHOR_M='/root/m3_p_places_materials';SOURCE='SRC-M3-HAU-SOUL'
INPUTS=[(CU/'literary-rework-20261013/hau-nine-consumers.md','46F7FC3711654016A0DA61CAE07CD3C8FB63B1CDAB9E68831E59FF76AADB9148'),(CU/'hau-publisher-interface-20261015.md','4DCFBB6D3332BF7EAC0F45B96BA0854627ED31A154FB46A2C9DD72D3335113F8'),(SP/'bounded-repairs-20261015/hau-species-190-and-abilities-48.md','B2C9F0DEF1857F3BC3D76378F0C5E567CFC89C4F7CAC8A9E26982C0C449B6076'),(SP/'hau-publisher-interface-confirmation-20261015.md','354DA2DC7416E13503742098E80E57CFCA25739C3FF278D460FEBCDF5FC3FA53')]
FORMAL='data/nomenclature/batches/attempts/'
BASES={'CULTURE':(FORMAL+'M3-N2N4-20261011-CULTURE.final-20261013.producer.json','123F900C4AFB6DCA6D6B8DCD6C7C907D00C590BD8C64A37463A3452A6B2EB84C'),'ALLUSIONS':(FORMAL+'M3-N2N4-20261011-ALLUSIONS.final-20261013.producer.json','67711EDED337A9741A81C05CB1536DF44A24E10C262DF9CADC92BDF03E1C0599'),'OTHER':(FORMAL+'M3-N2N4-20261011-OTHER.final-20261013.producer.json','382EBA0395137F678E10BE9346EB96E9118AF8F4FBA4740E85BE285F77F744F2'),'SPECIES':(FORMAL+'M3-N2N4-20261011-SPECIES.final-20261013.producer.json','F8D6D5831BB2A1246D1131946888472C5560C47960A7CFE09346B2614C88A97F'),'ABILITIES':(FORMAL+'M3-N2N4-20261011-ABILITIES.rework-01-20261013.producer.json','E8AD159149C849ECAB0800863865AEFAEE3589AF06061CEA672D34796A1995F1')}
AR=W/'evidence-archive-v25';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence';MAP=ROOT/'build/cli-construction/m3-delivery-a-remainder-sol-20261015/job-01/measures-six-map-transport.json'

def main():
 assert not OUT.exists() and not AR.exists();locks=[verify(PRE/'output-locks.json',CL),verify(MA/'output-locks.json','193B2349976C8ECFC4D9BFA18E35089E590E10EC284ED01AB69763B421D62B2C')]
 for p,h in INPUTS:assert sha(p)==h
 docs={}
 for name,(path,h) in BASES.items():assert sha(ROOT/path)==h,(name,sha(ROOT/path));docs[name]=js(ROOT/path)
 mdeltas=jl(MA/'exact-current-delta.jsonl');mp=ROOT/mdeltas[0]['candidate_path'];assert sha(mp)==mdeltas[0]['candidate_sha256'];docs['MATERIALS']=js(mp)
 byitem={r['item_id']:(name,n,r) for name,d in docs.items() for n,r in enumerate(d['item_records'])}
 col,rows=load_table(PRE/'candidate-root/nomenclature/english-precedents.tsv');en={r['precedent_id']:r for r in rows};scols,srows=load_table(PRE/'candidate-root/research/sources.tsv');source=next(r for r in srows if r['source_id']==SOURCE);source_before=copy.deepcopy(source);ops=[];requesters={}
 def record(new,author,p):
  old=en[new['precedent_id']];assert old['source_id']==new['source_id']==SOURCE and old['item_id']==new['item_id'];name,n,ir=byitem[old['item_id']];prs=ir['exact_current_projection']['english_precedents'];at=next(j for j,x in enumerate(prs) if x['precedent_id']==old['precedent_id']);assert prs[at]==old
  requesters[old['item_id']]={'batch':name,'producer_task_id':author,'source_path':rel(p),'source_sha256':sha(p),'base_producer_sha256':sha(mp) if name=='MATERIALS' else BASES[name][1],'item_record_index':n,'precedent_index':at}
  for field,val in new.items():
   if val==old[field]:continue
   ops.append({'item_id':old['item_id'],'precedent_id':old['precedent_id'],'field':field,'before':old[field],'after':val,'pointer':f'/item_records/{n}/exact_current_projection/english_precedents/{at}/{field}',**requesters[old['item_id']]});old[field]=val
 text=INPUTS[0][0].read_text(encoding='utf-8-sig');quotes=re.findall(r'^> (.*)$',text,re.M);assert len(quotes)==2
 for line in text.splitlines():
  if not re.match(r'\| \d+ / ENPR-',line):continue
  parts=[x.strip() for x in line.strip('|').split('|')];item,ep=[x.strip() for x in parts[0].split('/')];new=copy.deepcopy(en[ep]);assert new['item_id']==f'NOM-{int(item):06d}'
  typ,status=parts[1].split('；');tb,ta=typ.split('→');sb,sa=status.split('→');assert new['evidence_type']==tb and new['status']==sb;new['evidence_type']=ta;new['status']=sa
  for field,val in zip(('locator','sense_scope','strengths','risks'),parts[2:]):assert val.startswith('`') and val.endswith('`');new[field]=val[1:-1]
  new['cultural_assumptions']=quotes[0];new['notes']=quotes[1];record(new,AUTHOR_C,INPUTS[0][0])
 stext=INPUTS[2][0].read_text(encoding='utf-8-sig');blocks=[json.loads(x) for x in re.findall(r'```json\s*(.*?)\s*```',stext,re.S)];assert len(blocks)==3
 for new in blocks[:2]:record(new,AUTHOR_S,INPUTS[2][0])
 new=copy.deepcopy(en['ENPR-001706'])
 for d in mdeltas:
  if 'precedent_id' in d['standard_row_key']:assert new[d['field']]==d['before'];new[d['field']]=d['after']
 record(new,AUTHOR_M,MA/'exact-current-delta.jsonl');assert len(requesters)==12
 # All shared prose remains literal and explicitly attributed. No P is credited with another P's access or exclusions.
 csource={}
 for line in text.splitlines():
  if line.startswith('| ') and any(line.startswith('| '+f+' |') for f in ('title','allowed_use','notes')):
   parts=[x.strip() for x in line.strip('|').split('|')];assert parts[1][1:-1]==source[parts[0]];csource[parts[0]]=parts[2][1:-1]
 msource={d['field']:d['after'] for d in mdeltas if 'source_id' in d['standard_row_key']};ssource=blocks[2]
 assert csource['title']==ssource['title']==msource['title']=='Governing the souls of Chinese modernity';assert source['publisher_or_owner']=='HAU / University of Chicago Press'
 source['title']=csource['title'];source_requests=[{'producer_task_id':AUTHOR_C,'scope':'CULTURE 94/112/141/221/296; ALLUSIONS 120/592; OTHER 1524/1526','fields':csource},{'producer_task_id':AUTHOR_S,'scope':'SPECIES 190; ABILITIES 48','fields':ssource},{'producer_task_id':AUTHOR_M,'scope':'MATERIALS 1525','fields':msource}]
 for field in ('allowed_use','notes'):source[field]=' '.join('['+r['producer_task_id']+'; '+r['scope']+'] '+r['fields'][field] for r in source_requests)
 sourceops=[{'source_id':SOURCE,'field':f,'before':source_before[f],'after':source[f],'composition':'Literal concatenation of the three real original-P field requests with exact responsibility labels; no new literary synthesis. Publisher resolved by the two locked interface notes.'} for f in ('title','allowed_use','notes')]
 assert [(r['precedent_id'],r['item_id']) for r in rows if r['source_id']==SOURCE]==[(r['precedent_id'],r['item_id']) for r in tsv(PRE/'candidate-root/nomenclature/english-precedents.tsv') if r['source_id']==SOURCE]
 assert en['ENPR-000195']['evidence_type']=='attested' and en['ENPR-000195']['status']=='verified';assert all(en[x]['status']=='verified' for x in ('ENPR-000157','ENPR-000368'))
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.iterdir():
  if p.is_file() and (p.suffix=='.tsv' or p.name=='successor-id-allocation.jsonl'):shutil.copyfile(p,OUT/p.name)
 write_tsv(dest/'nomenclature/english-precedents.tsv',col,rows);write_tsv(dest/'research/sources.tsv',scols,srows);mat=dest/'materialization';savejl(mat/'hau-twelve-original-P-ENPR-operations.jsonl',ops);save(mat/'hau-shared-source-operations.json',sourceops);save(mat/'hau-exact-source-requests-and-interface.json',{'requests':source_requests,'resolved_publisher_before_and_after':source['publisher_or_owner'],'exact_interface_files':[{'path':rel(p),'sha256':h} for p,h in (INPUTS[1],INPUTS[3])],'source_before':source_before,'source_after':source,'future_original_P_confirmation_required':True})
 projections=[]
 for i,req in sorted(requesters.items()):
  name,n,r=byitem[i];cur=copy.deepcopy(r);cur['exact_current_projection']['english_precedents']=[x for x in rows if x['item_id']==i]
  for j,s in enumerate(cur['exact_current_projection']['linked_sources']):
   if s['source_id']==SOURCE:cur['exact_current_projection']['linked_sources'][j]=copy.deepcopy(source)
  projections.append({'item_id':i,'original_P_request':req,'before_record':r,'current_record':cur,'boundary':'Only exact current ENPR and HAU source projection changed here; later complete package must include other separately authorized repairs. No final P signature, guard or acceptance.'})
 np,tables,owners,tb,sources=model(dest);_,pt,po,ptb,ps=model(PRE/'candidate-root');changed=[]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=po,tables=pt)
  b=np.nomenclature_item_subject_sha256(i,'M3',item_owners=po,tables=pt,research_source_metadata=ps,termbase_tables=ptb);a=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if b!=a:changed.append({'item_id':i,'before':b,'after':a})
 assert {x['item_id'] for x in changed}==set(requesters)
 for r in projections:
  r['current_record']['item_subject_sha256']=next(x['after'] for x in changed if x['item_id']==r['item_id']);r['current_record']['effective_HAU_original_P_authority']=r['original_P_request']
 savejl(mat/'hau-twelve-current-item-projections.jsonl',projections)
 for p in (dest/'materialization').rglob('*'):
  prior=PRE/'candidate-root'/p.relative_to(dest)
  if p.is_file() and prior.exists():assert sha(p)==sha(prior)
 # Append exact HAU P/interface files and the six complete MEASURES maps; signed P bytes are untouched.
 previous=W/'evidence-archive-v24/installation-root'/TARGET/'archive-index-v23.json';assert sha(previous)=='B30EE4CB3DA77E3C7BC7165279BB370AB05CF08802F4F79E1D0D5C0AB67BA5DA';idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def add(p,h,role):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v24'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);row={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':role,'installed':False};idx['files'].append(row);known.add((rel(p),h));added.append(row)
 for p,h in INPUTS:add(p,h,'Exact original-P HAU consumer request or mutually resolved metadata interface; original author retained')
 for path,h in BASES.values():add(ROOT/path,h,'Actual signed antecedent only; not a signature for changed HAU current bytes')
 for r in locks[1]['files']:add(ROOT/r['path'],r['sha256'],'Exact original places-P HAU local request, original responsibility retained')
 maps=js(MAP);assert len(maps['checks'])==6;mapchecks=[]
 for check in maps['checks']:
  decl=check['AA_declaration'];p=ROOT/decl['path'];assert sha(p)==decl['sha256'];data=jl(p);assert len(data)==decl['line_count'];targets=sum(len(r['targets']) if decl['target_container']=='targets[*]' else 1 for r in data);assert targets==decl['target_row_count'];add(p,decl['sha256'],'Complete original MEASURES map under already-current AA priority and all-target selectors; not a new literary judgment');mapchecks.append({'declaration':decl,'whole_original_hash_verified':True,'physical_rows':len(data),'target_rows':targets})
 add(MAP,sha(MAP),'Independent mechanical six-map transport finding; not literary authorship');save(AR/'measures-six-map-archive-repair.json',{'actual_signed_MEASURES_P_unchanged':maps['producer_sha256'],'maps':mapchecks,'target_row_total':sum(x['target_rows'] for x in mapchecks),'current_AA_precedence_and_selectors_unchanged':True,'no_new_unique_occurrence_or_adoption_count_claimed':True})
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['current_addition_scope']='Exact HAU consumer/interface requests and six complete MEASURES map originals; no change to signed P/C/A bytes or other literary interfaces.';archive=AR/'installation-root'/TARGET/'archive-index-v24.json';save(archive,idx);save(AR/'qa.json',{'added_files':added,'script_sha256':sha(Path(__file__))});files_lock(AR)
 report={'mechanical_task_id':TASK,'consumer_count':12,'ENPR_field_operations':len(ops),'shared_source_field_operations':3,'publisher_unchanged_by_two_original_P_agreement':True,'literal_attributed_source_prose_no_literary_synthesis':True,'changed_M3_items':changed,'all3355_M2_unchanged':True,'all_prior_raw_and_current_use_and_condition_files_byte_unchanged':True,'141_limited_positive_and112_296_analytical_verified_preserved':True,'no_guard_or_final_P_signature_or_acceptance':True,'archive_output_lock_sha256':sha(AR/'output-locks.json'),'archive_index_sha256':sha(archive),'six_measures_maps_byte_archived_without_changing_signed_P':True}
 save(OUT/'qa.json',report);save(OUT/'input-locks.json',{'locks':locks,'exact_original_P_inputs':[{'path':rel(p),'sha256':h} for p,h in INPUTS],'signed_antecedents':BASES,'measures_mechanical_transport_input':{'path':rel(MAP),'sha256':sha(MAP)},'script_sha256':sha(Path(__file__))});files_lock(OUT);print(json.dumps({**report,'output_lock_sha256':sha(OUT/'output-locks.json')}),flush=True)

if __name__=='__main__':main()
