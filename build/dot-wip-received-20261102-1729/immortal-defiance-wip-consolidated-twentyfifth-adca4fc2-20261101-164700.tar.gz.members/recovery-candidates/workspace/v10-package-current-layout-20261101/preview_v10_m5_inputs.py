#!/usr/bin/env python3
"""V10-only mechanical preview; no receipt, execute, repo write or literary authorship.
Inventory may be partial. prepare-manifest fails until all 136 FORMAL drafts exist.
Root must supply the real volume producer; actual P freezes only after own work.
"""
from pathlib import Path
from datetime import datetime,timezone
from types import SimpleNamespace
from collections import defaultdict
import argparse,csv,io,json,re,hashlib,sys,tempfile,importlib.util
sys.dont_write_bytecode=True
# Existing native primitives are external read-only code, never copied or repaired.
# Lock every explicit transitive import BEFORE executing the inherited V05 module.
REUSE_DEPENDENCIES = {'[historical staging path omitted]': ('F219CACA7F175FE47F889F5FBB707ACDE52F31B5E7CB3193E3A7E4078AD51977', 30817), '[historical staging path omitted]': ('328FA05B4B4A74204D326338809234C233EA331D7E8EB7AB2C7C512660CEF025', 16085), '[historical staging path omitted]': ('2C227B51978216498091D7B79DDA53054B4A53F089BE72DE5C54A60E121971FF', 19476), '[historical staging path omitted]': ('1E2441E96D96158D973D1E8CC1948CE1432274D04EFE2A8D14EB8FF8A2F33268', 23668), '[historical staging path omitted]': ('9C8DA4C4849A9E9EF580007B2E905C3AF199F345AE322C241B2ACE3F1A0A1F6E', 28878), '[historical staging path omitted]': ('E9A9F37A53A2182BE306F43FF32FAAEFC30060B5181F1FBF357C2429F8578BA8', 15239)}
PIPELINE_DEPENDENCIES = {'scripts/novel_pipeline.py': ('67DC5192E24FA3C4DD36B78FC2E50A0B98BBB9F66805DF6A2D9D7E6014EA00C5', 1368420), 'scripts/project_paths.py': ('BDA9C55599E3B10F3590084E856627E49C0EBBCBFC21D1311C36513BF400ECAC', 6758), 'scripts/m3_m2_validation_reuse.py': ('7371C008EE54368C613066842DB8E0884A27A2425C738E7B736B01480623112B', 18171), 'scripts/pipeline_governance.py': ('62E58F463C382A6FF59A622EC8A40BEB81B566677CC05F21099C834856981E38', 55170), 'scripts/m2_recall_projection.py': ('42F9E5F309BBD15ACB0762E40E909F45B63D1EF78827BCC16FD361F20662BFF0', 25843)}
def verify_code_dependencies():
 for path,expected in REUSE_DEPENDENCIES.items():
  raw=Path(path).read_bytes()
  if (hashlib.sha256(raw).hexdigest().upper(),len(raw))!=expected:
   raise RuntimeError('Exact inherited code dependency changed: '+path)
verify_code_dependencies()
spec=importlib.util.spec_from_file_location('existing_v05_readonly_primitives','[historical staging path omitted]');v5=importlib.util.module_from_spec(spec);spec.loader.exec_module(v5)
verify_code_dependencies()
v=v5.v;require=v.require;digest=v.digest
def import_locked_pipeline(root):
 for path,expected in PIPELINE_DEPENDENCIES.items():
  raw=(root/path).read_bytes()
  require((digest(raw),len(raw))==expected,'Exact native pipeline dependency changed: '+path)
 p=v.import_pipeline(root)
 for path,expected in PIPELINE_DEPENDENCIES.items():
  raw=(root/path).read_bytes()
  require((digest(raw),len(raw))==expected,'Native pipeline changed during import: '+path)
 return p
IDS=[f'SU-{n:06d}' for n in range(1468,1604)];SCOPE='TR-V10';TEMPLATE=v5.TEMPLATE
MECHANICAL_PREPARER='/root/prepare_v10_package_layout'
DEFAULT_DOMAIN=None  # Only root may select the actual final volume producer/domain.
TASK_PATTERN=r'/root/[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*'
EXPECTED_UNITS=136;EXPECTED_PARAGRAPHS=8010;EXPECTED_TITLES=136
ACTUAL_PRODUCER='/root/resume_1307_1314_drafts'
DOMAIN='data/editorial/m5/local-20261031/v10-1596-1603/volume-input-manifest.json'
# Concrete new findings are still with their original chapter authors. Do not
# freeze a complete-looking population before these exact current edges exist.
CURRENT_NETHER_BEAST_SUCCESSOR_INPUTS=None
# Root identified necessary1470 note/1471 wording successors after the current
# snapshot. Until their exact retained direct interfaces are supplied, final
# preparation must not silently freeze the older complete-looking population.
CURRENT_REQUIRED_SUCCESSOR_BINDINGS=(
 {'path':'data/editorial/m5/local-20261031/v10-1468-1475/production-notes.md','bytes':65433,'sha256':'6AD9CDBD96567EF75D86E2B4F33434EDB0A7684E51F87464E095448C525E636F'},
 {'path':'data/editorial/m5/local-20261031/v10-1468-1475/local-issues/producer/1470-note-identity-clarification.json','bytes':5278,'sha256':'ABFD8545A1064754E0D4972BAF8BB86729E77C2E332D9EA180F67DDD7077FD10'},
 {'path':'data/editorial/m5/local-20261031/v10-1468-1475/local-issues/producer/1471-glimpsing-successor.json','bytes':8946,'sha256':'0779F7E71D0E7CBC190B95340099401D48ACA7C107789BE8E66CFA41EF38DB04'},
 {'path':'data/editorial/m5/local-20261031/v10-1468-1475/producer-scoped-qa-1471-glimpsing-successor.json','bytes':2135,'sha256':'9247A9900083D64A5F10845DFEB2AB06A7ADCD9C906DFC6C7E481C7624FC7C15'},
)
# Exact observed allocation/author contract; no history or alias discovery.
def batch_for_unit(uid):
 require(uid in IDS,'Unit outside exact V10 scope '+str(uid))
 lo=1468+((int(uid[3:])-1468)//8)*8
 return lo,lo+7

def expected_author(uid):
 lo,_=batch_for_unit(uid)
 if lo in (1476,1508,1532,1556,1580):return '/root/resume_1315_1322_drafts'
 if lo in (1484,1500,1524,1540,1564,1588):return '/root/resume_1331_1338_drafts'
 return '/root/resume_1323_1330_drafts'

def owner_for_notes(inputs,path):
 raw=inputs.read(path);lines=raw.decode('utf-8').splitlines();declarations=[]
 header=lines[:next((i for i,line in enumerate(lines) if line.startswith('## ')),len(lines))]
 label=r'(?:Original body author|task_id|Actual (?:literary )?(?:producer(?: task_id)?|author|task)|Producer|Author|P|作者|实际作者|真实(?:原)?作者|实际\s*P|真实\s*producer|接续制作／自核)'
 pattern=re.compile(r'^'+label+r'(?:\s*[:：]\s*|\s+)(?:(?:\*\*)?dot(?:\*\*)?,?\s*)?`?('+TASK_PATTERN+r')`?(?=$|[\s.,;:。；，])',re.I)
 for n,line in enumerate(lines,1):
  if line.startswith('## '):break
  match=pattern.match(line)
  if re.match(r'^'+label+r'(?:\s*[:：]\s*|\s+)',line,re.I):
   require(match,'Malformed explicit producer declaration in '+path)
  if match:declarations.append({'line':n,'text':line,'task_id':match.group(1)})
 require(declarations,'No explicit original producer declaration in '+path)
 require(len({x['task_id'] for x in declarations})==1,'Conflicting explicit producer declarations in '+path)
 scalar={key:[line[len(key)+1:].strip() for line in header if line.startswith(key+':')] for key in ('role','stage','formal_target')}
 if any(line.startswith('task_id:') for line in header):
  require(scalar['role']==['producer'] and scalar['stage']==['M5'],'Structured notes producer role/stage differs '+path)
  require(scalar['formal_target']==[path],'Structured production-note formal_target differs '+path)
 first=declarations[0]
 return {'path':path,'sha256':digest(raw),'bytes':len(raw),'notes_producer_task_id':first['task_id'],
         'owner_header_line':first['line'],'owner_header_text':first['text'],'producer_declarations':declarations,
         'boundary':'Explicit signer of this production evidence, not automatically the sole author of all inherited prose.'}

def volume_metadata(inputs, units):
 manifest_path='data/editorial/m5/local-20261028/metadata/input-manifest.json'
 raw=inputs.read(manifest_path);meta=json.loads(raw)
 require(digest(raw)=='F066D51B08B8F746810217B14F5CFCFA835C372DC7A317DE5137A4CE81E973FA','Retained TR-META manifest changed')
 inputs.check(meta['output']);doc=json.loads(inputs.read(meta['output']['path']))
 require(doc['status']=='draft','Inherited metadata is no longer the locked M5 draft')
 source=[x for x in meta['source_metadata']['items'] if x['source_id']=='V10-H']
 target=[x for x in doc['segments'] if 'V10-H' in x['source_ids']]
 require(len(source)==len(target)==1 and target[0]['source_ids']==['V10-H'] and target[0]['en'].strip(),'Missing/ambiguous V10 metadata mapping')
 require(source[0]['zh_critical']=='第十卷 '+units['SU-001468']['volume_title_zh']
         and digest(source[0]['zh_critical'].encode())==source[0]['critical_sha256'],'V10 generated heading/source hash mismatch')
 require(len({units[x]['volume_title_zh'] for x in IDS})==1,'V10 unit volume-title drift')
 return {'manifest':{'path':manifest_path,'sha256':digest(raw),'bytes':len(raw)},'output':meta['output'],
         'source':source[0],'target':target[0],'status':doc['status'],
         'boundary':'Existing TR-META draft/producer inherited unchanged; no new title translation or metadata approval.'}

def notes_for_unit(inputs,uid,saved=None):
 """Only required current edges from exact first line; later history is inert."""
 lo,hi=batch_for_unit(uid);n=int(uid[3:])
 if saved is None:return []
 require(isinstance(saved,str),'Unexpected V10 notes edge '+uid)
 first=saved.partition('\n')[0];prefix='M5 producer rationale: '
 first=first[len(prefix):] if first.startswith(prefix) else first
 edges=first.split('; ')
 expected_multi=n in (1556,1557)
 require(len(edges)==(2 if expected_multi else 1) and len(set(edges))==len(edges),'Wrong number/duplicate V10 first-note edges '+uid)
 for index,edge in enumerate(edges):
  inputs.path(edge)
  match=re.fullmatch(rf'data/editorial/m5/local-20261031/v10-{lo}-{hi}/([^/]+[.]md)',edge)
  require(match,'Unexpected V10 notes edge '+uid)
  name=match.group(1)
  expected=f'production-{uid}.md'
  if expected_multi:
   require(name==(expected if index==0 else 'production-current-forms-01.md'),'Wrong unit/current-forms edge order '+uid)
  else:require(name in ('production-notes.md',expected),'Wrong unit or unsupported V10 production-note filename '+uid)
  require(inputs.path(edge).is_file(),'Formal unit refers to absent production notes '+uid)
 return edges

def evidence_lines(inputs,path,fragments):
 raw=inputs.read(path);lines=raw.decode('utf-8').splitlines();selected=[]
 for fragment in fragments:
  found=[{'line':i,'text':line} for i,line in enumerate(lines,1) if fragment in line]
  require(len(found)==1,'Missing or ambiguous explicit responsibility evidence '+path+' :: '+fragment)
  selected.extend(found)
 return {'path':path,'sha256':digest(raw),'bytes':len(raw),'declarations_as_saved':selected}

def required_current_successors(inputs,documents):
 """Exact root-identified direct current edges, never recursive history parsing."""
 for binding in CURRENT_REQUIRED_SUCCESSOR_BINDINGS:inputs.check(binding)
 note_binding,clar_binding,delta_binding,qa_binding=CURRENT_REQUIRED_SUCCESSOR_BINDINGS
 note_raw=inputs.read(note_binding['path'])
 require(digest(note_raw[:60271])=='8A2B4AFB41BE1AA68704D3EFFED78DC7E146F4E1E0EEC800D74BA1A93D9B6790','Original60271-byte notes prefix changed')
 clar=json.loads(inputs.read(clar_binding['path']));delta=json.loads(inputs.read(delta_binding['path']));qa=json.loads(inputs.read(qa_binding['path']))
 author='/root/resume_1323_1330_drafts'
 for doc,binding in ((clar,clar_binding),(delta,delta_binding),(qa,qa_binding)):
  require(doc['producer_task_id']==author and doc['formal_target']==binding['path'],'Exact current successor original author/target differs')
 require(clar['original_notes']['locked_prefix']=={'bytes':60271,'sha256':'8A2B4AFB41BE1AA68704D3EFFED78DC7E146F4E1E0EEC800D74BA1A93D9B6790'} and clar['original_notes']['path']==note_binding['path'],'Clarification predecessor notes differs')
 require(note_raw.decode().splitlines()[187]==clar['original_notes']['exact_original_line'],'Original signed clarification line not retained')
 inputs.check(clar['formal_1470_unchanged'])
 for anchor in clar['exact_anchors']:
  selected=[x for x in documents['SU-001470']['segments'] if x['source_paragraph_ids']==[anchor['source']['paragraph_id']]]
  require(selected==[anchor['existing_formal_segment']],'1470 unchanged carrier/note differs')
 root_inputs=delta['inputs']
 require(len(root_inputs)==4,'Unexpected narrow successor current-root direct input count')
 for binding in root_inputs:inputs.check(binding)
 require(qa['raw_proof']=={'formal_path':delta_binding['path'],'bytes':delta_binding['bytes'],'sha256':delta_binding['sha256']},'1471 QA direct proof binding differs')
 require(qa['candidate']['sha256']==delta['new_complete_candidate']['sha256'] and qa['candidate']['bytes']==delta['new_complete_candidate']['bytes'],'1471 QA proposed exact carrier differs')
 require(qa['native_report']['valid'] and not qa['native_report']['errors'] and not qa['native_report']['warnings'],'1471 saved narrow QA invalid')
 # validation-only report flags do not adjudicate actual user authorization.
 require(qa['native_report']['validation_only'] is True,'1471 saved narrow QA mode differs')
 raw=inputs.read('translation/en/units/SU-001471.json');sha=digest(raw)
 old,new=delta['old_complete_candidate'],delta['new_complete_candidate']
 require((sha,len(raw)) in ((old['sha256'],old['bytes']),(new['sha256'],new['bytes'])),'1471 current bytes are neither exact predecessor nor offered successor')
 applied=(sha,len(raw))==(new['sha256'],new['bytes'])
 offset=delta['raw_single_span']['old_offset_zero_based_bytes']
 if applied:
  require(raw[offset:offset+3]==b'ing','1471 successor exact raw span differs')
  old_raw=raw[:offset]+b'e'+raw[offset+3:]
  require((digest(old_raw),len(old_raw))==(old['sha256'],old['bytes']),'1471 successor changes protected bytes beyond exact raw span')
 else:
  require(raw[offset:offset+1]==b'e','1471 predecessor exact raw span differs')
  new_raw=raw[:offset]+b'ing'+raw[offset+1:]
  require((digest(new_raw),len(new_raw))==(new['sha256'],new['bytes']),'1471 offered successor reconstruction differs')
 doc=documents['SU-001471'];segment=doc['segments'][18]
 require(segment['source_paragraph_ids']==['SU-001471-P0019'] and 'notes' not in segment and segment['en']==delta['new_complete_en' if applied else 'old_complete_en'],'1471 complete carrier/note state differs')
 require(doc['notes']=='M5 producer rationale: '+note_binding['path'],'1471 original first notes edge changed')
 return {'bindings':list(CURRENT_REQUIRED_SUCCESSOR_BINDINGS),'accepted_root_direct_inputs':root_inputs,
  'original_notes_prefix':clar['original_notes']['locked_prefix'],'producer_task_id':author,
  '1470_rationale_only':{'evidence':clar_binding,'kind_as_saved':clar['kind'],'source_anchor_context':['SU-001470-P0015','SU-001470-P0019'],'body_changed':False},
  '1471_bounded_span':{'evidence':delta_binding,'qa_evidence':qa_binding,'kind_as_saved':delta['kind'],'source_paragraph_ids':['SU-001471-P0019'],'current_formal_successor_bytes_applied':applied,'old_formal_identity':old,'new_formal_identity':new},
  'pending_formal_successor_source_unit_ids':[] if applied else ['SU-001471'],
  'boundary':'Exact signed necessary current interfaces only. Old note prefix and original author retained;1470 changes rationale only;1471 changes one author-owned span, not whole-chapter authorship. Offered/applied byte state is not a claim of author confirmation, literary acceptance or user authorization. Pinned historical uses and arbitrary body addresses are not live runtime dependencies.'}

def require_final_successor_state(current):
 require(not current['pending_formal_successor_source_unit_ids'],'1471 exact required successor not formally applied; no final V10 preparation')

def responsibility_for_unit(inputs,uid,edges,owners,paragraph_count,document,supplementary=None):
 base=owners[edges[0]]['notes_producer_task_id']
 require(base==expected_author(uid),'Original V10 author differs from exact allocated responsibility '+uid)
 evidence=[owners[e] for e in edges];contributions=[]
 if len(edges)==2:
  successor=owners[edges[1]]['notes_producer_task_id']
  require(successor==base,'Current forms original author responsibility differs '+uid)
  path=str(Path(edges[1]).parent/'current-forms-01/corrections.jsonl');raw=inputs.read(path)
  require((digest(raw),len(raw))==('A473C72907AD7B00999ED192A439081F1E7F719E99147D30640A41F88F247C52',7047),'Exact retained current-forms delta changed')
  rows=[json.loads(line) for line in raw.splitlines()]
  expected={'SU-001556':[45,50,53,54,55,56],'SU-001557':[6,43,47]}
  require(len(rows)==9 and all([int(x['source_paragraph_id'].split('-P')[1]) for x in rows if x['source_unit_id']==u]==ps for u,ps in expected.items()),'Current forms exact delta anchors/order differ')
  selected=[x for x in rows if x['source_unit_id']==uid]
  for row in selected:
   require(digest(row['old_en'].encode())==row['old_en_sha256'] and digest(row['new_en'].encode())==row['new_en_sha256'],'Current forms string hashes differ')
   segments=[x for x in document['segments'] if row['source_paragraph_id'] in x['source_paragraph_ids']]
   require(len(segments)==1 and segments[0]['source_paragraph_ids']==[row['source_paragraph_id']] and segments[0]['en']==row['new_en'],'Current forms target carrier differs '+uid)
  contributions.append({'task_id':successor,'kind':'declared current-root restoration / separate ordinary wording; no whole-chapter reauthorship',
      'affected_source_paragraph_ids':[x['source_paragraph_id'] for x in selected],
      'evidence':{'path':path,'sha256':digest(raw),'bytes':len(raw),'unit_records_as_saved':selected},
      'boundary':'Full signed successor governs nine bounded changes; original notes and valid full checks remain unchanged. Mechanical transcription, not a literary judgment.'})
 if supplementary and uid in ('SU-001470','SU-001471'):
  record=supplementary['1470_rationale_only' if uid=='SU-001470' else '1471_bounded_span']
  require(supplementary['producer_task_id']==base,'Narrow successor original author differs')
  evidence.append(record['evidence'])
  if 'qa_evidence' in record:evidence.append(record['qa_evidence'])
  contributions.append({'task_id':base,'kind':record['kind_as_saved'],
   'affected_source_paragraph_ids':record.get('source_paragraph_ids',[]),
   'evidence':record['evidence'],
   'current_formal_successor_bytes_applied':record.get('current_formal_successor_bytes_applied'),
   'boundary':'1470 rationale-only clarification does not change any target paragraph;1471 exact single-span accepted-root restoration retains original chapter author. Full signed record governs conditions, not this mechanical transcription.'})
 return {'base_producer_task_id':base,'current_production_task_id':owners[edges[-1]]['notes_producer_task_id'],
  'base_source_paragraph_groups':[{'task_id':base,'source_paragraph_ids':[f'{uid}-P{i:04d}' for i in range(1,paragraph_count+1)],'paragraphs':paragraph_count}],
  'bounded_revision_contributions':contributions,'explicit_responsibility_evidence':evidence,
  'required_first_note_paths':edges,
  'boundary':'Base chapter author retained. Required current note edges and any declared bounded successor are distinct. Full locked original notes preserve all local P/C/A conditions and responsibility; no recursive path mining, literary acceptance or fresh-read claim.'}

def inventory(root):
 inputs=v.Inputs(root);template=json.loads(inputs.read(TEMPLATE))
 source_binding=next(x for x in template['inputs'] if x['path']==v.UNITS);inputs.check(source_binding)
 source_rows=[json.loads(line) for line in inputs.read(v.UNITS).splitlines()]
 require([x['source_unit_id'] for x in source_rows if x['source_unit_id'] in IDS]==IDS,'V10 retained source order differs')
 units={r['source_unit_id']:r for r in source_rows}
 plan_raw=inputs.read('data/editorial/translation-volume-plan.tsv')
 plan=[r for r in csv.DictReader(io.StringIO(plan_raw.decode()),delimiter='\t') if r['checkpoint_id']==SCOPE]
 require(len(plan)==1 and plan[0]['first_source_unit']==IDS[0] and plan[0]['last_source_unit']==IDS[-1]
   and int(plan[0]['expected_units'])==136 and int(plan[0]['expected_paragraphs'])==8010,'Current V10 volume-plan boundary differs')
 with inputs.path('data/alignment/status.tsv').open(encoding='utf-8',newline='') as h:
  selected_rows=[r for r in csv.DictReader(h,delimiter='\t') if r['source_unit_id'] in IDS]
 require(len(selected_rows)==len({r['source_unit_id'] for r in selected_rows}),'Duplicate V10 status row')
 status={r['source_unit_id']:r for r in selected_rows};files=[];notes={};groups=defaultdict(list)
 successor_documents={uid:json.loads(inputs.read(f'translation/en/units/{uid}.json')) for uid in ('SU-001470','SU-001471')}
 supplementary=required_current_successors(inputs,successor_documents)
 for uid in IDS:
  path=f'translation/en/units/{uid}.json';present=inputs.path(path).is_file();u=units[uid]
  row={'source_unit_id':uid,'path':path,'installed':present,'paragraph_count':u['paragraph_count'],'source_critical_sha256':u['critical_sha256'],'has_source_title':bool(u['title_zh']),'status_row':status.get(uid)}
  saved=None;doc=None
  if present:
   raw=inputs.read(path);doc=json.loads(raw);saved=doc.get('notes')
   row.update(sha256=digest(raw),bytes=len(raw),saved_status=doc.get('status'),saved_notes=saved)
   require(doc['source_unit_id']==uid and doc['source_critical_sha256']==u['critical_sha256'],'Unit identity/source mismatch '+uid)
   require(isinstance(saved,str) and saved,'Formal V10 unit missing production-notes pointer '+uid)
  edges=notes_for_unit(inputs,uid,saved)
  for edge in edges:
   if edge not in notes:notes[edge]=owner_for_notes(inputs,edge)
  rr=responsibility_for_unit(inputs,uid,edges,notes,u['paragraph_count'],doc,supplementary) if edges else None
  row.update(expected_notes_paths=edges,expected_notes_path=edges[0] if edges else None,
    original_author_task_id=rr['base_producer_task_id'] if rr else None,notes_producer_task_ids=[notes[e]['notes_producer_task_id'] for e in edges],production_responsibility=rr)
  files.append(row);groups[row['original_author_task_id']].append(row)
 paragraph_authors=defaultdict(list)
 for row in files:
  if row['production_responsibility']:
   for g in row['production_responsibility']['base_source_paragraph_groups']:paragraph_authors[g['task_id']].extend(g['source_paragraph_ids'])
 installed_paragraphs=sum(x['paragraph_count'] for x in files if x['installed'])
 flat=[p for ids in paragraph_authors.values() for p in ids]
 require(len(flat)==len(set(flat))==installed_paragraphs,'Duplicate/incomplete installed paragraph attribution')
 result={'artifact':'TR-V10 UNFROZEN presence/responsibility inventory, NOT complete QA or final input manifest',
  'prepared_at_utc':datetime.now(timezone.utc).isoformat(),'mechanical_preparer_task_id':MECHANICAL_PREPARER,'designated_volume_producer_task_id':ACTUAL_PRODUCER,
  'current_required_successors':supplementary,'pending_formal_successor_source_unit_ids':supplementary['pending_formal_successor_source_unit_ids'],
  'known_nether_beast_current_inputs_pending':CURRENT_NETHER_BEAST_SUCCESSOR_INPUTS is None,
  'final_preparation_state':'BLOCKED: original-author exact1505/1506/1510/1523 current successor interfaces pending' if CURRENT_NETHER_BEAST_SUCCESSOR_INPUTS is None else 'Current-specific interface bindings supplied; not literary completion or final-manifest QA',
  'scope_id':SCOPE,'expected_units':136,'expected_paragraphs':8010,'expected_titles':136,'source_units_without_titles':[x['source_unit_id'] for x in files if not x['has_source_title']],
  'source_units_binding':source_binding,'volume_plan_row':plan[0],'formal_draft_units':sum(x['installed'] for x in files),
  'saved_status_counts':{s:sum(x.get('saved_status')==s for x in files) for s in sorted({x.get('saved_status') for x in files if x['installed']})},
  'missing_formal_source_unit_ids':[x['source_unit_id'] for x in files if not x['installed']],
  'expected_paragraphs_checked':sum(x['paragraph_count'] for x in files),'installed_source_paragraphs':installed_paragraphs,
  'unknown_original_author_source_unit_ids':[x['source_unit_id'] for x in files if x['original_author_task_id'] is None],'files':files,
  'original_source_paragraph_author_groups':[{'task_id':a,'source_paragraph_ids':ids,'paragraphs':len(ids)} for a,ids in paragraph_authors.items()],
  'volume_metadata_input':volume_metadata(inputs,units),'production_notes_inputs':list(notes.values()),
  'original_author_groups':[{'task_id':a,'source_unit_ids':[x['source_unit_id'] for x in rs],'units':len(rs),'paragraphs':sum(x['paragraph_count'] for x in rs),'installed_units':sum(x['installed'] for x in rs),'installed_paragraphs':sum(x['paragraph_count'] for x in rs if x['installed']),'evidence_notes_paths':sorted({e for x in rs for e in x['expected_notes_paths']})} for a,rs in groups.items()],
  'notes_reader_boundary':'Only exact saved first-line current edges. All complete notes retained unchanged. Historical body addresses are provenance, not recursively required runtime dependencies.',
  'boundary':'Point-in-time presence/source-identity/explicit responsibility inventory only. Missing units stay unattributed and incomplete; candidate/local A cannot supply absent formal drafts. Mechanical preparer is not literary P; root alone writes/allocates/commits. Validation-only false formal-entry flag is not a statement about user authorization.'}
 require(len(files)==136 and result['expected_paragraphs_checked']==8010 and sum(x['has_source_title'] for x in files)==136 and result['source_units_without_titles']==[],'V10 source denominator/title mismatch')
 verify_code_dependencies();inputs.verify();return result

def selected_status(inputs):
 with inputs.path('data/alignment/status.tsv').open(encoding='utf-8',newline='') as f:
  reader=csv.DictReader(f,delimiter='\t');header=reader.fieldnames;rows=[r for r in reader if r['source_unit_id'] in IDS]
 require(len(rows)==136 and len({r['source_unit_id'] for r in rows})==136,'V10 ledger coverage/uniqueness differs');rows.sort(key=lambda r:IDS.index(r['source_unit_id']));out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=header,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows);return out.getvalue().encode()

def scoped_source_contract(p,units,paragraphs):
 require([x.source_unit_id for x in units]==IDS,'Retained V10 source order differs')
 require(len(paragraphs)==EXPECTED_PARAGRAPHS and sum(bool(x.title_zh) for x in units)==EXPECTED_TITLES,'V10 source paragraph/title denominator differs')
 for unit in units:
  own=[x for x in paragraphs if x.source_unit_id==unit.source_unit_id]
  require([x.paragraph_id for x in own]==[f'{unit.source_unit_id}-P{n:04d}' for n in range(1,unit.paragraph_count+1)],'Retained V10 paragraph count/order differs: '+unit.source_unit_id)
  require(all(p.sha256_text(x.zh_critical)==x.critical_sha256 for x in own),'Retained V10 paragraph content/hash differs: '+unit.source_unit_id)

def scoped_target_validation(p,corpus,scope,translation_dir,status_path,documents):
 require(scope=={'scope_id':SCOPE,'kind':'volume','volume_id':'V10','source_unit_ids':IDS},'Exact native V10 scope differs')
 require([x.get('source_unit_id') for x in documents]==IDS,'V10 subject documents must be exact source order')
 require(all(doc.get('source_critical_sha256')==unit.critical_sha256 for doc,unit in zip(documents,corpus.units)),'V10 target source hash differs')
 report=p.validate_translation_units(corpus,translation_dir=p.Path(translation_dir),status_path=p.Path(status_path),formal_entry_authorized=False,validation_only=True)
 require(report['valid'] and not report['warnings'],'Actual V10 unit validator: '+repr(report['errors']+report['warnings']))
 require(report['translation_files']==EXPECTED_UNITS and report['status_counts']=={'draft':EXPECTED_UNITS},'V10 draft population differs')
 require(sum(x['source_paragraphs_covered'] for x in report['files'])==EXPECTED_PARAGRAPHS and all(x['complete_source_coverage'] and not x['empty_english_segments'] and x['title_translated'] for x in report['files']),'V10 incomplete paragraph/title coverage')
 subject=p.translation_work_package_subject_sha256(milestone_id='M5',scope=scope,documents=documents)
 return report,subject

def content_candidate(root, temp, producer, domain_path):
    p, inputs = import_locked_pipeline(root), v.Inputs(root)
    require(producer==ACTUAL_PRODUCER, 'Root-designated true V10 volume producer differs; mechanical preparer is not P')
    inputs.path(domain_path)
    require(domain_path==DOMAIN,'Root must supply exact retained V10 manifest domain')
    missing = [x for x in IDS if not inputs.path(f'translation/en/units/{x}.json').is_file()]
    require(not missing, 'V10 incomplete: missing formal units ' + ', '.join(missing))
    current=required_current_successors(inputs,{uid:json.loads(inputs.read(f'translation/en/units/{uid}.json')) for uid in ('SU-001470','SU-001471')})
    require_final_successor_state(current)
    require(CURRENT_NETHER_BEAST_SUCCESSOR_INPUTS is not None,'Known1505P54/1506P16,P20/1510P9/1523title,P38,P39,P40,P42,P43,P54 original-author current successor interfaces pending; no final V10 preparation')
    template = json.loads(inputs.read(TEMPLATE))
    bindings = []
    for old in template['inputs']:
        path = old['path']
        # Immutable retained source originals keep the original explicit locks.
        if path in (v.UNITS, v.PARAS, 'data/source/history/zh-critical-B180D6461297.txt'):
            inputs.check(old)
        raw_sha, size = inputs.identity(path)
        row = {'path': path, 'sha256': raw_sha, 'bytes': size}
        inputs.check(row); bindings.append(row)
    pilot = json.loads(inputs.read('data/editorial/pilot-approval.json'))
    style = json.loads(inputs.read('data/editorial/style-freeze.json'))
    require(pilot['status'] == 'approved' and style['status'] == 'frozen',
            'Current M4 pilot/style are not approved/frozen')
    all_units = [p.SourceUnit(**json.loads(line)) for line in inputs.path(v.UNITS).open(encoding='utf-8')]
    units = [x for x in all_units if x.source_unit_id in IDS]
    require([x.source_unit_id for x in units] == IDS, 'Retained V10 source order differs')
    paragraphs, all_refs = [], []
    with inputs.path(v.PARAS).open(encoding='utf-8') as handle:
        for line in handle:
            row = json.loads(line)
            if row['source_unit_id'] in IDS:
                paragraph = p.Paragraph(**row)
                require(p.sha256_text(paragraph.zh_critical) == paragraph.critical_sha256,
                        'Source paragraph content/hash differs')
                paragraphs.append(paragraph); all_refs.append(paragraph)
            else:
                all_refs.append(SimpleNamespace(source_unit_id=row['source_unit_id']))
    scoped_source_contract(p,units,paragraphs)
    corpus = p.Corpus(volumes=[], units=units, paragraphs=paragraphs, paratext_paragraphs=[], coverage={})
    plan_corpus = p.Corpus(volumes=[], units=all_units, paragraphs=all_refs, paratext_paragraphs=[], coverage={})
    plan = p.validate_translation_volume_plan(plan_corpus)
    require(plan['valid'], 'Actual volume-plan validator: ' + repr(plan['errors']))
    scope = next(x for x in p.translation_work_package_scopes(plan, {'items': []}) if x['scope_id'] == SCOPE)
    status = selected_status(inputs); status_path = temp / 'v10-status.tsv'; status_path.write_bytes(status)
    selected = temp / 'v10-units'; selected.mkdir()
    documents, files = [], []
    for unit in units:
        path = f'translation/en/units/{unit.source_unit_id}.json'; raw = inputs.read(path); doc = json.loads(raw)
        require(doc['source_critical_sha256'] == unit.critical_sha256, 'V10 unit source hash differs: ' + path)
        documents.append(doc)
        files.append({'path': path, 'sha256': digest(raw), 'bytes': len(raw),
                      'source_critical_sha256': unit.critical_sha256, 'paragraph_count': unit.paragraph_count,
                      'production_notes_pointer_as_saved': doc.get('notes', '')})
        (selected / (unit.source_unit_id + '.json')).symlink_to(inputs.path(path))
    report,subject=scoped_target_validation(p,corpus,scope,selected,status_path,documents)
    inv=inventory(root);counts={x['source_unit_id']:x['paragraph_count'] for x in inv['files']}
    for binding in inv['production_notes_inputs']:inputs.check(binding)
    for row in inv['files']:
        responsibility=row['production_responsibility']
        if responsibility:
            for binding in responsibility['explicit_responsibility_evidence']:inputs.check(binding)
            for contribution in responsibility['bounded_revision_contributions']:
                if 'evidence' in contribution:inputs.check(contribution['evidence'])
    require(not inv['unknown_original_author_source_unit_ids'],'Final V10 authorship notes still absent')
    for row in (inv['volume_metadata_input']['manifest'],inv['volume_metadata_input']['output']):inputs.check(row)
    direct=[x['source_unit_id'] for x in inv['files'] if all(g['task_id']==producer for g in x['production_responsibility']['base_source_paragraph_groups'])];inherited=[x for x in IDS if x not in direct]
    direct_paragraphs=[p for g in inv['original_source_paragraph_author_groups'] if g['task_id']==producer for p in g['source_paragraph_ids']]
    inherited_paragraphs=[p for g in inv['original_source_paragraph_author_groups'] if g['task_id']!=producer for p in g['source_paragraph_ids']]
    groups=[x for x in inv['original_author_groups'] if x['task_id']!=producer]
    manifest={'schema_version':1,'artifact':'TR-V10 M5 exact volume input preparation','prepared_by':MECHANICAL_PREPARER,'mechanical_preparer_task_id':MECHANICAL_PREPARER,'prepared_at_utc':datetime.now(timezone.utc).isoformat(),'proposed_domain_path':domain_path,'scope':scope,'m5_subject_sha256':subject,'subject_method':'scripts/novel_pipeline.py::translation_work_package_subject_sha256(M5, exact scope, 136 actual documents in source order)','summary':{'expected_units':136,'formal_draft_units':136,'expected_paragraphs':8010,'covered_paragraphs':8010,'nonempty_english_segments':sum(x['nonempty_english_segments'] for x in report['files']),'required_chapter_titles':136,'source_units_without_titles':inv['source_units_without_titles'],'required_chapter_titles_present':True},'inputs':bindings,'files':files,'scoped_status_evidence':{'source_path':'data/alignment/status.tsv','selected_rows':136,'selection':'V10 source-order rows; original header; UTF-8/LF TSV','selected_tsv_sha256':digest(status),'selected_tsv_bytes':len(status)},'volume_metadata_input':inv['volume_metadata_input'],'current_required_successors':inv['current_required_successors'],'production_responsibility':{'producer_task_id_supplied_by_root':producer,'direct_production_source_unit_ids':direct,'direct_units':len(direct),'direct_paragraphs':len(direct_paragraphs),'direct_source_paragraph_ids':direct_paragraphs,'inherited_source_unit_ids':inherited,'inherited_units':len(inherited),'inherited_paragraphs':len(inherited_paragraphs),'inherited_source_paragraph_ids':inherited_paragraphs,'base_source_paragraph_author_groups':inv['original_source_paragraph_author_groups'],'inherited_author_groups':groups,'original_author_groups':inv['original_author_groups'],'production_notes_inputs':inv['production_notes_inputs'],'per_unit_responsibility':[{'source_unit_id':x['source_unit_id'],**x['production_responsibility']} for x in inv['files']],'boundary':'Mechanical base-unit authorship partition only; mixed and local contributions remain explicitly in per_unit_responsibility, so whole-unit count is NOT exclusive authorship. Actual volume P must supply own real reading/judgment/freeze. No claim of personal whole-volume translation or reread; bounded amendments do not transfer base authorship.'},'metadata_boundary':'TR-META and existing V01–V09 controls/receipts remain untouched; no old-volume unit QA invoked.','limits':'External mechanical candidate only; not literary P, receipt allocation, formal acceptance/installation, M5 PROJECT or M6/M7.'}
    require(len(direct)+len(inherited)==136 and set(direct).isdisjoint(inherited),'V10 authorship partition mismatch');inputs.verify();import_locked_pipeline(root);require(selected_status(inputs)==status,'V10 ledger drift during preparation');return p,inputs,corpus,plan,report,selected,status,manifest

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--repo',required=True);parser.add_argument('--output');parser.add_argument('--prepare-manifest',action='store_true');parser.add_argument('--producer-task-id');parser.add_argument('--input-manifest-path',default=DEFAULT_DOMAIN);args=parser.parse_args();root=Path(args.repo).resolve()
 if args.prepare_manifest:
  require(args.producer_task_id and args.input_manifest_path and args.output,'Prepare requires root-supplied actual producer, exact domain path and external output')
  with tempfile.TemporaryDirectory(prefix='v10-input-preview-') as td:result=content_candidate(root,Path(td),args.producer_task_id,args.input_manifest_path)[-1]
 else:result=inventory(root)
 raw=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()
 if args.output:
  out=Path(args.output).resolve();require(not out.is_relative_to(root),'Output must remain outside formal repo');out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(raw)
 print(json.dumps({'prepared_manifest':bool(args.prepare_manifest),'output':args.output,'bytes':len(raw),'sha256':digest(raw),'expected_units':136,'expected_paragraphs':8010,'formal_units':result.get('formal_draft_units',136),'missing':result.get('missing_formal_source_unit_ids',[]),'subject_sha256':result.get('m5_subject_sha256'),'no_formal_write_or_receipt':True}))
if __name__=='__main__':main()
