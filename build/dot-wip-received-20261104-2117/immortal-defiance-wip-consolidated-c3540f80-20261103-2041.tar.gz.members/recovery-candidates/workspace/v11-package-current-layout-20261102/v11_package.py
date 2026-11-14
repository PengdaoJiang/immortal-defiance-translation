#!/usr/bin/env python3
"""TR-V11 mechanical adapter over existing native primitives; no literary signature.
prepare/check never write the repository. intake defaults to read-only preflight;
only a later explicit /root --execute may atomically append receipt + M5 control.
No copied old helper modules, historical build, old-unit QA, or M6/PROJECT work.
"""
import argparse, copy, csv, hashlib, io, json, re, sys, tempfile
from pathlib import Path
from datetime import datetime, timezone
from types import SimpleNamespace
sys.dont_write_bytecode = True
AUTHOR='/root/inspect_v11_completion_route'
SCOPE='TR-V11'; IDS=[f'SU-{n:06d}' for n in range(1604,1785)]
DOMAIN='data/editorial/m5/local-20261102/v11-1780-1784/volume-input-manifest.json'
CONTROL='data/editorial/translation-work-packages.json'; REGISTRY='data/governance/task-receipts.tsv'
V10='data/editorial/m5/local-20261031/v10-1596-1603/volume-input-manifest-r2.json'
UNITS='data/source/history/source-units-8E0A7047DCB2.jsonl'
PARAS='data/source/history/paragraphs-BFB1F7BD9B4C.jsonl'
REF=re.compile(r'[A-Za-z0-9_./-]+\.(?:md|jsonl?|tsv|txt)')
TASK=re.compile(r'/root/[A-Za-z0-9_-]+(?:/[A-Za-z0-9_-]+)*')
def require(ok,msg):
 if not ok: raise RuntimeError(msg)
def sha(raw):return hashlib.sha256(raw).hexdigest().upper()
def encoded(x):return (json.dumps(x,ensure_ascii=False,indent=2)+'\n').encode()
def native(root):
 sys.path.insert(0,str(root));from scripts import novel_pipeline as p
 require(p.ROOT.resolve()==root,'Native root differs');return p
class Inputs:
 def __init__(self,root):self.root=root;self.locks={}
 def path(self,name):
  require(isinstance(name,str) and not Path(name).is_absolute() and '..' not in Path(name).parts,'Unsafe repository reference')
  path=self.root/name;require(path.resolve().is_relative_to(self.root),'Reference escapes checkout');return path
 def read(self,name):
  raw=self.path(name).read_bytes(); lock={'path':name,'bytes':len(raw),'sha256':sha(raw)}
  require(name not in self.locks or self.locks[name]==lock,'Input drift: '+name);self.locks[name]=lock;return raw
 def bind(self,name):self.read(name);return self.locks[name]
 def verify(self):
  for name,lock in self.locks.items():
   raw=self.path(name).read_bytes();require((len(raw),sha(raw))==(lock['bytes'],lock['sha256']),'Input drift: '+name)
def selected_status(root):
 raw=(root/'data/alignment/status.tsv').read_bytes();reader=csv.DictReader(io.StringIO(raw.decode()),delimiter='\t');rows=list(reader)
 selected=[r for r in rows if r['source_unit_id'] in IDS]
 by={r['source_unit_id']:r for r in selected};require(len(selected)==len(by)==181,'V11 status missing/duplicate')
 require(all(by[u]['volume_id']=='V11' and by[u]['translation_status']=='draft' for u in IDS),'V11 ledger not all draft')
 out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=reader.fieldnames,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(by[u] for u in IDS)
 return out.getvalue().encode()
def prepare(root,prepared_at,domain=DOMAIN):
 p=native(root);inp=Inputs(root);template=json.loads(inp.read(V10));bindings=[]
 for row in template['inputs']:
  current=inp.bind(row['path'])
  if row['path'] in (UNITS,PARAS,'data/source/history/zh-critical-B180D6461297.txt'):require(current==row,'Retained source identity changed')
  bindings.append(current)
 require(domain==DOMAIN,'Only proposed V11 final-batch domain supported')
 all_units=[p.SourceUnit(**json.loads(line)) for line in inp.read(UNITS).splitlines()]
 units=[u for u in all_units if u.source_unit_id in IDS];require([u.source_unit_id for u in units]==IDS,'Actual V11 source order differs')
 paragraphs=[];refs=[]
 for line in inp.read(PARAS).splitlines():
  row=json.loads(line)
  if row['source_unit_id'] in IDS:paragraphs.append(p.Paragraph(**row));refs.append(paragraphs[-1])
  else:refs.append(SimpleNamespace(source_unit_id=row['source_unit_id']))
 require(len(paragraphs)==9999 and all(u.volume_id=='V11' and u.title_zh for u in units),'Actual V11 source denominator/title differs')
 # Only the new combination's selected source binding is checked; accepted source-root QA is inherited.
 for u in units:
  own=[x for x in paragraphs if x.source_unit_id==u.source_unit_id]
  require([x.paragraph_id for x in own]==[f'{u.source_unit_id}-P{n:04d}' for n in range(1,u.paragraph_count+1)],'Selected source paragraph order/count differs')
  require(all(p.sha256_text(x.zh_critical)==x.critical_sha256 for x in own),'Selected paragraph content/hash differs')
 corpus=p.Corpus(volumes=[],units=units,paragraphs=paragraphs,paratext_paragraphs=[],coverage={})
 plan=p.validate_translation_volume_plan(p.Corpus(volumes=[],units=all_units,paragraphs=refs,paratext_paragraphs=[],coverage={}))
 require(plan['valid'],'Native source plan invalid: '+repr(plan['errors']))
 scope=next(s for s in p.translation_work_package_scopes(plan,{'items':[]}) if s['scope_id']==SCOPE)
 require(scope=={'scope_id':SCOPE,'kind':'volume','volume_id':'V11','source_unit_ids':IDS},'Native V11 scope differs')
 status=selected_status(root);documents=[];files=[];notes={};groups={}
 for u in units:
  name=f'translation/en/units/{u.source_unit_id}.json';doc=json.loads(inp.read(name));documents.append(doc)
  require(doc['status']=='draft' and doc['source_critical_sha256']==u.critical_sha256,'Actual draft/source binding differs: '+name)
  paths=list(dict.fromkeys(re.findall(r'data/[A-Za-z0-9_./-]+\.md',doc.get('notes',''))));require(paths,'No exact primary production reference: '+name)
  owners=[]
  for path in paths:
   text=inp.read(path).decode();pre=text.split('\n## ')[0];identities=list(dict.fromkeys(TASK.findall(pre)))
   require(len(identities)==1,'Unclear actual primary owner: '+path);owners.append(identities[0]);notes[path]={'binding':inp.locks[path],'author_task_id':identities[0],'header':pre}
  require(len(set(owners))==1,'Multiple primary/successor authors require explicit handling: '+name)
  if n:=TASK.search(doc.get('notes','')):require(n.group()==owners[0],'Explicit saved note responsibility differs')
  groups.setdefault(owners[0],[]).append(u.source_unit_id)
  files.append({**inp.locks[name],'source_unit_id':u.source_unit_id,'source_critical_sha256':u.critical_sha256,'paragraph_count':u.paragraph_count,
   'source_paragraph_ids':[x.paragraph_id for x in paragraphs if x.source_unit_id==u.source_unit_id],'chapter_title_zh':u.title_zh,'chapter_title_en':doc['chapter_title_en'],
   'production_notes_as_saved':doc.get('notes',''),'primary_production_paths':paths,'base_author_task_id':owners[0]})
 with tempfile.TemporaryDirectory(prefix='v11-scoped-native-') as td:
  td=Path(td);selected=td/'units';selected.mkdir();sp=td/'status.tsv';sp.write_bytes(status)
  for u in IDS:(selected/(u+'.json')).symlink_to(root/f'translation/en/units/{u}.json')
  qa=p.validate_translation_units(corpus,translation_dir=selected,status_path=sp,formal_entry_authorized=False,validation_only=True)
 require(qa['valid'] and not qa['errors'] and not qa['warnings'],'Native scoped QA: '+repr(qa['errors']+qa['warnings']))
 require(qa['translation_files']==181 and qa['status_counts']=={'draft':181} and sum(x['source_paragraphs_covered'] for x in qa['files'])==9999,'Native population/coverage differs')
 require(all(x['complete_source_coverage'] and not x['empty_english_segments'] and x['title_translated'] for x in qa['files']),'Incomplete native targets')
 subject=p.translation_work_package_subject_sha256(milestone_id='M5',scope=scope,documents=documents)
 # Navigation of literal current production references only. No upstream recursion,
 # no global filename/hash search, no conclusion inferred from a cited filename.
 navigation=[];cited={};missing={};batch_indexes={}
 for path,record in notes.items():
  base=Path(path).parent
  if str(base) not in batch_indexes:
   index={}
   for f in (root/base).rglob('*'):
    if f.is_file():index.setdefault(f.name,[]).append(f.relative_to(root).as_posix())
   batch_indexes[str(base)]=index
  for token in sorted(set(REF.findall(inp.read(path).decode()))):
   if Path(token).is_absolute() or '..' in Path(token).parts:continue
   resolved=None;kind=None
   if token.startswith(('data/','docs/','translation/','scripts/','build/')):
    if inp.path(token).is_file():resolved=token;kind='explicit-domain'
    elif token.startswith(('data/','docs/')):missing.setdefault(token,[]).append(path)
   else:
    rel=(base/token).as_posix()
    if '..' not in Path(token).parts and inp.path(rel).is_file():resolved=rel;kind='explicit-relative'
    else:
     matches=batch_indexes[str(base)].get(Path(token).name,[])
     if len(matches)==1:resolved=matches[0];kind='unique-name-within-own-batch-navigation-only'
   if resolved:
    # Source and target bytes are already locked. Old named domain records are
    # references, not an obligation to reopen their complete literary history.
    if not resolved.startswith(('build/','scripts/')):
     cited[resolved]=inp.bind(resolved);navigation.append({'from':path,'token':token,'path':resolved,'resolution':kind})
 metadata=json.loads(inp.read('translation/en/metadata.json'));mt=[s for s in metadata['segments'] if 'V11-H' in s['source_ids']]
 require(len(mt)==1,'V11 metadata source target is not unique')
 control=json.loads(inp.read(CONTROL));row=next(x for x in control['packages'] if x['scope_id']==SCOPE)
 require(row['m5']['status']=='not-started' and all(row['m5'][k] is None for k in ('producer_receipt_id','review_receipt_id','adjudication_receipt_id','dossier_path','updated_at')),'V11 already active')
 require(all(x['m6']['status']=='not-started' for x in control['packages']),'Unexpected active M6')
 prior=[x for x in control['packages'] if x['m5']['status']=='produced'];require(len(prior)==11,'Expected11 prior produced packages')
 ids=[x['m5']['producer_receipt_id'] for x in prior]
 receipts=p._pipeline_governance.validate_selected_task_receipts(ids,workspace_root=root)
 require(receipts['valid'],'Native selected prior receipts invalid: '+repr(receipts['errors']))
 prior_bindings=[]
 for old in prior:
  st=old['m5'];rc=receipts['by_id'][st['producer_receipt_id']]
  report=p.validate_codex_artifact_receipts(st,receipts,stage='M5',scope_id=old['scope_id'],producer_required=True)
  require(report['valid'],'Prior selected receipt/control mismatch: '+old['scope_id'])
  prior_bindings.append({'scope_id':old['scope_id'],'m5':st,'receipt':{k:rc[k] for k in p.TASK_RECEIPT_HEADER},'dossier':inp.bind(st['dossier_path'])})
 manifest={'schema_version':1,'artifact':'TR-V11 M5 exact mechanical volume input preparation','prepared_by':AUTHOR,'mechanical_preparer_task_id':AUTHOR,'prepared_at_utc':prepared_at,
  'proposed_domain_path':domain,'volume_producer_task_id':None,'scope':scope,'m5_subject_sha256':subject,
  'subject_method':'scripts/novel_pipeline.py::translation_work_package_subject_sha256(M5, derived TR-V11 scope, 181 actual formal documents in source order)',
  'summary':{'expected_units':181,'formal_draft_units':181,'expected_paragraphs':9999,'covered_paragraphs':9999,'nonempty_english_segments':sum(x['nonempty_english_segments'] for x in qa['files']),'required_chapter_titles':181,'source_units_without_titles':[]},
  'inputs':bindings,'files':files,'scoped_status_evidence':{'source_path':'data/alignment/status.tsv','selected_rows':181,'selection':'source-order V11 rows only; global ledger is not frozen while V12 production continues','selected_tsv_sha256':sha(status),'selected_tsv_bytes':len(status)},
  'volume_metadata_input':{'output':inp.locks['translation/en/metadata.json'],'source_id':'V11-H','target':mt[0],'status':metadata['status'],'boundary':'Existing TR-META draft inherited unchanged; no new title approval.'},
  'production_responsibility':{'base_author_groups':[{'task_id':a,'source_unit_ids':us,'units':len(us),'paragraphs':sum(x['paragraph_count'] for x in files if x['source_unit_id'] in us)} for a,us in groups.items()],
   'primary_production_inputs':[{'binding':r['binding'],'author_task_id':r['author_task_id'],'owner_header':r['header']} for r in notes.values()],
   'boundary':'Actual source declarations, not dispatch attribution. Base authors retain their valid full-unit checks. Successor paths are preserved per unit; local P/C/A are scoped judgments, not whole-unit acceptance. Volume producer remains unassigned and unsigned.'},
  'cited_reference_bindings':[cited[k] for k in sorted(cited)],'reference_navigation':navigation,
  'nonphysical_cited_originals':[{'path':k,'cited_by':v,'boundary':'Historical original cited by production prose; use its existing explicit reading wrapper/pinned Git when actually needed. No recovery, fallback, or new whole-upstream reading requirement is asserted.'} for k,v in sorted(missing.items())],
  'prior_control_snapshot':control,'preserved_prior_m5_bindings':prior_bindings,
  'native_code_bindings':[inp.bind(n) for n in ('scripts/novel_pipeline.py','scripts/pipeline_governance.py','scripts/project_paths.py','scripts/m3_m2_validation_reuse.py','scripts/m2_recall_projection.py')],
  'limits':'Technical input candidate only; no literary combination delivery, first confirmation, receipt allocation, produced registration, PROJECT acceptance, M6/M7, Git or upload. Cited references include historical competing versions; citation does not select their applicability.'}
 inp.verify();require(selected_status(root)==status,'Selected V11 ledger changed during preparation')
 return p,manifest,qa

def frozen_bindings(m):
 out={}
 for b in (m['inputs']+m['files']+m['cited_reference_bindings']+m['native_code_bindings']
           +[x['binding'] for x in m['production_responsibility']['primary_production_inputs']]
           +[m['volume_metadata_input']['output']]+[x['dossier'] for x in m['preserved_prior_m5_bindings']]):
  require(b['path'] not in out or out[b['path']]=={k:b[k] for k in ('path','bytes','sha256')},'Conflicting manifest lock')
  out[b['path']]={k:b[k] for k in ('path','bytes','sha256')}
 return list(out.values())
def check(root,path):
 # Recheck exact identities and native subject only. The actual complete scoped
 # QA above is inherited, not repeatedly run during literary freeze/intake.
 raw=path.read_bytes();m=json.loads(raw);p=native(root);inp=Inputs(root)
 require(m['scope']=={'scope_id':SCOPE,'kind':'volume','volume_id':'V11','source_unit_ids':IDS},'Frozen V11 scope differs')
 require(m['volume_producer_task_id'] is None and m['mechanical_preparer_task_id']==AUTHOR,'Mechanical/volume roles changed')
 for b in frozen_bindings(m):require(inp.bind(b['path'])==b,'Frozen exact input differs: '+b['path'])
 require(sha(selected_status(root))==m['scoped_status_evidence']['selected_tsv_sha256'],'Selected V11 ledger drift')
 require(json.loads((root/CONTROL).read_bytes())==m['prior_control_snapshot'],'Work-package control changed')
 rows={r['receipt_id']:r for r in csv.DictReader(io.StringIO((root/REGISTRY).read_text()),delimiter='\t')}
 for old in m['preserved_prior_m5_bindings']:require(rows.get(old['receipt']['receipt_id'])==old['receipt'],'Prior receipt identity changed')
 documents=[json.loads(inp.read(f'translation/en/units/{uid}.json')) for uid in IDS]
 require(p.translation_work_package_subject_sha256(milestone_id='M5',scope=m['scope'],documents=documents)==m['m5_subject_sha256'],'Actual native subject changed')
 inp.verify();return p,m,None,sha(raw)
def intake(root,args):
 p,m,qa,mhash=check(root,Path(args.manifest));require(mhash==args.input_sha256,'Input freeze hash differs')
 require(args.input_manifest_path==m['proposed_domain_path'],'Actual manifest domain differs')
 require((root/args.input_manifest_path).read_bytes()==Path(args.manifest).read_bytes(),'Formal manifest bytes not placed')
 require(args.dossier_path==str(Path(args.input_manifest_path).parent/'volume-producer-dossier.md'),'Dossier must use declared same volume/local domain')
 require(args.producer_task_id!=AUTHOR,'Mechanical preparer is not this volume literary producer')
 raw=(root/args.dossier_path).read_bytes();require(sha(raw)==args.dossier_sha256,'Dossier frozen bytes differ')
 for k,value in {'task_id':args.producer_task_id,'role':'producer','stage':'M5','scope_id':SCOPE,'formal_target':args.dossier_path,'input_sha256':mhash,'subject_sha256':m['m5_subject_sha256'],'confirmed_at_utc':args.confirmed_at}.items():
  require(p._pipeline_governance._parse_dossier_scalar_field(raw.decode(),k)==value,'Frozen dossier binding differs: '+k)
 require(re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ',args.confirmed_at or ''),'Actual confirmation requires UTC seconds')
 require(datetime.strptime(args.confirmed_at,'%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)<=datetime.now(timezone.utc),'Future confirmation is not actual')
 oldreg=(root/REGISTRY).read_bytes();oldctl=(root/CONTROL).read_bytes();ctl=json.loads(oldctl)
 require(ctl==m['prior_control_snapshot'],'Control changed from exact prepare snapshot')
 rows=list(csv.DictReader(io.StringIO(oldreg.decode()),delimiter='\t'))
 require(args.receipt_id not in {r['receipt_id'] for r in rows},'Receipt ID already used')
 require(not any(r['stage']=='M5' and r['scope_id']==SCOPE and r['role']=='producer' for r in rows),'V11 producer already registered')
 receipt={'receipt_id':args.receipt_id,'task_id':args.producer_task_id,'role':'producer','stage':'M5','scope_id':SCOPE,'input_sha256':mhash,'output_path':args.dossier_path,'output_sha256':args.dossier_sha256,'review_of_receipt_id':'','context_policy':'full-context','status':'completed','created_at':args.confirmed_at,'notes':'Actual TR-V11 volume producer;181 draft units/9999 paragraphs; original authors retained; not M6/PROJECT acceptance.'}
 with tempfile.TemporaryDirectory(prefix='v11-receipt-candidate-') as td:
  td=Path(td);incoming=td/'incoming.tsv';incoming.write_text(p._tsv_rows_text(p.TASK_RECEIPT_HEADER,[receipt]),encoding='utf-8',newline='');registry=td/'registry.tsv';registry.write_bytes(oldreg)
  rr=p.assemble_task_receipts(incoming,registry_path=registry);require(rr['valid'] and set(rr['validated_output_receipt_ids'])=={args.receipt_id},'Native incoming receipt validation failed')
  newreg=registry.read_bytes();require(newreg.startswith(oldreg),'Existing registry prefix changed')
  newctl=copy.deepcopy(ctl);stage=next(x for x in newctl['packages'] if x['scope_id']==SCOPE)['m5'];stage.update(status='produced',producer_receipt_id=args.receipt_id,dossier_path=args.dossier_path,updated_at=args.confirmed_at,notes='Actual volume producer completed; exact181-unit draft/9999 paragraphs only; original authors retained; no M6 or whole-book M5 acceptance.')
  rc=p._pipeline_governance.validate_selected_task_receipts([args.receipt_id],receipt_path=registry,workspace_root=root)
  cr=p.validate_codex_artifact_receipts(stage,rc,stage='M5',scope_id=SCOPE,producer_required=True,subject_sha256=m['m5_subject_sha256']);require(cr['valid'],'Native package receipt subject binding failed: '+repr(cr['errors']))
  require([x for x in newctl['packages'] if x['scope_id']!=SCOPE]==[x for x in ctl['packages'] if x['scope_id']!=SCOPE],'Other package changed')
  require(next(x for x in newctl['packages'] if x['scope_id']==SCOPE)['m6']==next(x for x in ctl['packages'] if x['scope_id']==SCOPE)['m6'],'V11 M6 changed')
  payload={root/REGISTRY:newreg,root/CONTROL:encoded(newctl)}
  require((root/REGISTRY).read_bytes()==oldreg and (root/CONTROL).read_bytes()==oldctl,'Formal registry/control drift before commit')
  check(root,Path(args.manifest));require(sha((root/args.dossier_path).read_bytes())==args.dossier_sha256,'Dossier drift before commit')
  if args.execute:
   require(args.executor_task_id=='/root','Only actual root may explicitly execute')
   def verify():
    for path,body in payload.items():require(path.read_bytes()==body,'Installed bytes differ')
    # Exact selected inputs were checked immediately before replacement. Only
    # registry/control may change; every other manifest input is rechecked below.
    for binding in frozen_bindings(m):
     if binding['path'] in (REGISTRY,CONTROL):continue
     raw=(root/binding['path']).read_bytes();require((len(raw),sha(raw))==(binding['bytes'],binding['sha256']),'Input drift during transaction: '+binding['path'])
    require(sha((root/args.dossier_path).read_bytes())==args.dossier_sha256,'Dossier drift during transaction')
    require(sha(selected_status(root))==m['scoped_status_evidence']['selected_tsv_sha256'],'V11 selected ledger drift during transaction')
    installed=p._pipeline_governance.validate_selected_task_receipts([args.receipt_id],workspace_root=root)
    actual=p.validate_codex_artifact_receipts(stage,installed,stage='M5',scope_id=SCOPE,producer_required=True,subject_sha256=m['m5_subject_sha256'])
    require(actual['valid'],'Installed native producer/subject binding failed')
   p._atomic_replace_file_set(payload,verify=verify)
  return {'executed':bool(args.execute),'scope_id':SCOPE,'receipt_id':args.receipt_id,'m5_produced_packages':12,'m5_complete':False,'m6_approved_packages':0,'accepted_not_asserted':True,'subject_sha256':m['m5_subject_sha256'],'registry_sha256':sha(newreg),'control_sha256':sha(payload[root/CONTROL])}
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo',required=True,type=Path);sub=ap.add_subparsers(dest='command',required=True)
 a=sub.add_parser('prepare');a.add_argument('--output',required=True,type=Path)
 a=sub.add_parser('check');a.add_argument('--manifest',required=True,type=Path)
 a=sub.add_parser('intake');a.add_argument('--manifest',required=True,type=Path)
 for n in ('producer-task-id','input-manifest-path','input-sha256','dossier-path','dossier-sha256','confirmed-at','receipt-id'):a.add_argument('--'+n,required=True)
 a.add_argument('--execute',action='store_true');a.add_argument('--executor-task-id')
 args=ap.parse_args();root=args.repo.resolve()
 if args.command=='prepare':
  require(not args.output.resolve().is_relative_to(root),'Prepare output must remain outside formal repository')
  require(not args.output.exists(),'Refuse overwriting an existing input candidate; preserve frozen bytes')
  _,m,qa=prepare(root,datetime.now(timezone.utc).isoformat());args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_bytes(encoded(m));args.output.with_name('native-v11-qa.json').write_bytes(encoded(qa));result={'manifest':str(args.output),'bytes':args.output.stat().st_size,'sha256':sha(args.output.read_bytes()),'subject_sha256':m['m5_subject_sha256'],'summary':m['summary']}
 elif args.command=='check':
  _,m,qa,h=check(root,args.manifest);result={'valid':True,'manifest_sha256':h,'subject_sha256':m['m5_subject_sha256'],'scope':SCOPE,'units':181,'paragraphs':9999}
 else:result=intake(root,args)
 print(json.dumps(result,ensure_ascii=False,sort_keys=True))
if __name__=='__main__':main()
