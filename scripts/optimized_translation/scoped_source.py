"""Bounded, authenticated source reads from already retained domain originals.

One explicit import scans pinned JSONL originals. Ordinary work reads only exact
selected byte ranges. Index authentication is supplied externally by the host;
this is mechanical source access, not a new literary approval or source repair.
"""
import csv,hashlib,io,json,pathlib,time
from mainline_bridge import Snapshot,need,sha,canonical,strict_json
SOURCE_FILES={'units':'data/source/history/source-units-8E0A7047DCB2.jsonl','paragraphs':'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl'}
SOURCE_GUARDS=['仙逆.txt','data/editorial/patches.json']
# One supported, previously admitted current source basis, not an inference that
# old history JSONL matches arbitrary later patches. A changed basis is rejected.
KNOWN_BASIS={'仙逆.txt':'128eb21cc9cfd7aa96adfa24d10ca186d237f092','data/editorial/patches.json':'17f019d870cd577768d581daca411ccf934eec46','data/source/history/paragraphs-BFB1F7BD9B4C.jsonl':'8cd1269448fddc7eb07cd40cf13cd9e3a488d08c','data/source/history/source-units-8E0A7047DCB2.jsonl':'7f758782301b3b461025d0588a3020750e0bb96a'}
def check_basis(snapshot):
 for path,oid in KNOWN_BASIS.items():need(snapshot.ref(path)==oid,'unsupported changed source basis; regenerate and independently admit matching source originals first')
def build(snapshot,output):
 check_basis(snapshot);start=time.monotonic();index={'format':'pinned-source-ranges/v1','guards':{p:snapshot.ref(p) for p in SOURCE_GUARDS},'files':{}}
 for kind,path in SOURCE_FILES.items():
  raw=snapshot.read(path,source_admission=True);ranges={};offset=0
  for line in raw.splitlines(keepends=True):
   row=strict_json(line);unit=row.get('source_unit_id');need(type(unit)is str,'source unit binding')
   if unit not in ranges:ranges[unit]={'offset':offset,'bytes':0,'rows':0}
   info=ranges[unit];need(info['offset']+info['bytes']==offset,'noncontiguous source unit')
   info['bytes']+=len(line);info['rows']+=1;offset+=len(line)
  for value in ranges.values():value['sha256']=sha(raw[value['offset']:value['offset']+value['bytes']])
  index['files'][kind]={'path':path,'git_blob':snapshot.ref(path),'bytes':len(raw),'sha256':sha(raw),'ranges':ranges}
 raw=canonical(index);pathlib.Path(output).write_bytes(raw)
 return {'index_sha256':sha(raw),'index_bytes':len(raw),'import_read_bytes':snapshot.read_bytes,'seconds':time.monotonic()-start}
def read(snapshot,index_path,index_sha,unit_ids):
 check_basis(snapshot);raw=pathlib.Path(index_path).read_bytes();need(sha(raw)==index_sha,'external source index hash');index=strict_json(raw);need(index['format']=='pinned-source-ranges/v1','source index format')
 for path,oid in index['guards'].items():need(snapshot.ref(path)==oid,'source changed; explicit new source admission required')
 out={};read_bytes=0
 for kind,entry in index['files'].items():
  need(snapshot.ref(entry['path'])==entry['git_blob'],'source original version changed');path=snapshot.repo/entry['path'];need(not path.is_symlink() and path.resolve().is_relative_to(snapshot.repo),'source path safety')
  rows=[]
  with path.open('rb') as f:
   for unit in unit_ids:
    info=entry['ranges'][unit];f.seek(info['offset']);chunk=f.read(info['bytes']);read_bytes+=len(chunk);need(sha(chunk)==info['sha256'],'selected source bytes changed')
    selected=[strict_json(x) for x in chunk.splitlines()];need(len(selected)==info['rows'] and all(x['source_unit_id']==unit for x in selected),'selected source identities');rows.extend(selected)
  out[kind]=rows
 for row in out['paragraphs']:
  need(sha(row['zh_critical'].encode()).upper()==row['critical_sha256'],'critical paragraph hash')
  need(sha(row['zh_diplomatic'].encode()).upper()==row['diplomatic_sha256'],'diplomatic paragraph hash')
 out['read_bytes']=read_bytes;out['index_bytes']=len(raw);return out

def candidate_source_anchors(plans, selected_source):
 """Pure source binding; paragraph, title and unit-note anchors stay separate."""
 by_id={r['paragraph_id']:r for r in selected_source['paragraphs']}
 by_unit={r['source_unit_id']:r for r in selected_source['units']}
 paragraphs=titles=unit_notes=0
 for plan in plans:
  for change in plan['changes']:
   if change.get('field_kind')=='unit_notes':
    unit=change.get('target');need(unit in by_unit,'candidate unit-note source unit missing');row=by_unit[unit]
    need(change.get('pointer')=='/notes' and change.get('path')=='translation/en/units/'+unit+'.json' and change.get('operation')=='replace' and change.get('before_present')is True and change.get('after_present')is True,'candidate unit-note whole-unit replacement mismatch')
    need(type(change.get('source_unit_critical_sha256'))is str and type(change.get('source_critical_sha256'))is str and change['source_unit_critical_sha256'].lower()==change['source_critical_sha256'].lower()==row['critical_sha256'].lower(),'candidate unit-note complete source unit hash mismatch')
    ids=change.get('source_ids');anchors=change.get('source_anchors')
    need(type(ids)is list and len(ids)==1 and type(ids[0])is str and ids[0] in by_id and by_id[ids[0]]['source_unit_id']==unit,'candidate unit-note affected paragraph mismatch')
    need(type(anchors)is list and len(anchors)==1 and type(anchors[0])is dict and set(anchors[0])=={'source_paragraph_id','source_line','critical_sha256','patch_ids'},'candidate unit-note exact affected anchor fields')
    anchor=anchors[0];paragraph=by_id[ids[0]]
    need(anchor['source_paragraph_id']==ids[0] and type(anchor['source_line'])is int and anchor['source_line']==paragraph['source_line'] and type(anchor['critical_sha256'])is str and anchor['critical_sha256'].lower()==paragraph['critical_sha256'].lower() and type(anchor['patch_ids'])is list and anchor['patch_ids']==paragraph['patch_ids'],'candidate unit-note affected source anchor mismatch');unit_notes+=1
   elif change.get('field_kind')=='chapter_title_en':
    unit=change.get('target');need(unit in by_unit,'candidate title source unit missing');row=by_unit[unit]
    need(change.get('pointer')=='/chapter_title_en' and change.get('path')=='translation/en/units/'+unit+'.json' and change.get('source_ids')==[unit+'#heading'],'candidate title heading identity mismatch')
    need(type(change.get('source_line'))is int and change['source_line']==row['source_line_start'] and change.get('source_title_zh')==row['title_zh'] and change.get('heading_critical')==row['heading_critical'],'candidate title source heading mismatch')
    need(type(change.get('source_critical_sha256'))is str and change['source_critical_sha256'].lower()==row['source_anchor_sha256'].lower()==sha(row['heading_critical'].encode()),'candidate title source heading hash mismatch')
    need(type(change.get('source_unit_critical_sha256'))is str and change['source_unit_critical_sha256'].lower()==row['critical_sha256'].lower(),'candidate title source unit hash mismatch');titles+=1
   else:
    need(type(change.get('source_ids'))is list and len(change['source_ids'])==1,'this candidate protocol requires one exact paragraph anchor')
    need(change['source_ids'][0] in by_id and by_id[change['source_ids'][0]]['critical_sha256'].lower()==change['source_critical_sha256'].lower(),'candidate source paragraph anchor mismatch');paragraphs+=1
 need(titles<=1,'at most one candidate title heading')
 result={'candidate_source_anchors_checked':paragraphs+titles+unit_notes,'candidate_paragraph_anchors_checked':paragraphs,'candidate_title_anchors_checked':titles}
 if unit_notes:result['candidate_unit_note_anchors_checked']=unit_notes
 return result

def qa(snapshot,plans,patches,pipeline,index_path,index_sha,output):
 """One scoped validation call for a prepared final candidate, no authority change."""
 import tempfile
 units=list(dict.fromkeys(p.rsplit('/',1)[1][:-5] for plan in plans for p in plan['scope_units']));source=read(snapshot,index_path,index_sha,units)
 anchors=candidate_source_anchors(plans,source)
 corpus=pipeline.Corpus(volumes=[],units=[pipeline.SourceUnit(**r) for r in source['units']],paragraphs=[pipeline.Paragraph(**r) for r in source['paragraphs']],paratext_paragraphs=[],coverage={})
 with tempfile.TemporaryDirectory(prefix='bounded-literature-qa-') as td:
  folder=pathlib.Path(td);targets=folder/'units';targets.mkdir()
  for unit in units:
   path='translation/en/units/'+unit+'.json';(targets/(unit+'.json')).write_bytes(patches.get(path,snapshot.read(path)))
  status=snapshot.read('data/alignment/status.tsv').decode('utf-8');reader=csv.DictReader(io.StringIO(status),delimiter='\t');selected=[r for r in reader if r['source_unit_id'] in units];need(len(selected)==len(units),'scoped status coverage')
  with (folder/'status.tsv').open('w',newline='',encoding='utf-8') as f:
   writer=csv.DictWriter(f,reader.fieldnames,delimiter='\t');writer.writeheader();writer.writerows(selected)
  start=time.monotonic();result=pipeline.validate_translation_units(corpus,translation_dir=targets,status_path=folder/'status.tsv',pilot_entry_authorized=False,formal_entry_authorized=False,validation_only=True);seconds=time.monotonic()-start
 result['scope_units']=units;result['source_selected_bytes']=source['read_bytes'];result['source_index_bytes']=source['index_bytes'];result['qa_seconds']=seconds;result['calls']=1;result['candidate_source_anchors_checked']=anchors['candidate_source_anchors_checked'];
 if anchors['candidate_title_anchors_checked'] or anchors.get('candidate_unit_note_anchors_checked',0):result.update(anchors)
 result['new_approval']=False
 pathlib.Path(output).write_bytes(canonical(result));need(result['valid'],'scoped existing QA failed');return result
