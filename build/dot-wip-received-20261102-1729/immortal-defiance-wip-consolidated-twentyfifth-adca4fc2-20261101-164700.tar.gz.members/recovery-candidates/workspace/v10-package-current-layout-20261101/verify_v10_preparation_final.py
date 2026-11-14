#!/usr/bin/env python3
"""Bounded V10 technical fixtures and read-only current inventory, never production.
Synthetic English/dossiers/receipt dictionaries exist only in deleted local
fixtures; they are not translations, literary evidence, formal receipts or IDs.
"""
from pathlib import Path
from datetime import datetime,timezone
from types import SimpleNamespace
from copy import deepcopy
from dataclasses import replace
from unittest.mock import patch
import argparse,ast,csv,hashlib,importlib.util,io,json,subprocess,sys,tempfile
sys.dont_write_bytecode=True
C=Path(__file__).resolve().parent

def identity(path):
 raw=path.read_bytes();return {'path':str(path),'sha256':hashlib.sha256(raw).hexdigest().upper(),'bytes':len(raw)}
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo',required=True);args=ap.parse_args();root=Path(args.repo).resolve()
 checks=[]
 def passed(name,**extra):checks.append({'case':name,'passed':True,**extra})
 def rejects(name,call,contains=None):
  try:call()
  except (RuntimeError,ValueError,AssertionError) as e:
   if contains:assert contains in str(e),(name,str(e))
   passed(name,rejected=True,message=str(e)[:400]);return
  raise AssertionError('Invalid input accepted: '+name)
 code=[C/'preview_v10_m5_inputs_final.py',C/'install_v10_m5_producer_final.py',Path(__file__).resolve()]
 for f in code:
  compile(f.read_bytes(),str(f),'exec')
  assert 'usage:' in subprocess.run([sys.executable,'-B',str(f),'--help'],capture_output=True,text=True,check=True).stdout
 passed('all three syntax/help/import paths')
 m=load('v10_preparation_installer_test',code[1]);q=m.q;p=q.import_locked_pipeline(root)
 assert m.PRODUCER is m.MANIFEST is m.MANIFEST_SHA is m.SUBJECT is m.DOSSIER is None
 assert q.MECHANICAL_PREPARER=='/root/prepare_v10_package_layout' and q.ACTUAL_PRODUCER=='/root/resume_1307_1314_drafts'
 passed('tool author and true volume P distinct; no frozen P facts assigned')
 inputs=q.v.Inputs(root)
 protected_names={q.v.REGISTRY,q.v.CONTROL,'data/editorial/full-draft-approval.json','schemas/translation-unit.schema.json'}
 for prior in m.PRIOR:
  protected_names.update((prior['manifest_path'],prior['receipt']['output_path']))
 protected_names.update(x['path'] for x in m.PRIOR_LITERARY)
 # All old formal prose is protected, but never re-QA'd or reread for literature.
 protected_names.update(f'translation/en/units/SU-{n:06d}.json' for n in range(1,1468))
 protected_names.update(x['path'] for x in q.FINAL_LOCAL_BINDINGS+q.FINAL_CANONICAL_BINDINGS+q.FINAL_NAMED_ROOT_INPUTS+q.FINAL_PROTECTED_UNCHANGED)
 protected_names.update(f'translation/en/units/SU-{n:06d}.json' for n in range(1468,1604))
 before={name:identity(root/name) for name in sorted(protected_names)}
 structure_identities=json.loads((C/'candidate-code-identities.json').read_bytes())
 structure_files={row['path']:row for row in structure_identities['artifacts']}
 structure_files[str(C/'candidate-code-identities.json')]=identity(C/'candidate-code-identities.json')
 assert all(identity(Path(path))==row for path,row in structure_files.items())
 old_preparation={str(path):identity(path) for base in ('v09-package-current-layout-20261031','v09-package-layout-audit-20261031') for path in (root.parent/base).iterdir() if path.is_file()}
 units_raw=[json.loads(line) for line in inputs.read(q.v.UNITS).splitlines()]
 all_units=[p.SourceUnit(**x) for x in units_raw];units=[u for u in all_units if u.source_unit_id in q.IDS]
 paragraphs=[];refs=[]
 with inputs.path(q.v.PARAS).open(encoding='utf-8') as handle:
  for line in handle:
   row=json.loads(line)
   if row['source_unit_id'] in q.IDS:
    para=p.Paragraph(**row);paragraphs.append(para);refs.append(para)
   else:refs.append(SimpleNamespace(source_unit_id=row['source_unit_id']))
 q.scoped_source_contract(p,units,paragraphs)
 corpus=p.Corpus(volumes=[],units=units,paragraphs=paragraphs,paratext_paragraphs=[],coverage={})
 plan_corpus=p.Corpus(volumes=[],units=all_units,paragraphs=refs,paratext_paragraphs=[],coverage={})
 plan=p.validate_translation_volume_plan(plan_corpus);assert plan['valid'],plan['errors']
 scope=next(s for s in p.translation_work_package_scopes(plan,{'items':[]}) if s['scope_id']==q.SCOPE)
 assert scope['source_unit_ids']==q.IDS and len(units)==136 and len(paragraphs)==8010 and all(u.title_zh for u in units)
 passed('actual native volume-plan then work-package scope; 136/8010/136 exact source contract')
 rejects('wrong retained source order',lambda:q.scoped_source_contract(p,[units[1],units[0]]+units[2:],paragraphs))
 rejects('wrong retained paragraph order',lambda:q.scoped_source_contract(p,units,[paragraphs[1],paragraphs[0]]+paragraphs[2:]))
 rejects('missing retained source paragraph',lambda:q.scoped_source_contract(p,units,paragraphs[:-1]))
 rejects('bad retained paragraph hash',lambda:q.scoped_source_contract(p,units,[replace(paragraphs[0],critical_sha256='0'*64)]+paragraphs[1:]))
 rejects('wrong V10 required source-title denominator',lambda:q.scoped_source_contract(p,[replace(units[0],title_zh='')]+units[1:],paragraphs))
 registry=(root/q.v.REGISTRY).read_bytes();control=json.loads((root/q.v.CONTROL).read_bytes())
 rows=list(csv.DictReader(io.StringIO(registry.decode()),delimiter='\t'))
 scopes=m.preserved_inputs(p,inputs,control,rows,plan);m.control_shape(control,scopes,set(m.PRESERVED))
 assert len(m.PRIOR)==10 and 'TR-V09' in m.PRESERVED
 selected=[r['receipt']['receipt_id'] for r in m.PRIOR]
 receipts=p._pipeline_governance.validate_selected_task_receipts(selected,workspace_root=p.Path(root),byte_reader=inputs.read)
 assert receipts['valid'],receipts['errors']
 for bound in m.PRIOR:
  stage=next(r for r in control['packages'] if r['scope_id']==bound['scope_id'])['m5']
  result=p.validate_codex_artifact_receipts(stage,receipts,stage='M5',scope_id=bound['scope_id'],producer_required=True,subject_sha256=bound['subject_sha256'])
  assert result['valid'],result['errors']
 passed('ten exact prior producer bindings/native selected receipts; all fourteen M6 rows inactive')
 inv=q.inventory(root)
 (C/'FINAL-inventory-unfrozen.json').write_text(json.dumps(inv,ensure_ascii=False,indent=2)+'\n')
 for uid in ('SU-001468','SU-001476','SU-001513','SU-001532','SU-001556','SU-001557','SU-001583','SU-001600'):
  row=next(x for x in inv['files'] if x['source_unit_id']==uid)
  if not row['installed']:continue
  saved=row['saved_notes'];edges=q.notes_for_unit(inputs,uid,saved)
  assert edges==row['expected_notes_paths'] and json.loads((root/row['path']).read_bytes())['notes']==saved
  assert row['original_author_task_id']==q.expected_author(uid)
  passed('actual current first-edge interface '+uid,paths=edges,original_author=row['original_author_task_id'])
 flat=[s for g in inv['original_source_paragraph_author_groups'] for s in g['source_paragraph_ids']]
 assert len(flat)==len(set(flat))==inv['installed_source_paragraphs']
 assert all(r['original_author_task_id']!=q.MECHANICAL_PREPARER for r in inv['files'])
 for uid,n in [('SU-001556',6),('SU-001557',3)]:
  rr=next(x for x in inv['files'] if x['source_unit_id']==uid)['production_responsibility']
  assert len(rr['required_first_note_paths'])==2 and len(rr['bounded_revision_contributions'][0]['affected_source_paragraph_ids'])==n
  assert rr['base_producer_task_id']==rr['bounded_revision_contributions'][0]['task_id']=='/root/resume_1315_1322_drafts'
 passed('disjoint base paragraph authorship, original1556/57 retained plus bounded6/3 current-forms contributions')
 with tempfile.TemporaryDirectory(prefix='v10-fixture-',dir=C) as td:
  f=Path(td);fi=q.v.Inputs(f)
  good='data/editorial/m5/local-20261031/v10-1468-1475/production-notes.md'
  fp=f/good;fp.parent.mkdir(parents=True);fp.write_text('Actual producer: `/root/resume_1323_1330_drafts`.\n\n## Body\n/root/irrelevant_history\n')
  assert q.notes_for_unit(fi,'SU-001468',good+'\nHistorical nonexistent/path.md /root/not_author')==[good]
  assert q.owner_for_notes(fi,good)['notes_producer_task_id']=='/root/resume_1323_1330_drafts'
  passed('later arbitrary historical address inert; initial author not body name')
  for name,value,uid in [
   ('wrong batch with good later line',good.replace('1468-1475','1476-1483')+'\n'+good,'SU-001468'),
   ('wrong volume',good.replace('/v10-','/v09-'),'SU-001468'),
   ('wrong exact date',good.replace('20261031','20261101'),'SU-001468'),
   ('wrong unit filename',good.replace('production-notes.md','production-SU-001469.md'),'SU-001468'),
   ('unsupported revision filename',good.replace('production-notes.md','production-SU-001468-R2.md'),'SU-001468'),
   ('traversal',good.replace('/production-notes.md','/../production-notes.md'),'SU-001468'),
   ('absolute',str(f/good),'SU-001468'),
   ('backslash',good.replace('/production-notes','\\production-notes'),'SU-001468'),
   ('leading whitespace',' '+good,'SU-001468'),('trailing whitespace',good+' ','SU-001468'),
   ('CRLF first edge',good+'\r\nLater','SU-001468'),('nonstring',{},'SU-001468'),
   ('outside V10',good,'SU-001467'),('unknown prefix','Producer rationale: '+good,'SU-001468'),
   ('extra semicolon edge',good+'; '+good,'SU-001468')]:rejects(name,lambda value=value,uid=uid:q.notes_for_unit(fi,uid,value))
  assert q.notes_for_unit(fi,'SU-001589',None)==[]
  passed('absent prose remains unassigned, not inferred from neighboring notes')
  multi='data/editorial/m5/local-20261031/v10-1556-1563/production-SU-001556.md';succ=multi.replace('production-SU-001556.md','production-current-forms-01.md')
  for path in (multi,succ):(f/path).parent.mkdir(parents=True,exist_ok=True);(f/path).write_text('真实原作者 `/root/resume_1315_1322_drafts`。\n')
  assert q.notes_for_unit(fi,'SU-001556',multi+'; '+succ)==[multi,succ]
  passed('both necessary1556 first-line edges read in preserved order')
  for name,value in [('missing second necessary edge',multi),('swapped required edges',succ+'; '+multi),('duplicate first edge',multi+'; '+multi),('third edge',multi+'; '+succ+'; '+good),('semicolon without exact separator',multi+';'+succ),('wrong chapter second edge',multi+'; '+succ.replace('1556-1563','1548-1555'))]:rejects(name,lambda value=value:q.notes_for_unit(fi,'SU-001556',value))
  (f/succ).unlink();rejects('missing necessary second-edge file',lambda:q.notes_for_unit(q.v.Inputs(f),'SU-001556',multi+'; '+succ))
  (f/good).unlink();(f/good).symlink_to(root/q.v.UNITS);rejects('symlink escape',lambda:q.notes_for_unit(q.v.Inputs(f),'SU-001468',good));(f/good).unlink()
  op='owner.md';owner=f/op
  for name,text in [
   ('arbitrary name not authorship','# No declaration\nRoot /root/dispatch_owner reads.\n'),
   ('malformed explicit owner','Producer: /not_root/invalid\nActual producer: /root/okay\n'),
   ('conflicting explicit owners','Actual producer: /root/first\nAuthor: /root/second\n'),
   ('wrong structured role','task_id: /root/test_author\nrole: counter-reviewer\nstage: M5\nformal_target: owner.md\n'),
   ('wrong structured stage','task_id: /root/test_author\nrole: producer\nstage: M6\nformal_target: owner.md\n'),
   ('wrong structured target','task_id: /root/test_author\nrole: producer\nstage: M5\nformal_target: wrong.md\n')]:
   owner.write_text(text);rejects(name,lambda:q.owner_for_notes(q.v.Inputs(f),op))
  wrong_owner={'notes_producer_task_id':'/root/not_allocated_author'}
  rejects('wrong original chapter author cannot be silently reassigned',lambda:q.responsibility_for_unit(fi,'SU-001468',[good],{good:wrong_owner},62,{}))
  owner.write_text('task_id: /root/test_author\nrole: producer\nstage: M5\nformal_target: owner.md\n\n## Body\nAuthor: /root/not_owner\n')
  assert q.owner_for_notes(q.v.Inputs(f),op)['notes_producer_task_id']=='/root/test_author';passed('exact structured initial owner accepted')
  lock=q.v.Inputs(f);lock.read(op);owner.write_text(owner.read_text()+'new drift\n');rejects('stale read-set input',lock.verify)
  # Missing-formal guard executes before any input template read. This fixture
  # deliberately contains no prose at all; it cannot manufacture missing units.
  with patch.object(q,'import_locked_pipeline',return_value=p):rejects('content candidate refuses missing formal units',lambda:q.content_candidate(f,f,q.ACTUAL_PRODUCER,q.DOMAIN),'missing formal units')
  rejects('mechanical preparer cannot be volume P',lambda:q.content_candidate(root,f,q.MECHANICAL_PREPARER,q.DOMAIN),'true V10 volume producer')
  rejects('wrong formal manifest domain',lambda:q.content_candidate(root,f,q.ACTUAL_PRODUCER,q.DOMAIN.replace('20261031','20261101')),'exact retained V10')
  # Exact two root-identified current successors, without whole/history replay.
  successor_fixture=f/'current-successors';successor_fixture.mkdir()
  current=inv['current_required_successors']
  direct=current['bindings']+current['accepted_root_direct_inputs']
  direct=direct+[{'path':f'translation/en/units/{uid}.json'} for uid in ('SU-001470','SU-001471')]
  for binding in direct:
   target=successor_fixture/binding['path'];target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((root/binding['path']).read_bytes())
  def successor_docs():return {uid:json.loads((successor_fixture/f'translation/en/units/{uid}.json').read_bytes()) for uid in ('SU-001470','SU-001471')}
  current=q.required_current_successors(q.v.Inputs(successor_fixture),successor_docs())
  cp=successor_fixture/'translation/en/units/SU-001471.json';actual=cp.read_bytes();offset=5922
  if current['1471_bounded_span']['current_formal_successor_bytes_applied']:
   new_raw=actual;old_raw=actual[:offset]+b'e'+actual[offset+3:]
  else:old_raw=actual;new_raw=actual[:offset]+b'ing'+actual[offset+1:]
  cp.write_bytes(old_raw);old_state=q.required_current_successors(q.v.Inputs(successor_fixture),successor_docs())
  assert old_state['pending_formal_successor_source_unit_ids']==['SU-001471']
  rejects('all136 present still cannot freeze unapplied1471 successor',lambda:q.require_final_successor_state(old_state),'not formally applied')
  cp.write_bytes(new_raw);new_state=q.required_current_successors(q.v.Inputs(successor_fixture),successor_docs());q.require_final_successor_state(new_state)
  assert new_state['1470_rationale_only']['body_changed'] is False
  passed('exact1470 rationale-only and1471 raw single-span successor, original note prefix and author retained; no historical pinned address required')
  cp.write_bytes(new_raw+b' ');rejects('1471 protected byte outside span changed',lambda:q.required_current_successors(q.v.Inputs(successor_fixture),successor_docs()));cp.write_bytes(new_raw)
  for binding in current['bindings']+current['accepted_root_direct_inputs']:
   target=successor_fixture/binding['path'];original=target.read_bytes();target.write_bytes(original+b' ')
   rejects('stale necessary current successor/root edge '+Path(binding['path']).name,lambda:q.required_current_successors(q.v.Inputs(successor_fixture),successor_docs()))
   target.write_bytes(original)
  c1470=successor_fixture/'translation/en/units/SU-001470.json';original=c1470.read_bytes();c1470.write_bytes(original+b' ')
  rejects('1470 clarification cannot silently change protected prose',lambda:q.required_current_successors(q.v.Inputs(successor_fixture),successor_docs()));c1470.write_bytes(original)
  wrong=deepcopy(new_state);wrong['producer_task_id']=q.MECHANICAL_PREPARER
  row=next(x for x in inv['files'] if x['source_unit_id']=='SU-001471');owners={binding['path']:binding for binding in inv['production_notes_inputs']}
  rejects('narrow successor cannot transfer original author to mechanical task',lambda:q.responsibility_for_unit(inputs,'SU-001471',row['expected_notes_paths'],owners,60,successor_docs()['SU-001471'],wrong))
  # Final exact current interfaces, not a production manifest/preflight.
  final=inv['final_current_successors'];assert len(final['per_unit'])==10
  all_changed={'SU-001471'}|set(final['per_unit'])
  assert all_changed=={f'SU-{n:06d}' for n in (1471,1505,1506,1510,1516,1523,1548,1569,1572,1579,1598)}
  for uid,r in final['per_unit'].items():
   assert r['task_id']==q.expected_author(uid) and r['task_id'] not in (q.ACTUAL_PRODUCER,q.MECHANICAL_PREPARER,'/root')
   assert r['net_new_source_paragraphs']==0
  assert final['per_unit']['SU-001523']['chapter_title_changed'] is True
  assert final['per_unit']['SU-001569']['exact_raw_span_count']==12
  passed('all eleven exact replacements preserve three original chapter authors, title1523 and twelve1569 spans; zero new coverage')
  ff=f/'final-current';ff.mkdir()
  fixed=q.FINAL_LOCAL_BINDINGS+q.FINAL_CANONICAL_BINDINGS+q.FINAL_NAMED_ROOT_INPUTS+q.FINAL_PROTECTED_UNCHANGED
  for binding in fixed+[{'path':f'translation/en/units/{uid}.json'} for uid in final['per_unit']]:
   path=ff/binding['path'];path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((root/binding['path']).read_bytes())
  result=q.final_current_successors(q.v.Inputs(ff));assert result==final
  passed('exact final current reader succeeds from bounded necessary originals only, no historical addresses')
  for recipe in q.FINAL_REVISION_RECIPES:
   uid=recipe['source_unit_id'];path=ff/f'translation/en/units/{uid}.json';raw=path.read_bytes()
   # Reconstruct exact predecessor in memory; never write missing formal prose.
   old=raw;delta=0;located=[]
   for span in recipe['raw_spans']:
    prior_span=span['old'].encode();next_span=span['new'].encode();located.append((span['old_offset']+delta,prior_span,next_span));delta+=len(next_span)-len(prior_span)
   for offset,prior_span,next_span in reversed(located):old=old[:offset]+prior_span+old[offset+len(next_span):]
   assert q.digest(old)==recipe['old']['sha256'] and len(old)==recipe['old']['bytes']
   path.write_bytes(old);rejects('old complete predecessor cannot count as final '+uid,lambda recipe=recipe:q.validate_final_recipe(q.v.Inputs(ff),recipe));path.write_bytes(raw)
   path.write_bytes(raw+b' ');rejects('protected extra byte rejects '+uid,lambda recipe=recipe:q.validate_final_recipe(q.v.Inputs(ff),recipe));path.write_bytes(raw)
   bad=deepcopy(recipe);bad['producer_task_id']=q.MECHANICAL_PREPARER;rejects('precise final author rejects reassignment '+uid,lambda bad=bad:q.validate_final_recipe(q.v.Inputs(ff),bad))
   bad=deepcopy(recipe);bad['raw_spans'][0]['old_offset']+=1;rejects('bad exact raw coordinate '+uid,lambda bad=bad:q.validate_final_recipe(q.v.Inputs(ff),bad))
   bad=deepcopy(recipe);bad['changed_fields'][0]['new']+='tampered';rejects('bad complete changed carrier '+uid,lambda bad=bad:q.validate_final_recipe(q.v.Inputs(ff),bad))
  for binding in fixed:
   path=ff/binding['path'];raw=path.read_bytes();path.write_bytes(raw+b' ')
   rejects('stale final necessary edge '+Path(binding['path']).name,lambda:q.final_current_successors(q.v.Inputs(ff)));path.write_bytes(raw)
  # Prefix protection still applies independently of the full current lock.
  binding=q.FINAL_CANONICAL_BINDINGS[0];path=ff/binding['path'];raw=path.read_bytes();changed=b'X'+raw[1:];path.write_bytes(changed)
  replacement=[{**x,'sha256':q.digest(changed)} if x['path']==binding['path'] else x for x in q.FINAL_CANONICAL_BINDINGS]
  with patch.object(q,'FINAL_CANONICAL_BINDINGS',replacement):rejects('original signed prefix cannot be replaced even under a refreshed full-note lock',lambda:q.final_current_successors(q.v.Inputs(ff)))
  path.write_bytes(raw)
  for uid in ('SU-001529','SU-001531'):
   r=next(x for x in inv['files'] if x['source_unit_id']==uid)
   assert any('1529-1531-source-title' in b['path'] for b in r['production_responsibility']['explicit_responsibility_evidence'])
   assert not any(c.get('chapter_title_changed') for c in r['production_responsibility']['bounded_revision_contributions'])
  passed('citation-only1529/1531 retains current prose/title/original notes; no fabricated bookboy,1581 or1569封尊 blockers')
  # Real native scoped validator/subject API on explicitly synthetic136/8010.
  selected=f/'synthetic-units';selected.mkdir();status_path=f/'synthetic-status.tsv'
  documents=[]
  for unit in units:
   doc={'schema_version':1,'source_unit_id':unit.source_unit_id,'source_critical_sha256':unit.critical_sha256,'status':'draft','chapter_title_en':'SYNTHETIC TEST TITLE — NOT A TRANSLATION','notes':'SYNTHETIC FIXTURE ONLY',
    'segments':[{'target_segment_id':f'{unit.source_unit_id}-T{i:04d}','source_paragraph_ids':[f'{unit.source_unit_id}-P{i:04d}'],'en':'SYNTHETIC TEST TEXT — NOT A TRANSLATION.'} for i in range(1,unit.paragraph_count+1)]}
   documents.append(doc);(selected/(unit.source_unit_id+'.json')).write_text(json.dumps(doc))
  header=['source_unit_id','volume_id','declared_chapter','translation_status','source_critical_sha256','updated_at','notes']
  status_rows=[{'source_unit_id':u.source_unit_id,'volume_id':u.volume_id,'declared_chapter':u.declared_start,'translation_status':'draft','source_critical_sha256':u.critical_sha256,'updated_at':'','notes':'SYNTHETIC FIXTURE ONLY'} for u in units]
  def write_status(rows=status_rows):
   o=io.StringIO(newline='');w=csv.DictWriter(o,fieldnames=header,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows);status_path.write_text(o.getvalue())
  def write_doc(index,doc): (selected/(documents[index]['source_unit_id']+'.json')).write_text(json.dumps(doc))
  write_status()
  with patch.object(p,'validate_translation_units',wraps=p.validate_translation_units) as native,patch.object(p,'translation_work_package_subject_sha256',wraps=p.translation_work_package_subject_sha256) as subject_native:
   qa,subject=q.scoped_target_validation(p,corpus,scope,selected,status_path,documents)
   assert native.call_args.kwargs['formal_entry_authorized'] is False and native.call_args.kwargs['validation_only'] is True
   assert subject_native.call_args.kwargs['milestone_id']=='M5' and subject_native.call_args.kwargs['documents']==documents
  passed('synthetic136/8010/136 actual native scoped QA and source-order M5 subject; exact validation-only flags',synthetic_subject=subject)
  for name,change in [
   ('target bad source hash',lambda d:d.update(source_critical_sha256='0'*64)),
   ('target stale status',lambda d:d.update(status='stale')),
   ('target pilot status',lambda d:d.update(status='pilot-draft')),
   ('target review status forbidden by exact draft contract',lambda d:d.update(status='review')),
   ('target missing title',lambda d:d.update(chapter_title_en='')),
   ('target empty English',lambda d:d['segments'][0].update(en='  ')),
   ('target missing paragraph',lambda d:d['segments'].pop()),
   ('target unknown paragraph',lambda d:d['segments'][0].update(source_paragraph_ids=['SU-001468-P9999'])),
   ('target reverse source alignment',lambda d:d['segments'][0].update(source_paragraph_ids=['SU-001468-P0002','SU-001468-P0001']))]:
   changed=deepcopy(documents);change(changed[0]);write_doc(0,changed[0]);rejects(name,lambda:q.scoped_target_validation(p,corpus,scope,selected,status_path,changed));write_doc(0,documents[0])
  rejects('subject wrong document order',lambda:q.scoped_target_validation(p,corpus,scope,selected,status_path,[documents[1],documents[0]]+documents[2:]))
  rejects('wrong target scope',lambda:q.scoped_target_validation(p,corpus,{**scope,'scope_id':'TR-V09'},selected,status_path,documents))
  for name,change in [('stale ledger hash',lambda r:r[0].update(source_critical_sha256='0'*64)),('ledger status mismatch',lambda r:r[0].update(translation_status='stale')),('duplicate ledger row',lambda r:r.append(r[0])),('missing ledger row',lambda r:r.pop())]:
   sr=deepcopy(status_rows);change(sr);write_status(sr);rejects(name,lambda:q.scoped_target_validation(p,corpus,scope,selected,status_path,documents));write_status()
  missing=selected/(documents[-1]['source_unit_id']+'.json');saved=missing.read_bytes();missing.unlink();rejects('native scoped missing translation file',lambda:q.scoped_target_validation(p,corpus,scope,selected,status_path,documents));missing.write_bytes(saved)
  # Actual source-plan validator rejects a wrong discrete denominator.
  plan_path=f/'synthetic-plan.tsv';plan_raw=(root/'data/editorial/translation-volume-plan.tsv').read_text();plan_path.write_text(plan_raw.replace('\t136\t8010\t','\t136\t8009\t'))
  with patch.object(p,'TRANSLATION_VOLUME_PLAN_PATH',p.Path(plan_path)):
   badplan=p.validate_translation_volume_plan(plan_corpus);assert not badplan['valid'] and any('expected_paragraphs' in x for x in badplan['errors'])
  passed('actual native plan rejects wrong V10 paragraph denominator')
  # Frozen-manifest comparator is exactly the installer's production path.
  generated={k:{'SYNTHETIC':k} for k in m.MANIFEST_KEYS};generated['proposed_domain_path']=q.DOMAIN
  target=f/q.DOMAIN;target.parent.mkdir(parents=True);raw=(json.dumps(generated)+'\n').encode();target.write_bytes(raw)
  frozen=SimpleNamespace(input_manifest_path=q.DOMAIN,input_sha256=q.digest(raw))
  assert m.compare_frozen_manifest(q.v.Inputs(f),frozen,generated)==generated
  for key in m.MANIFEST_KEYS:
   changed=deepcopy(generated);changed[key]={'STALE':key};rejects('frozen manifest rejects changed '+key,lambda changed=changed:m.compare_frozen_manifest(q.v.Inputs(f),frozen,changed))
  target.write_bytes(raw+b' ');rejects('frozen manifest SHA drift',lambda:m.compare_frozen_manifest(q.v.Inputs(f),frozen,generated));target.write_bytes(raw)
  # No formal ID allocation: this deliberately synthetic dictionary is never assembled.
  args0=SimpleNamespace(producer_task_id=q.ACTUAL_PRODUCER,input_manifest_path=q.DOMAIN,dossier_path=str(Path(q.DOMAIN).parent/'volume-producer-dossier.md'),input_sha256='A'*64,dossier_sha256='B'*64,receipt_id='RCP-20000101-9999',confirmed_at='2000-01-01T00:00:00Z')
  m.frozen_arguments(args0)
  for key,value in [('producer_task_id',q.MECHANICAL_PREPARER),('dossier_path','wrong.md'),('input_sha256','bad'),('receipt_id','not-a-receipt'),('confirmed_at','2999-01-01T00:00:00Z')]:
   aa=deepcopy(args0);setattr(aa,key,value);rejects('frozen arguments wrong '+key,lambda aa=aa:m.frozen_arguments(aa))
  rejects('duplicate registered receipt',lambda:m.no_duplicate(registry,control,m.PRIOR[0]['receipt']['receipt_id']))
  active=deepcopy(control);next(x for x in active['packages'] if x['scope_id']==q.SCOPE)['m5']['status']='produced';rejects('existing V10 produced control cannot be overwritten',lambda:m.no_duplicate(registry,active,args0.receipt_id))
  resp={'direct_units':0,'direct_paragraphs':0,'inherited_units':136,'inherited_paragraphs':8010};candidate=m.candidate_control(control,args0,resp)
  assert [x for x in candidate['packages'] if x['scope_id']!=q.SCOPE]==[x for x in control['packages'] if x['scope_id']!=q.SCOPE]
  assert next(x for x in candidate['packages'] if x['scope_id']==q.SCOPE)['m6']==next(x for x in control['packages'] if x['scope_id']==q.SCOPE)['m6']
  m.control_shape(candidate,scopes,set(m.PRESERVED)|{q.SCOPE});passed('candidate control alters only V10 M5; inherited136/8010 and all other package/M6 facts retained')
  # Native transactional installation exercised ONLY on disposable fixture files.
  a=f/'atomic-a';b=f/'atomic-b';new=f/'atomic-new';a.write_bytes(b'old-a');b.write_bytes(b'old-b')
  payloads={p.Path(a):b'new-a',p.Path(b):b'new-b',p.Path(new):b'new-created'}
  def fail_verify():raise RuntimeError('SYNTHETIC post-install verifier failure')
  rejects('native transaction verifier failure',lambda:p._atomic_replace_file_set(payloads,verify=fail_verify))
  assert a.read_bytes()==b'old-a' and b.read_bytes()==b'old-b' and not new.exists();passed('native rollback restores both originals and removes newly created file')
  actual_replace=p.os.replace;calls=[0]
  def fail_second(src,dst):
   calls[0]+=1
   if calls[0]==2:raise RuntimeError('SYNTHETIC second replace failure')
   return actual_replace(src,dst)
  with patch.object(p.os,'replace',side_effect=fail_second):rejects('native transaction partial replace failure',lambda:p._atomic_replace_file_set(payloads))
  assert a.read_bytes()==b'old-a' and b.read_bytes()==b'old-b' and not new.exists();passed('native rollback after partial replacement restores original bytes')
  p._atomic_replace_file_set(payloads,verify=lambda:all(path.read_bytes()==body for path,body in payloads.items()))
  assert all(path.read_bytes()==body for path,body in payloads.items());assert not list(f.glob('.atomic-*'));passed('native transaction success and temporary-file cleanup')
  # Installer refuses edited sibling BEFORE it can execute dependency code.
  locked=f/'code-lock';locked.mkdir();(locked/code[1].name).write_bytes(code[1].read_bytes());(locked/code[0].name).write_bytes(code[0].read_bytes()+b'\n# SYNTHETIC tamper\n')
  result=subprocess.run([sys.executable,'-B',str(locked/code[1].name),'--help'],capture_output=True,text=True)
  assert result.returncode and 'Exact V10 scoped preview dependency changed' in result.stderr;passed('modified exact sibling preview rejects before import')
  deps=dict(q.REUSE_DEPENDENCIES);key=next(iter(deps));q.REUSE_DEPENDENCIES[key]=('0'*64,deps[key][1]);rejects('inherited primitive byte lock failure',q.verify_code_dependencies);q.REUSE_DEPENDENCIES=deps
  deps=dict(q.PIPELINE_DEPENDENCIES);key=next(iter(deps));q.PIPELINE_DEPENDENCIES[key]=('0'*64,deps[key][1]);rejects('native pipeline exact lock failure',lambda:q.import_locked_pipeline(root));q.PIPELINE_DEPENDENCIES=deps
 # Audited mechanics remain inherited; no generic install or new acceptance path.
 old_ast=ast.parse((root.parent/'v09-package-current-layout-20261031/install_v09_m5_producer.py').read_bytes());new_ast=ast.parse(code[1].read_bytes())
 oldf={x.name:x for x in old_ast.body if isinstance(x,ast.FunctionDef)};newf={x.name:x for x in new_ast.body if isinstance(x,ast.FunctionDef)}
 inherited=['frozen_dossier','control_shape','preserved_inputs','validate_scoped_receipts']
 assert all(ast.dump(oldf[n])==ast.dump(newf[n]) for n in inherited);passed('four audited native receipt/preservation function ASTs inherited exactly',functions=inherited)
 q.verify_code_dependencies();q.import_locked_pipeline(root);inputs.verify()
 assert all(identity(root/name)==raw for name,raw in before.items())
 assert all(identity(Path(name))==raw for name,raw in old_preparation.items())
 assert all(identity(Path(path))==row for path,row in structure_files.items())
 passed('all original structure-stage code, documents, snapshots, diffs and identities unchanged')
 passed('1467 prior formal unit bytes, prior signed evidence, governance/schema and old prep/audit untouched')
 result={'checked_at_utc':datetime.now(timezone.utc).isoformat(),'scope':'V10 bounded mechanical candidate, not final production','passed_cases':len(checks),'checks':checks,
  'current_inventory_time':inv['prepared_at_utc'],'inventory_formal_units':inv['formal_draft_units'],'inventory_paragraphs':inv['installed_source_paragraphs'],'inventory_missing':inv['missing_formal_source_unit_ids'],
  'exact_source_contract':{'units':136,'paragraphs':8010,'titles':136,'titleless_units':[]},'retained_produced_scopes':list(m.PRESERVED),'protected_before_after':list(before.values()),'original_structure_stage_before_after':list(structure_files.values()),'final_successor_files':sorted(all_changed),
  'old_preparation_and_audit_before_after':list(old_preparation.values()),'synthetic_native_qa_exercised':True,'synthetic_native_atomic_rollback_exercised':True,
  'not_run':['actual full V10 content_candidate/prepare-manifest','actual installer main/preflight','actual receipt assembly/registration','formal execute/install','literary rereading/judgment/acceptance','ID allocation','build','Git write','upload','desktop','sharing','M5 PROJECT','M6/M7'],
  'boundary':'Synthetic fixtures are isolated test bytes, never missing formal production or literary evidence. Current inventory is only observed presence, source identity and explicit responsibility. Formal user authorization is unchanged; validation_only flags control validator interpretation only.'}
 out=C/'FINAL-technical-checks.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({'passed':True,'cases':len(checks),'current_inventory_units':inv['formal_draft_units'],'current_inventory_paragraphs':inv['installed_source_paragraphs'],'missing':inv['missing_formal_source_unit_ids'],'checks':identity(out)}))
if __name__=='__main__':main()
