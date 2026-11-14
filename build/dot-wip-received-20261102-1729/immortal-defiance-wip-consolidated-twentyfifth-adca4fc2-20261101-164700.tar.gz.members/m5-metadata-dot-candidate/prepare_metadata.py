from pathlib import Path
import json, hashlib, sys
from datetime import datetime, timezone
sys.path.insert(0, '.')
from scripts import novel_pipeline as p
ROOT=Path('.')
OUT=Path('[historical staging path omitted]')
DOMAIN='data/editorial/m5/local-20261028/metadata'
def sha(data): return hashlib.sha256(data).hexdigest().upper()
def write(path,x):
 b=(json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode(); (OUT/path).write_bytes(b);return sha(b)
*_, corpus, critical=p._current_corpus_for_assembly()
source=p.build_metadata_source(corpus)
assert critical=='B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0'
assert source['source_metadata_sha256']=='E9B94EB1FFF5D5F5206A9360D5989966943240B22326CE91B5A07378054415B8'
assert len(source['items'])==23
english=[
'Title: Immortal Defiance',
'Author: Ergen',
'Synopsis:',
'The Way is made by human effort! After many twists and turns, young Wang Lin sets foot on the path of immortal cultivation despite his unremarkable aptitude. Beset by hardship, he relies on his keen mind as he struggles onward along the rugged road to immortality.',
'Yield, and remain mortal; defy, and become immortal. The difference lies in a single thought… Cultivating reality—what, in the end, is it that one cultivates?',
'Better to forget one another amid rivers and lakes!',
'Cultivating the Dao, cultivating immortality, cultivating reality. Supernatural powers, Dao arts, immortal methods.',
'Watch an ordinary boy, after many twists and turns, set foot on the path of immortal cultivation despite his unremarkable aptitude. Through hardship, he relies on his tenacity to press on along the rugged road to immortality.',
'Foundation seizure, killing, secret sects, battlefields, Ancient Gods… This is the story of how he climbs to the summit, step by step, and makes his name in the world of cultivation by his own strength.',
'This book chronicles the struggles of one of the great figures of his age in the world of cultivation—a biography centered on the “cultivation of the heart”!',
'Volume One: An Ordinary Boy',
"Volume Two: Blood Shadows on the Cultivator's Path",
'Volume Three: A Name Made on the Sea of Demonic Cultivation',
'Volume Four: Wind Sweeps the Last Clouds Away',
'Volume Five: Cultivation-Star Crystal',
'Volume Six: First Steps into Tianyun',
'Volume Seven: A Name That Shakes Luotian',
'Volume Eight: Secrets of the Alliance',
'Volume Nine: At the Summit of the Cloud Sea',
'Volume Ten: A Voice That Shakes the Inner Realm',
'Volume Eleven: Mysteries of the Distant Past',
'Volume Twelve: The Tenth Sun of Xiangang',
'Volume Thirteen: Where the Lamplight Fades',
]
meta={'schema_version':1,'metadata_translation_id':'META-EN-0001','source_metadata_sha256':source['source_metadata_sha256'],'status':'draft','segments':[{'target_segment_id':f'META-EN-T{i:04d}','source_ids':[s['source_id']],'en':en} for i,(s,en) in enumerate(zip(source['items'],english),1)],'notes':'M5 TR-META producer draft only. All 23 controlled metadata source items are aligned in source order. Production reasoning and exact inputs: data/editorial/m5/local-20261028/metadata/production-notes.md. Existing approved naming and its local usage limits are inherited; this metadata translation is not independently approved.'}
metasha=write('translation/en/metadata.json',meta)
scope=p.translation_work_package_scopes({'rows':[]},source)[0]
subject=p.translation_work_package_subject_sha256(milestone_id='M5',scope=scope,documents=[meta])
qa=p.validate_metadata_translation(source,translation_path=p.Path(str(OUT/'translation/en/metadata.json')),pilot_entry_authorized=True,formal_entry_authorized=True)
assert qa['valid'] and qa['source_items_covered']==23 and qa['empty_english_segments']==0 and not qa['warnings'],qa
paths=['docs/workflow/translation-production.md','schemas/metadata-translation.schema.json','scripts/novel_pipeline.py','data/editorial/patches.json','project.json','data/source/history/zh-critical-B180D6461297.txt','docs/editorial/translation-style-guide.md','docs/editorial/taste-profile.md','data/editorial/m3-english-naming-snapshot.json','data/editorial/pilot-approval.json','data/editorial/style-freeze.json','data/editorial/history/m5-local-successors-20261025/dot-next-locals-m4-install-20261028.json','data/nomenclature/items.tsv','data/nomenclature/rendering-candidates.tsv','data/nomenclature/name-analysis.tsv','data/nomenclature/dossiers.tsv','data/termbase/terms.tsv','data/termbase/entities.tsv']
for pack,suff in [('ALLUSIONS','cultural-20261022'),('CULTURE','cultural-20261022'),('PERSONS','cultural-20261022'),('ABILITIES','cultural-20261022'),('TECHNIQUES','m5-eight-source-20261023'),('SPECIES','cultural-20261022'),('ARTIFACTS','m5-eight-source-20261023'),('PLACES','m5-three-existing-20261022')]:
 base=f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{pack}.{suff}'
 paths += [base+'.producer.reading.json',base+'-adjudication/adjudication.json']
paths += ['data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/item-adjudication.md','data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/group-adjudication.md','data/nomenclature/batches/attempts/M3-N2N4-20261011-ALLUSIONS.cultural-20261022/current-assets/M3-N2N4-20261011-ALLUSIONS.final-20261013/actual-use-current.jsonl','data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BZ-producer.md','data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BZ-use-decisions.md','data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-CU-producer.md','data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BL-producer.md','data/nomenclature/batches/attempts/M3-persons-20261007-complete/inherited-decisions.md','data/nomenclature/batches/attempts/M3-abilities-20261007-complete/counter-item-review.md','data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/dispositions.tsv','data/nomenclature/batches/attempts/M3-species-20261007-complete/decisions-inherited.md','data/nomenclature/batches/attempts/m3-artifact-naming-20261007/resumed-natural-producers/artifact-naming.md','data/nomenclature/batches/attempts/M3-places-20261007-local-issues/original-evidence/01a1146c-1b1a-74d2-b4c8-9b0d8c312534/producer.md','data/nomenclature/batches/attempts/M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/M3-N2N4-20261011-PLACES.producer-C7CB673C39D4.json']
inputs=[]
for path in paths:
 b=(ROOT/path).read_bytes();row={'path':path,'sha256':sha(b),'bytes':len(b)}
 if path.endswith('.reading.json'):
  x=json.loads(b);row['reading_view_of']={'path':x['original']['path'],'sha256':x['original']['sha256'],'bytes':x['original']['bytes'],'git_commit':x['source_git_commit']}
 inputs.append(row)
manifest={'schema_version':1,'scope':scope,'producer_task_id':'/root/draft_m5_metadata','created_at_utc':datetime.now(timezone.utc).isoformat(),'proposed_domain_path':DOMAIN+'/input-manifest.json','source_critical_sha256':critical,'source_metadata':source,'source_method':'Standard read-only novel_pipeline._current_corpus_for_assembly() and build_metadata_source(); generated content matches the retained critical source. No build tree, baseline or formal files written.','inputs':inputs,'input_reading_limit':'Whole 23-item metadata source and complete applicable local naming clauses read. Input-file hashes identify byte versions, not a claim to have reread every item or the whole inherited P/C/A of those files. Current accepted results are consumed, not re-adjudicated. Original references inside reading views remain exact pinned historical evidence, not new copies or aliases.','output':{'path':'translation/en/metadata.json','sha256':metasha,'bytes':len((OUT/'translation/en/metadata.json').read_bytes())},'m5_subject_sha256':subject,'metadata_qa':qa,'limits':'M5 TR-META draft production only. No M6, metadata independent approval, PROJECT acceptance, receipt allocation, installation, project-title-field change, rights claim, external English edition/catalog, Git or remote operation.'}
insha=write(DOMAIN+'/input-manifest.json',manifest)
print(json.dumps({'metadata_sha256':metasha,'input_sha256':insha,'subject_sha256':subject,'qa':qa},ensure_ascii=False,indent=2))
