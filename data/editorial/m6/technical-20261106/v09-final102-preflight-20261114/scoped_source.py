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

# Exact accepted V09 seven whole-unit commentary attachments, not generic notes.
V09_A_PIN = {'path': 'data/editorial/m6/v09/volume-adjudication-restart-20261113/output-locks.json', 'bytes': 3251, 'sha256': '254666cc37bdb7bbcb270287bf12c27e6dc39f5c75ce37d9f27efb608d34a73a'}
V09_P_PIN = {'path': 'data/editorial/m6/v09/volume-producer-final-20261114/output-locks.json', 'bytes': 5498, 'sha256': '85d0d808705702e5e696b1dcc81980029236df110edb68219c476886ebcd9c20'}
V09_C_PIN = {'path': 'data/editorial/m6/v09/volume-counter-restart-20261113/output-locks.json', 'bytes': 2998, 'sha256': 'b8a12a2de41973810942c6f32d8bddd798cd0e80d9bb5fd45197c08c22cfe428'}
V09_NOTE_PINS = {'translation/en/units/SU-001390.json': {'index': 71, 'before_sha256': '4b395c4d06f75e51df01b16a7e57061edc953e777011c4ef15daa9f8da43acae', 'after_sha256': 'dd7f84a47ac2e6618eddd10ed21f908cb19dab9b6d131bf587a0a6d7baade481', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-unit-notes-20261113/correction-SU-001390.md', 'bytes': 1369, 'sha256': '8c3e24d2f2f2a1f08acc6a0e83c9bec0c72b589fc0dc97891663bf61c311d48b'}}, 'translation/en/units/SU-001395.json': {'index': 73, 'before_sha256': 'd0791534e72b63b22c2f6cdde43ae2a0bc04e71066bd93494bd766eba7767ab6', 'after_sha256': 'f10133383d6d16f24a1bd2d2f3976e2f880a6719d6b215fedfa9b308c74ec09f', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-unit-notes-successor-20261113/correction-SU-001395.md', 'bytes': 3744, 'sha256': '4ff6a19b1315e9e63f426d5c2b208ac38eec3ea9b13f0ff67be4cd30e1335b36'}}, 'translation/en/units/SU-001396.json': {'index': 74, 'before_sha256': 'e94d7ec9fffc59fdc143456fd5161191170194a00d535739d32a000a0451e8a2', 'after_sha256': '45942a39595d802a37a8a4d0483ed218dfd520d4c8763695982c7a08e3b202f0', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-unit-notes-20261113/correction-SU-001396.md', 'bytes': 2246, 'sha256': '38af27e636e7a116ea302548ea3279459e3fb8e90ad91c0d750a4e3212ced721'}}, 'translation/en/units/SU-001404.json': {'index': 76, 'before_sha256': '3a7ac4d15781e4a7d7908d000da9b903627888d55a39d2aab6050b64d4e4d413', 'after_sha256': 'a474ed5767e949cca76dc77d9a0962ba8e938a66ea7a6e97a2be3655e33a408f', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001404.md', 'bytes': 1235, 'sha256': 'a34e47c444efe108ac2ac6c389e1078785c9ce64021dbb3a30ecec9cbf89c553'}}, 'translation/en/units/SU-001421.json': {'index': 83, 'before_sha256': '6ac7e8e4d969a16d5353455a5197903c2263afc0ddb7239718e3007b71b21740', 'after_sha256': '4d7160f48741f249aa754b4ed1a7a556b7ce0ec9bc4c6baaf71bbc5481b9fc73', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001421.md', 'bytes': 1655, 'sha256': 'd138c5336891d4ac3edc1dc56559eb0281c55ea88849d1e89d6317b8401e7603'}}, 'translation/en/units/SU-001441.json': {'index': 94, 'before_sha256': '466b8d08eee87d9608526595523b82beb8fec6e6a7a06667e2a57f86db992d3c', 'after_sha256': 'dc72d294b7a648432e067f2e4f3c57946ba8ec45b732b3bfd5f7a0335290b225', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001441.md', 'bytes': 1134, 'sha256': 'd72614228d803505644f4d6b0ed9370bee9e5367d3419ea7559125de054746cf'}}, 'translation/en/units/SU-001442.json': {'index': 95, 'before_sha256': '226871edaf08f2a3b123aaa7c2eab9015e071f53adcbd1c7a35069204ed7f6d7', 'after_sha256': '289127b0466b7585a13b3aeb3cb91b5c23adb2cd4512a12106ee61e180794306', 'attachment': {'path': 'data/editorial/m6/v09/producer-followup-tail-notes-20261114/correction-SU-001442.md', 'bytes': 1283, 'sha256': 'bb0a8374a262578b4f14427fafd11b40c3ffd929309c3204cf35be1b5c94ffe4'}}}

def _v09_whole_note(plan, change, by_unit, by_id):
 if plan.get('adjudication',{}).get('path')!=V09_A_PIN['path']:return False
 for actual,pin in ((plan['adjudication'],V09_A_PIN),):
  need(all(actual.get(k)==v for k,v in pin.items()),'V09 actual A identity for whole-unit source binding')
 components=plan.get('components');need(type(components)is list and len(components)==1,'V09 exact single P/C component')
 for name,pin in (('producer_output_lock',V09_P_PIN),('counter_output_lock',V09_C_PIN)):
  need(all(components[0][name].get(k)==v for k,v in pin.items()),'V09 actual P/C source-binding provenance')
 notes=[x for x in plan['changes'] if x.get('field_kind')=='unit_notes']
 need(len(plan['changes'])==102 and len(notes)==7 and {x['path'] for x in notes}==set(V09_NOTE_PINS),'V09 exact seven source-bound notes')
 path=change['path'];need(path in V09_NOTE_PINS,'V09 unknown note path');pin=V09_NOTE_PINS[path]
 need(change.get('source_binding')=='v09-exact-whole-unit-attachment/v1' and
      change.get('before_sha256')==pin['before_sha256'] and change.get('after_sha256')==pin['after_sha256'] and
      change.get('attachment')==pin['attachment'] and change.get('delta_path')==V09_P_PIN['path'].replace('output-locks.json','changes.json') and
      change.get('delta_pointer')=='/changes/%d'%pin['index'],'V09 exact note operation/attachment provenance')
 unit=change.get('target');need(unit in by_unit and change.get('source_unit_id')==unit and path=='translation/en/units/'+unit+'.json','V09 exact source unit')
 rows=[p for p in by_id.values() if p['source_unit_id']==unit]
 ids=[p['paragraph_id'] for p in rows]
 anchors=[{'source_paragraph_id':p['paragraph_id'],'source_line':p['source_line'],'critical_sha256':p['critical_sha256'],'patch_ids':p['patch_ids']} for p in rows]
 need(bool(rows) and change.get('source_ids')==ids and change.get('source_anchors')==anchors,'V09 complete exact whole-unit paragraph anchor coverage')
 return True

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
    if _v09_whole_note(plan,change,by_unit,by_id):
     unit_notes+=1;continue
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
