from pathlib import Path
import json, hashlib
R=Path(__file__).resolve().parents[4]; D=Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def ref(p): return {'path':p.relative_to(R).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size}
def write(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if (D/'output-locks.json').exists():
 for x in json.loads((D/'output-locks.json').read_text('utf-8'))['files']: assert ref(R/x['path'])==x
 raise SystemExit('Frozen output verified; no overwrite.')
base=R/'build/native-construction/m3-final-combination-astra-20261013/standard-package-materials-v15'
q=json.loads((base/'qa.json').read_text('utf-8')); p=R/q['producer_path']
assert sha(p)=='CA92D7BE9DC698DA8B9D4195F9D16039CBD41694DD140FA0662D521C211D43EF'
o=json.loads(p.read_text('utf-8')); ix=next(i for i,x in enumerate(o['item_records']) if x['item_id']=='NOM-001525'); assert ix==65
x=o['item_records'][ix]['exact_current_projection']; e=x['english_precedents'][0]; s=x['linked_sources'][0]
assert e['precedent_id']=='ENPR-001706' and e['source_id']==s['source_id']=='SRC-M3-HAU-SOUL'
assert x['selection']['english_main']=='Mountain-and-Sea Tree Essence'
en={
 'sense_scope':'Excluded historical discovery comparison for NOM-001525; not a current English precedent for the selected Mountain-and-Sea Tree Essence or for a general soul/spirit taxonomy.',
 'locator':'Historical discovery locator not adopted: no verified HAU passage supports this item\'s proposed soul/spirit distinction. The locked bibliographic correction reports abstract/metadata access only; no full-article reading is claimed here.',
 'cultural_assumptions':'No doctrine or soul-vocabulary taxonomy from this source is adopted for NOM-001525. The tree, its dead soul, and the countable resource are distinguished by the novel and the effective CL/CT/local-A chain.',
 'strengths':'No current positive evidentiary support is claimed from this record; the former English proposal is retained solely for historical traceability.',
 'risks':'The former incorrect title and unsupported article-discussion locator must not be reused to certify a soul/spirit taxonomy or the selected resource name.',
 'status':'excluded',
 'notes':'Historical discovery M3M2R28-001525, original date 2026-08-26 retained. Current exclusion by /root/m3_p_places_materials on 2026-10-13 after the complete effective materials/tree chain; no new external access. Mountain-and-Sea Tree Essence and its local use conditions remain unchanged; old Spirit is not a parallel selection.'
}
src={
 'title':'Governing the souls of Chinese modernity',
 'allowed_use':'Correct bibliographic identity may be retained. NOM-001525 does not adopt this source as positive evidence for its name or soul/spirit distinction; any other substantive use requires its own locked item-specific evidence and limits.',
 'notes':'Andrew B. Kipnis. The earlier title Soul and the ancestral in Chinese thought was incorrect. The locked species P/C of 2026-10-07 report abstract/metadata access and do not support the former linghun/jing/shen/hun/po article-discussion claim. This records their actual access responsibility, not new access or full-article reading by the current materials P; original accessed_at is preserved. ENPR-001706 is excluded for NOM-001525, not a project-wide prohibition on this URL.'
}
ops=[]
for prefix,row,after,key in [('english_precedents/0',e,en,{'precedent_id':'ENPR-001706'}),('linked_sources/0',s,src,{'source_id':'SRC-M3-HAU-SOUL'})]:
 for f,v in after.items():
  assert row[f]!=v
  ops.append({'producer_task_id':'/root/m3_p_places_materials','item_id':'NOM-001525','candidate_path':p.relative_to(R).as_posix(),'candidate_sha256':sha(p),'json_pointer':f'/item_records/{ix}/exact_current_projection/{prefix}/{f}','before':row[f],'after':v,'standard_row_key':key,'field':f,'scope':'NOM-001525 current N2; shared bibliographic identity coordinated by sole outlet, other consumers not adjudicated here'})
(D/'exact-current-delta.jsonl').write_text(''.join(json.dumps(z,ensure_ascii=False)+'\n' for z in ops),encoding='utf-8')
write(D/'current-rows.json',{'producer_task_id':'/root/m3_p_places_materials','item_id':'NOM-001525','english_precedent':dict(e,**en),'linked_source':dict(s,**src),'unchanged_selection':x['selection'],'limit':'No final package, independent C/A, formal receipt or acceptance is signed.'})
paths=[p,base/'qa.json',D/'producer.md',Path(__file__),R/'data/governance/schema.md',R/'data/nomenclature/schema.md']
for rel in [
 'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01/n2-sources.md',
 'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-01/choices.md',
 'build/cli-construction/m3-materials-complete-counter-20261007-an/job-01/n2-review.md',
 'build/cli-construction/m3-materials-complete-counter-20261007-an/job-01/counter-review.md',
 'data/nomenclature/batches/attempts/M3-materials-20261007-complete/adjudication.md',
 'build/cli-construction/m3-other-local-rework-20261007-cl/job-01/producer.md',
 'build/cli-construction/m3-other-allusions-chinese-counters-20261007-ct/job-01/counter-review.md',
 'build/cli-construction/m3-other-allusions-chinese-counters-20261007-ct/job-01/sources-and-limits.md',
 'data/nomenclature/batches/attempts/M3-other-20261011-local-final/adjudication.md',
 'build/cli-construction/m3-final-natural-producers-20261007-bp/job-02/n2-sources.md',
 'build/cli-construction/m3-ready-counters-species-local-20261007-by/job-01/n2-review.md',
 'data/nomenclature/batches/attempts/M3-species-20261007-complete/sources-inherited.md',
 'data/nomenclature/batches/attempts/M3-species-20261007-complete/source-review.md',
 'data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.final-20261013-adjudication/adjudication.md'
]:paths.append(R/rel)
write(D/'input-locks.json',{'producer_task_id':'/root/m3_p_places_materials','files':[ref(z) for z in paths],'reading_boundary':'See producer.md; input availability is not full-book or external-text rereading.'})
write(D/'checks.json',{'item_count':1,'precedent_count':1,'linked_source_count':1,'exact_field_operations':len(ops),'selected_English_unchanged':True,'historical_files_unchanged':True,'status_enum':'excluded','external_access_this_turn':False})
write(D/'output-locks.json',{'producer_task_id':'/root/m3_p_places_materials','files':[ref(z) for z in sorted(D.iterdir()) if z.is_file() and z.name!='output-locks.json']})
print(json.dumps({'output_lock':ref(D/'output-locks.json'),'input_lock':ref(D/'input-locks.json'),'ops':len(ops)},ensure_ascii=False))
