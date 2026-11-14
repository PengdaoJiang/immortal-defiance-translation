#!/usr/bin/env python3
"""V07-only mechanical preview; no receipt, execute, repo write or literary authorship.
Inventory may be partial. prepare-manifest fails until all 231 FORMAL drafts exist.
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
IDS=[f'SU-{n:06d}' for n in range(644,875)];SCOPE='TR-V07';TEMPLATE=v5.TEMPLATE
MECHANICAL_PREPARER='/root/prepare_v07_registration'
DEFAULT_DOMAIN='data/editorial/m5/local-20261029/v07-860-867/volume-input-manifest.json'
def owner_for_notes(inputs,path):
 raw=inputs.read(path);lines=raw.decode('utf-8').splitlines();found=[(i+1,s,re.search(r'/root/[A-Za-z0-9_]+',s)) for i,s in enumerate(lines[:12])];found=[(n,s,m) for n,s,m in found if m]
 require(bool(found),'No explicit original producer header in '+path);n,line,m=found[0]
 return {'path':path,'sha256':digest(raw),'bytes':len(raw),'original_author_task_id':m.group(),'owner_header_line':n,'owner_header_text':line}
def inventory(root):
 inputs=v.Inputs(root);units={r['source_unit_id']:r for r in map(json.loads,inputs.read(v.UNITS).splitlines())};status={r['source_unit_id']:r for r in csv.DictReader(io.StringIO(inputs.read('data/alignment/status.tsv').decode()),delimiter='\t')};files=[];notes={};groups=defaultdict(list)
 for uid in IDS:
  n=int(uid[3:]);lo=644+((n-644)//8)*8;hi=min(lo+7,874);expected_notes=f'data/editorial/m5/local-20261029/v07-{lo}-{hi}/production-notes.md';path=f'translation/en/units/{uid}.json';p=inputs.path(path);present=p.is_file();u=units[uid]
  row={'source_unit_id':uid,'path':path,'installed':present,'paragraph_count':u['paragraph_count'],'source_critical_sha256':u['critical_sha256'],'status_row':status.get(uid),'expected_notes_path':expected_notes}
  if present:
   raw=inputs.read(path);d=json.loads(raw);row.update(sha256=digest(raw),bytes=len(raw),saved_status=d.get('status'),saved_notes=d.get('notes'));require(d['source_unit_id']==uid and d['source_critical_sha256']==u['critical_sha256'],'Unit identity/source mismatch '+uid);require(d.get('notes')==expected_notes,'Unexpected notes edge '+uid)
  if expected_notes not in notes:notes[expected_notes]=owner_for_notes(inputs,expected_notes)
  row['original_author_task_id']=notes[expected_notes]['original_author_task_id'];files.append(row);groups[row['original_author_task_id']].append(row)
 result={'artifact':'TR-V07 UNFROZEN mechanical preparation, NOT final input manifest','prepared_at_utc':datetime.now(timezone.utc).isoformat(),'scope_id':SCOPE,'expected_units':231,'expected_paragraphs':13152,'expected_titles':229,'formal_draft_units':sum(x['installed'] for x in files),'missing_formal_source_unit_ids':[x['source_unit_id'] for x in files if not x['installed']],'expected_paragraphs_checked':sum(x['paragraph_count'] for x in files),'installed_source_paragraphs':sum(x['paragraph_count'] for x in files if x['installed']),'files':files,'production_notes_inputs':list(notes.values()),'original_author_groups':[{'task_id':a,'source_unit_ids':[x['source_unit_id'] for x in rs],'units':len(rs),'paragraphs':sum(x['paragraph_count'] for x in rs),'installed_units':sum(x['installed'] for x in rs),'installed_paragraphs':sum(x['paragraph_count'] for x in rs if x['installed']),'evidence_notes_paths':sorted({x['expected_notes_path'] for x in rs})} for a,rs in groups.items()],'boundary':'Original whole-unit authors retained; partial successors do not silently reassign full chapters. Missing files are not completed by candidate/A availability. Producer is not assigned or made to claim full-volume reread by this tool.'}
 require(len(files)==231 and result['expected_paragraphs_checked']==13152,'V07 source denominator mismatch');inputs.verify();return result

def selected_status(inputs):
 with inputs.path('data/alignment/status.tsv').open(encoding='utf-8',newline='') as f:
  reader=csv.DictReader(f,delimiter='\t');header=reader.fieldnames;rows=[r for r in reader if r['source_unit_id'] in IDS]
 require(len(rows)==231 and len({r['source_unit_id'] for r in rows})==231,'V07 ledger coverage/uniqueness differs');rows.sort(key=lambda r:IDS.index(r['source_unit_id']));out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=header,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows);return out.getvalue().encode()

def content_candidate(root, temp, producer, domain_path):
    p, inputs = v.import_pipeline(root), v.Inputs(root)
    require(re.fullmatch(r'/root/[A-Za-z0-9_/-]+', producer or ''), 'Root must supply an actual canonical producer task ID')
    inputs.path(domain_path)  # Validate the intended canonical domain reference.
    missing = [x for x in IDS if not inputs.path(f'translation/en/units/{x}.json').is_file()]
    require(not missing, 'V07 incomplete: missing formal units ' + ', '.join(missing))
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
    require([x.source_unit_id for x in units] == IDS, 'Retained V07 source order differs')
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
                'Retained V07 paragraph count/order differs: ' + unit.source_unit_id)
    require(len(paragraphs) == 13152 and sum(bool(x.title_zh) for x in units) == 229,
            'V07 expected 13152 paragraphs/229 required titles (SU749/SU750 have no source title)')
    corpus = p.Corpus(volumes=[], units=units, paragraphs=paragraphs, paratext_paragraphs=[], coverage={})
    plan_corpus = p.Corpus(volumes=[], units=all_units, paragraphs=all_refs, paratext_paragraphs=[], coverage={})
    plan = p.validate_translation_volume_plan(plan_corpus)
    require(plan['valid'], 'Actual volume-plan validator: ' + repr(plan['errors']))
    scope = next(x for x in p.translation_work_package_scopes(plan, {'items': []}) if x['scope_id'] == SCOPE)
    status = selected_status(inputs); status_path = temp / 'v07-status.tsv'; status_path.write_bytes(status)
    selected = temp / 'v07-units'; selected.mkdir()
    documents, files = [], []
    for unit in units:
        path = f'translation/en/units/{unit.source_unit_id}.json'; raw = inputs.read(path); doc = json.loads(raw)
        require(doc['source_critical_sha256'] == unit.critical_sha256, 'V07 unit source hash differs: ' + path)
        documents.append(doc)
        files.append({'path': path, 'sha256': digest(raw), 'bytes': len(raw),
                      'source_critical_sha256': unit.critical_sha256, 'paragraph_count': unit.paragraph_count,
                      'production_notes_pointer_as_saved': doc.get('notes', '')})
        (selected / (unit.source_unit_id + '.json')).symlink_to(inputs.path(path))
    report = p.validate_translation_units(corpus, translation_dir=p.Path(selected), status_path=p.Path(status_path),
                                         formal_entry_authorized=False, validation_only=True)
    require(report['valid'] and not report['warnings'], 'Actual V07 unit validator: ' + repr(report['errors'] + report['warnings']))
    require(report['translation_files'] == 231 and report['status_counts'] == {'draft':231}, 'V07 draft population differs')
    require(sum(x['source_paragraphs_covered'] for x in report['files']) == 13152
            and all(x['complete_source_coverage'] and not x['empty_english_segments'] and (x['title_translated'] or not next(u for u in units if u.source_unit_id==x['source_unit_id']).title_zh) for x in report['files']),
            'V07 incomplete paragraph/title coverage')
    subject = p.translation_work_package_subject_sha256(milestone_id='M5', scope=scope, documents=documents)
    inv=inventory(root);counts={x['source_unit_id']:x['paragraph_count'] for x in inv['files']}
    for binding in inv['production_notes_inputs']:inputs.check(binding)
    direct=[x['source_unit_id'] for x in inv['files'] if x['original_author_task_id']==producer];inherited=[x for x in IDS if x not in direct]
    groups=[x for x in inv['original_author_groups'] if x['task_id']!=producer]
    manifest={'schema_version':1,'artifact':'TR-V07 M5 exact volume input preparation','prepared_by':MECHANICAL_PREPARER,'mechanical_preparer_task_id':MECHANICAL_PREPARER,'prepared_at_utc':datetime.now(timezone.utc).isoformat(),'proposed_domain_path':domain_path,'scope':scope,'m5_subject_sha256':subject,'subject_method':'scripts/novel_pipeline.py::translation_work_package_subject_sha256(M5, exact scope, 231 actual documents in source order)','summary':{'expected_units':231,'formal_draft_units':231,'expected_paragraphs':13152,'covered_paragraphs':13152,'nonempty_english_segments':sum(x['nonempty_english_segments'] for x in report['files']),'required_chapter_titles':229,'required_chapter_titles_present':True},'inputs':bindings,'files':files,'scoped_status_evidence':{'source_path':'data/alignment/status.tsv','selected_rows':231,'selection':'V07 source-order rows; original header; UTF-8/LF TSV','selected_tsv_sha256':digest(status),'selected_tsv_bytes':len(status)},'production_responsibility':{'producer_task_id_supplied_by_root':producer,'direct_production_source_unit_ids':direct,'direct_units':len(direct),'direct_paragraphs':sum(counts[x] for x in direct),'inherited_source_unit_ids':inherited,'inherited_units':len(inherited),'inherited_paragraphs':sum(counts[x] for x in inherited),'inherited_author_groups':groups,'original_author_groups':inv['original_author_groups'],'production_notes_inputs':inv['production_notes_inputs'],'boundary':'Mechanical original authorship partition only. Actual volume P must supply own real reading/judgment/freeze. No claim of full-volume personal translation or reread; no reclassification of partial successors as whole authorship.'},'metadata_boundary':'TR-META and existing V01–V06 controls/receipts remain untouched; no old-volume unit QA invoked.','limits':'External mechanical candidate only; not literary P, receipt allocation, formal acceptance/installation, M5 PROJECT or M6/M7.'}
    require(len(direct)+len(inherited)==231 and set(direct).isdisjoint(inherited),'V07 authorship partition mismatch');inputs.verify();require(selected_status(inputs)==status,'V07 ledger drift during preparation');return p,inputs,corpus,plan,report,selected,status,manifest

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--repo',required=True);parser.add_argument('--output');parser.add_argument('--prepare-manifest',action='store_true');parser.add_argument('--producer-task-id');parser.add_argument('--input-manifest-path',default=DEFAULT_DOMAIN);args=parser.parse_args();root=Path(args.repo).resolve()
 if args.prepare_manifest:
  require(args.producer_task_id and args.output,'Prepare requires root-supplied actual producer and external output')
  with tempfile.TemporaryDirectory(prefix='v07-input-preview-') as td:result=content_candidate(root,Path(td),args.producer_task_id,args.input_manifest_path)[-1]
 else:result=inventory(root)
 raw=(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()
 if args.output:
  out=Path(args.output).resolve();require(not out.is_relative_to(root),'Output must remain outside formal repo');out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(raw)
 print(json.dumps({'prepared_manifest':bool(args.prepare_manifest),'output':args.output,'bytes':len(raw),'sha256':digest(raw),'expected_units':231,'expected_paragraphs':13152,'formal_units':result.get('formal_draft_units',231),'missing':result.get('missing_formal_source_unit_ids',[]),'subject_sha256':result.get('m5_subject_sha256'),'no_formal_write_or_receipt':True}))
if __name__=='__main__':main()
