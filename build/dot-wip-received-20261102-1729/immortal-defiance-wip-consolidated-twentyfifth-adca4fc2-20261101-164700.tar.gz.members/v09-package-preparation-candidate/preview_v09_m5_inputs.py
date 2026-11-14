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
spec=importlib.util.spec_from_file_location('existing_v05_readonly_primitives','[historical staging path omitted]');v5=importlib.util.module_from_spec(spec);spec.loader.exec_module(v5)
v=v5.v;require=v.require;digest=v.digest
IDS=[f'SU-{n:06d}' for n in range(1123,1468)];SCOPE='TR-V09';TEMPLATE=v5.TEMPLATE
MECHANICAL_PREPARER='/root/prepare_volume_nine_package'
DEFAULT_DOMAIN=None  # Root selects the existing volume/local domain at the actual freeze.
def owner_for_notes(inputs,path):
 raw=inputs.read(path);lines=raw.decode('utf-8').splitlines();found=[(i+1,s,re.search(r'/root/[A-Za-z0-9_]+',s)) for i,s in enumerate(lines[:12])];found=[(n,s,m) for n,s,m in found if m]
 require(bool(found),'No explicit original producer header in '+path);n,line,m=found[0]
 return {'path':path,'sha256':digest(raw),'bytes':len(raw),'original_author_task_id':m.group(),'owner_header_line':n,'owner_header_text':line}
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

def notes_for_unit(inputs, uid, saved=None):
 require(uid in IDS,'Unit outside exact V09 scope '+str(uid))
 n=int(uid[3:]);lo=1123+((n-1123)//8)*8;hi=min(lo+7,1467)
 pattern=rf'data/editorial/m5/local-[0-9]{{8}}/v09-{lo}-{hi}/production-notes[.]md'
 if saved is not None:
  require(isinstance(saved,str),'Unexpected V09 notes edge '+uid)
  # The schema's saved notes field may contain an existing complete note after
  # its exact first-line production-notes edge. Extract only that dependency;
  # do not strip, rewrite or adjudicate any saved annotation text. In particular,
  # never scan a wrong/missing first edge for some later acceptable path.
  edge=saved.partition('\n')[0]
  require(re.fullmatch(pattern,edge),'Unexpected V09 notes edge '+uid)
  require(inputs.path(edge).is_file(),'Formal unit refers to absent production notes '+uid)
  matches=sorted(inputs.root.glob(f'data/editorial/m5/local-*/v09-{lo}-{hi}/production-notes.md'))
  require(len(matches)==1 and matches[0].relative_to(inputs.root).as_posix()==edge,
          'Multiple or mismatched current note domains for '+uid)
  return edge
 matches=sorted(inputs.root.glob(f'data/editorial/m5/local-*/v09-{lo}-{hi}/production-notes.md'))
 require(len(matches)<=1,'Multiple current note domains for missing '+uid)
 return matches[0].relative_to(inputs.root).as_posix() if matches else None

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
  row.update(expected_notes_path=note,original_author_task_id=notes[note]['original_author_task_id'] if note else None)
  files.append(row);groups[row['original_author_task_id']].append(row)
 metadata=volume_metadata(inputs,units)
 result={'artifact':'TR-V09 UNFROZEN mechanical preparation, NOT final input manifest',
  'prepared_at_utc':datetime.now(timezone.utc).isoformat(),'scope_id':SCOPE,'expected_units':345,'expected_paragraphs':19134,
  'expected_titles':343,'source_units_without_titles':[x['source_unit_id'] for x in files if not x['has_source_title']],'source_units_binding':source_binding,'volume_plan_row':plan[0],
  'formal_draft_units':sum(x['installed'] for x in files),'saved_status_counts':{s:sum(x.get('saved_status')==s for x in files) for s in sorted({x.get('saved_status') for x in files if x['installed']})},
  'missing_formal_source_unit_ids':[x['source_unit_id'] for x in files if not x['installed']],
  'expected_paragraphs_checked':sum(x['paragraph_count'] for x in files),
  'installed_source_paragraphs':sum(x['paragraph_count'] for x in files if x['installed']),
  'unknown_original_author_source_unit_ids':[x['source_unit_id'] for x in files if x['original_author_task_id'] is None],
  'files':files,'volume_metadata_input':metadata,'production_notes_inputs':list(notes.values()),
  'original_author_groups':[{'task_id':a,'source_unit_ids':[x['source_unit_id'] for x in rs],'units':len(rs),
   'paragraphs':sum(x['paragraph_count'] for x in rs),'installed_units':sum(x['installed'] for x in rs),
   'installed_paragraphs':sum(x['paragraph_count'] for x in rs if x['installed']),
   'evidence_notes_paths':sorted({x['expected_notes_path'] for x in rs if x['expected_notes_path']})} for a,rs in groups.items()],
  'notes_reader_boundary':'Mechanical extraction of the existing first-line production-note dependency only; complete saved notes remain unchanged. This reader makes no literary acceptance judgment about appended annotations.',
  'boundary':'Point-in-time presence/source-identity inventory, not complete scoped QA/freeze or literary P. Original authors retained only where current notes identify them; absent future notes leave authorship unknown. Candidate/local A availability never completes missing formal units. Root has not assigned the volume producer through this tool.'}
 require(len(files)==345 and result['expected_paragraphs_checked']==19134
         and sum(x['has_source_title'] for x in files)==343,'V09 source denominator/title mismatch')
 inputs.verify();return result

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
    require(not inv['unknown_original_author_source_unit_ids'],'Final V09 authorship notes still absent')
    for row in (inv['volume_metadata_input']['manifest'],inv['volume_metadata_input']['output']):inputs.check(row)
    direct=[x['source_unit_id'] for x in inv['files'] if x['original_author_task_id']==producer];inherited=[x for x in IDS if x not in direct]
    groups=[x for x in inv['original_author_groups'] if x['task_id']!=producer]
    manifest={'schema_version':1,'artifact':'TR-V09 M5 exact volume input preparation','prepared_by':MECHANICAL_PREPARER,'mechanical_preparer_task_id':MECHANICAL_PREPARER,'prepared_at_utc':datetime.now(timezone.utc).isoformat(),'proposed_domain_path':domain_path,'scope':scope,'m5_subject_sha256':subject,'subject_method':'scripts/novel_pipeline.py::translation_work_package_subject_sha256(M5, exact scope, 345 actual documents in source order)','summary':{'expected_units':345,'formal_draft_units':345,'expected_paragraphs':19134,'covered_paragraphs':19134,'nonempty_english_segments':sum(x['nonempty_english_segments'] for x in report['files']),'required_chapter_titles':343,'source_units_without_titles':inv['source_units_without_titles'],'required_chapter_titles_present':True},'inputs':bindings,'files':files,'scoped_status_evidence':{'source_path':'data/alignment/status.tsv','selected_rows':345,'selection':'V09 source-order rows; original header; UTF-8/LF TSV','selected_tsv_sha256':digest(status),'selected_tsv_bytes':len(status)},'volume_metadata_input':inv['volume_metadata_input'],'production_responsibility':{'producer_task_id_supplied_by_root':producer,'direct_production_source_unit_ids':direct,'direct_units':len(direct),'direct_paragraphs':sum(counts[x] for x in direct),'inherited_source_unit_ids':inherited,'inherited_units':len(inherited),'inherited_paragraphs':sum(counts[x] for x in inherited),'inherited_author_groups':groups,'original_author_groups':inv['original_author_groups'],'production_notes_inputs':inv['production_notes_inputs'],'boundary':'Mechanical original authorship partition only. Actual volume P must supply own real reading/judgment/freeze. No claim of full-volume personal translation or reread; no reclassification of partial successors as whole authorship.'},'metadata_boundary':'TR-META and existing V01–V08 controls/receipts remain untouched; no old-volume unit QA invoked.','limits':'External mechanical candidate only; not literary P, receipt allocation, formal acceptance/installation, M5 PROJECT or M6/M7.'}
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
