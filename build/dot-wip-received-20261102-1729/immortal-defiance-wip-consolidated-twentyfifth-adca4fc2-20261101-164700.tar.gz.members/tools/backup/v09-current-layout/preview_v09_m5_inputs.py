#!/usr/bin/env python3
"""V09-only mechanical preview; no receipt, execute, repo write or literary authorship.
Inventory may be partial. prepare-manifest fails until all 345 FORMAL drafts exist.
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
def verify_code_dependencies():
 for path,expected in REUSE_DEPENDENCIES.items():
  raw=Path(path).read_bytes()
  if (hashlib.sha256(raw).hexdigest().upper(),len(raw))!=expected:
   raise RuntimeError('Exact inherited code dependency changed: '+path)
verify_code_dependencies()
spec=importlib.util.spec_from_file_location('existing_v05_readonly_primitives','[historical staging path omitted]');v5=importlib.util.module_from_spec(spec);spec.loader.exec_module(v5)
verify_code_dependencies()
v=v5.v;require=v.require;digest=v.digest
IDS=[f'SU-{n:06d}' for n in range(1123,1468)];SCOPE='TR-V09';TEMPLATE=v5.TEMPLATE
MECHANICAL_PREPARER='/root/repair_v09_package_reader'
DEFAULT_DOMAIN=None  # Only root may select the actual final volume producer/domain.
TASK_PATTERN=r'/root/[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*'
# These are existing compatibility interfaces, not a relocation or acceptance table.
SUCCESSOR_NOTE_SCOPES={
 'production-resumption-notes.md':{1310,1312,1313},
 'production-resumption-20261030.md':{1318,1322},
 'resumed-production-notes.md':{1329,1330},
 'production-current-forms-01.md':set(range(1339,1343)),
}
def batch_for_unit(uid):
 require(uid in IDS,'Unit outside exact V09 scope '+str(uid))
 n=int(uid[3:])
 # The actual last allocation is NINE units, 1459--1467, not 1459--1466+1467.
 lo=1123+((n-1123)//8)*8 if n<1459 else 1459
 return lo,min(lo+7,1467) if n<1459 else 1467

def owner_for_notes(inputs,path):
 raw=inputs.read(path);lines=raw.decode('utf-8').splitlines();declarations=[]
 header=lines[:next((i for i,line in enumerate(lines) if line.startswith('## ')),len(lines))]
 label=r'(?:Original body author|task_id|Actual (?:literary )?(?:producer(?: task_id)?|author|task)|Producer|Author|P|作者|实际作者|真实作者|真实\s*producer|接续制作／自核)'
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
 source=[x for x in meta['source_metadata']['items'] if x['source_id']=='V09-H']
 target=[x for x in doc['segments'] if 'V09-H' in x['source_ids']]
 require(len(source)==len(target)==1 and target[0]['source_ids']==['V09-H'] and target[0]['en'].strip(),'Missing/ambiguous V09 metadata mapping')
 require(source[0]['zh_critical']=='第九卷 '+units['SU-001123']['volume_title_zh']
         and digest(source[0]['zh_critical'].encode())==source[0]['critical_sha256'],'V09 generated heading/source hash mismatch')
 require(len({units[x]['volume_title_zh'] for x in IDS})==1,'V09 unit volume-title drift')
 return {'manifest':{'path':manifest_path,'sha256':digest(raw),'bytes':len(raw)},'output':meta['output'],
         'source':source[0],'target':target[0],'status':doc['status'],
         'boundary':'Existing TR-META draft/producer inherited unchanged; no new title translation or metadata approval.'}

def notes_for_unit(inputs,uid,saved=None):
 lo,hi=batch_for_unit(uid);n=int(uid[3:])
 # Absent prose has no saved dependency and confers no production attribution.
 if saved is None:return None
 require(isinstance(saved,str),'Unexpected V09 notes edge '+uid)
 first=saved.partition('\n')[0]
 prefix='M5 producer rationale: '
 edge=first[len(prefix):] if first.startswith(prefix) else first
 pattern=rf'data/editorial/m5/local-[0-9]{{8}}/v09-{lo}-{hi}/([^/]+[.]md)'
 match=re.fullmatch(pattern,edge)
 require(match,'Unexpected V09 notes edge '+uid)
 name=match.group(1)
 single=re.fullmatch(r'production-SU(?:-([0-9]{6})|([0-9]{4}))(?:-R([1-9][0-9]*))?[.]md',name)
 allowed=(name=='production-notes.md' or
          name in SUCCESSOR_NOTE_SCOPES and n in SUCCESSOR_NOTE_SCOPES[name] or
          single is not None and int(single.group(1) or single.group(2))==n)
 require(allowed,'Wrong unit or unsupported V09 production-note filename '+uid)
 require(inputs.path(edge).is_file(),'Formal unit refers to absent production notes '+uid)
 # A predecessor and successor in ONE domain are legal. The SAME selected
 # basename in two dated batch domains is ambiguous and must not be guessed.
 matches=sorted(inputs.root.glob(f'data/editorial/m5/local-*/v09-{lo}-{hi}/{name}'))
 require(len(matches)==1 and matches[0].relative_to(inputs.root).as_posix()==edge,
         'Multiple or mismatched current note domains for '+uid)
 return edge

def evidence_lines(inputs,path,fragments):
 raw=inputs.read(path);lines=raw.decode('utf-8').splitlines();selected=[]
 for fragment in fragments:
  found=[{'line':i,'text':line} for i,line in enumerate(lines,1) if fragment in line]
  require(len(found)==1,'Missing or ambiguous explicit responsibility evidence '+path+' :: '+fragment)
  selected.extend(found)
 return {'path':path,'sha256':digest(raw),'bytes':len(raw),'declarations_as_saved':selected}

def responsibility_for_unit(inputs,uid,note,owner,paragraph_count):
 """Transcribe explicit existing responsibility; no literary adjudication/read claim.
 Base paragraph allocations are disjoint. Bounded edits are CONTRIBUTIONS, not
 claims to have freshly translated every word of the affected source paragraph.
 """
 n=int(uid[3:]);current=owner['notes_producer_task_id'];base=current
 evidence=[];contributions=[];exceptions={}
 domain=Path(note).parent.as_posix()
 if n in (1310,1312,1313):
  base='/root/draft_su228_230_scenes'
  ev=evidence_lines(inputs,note,['The actual predecessor /root/draft_su228_230_scenes retains authorship',
       'My new contribution is these two local clothing restorations' if n==1310 else
       'No English or segment note is changed from the 55-paragraph inherited working original.' if n==1312 else
       'This was an unfrozen full draft by the predecessor, without a saved completed full self-check.'])
  evidence.append(ev)
  changed={1310:[40,43],1312:[],1313:[24,27,41,44]}[n]
  contributions.append({'task_id':current,'kind':'declared bounded amendments / assembly and source-A consumption',
      'affected_source_paragraph_ids':[f'{uid}-P{x:04d}' for x in changed],
      'boundary':'Only listed paragraph locations are new amendment locations; full existing declaration governs actual reading/checking limits. Empty locations do not mean no assembly work.'})
  retained=owner_for_notes(inputs,domain+'/production-notes.md')
  require(retained['notes_producer_task_id']==base,'Explicit predecessor producer differs')
  evidence.append(retained)
 elif n in (1318,1322):
  base='/root/complete_su219_221_drafts'
  evidence.append(evidence_lines(inputs,note,['原英文作者、原已完成自核及两项局部 P 均为 `/root/complete_su219_221_drafts`',
      '保留原英文作者责任，新增修订仅1318P1与1322P45']))
  contributions.append({'task_id':current,'kind':'declared bounded clause amendment and resumed checks/assembly',
      'affected_source_paragraph_ids':[f'{uid}-P{1 if n==1318 else 45:04d}'],
      'boundary':'Exact full saved declaration retains predecessor checks versus new reading; no whole-paragraph ownership transfer.'})
  retained=owner_for_notes(inputs,domain+'/production-notes.md')
  require(retained['notes_producer_task_id']==base,'Explicit predecessor producer differs')
  evidence.append(retained)
 elif 1323<=n<=1330:
  resumed=domain+'/resumed-production-notes.md';resumed_owner=owner_for_notes(inputs,resumed)
  successor=resumed_owner['notes_producer_task_id']
  evidence.append(evidence_lines(inputs,resumed,["The original producer `/root/complete_su220_draft` wrote SU1323–1328",
      "My new literary production is 105 paragraphs:"]))
  require(successor=='/root/resume_1323_1330_drafts','Unexpected declared resumption responsibility')
  if n<=1328:
   require(base=='/root/complete_su220_draft','Original six-unit producer differs')
   for proof_name in ('delta-proof.json','heavenly-dao-delta-proof.json'):
    path=domain+'/naming-successor/producer/'+proof_name;raw=inputs.read(path);proof=json.loads(raw)
    require(proof['actual_local_revision_producer_task_id']==successor and
        proof['original_whole_chapter_producer_task_id']==base,'Explicit delta responsibility differs')
    selected=[row for row in proof['units'] if row['unit']==uid];require(len(selected)==1,'Delta proof unit missing/ambiguous')
    anchors=[p for change in selected[0]['changes'] for p in change['source_paragraph_ids']]
    contributions.append({'task_id':successor,'kind':'declared exact name-span successor, not whole-paragraph authorship',
       'affected_source_paragraph_ids':sorted(set(anchors)),
       'evidence':{'path':path,'sha256':digest(raw),'bytes':len(raw),'unit_record_as_saved':selected[0]}})
   # Current saved first edge remains the original notes; this separate current
   # contributor is evidenced by exact domain originals, never a later-edge fix.
   current=successor
  elif n==1329:
   exceptions[3]='/root/complete_su220_draft'
   retained=owner_for_notes(inputs,domain+'/production-notes.md')
   require(retained['notes_producer_task_id']==exceptions[3],'Inherited P3 producer differs')
   evidence.append(retained)
 if n in (1339,1340,1341,1342):
  evidence.append(evidence_lines(inputs,note,['原四章完整逐段中英自核及另轮连续英语阅读有效，责任仍为本人']))
  old={1339:'production-SU-001339.md',1340:'production-SU-001340-1341.md',1341:'production-SU-001340-1341.md',1342:'production-SU-001342.md'}[n]
  retained=owner_for_notes(inputs,domain+'/'+old)
  require(retained['notes_producer_task_id']==base,'Retained prior selfcheck producer differs')
  evidence.append(retained)
 if n in (1380,1381):
  evidence.append(evidence_lines(inputs,note,['Earlier complete production notes']))
  retained=owner_for_notes(inputs,domain+f'/production-SU{n}.md')
  require(retained['notes_producer_task_id']==base,'Retained prior production producer differs')
  evidence.append(retained)
 groups=defaultdict(list)
 for i in range(1,paragraph_count+1):groups[exceptions.get(i,base)].append(f'{uid}-P{i:04d}')
 return {'base_producer_task_id':base,'current_production_task_id':current,
    'base_source_paragraph_groups':[{'task_id':task,'source_paragraph_ids':ids,'paragraphs':len(ids)} for task,ids in groups.items()],
    'bounded_revision_contributions':contributions,'explicit_responsibility_evidence':evidence,
    'boundary':'Transcription of exact retained declarations only. Base source paragraphs counted once; local amendments/assembly do not transfer all paragraph authorship. Actual P must consume full evidence and confirm its own real work; no independent literary acceptance or newly completed reading is asserted.'}

def inventory(root):
 inputs=v.Inputs(root)
 template=json.loads(inputs.read(TEMPLATE))
 source_binding=next(x for x in template['inputs'] if x['path']==v.UNITS);inputs.check(source_binding)
 units={r['source_unit_id']:r for r in map(json.loads,inputs.read(v.UNITS).splitlines())}
 plan_raw=inputs.read('data/editorial/translation-volume-plan.tsv')
 plan=[r for r in csv.DictReader(io.StringIO(plan_raw.decode()),delimiter='\t') if r['checkpoint_id']==SCOPE]
 require(len(plan)==1 and plan[0]['first_source_unit']==IDS[0] and plan[0]['last_source_unit']==IDS[-1]
         and int(plan[0]['expected_units'])==345 and int(plan[0]['expected_paragraphs'])==19134,'Current V09 volume-plan boundary differs')
 with inputs.path('data/alignment/status.tsv').open(encoding='utf-8',newline='') as handle:
  selected_rows=[r for r in csv.DictReader(handle,delimiter='\t') if r['source_unit_id'] in IDS]
 require(len(selected_rows)==len({r['source_unit_id'] for r in selected_rows}),'Duplicate V09 status row')
 status={r['source_unit_id']:r for r in selected_rows};files=[];notes={};groups=defaultdict(list)
 for uid in IDS:
  path=f'translation/en/units/{uid}.json';present=inputs.path(path).is_file();u=units[uid]
  row={'source_unit_id':uid,'path':path,'installed':present,'paragraph_count':u['paragraph_count'],
       'source_critical_sha256':u['critical_sha256'],'has_source_title':bool(u['title_zh']),'status_row':status.get(uid)}
  saved=None
  if present:
   raw=inputs.read(path);d=json.loads(raw);saved=d.get('notes')
   row.update(sha256=digest(raw),bytes=len(raw),saved_status=d.get('status'),saved_notes=saved)
   require(d['source_unit_id']==uid and d['source_critical_sha256']==u['critical_sha256'],'Unit identity/source mismatch '+uid)
   require(isinstance(saved,str) and saved,'Formal V09 unit missing its production-notes pointer '+uid)
  note=notes_for_unit(inputs,uid,saved)
  if note and note not in notes:notes[note]=owner_for_notes(inputs,note)
  responsibility=responsibility_for_unit(inputs,uid,note,notes[note],u['paragraph_count']) if note else None
  row.update(expected_notes_path=note,
      original_author_task_id=responsibility['base_producer_task_id'] if responsibility else None,
      notes_producer_task_id=notes[note]['notes_producer_task_id'] if note else None,
      production_responsibility=responsibility)
  files.append(row);groups[row['original_author_task_id']].append(row)
 metadata=volume_metadata(inputs,units)
 paragraph_authors=defaultdict(list)
 for row in files:
  if row['production_responsibility']:
   for group in row['production_responsibility']['base_source_paragraph_groups']:
    paragraph_authors[group['task_id']].extend(group['source_paragraph_ids'])
 require(len([p for ids in paragraph_authors.values() for p in ids])==len({p for ids in paragraph_authors.values() for p in ids})==sum(x['paragraph_count'] for x in files if x['installed']),'Duplicate or incomplete installed source paragraph attribution')
 result={'artifact':'TR-V09 UNFROZEN mechanical preparation, NOT final input manifest',
  'prepared_at_utc':datetime.now(timezone.utc).isoformat(),'mechanical_preparer_task_id':MECHANICAL_PREPARER,'scope_id':SCOPE,'expected_units':345,'expected_paragraphs':19134,
  'expected_titles':343,'source_units_without_titles':[x['source_unit_id'] for x in files if not x['has_source_title']],'source_units_binding':source_binding,'volume_plan_row':plan[0],
  'formal_draft_units':sum(x['installed'] for x in files),'saved_status_counts':{s:sum(x.get('saved_status')==s for x in files) for s in sorted({x.get('saved_status') for x in files if x['installed']})},
  'missing_formal_source_unit_ids':[x['source_unit_id'] for x in files if not x['installed']],
  'expected_paragraphs_checked':sum(x['paragraph_count'] for x in files),
  'installed_source_paragraphs':sum(x['paragraph_count'] for x in files if x['installed']),
  'unknown_original_author_source_unit_ids':[x['source_unit_id'] for x in files if x['original_author_task_id'] is None],
  'files':files,'original_source_paragraph_author_groups':[{'task_id':task,'source_paragraph_ids':ids,'paragraphs':len(ids)} for task,ids in paragraph_authors.items()],'primary_unit_group_boundary':'original_author_groups is a disjoint BASE/PRIMARY UNIT COVERAGE navigation, not exclusive prose authorship. original_source_paragraph_author_groups is the disjoint base-paragraph responsibility partition; per-unit contributions preserve bounded modifications without ownership transfer.','volume_metadata_input':metadata,'production_notes_inputs':list(notes.values()),
  'original_author_groups':[{'task_id':a,'source_unit_ids':[x['source_unit_id'] for x in rs],'units':len(rs),
   'paragraphs':sum(x['paragraph_count'] for x in rs),'installed_units':sum(x['installed'] for x in rs),
   'installed_paragraphs':sum(x['paragraph_count'] for x in rs if x['installed']),
   'evidence_notes_paths':sorted({x['expected_notes_path'] for x in rs if x['expected_notes_path']})} for a,rs in groups.items()],
  'notes_reader_boundary':'Mechanical first-line exact compatibility extraction of the existing first-line production-note dependency only; complete saved notes remain unchanged. This reader makes no literary acceptance judgment about appended annotations.',
  'boundary':'Point-in-time presence/source-identity inventory, not complete scoped QA/freeze or literary P. Original authors retained only where current notes identify them; absent future notes leave authorship unknown. Candidate/local A availability never completes missing formal units. Root has not assigned the volume producer through this tool.'}
 require(len(files)==345 and result['expected_paragraphs_checked']==19134
         and sum(x['has_source_title'] for x in files)==343
         and result['source_units_without_titles']==['SU-001361','SU-001378'],'V09 source denominator/title mismatch')
 verify_code_dependencies();inputs.verify();return result

def selected_status(inputs):
 with inputs.path('data/alignment/status.tsv').open(encoding='utf-8',newline='') as f:
  reader=csv.DictReader(f,delimiter='\t');header=reader.fieldnames;rows=[r for r in reader if r['source_unit_id'] in IDS]
 require(len(rows)==345 and len({r['source_unit_id'] for r in rows})==345,'V09 ledger coverage/uniqueness differs');rows.sort(key=lambda r:IDS.index(r['source_unit_id']));out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=header,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows);return out.getvalue().encode()

def content_candidate(root, temp, producer, domain_path):
    p, inputs = v.import_pipeline(root), v.Inputs(root)
    require(re.fullmatch(r'/root/[A-Za-z0-9_/-]+', producer or ''), 'Root must supply an actual canonical producer task ID')
    inputs.path(domain_path)
    require(re.fullmatch(r'data/editorial/m5/local-[0-9]{8}/v09-[0-9]+-[0-9]+/volume-input-manifest(?:-[a-z0-9]+)?[.]json',domain_path),'Root must supply a current V09 domain manifest path')
    missing = [x for x in IDS if not inputs.path(f'translation/en/units/{x}.json').is_file()]
    require(not missing, 'V09 incomplete: missing formal units ' + ', '.join(missing))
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
    require([x.source_unit_id for x in units] == IDS, 'Retained V09 source order differs')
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
    for unit in units:
        own = [x for x in paragraphs if x.source_unit_id == unit.source_unit_id]
        require([x.paragraph_id for x in own] == [f'{unit.source_unit_id}-P{n:04d}' for n in range(1, unit.paragraph_count+1)],
                'Retained V09 paragraph count/order differs: ' + unit.source_unit_id)
    require(len(paragraphs) == 19134 and sum(bool(x.title_zh) for x in units) == 343,
            'V09 expected 19134 paragraphs/343 required titles (SU1361 and SU1378 have no source titles)')
    corpus = p.Corpus(volumes=[], units=units, paragraphs=paragraphs, paratext_paragraphs=[], coverage={})
    plan_corpus = p.Corpus(volumes=[], units=all_units, paragraphs=all_refs, paratext_paragraphs=[], coverage={})
    plan = p.validate_translation_volume_plan(plan_corpus)
    require(plan['valid'], 'Actual volume-plan validator: ' + repr(plan['errors']))
    scope = next(x for x in p.translation_work_package_scopes(plan, {'items': []}) if x['scope_id'] == SCOPE)
    status = selected_status(inputs); status_path = temp / 'v09-status.tsv'; status_path.write_bytes(status)
    selected = temp / 'v09-units'; selected.mkdir()
    documents, files = [], []
    for unit in units:
        path = f'translation/en/units/{unit.source_unit_id}.json'; raw = inputs.read(path); doc = json.loads(raw)
        require(doc['source_critical_sha256'] == unit.critical_sha256, 'V09 unit source hash differs: ' + path)
        documents.append(doc)
        files.append({'path': path, 'sha256': digest(raw), 'bytes': len(raw),
                      'source_critical_sha256': unit.critical_sha256, 'paragraph_count': unit.paragraph_count,
                      'production_notes_pointer_as_saved': doc.get('notes', '')})
        (selected / (unit.source_unit_id + '.json')).symlink_to(inputs.path(path))
    report = p.validate_translation_units(corpus, translation_dir=p.Path(selected), status_path=p.Path(status_path),
                                         formal_entry_authorized=False, validation_only=True)
    require(report['valid'] and not report['warnings'], 'Actual V09 unit validator: ' + repr(report['errors'] + report['warnings']))
    require(report['translation_files'] == 345 and report['status_counts'] == {'draft':345}, 'V09 draft population differs')
    require(sum(x['source_paragraphs_covered'] for x in report['files']) == 19134
            and all(x['complete_source_coverage'] and not x['empty_english_segments'] and (x['title_translated'] or not next(u for u in units if u.source_unit_id==x['source_unit_id']).title_zh) for x in report['files']),
            'V09 incomplete paragraph/title coverage')
    subject = p.translation_work_package_subject_sha256(milestone_id='M5', scope=scope, documents=documents)
    inv=inventory(root);counts={x['source_unit_id']:x['paragraph_count'] for x in inv['files']}
    for binding in inv['production_notes_inputs']:inputs.check(binding)
    for row in inv['files']:
        responsibility=row['production_responsibility']
        if responsibility:
            for binding in responsibility['explicit_responsibility_evidence']:inputs.check(binding)
            for contribution in responsibility['bounded_revision_contributions']:
                if 'evidence' in contribution:inputs.check(contribution['evidence'])
    require(not inv['unknown_original_author_source_unit_ids'],'Final V09 authorship notes still absent')
    for row in (inv['volume_metadata_input']['manifest'],inv['volume_metadata_input']['output']):inputs.check(row)
    direct=[x['source_unit_id'] for x in inv['files'] if all(g['task_id']==producer for g in x['production_responsibility']['base_source_paragraph_groups'])];inherited=[x for x in IDS if x not in direct]
    direct_paragraphs=[p for g in inv['original_source_paragraph_author_groups'] if g['task_id']==producer for p in g['source_paragraph_ids']]
    inherited_paragraphs=[p for g in inv['original_source_paragraph_author_groups'] if g['task_id']!=producer for p in g['source_paragraph_ids']]
    groups=[x for x in inv['original_author_groups'] if x['task_id']!=producer]
    manifest={'schema_version':1,'artifact':'TR-V09 M5 exact volume input preparation','prepared_by':MECHANICAL_PREPARER,'mechanical_preparer_task_id':MECHANICAL_PREPARER,'prepared_at_utc':datetime.now(timezone.utc).isoformat(),'proposed_domain_path':domain_path,'scope':scope,'m5_subject_sha256':subject,'subject_method':'scripts/novel_pipeline.py::translation_work_package_subject_sha256(M5, exact scope, 345 actual documents in source order)','summary':{'expected_units':345,'formal_draft_units':345,'expected_paragraphs':19134,'covered_paragraphs':19134,'nonempty_english_segments':sum(x['nonempty_english_segments'] for x in report['files']),'required_chapter_titles':343,'source_units_without_titles':inv['source_units_without_titles'],'required_chapter_titles_present':True},'inputs':bindings,'files':files,'scoped_status_evidence':{'source_path':'data/alignment/status.tsv','selected_rows':345,'selection':'V09 source-order rows; original header; UTF-8/LF TSV','selected_tsv_sha256':digest(status),'selected_tsv_bytes':len(status)},'volume_metadata_input':inv['volume_metadata_input'],'production_responsibility':{'producer_task_id_supplied_by_root':producer,'direct_production_source_unit_ids':direct,'direct_units':len(direct),'direct_paragraphs':len(direct_paragraphs),'direct_source_paragraph_ids':direct_paragraphs,'inherited_source_unit_ids':inherited,'inherited_units':len(inherited),'inherited_paragraphs':len(inherited_paragraphs),'inherited_source_paragraph_ids':inherited_paragraphs,'base_source_paragraph_author_groups':inv['original_source_paragraph_author_groups'],'inherited_author_groups':groups,'original_author_groups':inv['original_author_groups'],'production_notes_inputs':inv['production_notes_inputs'],'per_unit_responsibility':[{'source_unit_id':x['source_unit_id'],**x['production_responsibility']} for x in inv['files']],'boundary':'Mechanical base-unit authorship partition only; mixed and local contributions remain explicitly in per_unit_responsibility, so whole-unit count is NOT exclusive authorship. Actual volume P must supply own real reading/judgment/freeze. No claim of full-volume personal translation or reread; no reclassification of partial successors as whole authorship. Unit partition means wholly direct base paragraphs versus not-wholly-direct; paragraph partition is independent and exact, including mixed SU1329.'},'metadata_boundary':'TR-META and existing V01–V08 controls/receipts remain untouched; no old-volume unit QA invoked.','limits':'External mechanical candidate only; not literary P, receipt allocation, formal acceptance/installation, M5 PROJECT or M6/M7.'}
    require(len(direct)+len(inherited)==345 and set(direct).isdisjoint(inherited),'V09 authorship partition mismatch');inputs.verify();require(selected_status(inputs)==status,'V09 ledger drift during preparation');return p,inputs,corpus,plan,report,selected,status,manifest

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--repo',required=True);parser.add_argument('--output');parser.add_argument('--prepare-manifest',action='store_true');parser.add_argument('--producer-task-id');parser.add_argument('--input-manifest-path',default=DEFAULT_DOMAIN);args=parser.parse_args();root=Path(args.repo).resolve()
 if args.prepare_manifest:
  require(args.producer_task_id and args.input_manifest_path and args.output,'Prepare requires root-supplied actual producer, exact domain path and external output')
  with tempfile.TemporaryDirectory(prefix='v09-input-preview-') as td:result=content_candidate(root,Path(td),args.producer_task_id,args.input_manifest_path)[-1]
 else:result=inventory(root)
 raw=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()
 if args.output:
  out=Path(args.output).resolve();require(not out.is_relative_to(root),'Output must remain outside formal repo');out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(raw)
 print(json.dumps({'prepared_manifest':bool(args.prepare_manifest),'output':args.output,'bytes':len(raw),'sha256':digest(raw),'expected_units':345,'expected_paragraphs':19134,'formal_units':result.get('formal_draft_units',345),'missing':result.get('missing_formal_source_unit_ids',[]),'subject_sha256':result.get('m5_subject_sha256'),'no_formal_write_or_receipt':True}))
if __name__=='__main__':main()
