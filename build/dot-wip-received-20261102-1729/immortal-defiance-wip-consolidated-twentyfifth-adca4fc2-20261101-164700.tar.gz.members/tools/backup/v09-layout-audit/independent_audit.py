#!/usr/bin/env python3
"""Independent candidate-only narrow audit. No content_candidate, installer main or receipts assembly."""
from pathlib import Path
from datetime import datetime,timezone
import ast,csv,hashlib,importlib.util,io,json,subprocess,sys,tempfile
sys.dont_write_bytecode=True
A=Path(__file__).resolve().parent
C=Path('[historical staging path omitted]')
R=Path('.')
O=Path('[historical staging path omitted]')
def ident(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest().upper()}
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
checks=[]
def ok(name,**e):checks.append({'name':name,'passed':True,**e})
def reject(name,fn):
 try:fn()
 except (RuntimeError,ValueError,OSError) as e:ok(name,error=str(e));return
 raise AssertionError('INVALID ACCEPTED: '+name)
control_paths=['data/governance/task-receipts.tsv','data/editorial/translation-work-packages.json','data/editorial/full-draft-approval.json','schemas/translation-unit.schema.json']
before={p:(R/p).read_bytes() for p in control_paths}
code_before={p.name:p.read_bytes() for p in C.iterdir() if p.is_file()}
code=[ident(C/p) for p in ['preview_v09_m5_inputs.py','install_v09_m5_producer.py','verify_v09_preparation.py']]
assert code[0]['sha256']=='0F24CBE7FA3058F8E42E7029E4E1B517F49F7BF015CB82FAE35A1FC3FA526F32'
for p in (C/'preview_v09_m5_inputs.py',C/'install_v09_m5_producer.py'):
 compile(p.read_bytes(),str(p),'exec')
 run=subprocess.run([sys.executable,'-B',str(p),'--help'],capture_output=True,text=True)
 assert run.returncode==0 and 'usage:' in run.stdout
ok('candidate exact identities / compile / both help imports')
m=load(C/'install_v09_m5_producer.py','audit_current_installer');q=m.q
assert m.PREVIEW==C/'preview_v09_m5_inputs.py' and m.PREVIEW_SHA==code[0]['sha256']
assert all(getattr(m,x) is None for x in ('PRODUCER','MANIFEST','MANIFEST_SHA','SUBJECT','DOSSIER'))
ok('installer pins sibling preview and assigns no real P / manifest / freeze')
deps=[ident(Path(p)) for p in q.REUSE_DEPENDENCIES]
for row in deps:assert (row['sha256'],row['bytes'])==q.REUSE_DEPENDENCIES[row['path']]
q.verify_code_dependencies();ok('all six existing import dependencies byte-exact',dependencies=deps)
oldids=json.loads((O/'candidate-code-identities.json').read_text())
old=[ident(O/p) for p in ['preview_v09_m5_inputs.py','install_v09_m5_producer.py','verify_v09_preparation.py']]
assert old[0]['sha256']=='E00C4B4797D42B6DFA9FABB57D9236212B99CDAAA2B29FF463FB01CE4A0E7F85'
for row in oldids['candidate_code']:
 p=Path(row['path']);actual=ident(p);assert actual['sha256']==row['sha256'] and actual['bytes']==row['bytes']
ok('old prep originals retain exact original byte identities',identities=old)
fi=q.v.Inputs(R)
actual={uid:json.loads((R/f'translation/en/units/{uid}.json').read_bytes()) for uid in ['SU-001167','SU-001310','SU-001318','SU-001329','SU-001343','SU-001355','SU-001380','SU-001460']}
oldq=load(O/'preview_v09_m5_inputs.py','audit_old_preview')
reject('original old reader reproduces SU1310 rejection',lambda:oldq.notes_for_unit(oldq.v.Inputs(R),'SU-001310',actual['SU-001310']['notes']))
for uid,d in actual.items():
 saved=d['notes'];b=saved.encode();edge=q.notes_for_unit(fi,uid,saved);assert saved.encode()==b
 own=q.owner_for_notes(fi,edge)
 assert own['notes_producer_task_id'].startswith('/root/')
 ok('actual first edge '+uid,edge=edge,owner=own['notes_producer_task_id'],saved_notes_sha256=q.digest(b))
with tempfile.TemporaryDirectory(prefix='fixtures-',dir=A) as td:
 F=Path(td);f=q.v.Inputs(F)
 good='data/editorial/m5/local-20261030/v09-1163-1170/production-notes.md'
 p=F/good;p.parent.mkdir(parents=True);p.write_text('Actual producer: `/root/actual_signer`. Former /root/not_current is mentioned.\n')
 for name,saved in [('bad first then valid later','wrong\n'+good),('empty first then valid later','\n'+good),('wrong first batch then valid later',good.replace('1163-1170','1171-1178')+'\n'+good),('traversal',good.replace('production-notes.md','../production-notes.md')),('post-md traversal',good+'/../production-notes.md'),('backslash',good.replace('/production-notes','\\production-notes')),('absolute',str(F/good)),('whitespace prefix',' '+good),('whitespace suffix',good+' '),('unknown prefix','producer rationale: '+good),('empty pointer',''),('CRLF first edge',good+'\r\nannotation')]:
  reject('reader rejects '+name,lambda saved=saved:q.notes_for_unit(f,'SU-001167',saved))
 for invalid in ({'notes':good},1,[],False):reject('reader rejects non-string '+str(type(invalid)),lambda invalid=invalid:q.notes_for_unit(f,'SU-001167',invalid))
 extra='M5 producer rationale: '+good+'\n\n  exact annotation /root/not_current  \n'+good+'\n';b=extra.encode()
 assert q.notes_for_unit(f,'SU-001167',extra)==good and extra.encode()==b
 ok('literal prefix and complete appended saved notes survive byte-for-byte')
 other=F/good.replace('20261030','20261031');other.parent.mkdir(parents=True);other.write_bytes(p.read_bytes())
 reject('same selected basename in two dated domains ambiguous',lambda:q.notes_for_unit(f,'SU-001167',good));other.unlink()
 p.unlink();reject('missing selected first edge does not search later',lambda:q.notes_for_unit(f,'SU-001167',good+'\n'+good))
 outside=A/'outside-note-fixture.md';outside.write_text('fixture')
 p.symlink_to(outside);reject('symlink may not escape checkout',lambda:q.notes_for_unit(f,'SU-001167',good));p.unlink();outside.unlink()
 p.write_text('# Header\nDispatcher /root/not_current did setup.\nReviewer /root/reviewer did QA.\n')
 reject('arbitrary root names do not establish author',lambda:q.owner_for_notes(q.v.Inputs(F),good))
 p.write_text('Actual producer: `/root/actual_signer`. Former /root/not_current retains base.\n## Body\nProducer: /root/not_header\n')
 assert q.owner_for_notes(q.v.Inputs(F),good)['notes_producer_task_id']=='/root/actual_signer';ok('explicit initial signer not earlier prose or later body')
 for name,body in [('conflict','Producer: /root/one\nActual producer: /root/two\n'),('malformed then valid','Producer: /root/one/../bad\nActual producer: /root/real\n'),('missing task_id','task_id:\nrole: producer\nstage: M5\nformal_target: '+good+'\n')]:
  p.write_text(body);reject('owner rejects '+name,lambda:q.owner_for_notes(q.v.Inputs(F),good))
 for key,value in [('role','counter-reviewer'),('stage','M6'),('formal_target',good.replace('1163-1170','1171-1178'))]:
  fields={'task_id':'/root/actual_signer','role':'producer','stage':'M5','formal_target':good};fields[key]=value
  p.write_text('\n'.join(k+': '+v for k,v in fields.items())+'\n');reject('structured wrong '+key,lambda:q.owner_for_notes(q.v.Inputs(F),good))
 for uid,path in [('SU-001467','data/editorial/m5/local-20261031/v09-1459-1467/production-SU1467.md'),('SU-001343','data/editorial/m5/local-20261031/v09-1339-1346/production-SU-001343-R2.md')]:
  t=F/path;t.parent.mkdir(parents=True,exist_ok=True);t.write_text('Producer: /root/test\n');assert q.notes_for_unit(q.v.Inputs(F),uid,path)==path
  ok('exact single-unit and tail interface '+uid)
 reject('wrong tail domain',lambda:q.notes_for_unit(f,'SU-001467','data/editorial/m5/local-20261031/v09-1467-1467/production-SU1467.md'))
 reject('wrong single-unit filename',lambda:q.notes_for_unit(f,'SU-001343','data/editorial/m5/local-20261031/v09-1339-1346/production-SU-001344.md'))
 reject('wrong successor unit scope',lambda:q.notes_for_unit(f,'SU-001311','data/editorial/m5/local-20261030/v09-1307-1314/production-resumption-notes.md'))
 assert q.notes_for_unit(f,'SU-001467',None) is None;ok('absent formal prose yields no inferred writer or completed unit')
 L=F/'code';L.mkdir();(L/'install_v09_m5_producer.py').write_bytes((C/'install_v09_m5_producer.py').read_bytes());(L/'preview_v09_m5_inputs.py').write_bytes((C/'preview_v09_m5_inputs.py').read_bytes()+b'\n#tamper\n')
 run=subprocess.run([sys.executable,'-B',str(L/'install_v09_m5_producer.py'),'--help'],capture_output=True,text=True)
 assert run.returncode!=0 and 'Exact V09 scoped preview dependency changed' in run.stderr
 ok('altered sibling preview rejected before any dependent import')
locked=dict(q.REUSE_DEPENDENCIES);first=next(iter(locked));q.REUSE_DEPENDENCIES[first]=('0'*64,locked[first][1])
reject('modified inherited-code lock rejected',q.verify_code_dependencies);q.REUSE_DEPENDENCIES=locked;q.verify_code_dependencies()
# Only read-only inventory, never prepare-manifest or content_candidate.
inv=q.inventory(R);(A/'independent-partial-inventory.json').write_text(json.dumps(inv,ensure_ascii=False,indent=2)+'\n')
assert (inv['expected_units'],inv['expected_paragraphs'],inv['expected_titles'])==(345,19134,343)
assert inv['source_units_without_titles']==['SU-001361','SU-001378']
assert 'm5_subject_sha256' not in inv and 'NOT final input manifest' in inv['artifact']
assert inv['formal_draft_units']<345 and inv['missing_formal_source_unit_ids']
allids=[p for g in inv['original_source_paragraph_author_groups'] for p in g['source_paragraph_ids']]
assert len(allids)==len(set(allids))==inv['installed_source_paragraphs']
for row in inv['files']:
 if row['installed']:
  raw=(R/row['path']).read_bytes();assert q.digest(raw)==row['sha256'] and json.loads(raw)['notes']==row['saved_notes']
 else:assert row['production_responsibility'] is None and row['original_author_task_id'] is None
ok('live partial inventory exact denominators / all saved annotations / disjoint installed attribution',time=inv['prepared_at_utc'],formal=inv['formal_draft_units'],paragraphs=inv['installed_source_paragraphs'],missing=inv['missing_formal_source_unit_ids'])
for uid,base,current in [('SU-001310','/root/draft_su228_230_scenes','/root/resume_1307_1314_drafts'),('SU-001312','/root/draft_su228_230_scenes','/root/resume_1307_1314_drafts'),('SU-001313','/root/draft_su228_230_scenes','/root/resume_1307_1314_drafts'),('SU-001318','/root/complete_su219_221_drafts','/root/resume_1315_1322_drafts'),('SU-001322','/root/complete_su219_221_drafts','/root/resume_1315_1322_drafts'),('SU-001323','/root/complete_su220_draft','/root/resume_1323_1330_drafts')]:
 r=next(x for x in inv['files'] if x['source_unit_id']==uid)['production_responsibility'];assert (r['base_producer_task_id'],r['current_production_task_id'])==(base,current)
ok('actual inherited base / current signer and bounded contributors stay distinct')
r=next(x for x in inv['files'] if x['source_unit_id']=='SU-001329')['production_responsibility'];g={x['task_id']:x for x in r['base_source_paragraph_groups']}
assert g['/root/complete_su220_draft']['source_paragraph_ids']==['SU-001329-P0003'] and g['/root/resume_1323_1330_drafts']['paragraphs']==54
proposal_path='data/editorial/m5/local-20261030/v09-1323-1330/local-issues/producer/source-proposals.jsonl'
proposals=[json.loads(s) for s in (R/proposal_path).read_text().splitlines()]
proposal=next(x for x in proposals if 'SU-001329-P0003' in str(x))
p3=next(s for s in actual['SU-001329']['segments'] if 'SU-001329-P0003' in s['source_paragraph_ids'])
assert p3['en']==proposal['english_carrier'] and p3['notes']==proposal['mandatory_segment_note']
ok('1329 P3 inherited complete joint carrier/note plus 54 new paragraphs',proposal_identity=ident(R/proposal_path),groups=r['base_source_paragraph_groups'])
# Read-only exact prior locks and native selected receipt validation, not installer preflight.
p=q.v.import_pipeline(R);i=q.v.Inputs(R);control=json.loads(before[q.v.CONTROL]);rows=list(csv.DictReader(io.StringIO(before[q.v.REGISTRY].decode()),delimiter='\t'))
units=[json.loads(x) for x in i.read(q.v.UNITS).splitlines()];planrows=list(csv.DictReader(io.StringIO(i.read('data/editorial/translation-volume-plan.tsv').decode()),delimiter='\t'))
plan={'rows':[{**r,'source_unit_ids':[u['source_unit_id'] for u in units if u['volume_id']==r['volume_id']]} for r in planrows]}
scopes=m.preserved_inputs(p,i,control,rows,plan);m.control_shape(control,scopes,set(m.PRESERVED))
selected=[x['receipt']['receipt_id'] for x in m.PRIOR]
validation=p._pipeline_governance.validate_selected_task_receipts(selected,workspace_root=p.Path(R),byte_reader=i.read)
assert validation['valid'] and set(validation['validated_output_receipt_ids'])==set(selected)
for bound in m.PRIOR:
 stage=next(x for x in control['packages'] if x['scope_id']==bound['scope_id'])['m5']
 v=p.validate_codex_artifact_receipts(stage,validation,stage='M5',scope_id=bound['scope_id'],producer_required=True,subject_sha256=bound['subject_sha256']);assert v['valid']
assert len(m.PRIOR)==9 and sum(x['m6']['status']=='not-started' for x in control['packages'])==14
i.verify();ok('nine produced scope/manifest/dossier/subject/native-selected-receipt bindings and 14 M6 not-started')
oldtree=ast.parse(Path('[historical staging path omitted]').read_bytes());newtree=ast.parse((C/'install_v09_m5_producer.py').read_bytes())
def fns(tree):return {x.name:ast.dump(x,include_attributes=False) for x in tree.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))}
x,y=fns(oldtree),fns(newtree)
for name in ['frozen_dossier','control_shape','preserved_inputs','validate_scoped_receipts']:assert x[name]==y[name]
ok('four original preservation function ASTs unchanged')
assert all((R/p).read_bytes()==b for p,b in before.items())
assert all((C/p).read_bytes()==b for p,b in code_before.items())
ok('candidate whole directory and selected governance/approval/schema bytes unchanged')
# Static not execution: final manifest construction occurs after exact presence+QA guards.
s=(C/'preview_v09_m5_inputs.py').read_text();start=s.index('def content_candidate');assert start<s.index('require(not missing',start)<s.index("manifest={'schema_version'",start)
assert "report['translation_files'] == 345" in s and "{'draft':345}" in s and 'len(paragraphs) == 19134' in s and "sum(bool(x.title_zh) for x in units) == 343" in s
ok('static final candidate retains missing-unit fail and exact source/title/status/coverage guards')
result={'auditor_task_id':'/root/audit_v09_package_reader','checked_at_utc':datetime.now(timezone.utc).isoformat(),'candidate_code':code,'old_code':old,'checks':checks,'partial':{k:inv[k] for k in ['prepared_at_utc','expected_units','expected_paragraphs','expected_titles','formal_draft_units','installed_source_paragraphs','missing_formal_source_unit_ids','source_units_without_titles']},'preserved_bindings':m.PRIOR,'control_identities':[ident(R/p) for p in control_paths],'not_run':['candidate verify script main','content_candidate','prepare-manifest','installer main/preflight','receipt assembly','ID allocation','execute','formal repo write','git mutation','upload','literary QA','M6/M7'],'boundary':'Narrow independent technical audit of exact candidate. Actual P responsibility/reading/freeze remain literary facts, not certified by mechanical declarations.'}
(A/'independent-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'checks':len(checks),'partial':result['partial'],'results':str(A/'independent-results.json')},ensure_ascii=False))
