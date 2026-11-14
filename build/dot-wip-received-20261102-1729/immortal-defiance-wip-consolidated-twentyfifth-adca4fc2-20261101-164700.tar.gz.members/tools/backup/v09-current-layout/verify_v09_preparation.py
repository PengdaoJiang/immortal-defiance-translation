#!/usr/bin/env python3
"""Narrow mechanical checks only; never content_candidate, installer main or receipt assembly."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, ast, csv, hashlib, importlib.util, io, json, subprocess, sys, tempfile
sys.dont_write_bytecode = True
C = Path(__file__).resolve().parent

def identity(path):
    raw = path.read_bytes()
    return {'path':str(path), 'sha256':hashlib.sha256(raw).hexdigest().upper(), 'bytes':len(raw)}

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', required=True)
    args = parser.parse_args(); root = Path(args.repo).resolve()
    code = [C/'preview_v09_m5_inputs.py', C/'install_v09_m5_producer.py']
    before = {name:(root/name).read_bytes() for name in (
        'data/governance/task-receipts.tsv', 'data/editorial/translation-work-packages.json',
        'data/editorial/full-draft-approval.json', 'schemas/translation-unit.schema.json',
        'translation/en/units/SU-001167.json', 'translation/en/units/SU-001166.json')}
    for file in code:
        compile(file.read_bytes(), str(file), 'exec')
        help_run = subprocess.run([sys.executable, '-B', str(file), '--help'], capture_output=True, text=True, check=True)
        assert 'usage:' in help_run.stdout
    m = load('v09_preparation_check', code[1]); q = m.q
    assert m.PRODUCER is m.MANIFEST is m.MANIFEST_SHA is m.SUBJECT is m.DOSSIER is None
    p = q.v.import_pipeline(root); inputs = q.v.Inputs(root)
    rows = list(csv.DictReader(io.StringIO(before[q.v.REGISTRY].decode()), delimiter='\t'))
    control = json.loads(before[q.v.CONTROL])
    units = [json.loads(line) for line in inputs.read(q.v.UNITS).splitlines()]
    unit_map = {u['source_unit_id']:u for u in units}
    # Scope membership only; no source-paragraph/content QA or whole build.
    plan_rows = list(csv.DictReader(io.StringIO(inputs.read('data/editorial/translation-volume-plan.tsv').decode()), delimiter='\t'))
    plan = {'rows':[{**r, 'source_unit_ids':[u['source_unit_id'] for u in units if u['volume_id']==r['volume_id']]} for r in plan_rows]}
    scopes = m.preserved_inputs(p, inputs, control, rows, plan)
    m.control_shape(control, scopes, set(m.PRESERVED))
    selected = [r['receipt']['receipt_id'] for r in m.PRIOR]
    receipts = p._pipeline_governance.validate_selected_task_receipts(selected, workspace_root=p.Path(root), byte_reader=inputs.read)
    assert receipts['valid'] and set(receipts['validated_output_receipt_ids'])==set(selected), receipts['errors']
    for bound in m.PRIOR:
        stage = next(r for r in control['packages'] if r['scope_id']==bound['scope_id'])['m5']
        report = p.validate_codex_artifact_receipts(stage, receipts, stage='M5', scope_id=bound['scope_id'], producer_required=True, subject_sha256=bound['subject_sha256'])
        assert report['valid'], report['errors']
    assert len(m.PRIOR)==9 and m.PRIOR[-1]['scope_id']=='TR-V08'
    inventory = json.loads((C/'inventory-unfrozen.json').read_bytes())
    note_cases=[]
    def passed(name,**extra):note_cases.append({'case':name,'passed':True,**extra})
    def rejects(name,call):
        try:call()
        except (RuntimeError,ValueError):passed(name,rejected=True);return
        raise AssertionError('Accepted invalid input: '+name)
    for uid in ('SU-001166','SU-001167','SU-001310','SU-001318','SU-001329','SU-001339','SU-001343','SU-001355','SU-001380','SU-001460'):
        path=f'translation/en/units/{uid}.json';raw=(root/path).read_bytes();doc=json.loads(raw)
        saved=doc['notes'];saved_bytes=saved.encode();edge=q.notes_for_unit(inputs,uid,saved)
        assert saved.encode()==saved_bytes
        snap=next(x for x in inventory['files'] if x['source_unit_id']==uid)
        assert snap['saved_notes']==saved and snap['sha256']==q.digest(raw)
        passed('actual '+uid,edge=edge,saved_notes_sha256=q.digest(saved_bytes))
    for row in inventory['files']:
        if row['installed']:
            raw=(root/row['path']).read_bytes()
            assert q.digest(raw)==row['sha256'] and json.loads(raw)['notes']==row['saved_notes']
            before[row['path']]=raw
    good='data/editorial/m5/local-20261030/v09-1163-1170/production-notes.md'
    saved=json.loads(before['translation/en/units/SU-001167.json'])['notes']
    assert '\n\n' in saved
    for name,value,uid in [
        ('wrong first batch, correct later',good.replace('1163-1170','1171-1178')+'\n'+good,'SU-001167'),
        ('wrong filename unit','data/editorial/m5/local-20261030/v09-1307-1314/production-SU1314.md','SU-001310'),
        ('wrong successor unit','data/editorial/m5/local-20261030/v09-1307-1314/production-resumption-notes.md','SU-001311'),
        ('wrong volume',good.replace('/v09-','/v08-'),'SU-001167'),
        ('arbitrary batch',good.replace('1163-1170','1160-1170'),'SU-001167'),
        ('path traversal',good.replace('/production-notes.md','/../v09-1163-1170/production-notes.md'),'SU-001167'),
        ('traversal after md',good+'/../production-notes.md','SU-001167'),
        ('backslash',good.replace('/production-notes','\\production-notes'),'SU-001167'),
        ('leading whitespace',' '+good,'SU-001167'),
        ('trailing whitespace',good+' ','SU-001167'),
        ('absolute path',str(root/good),'SU-001167'),
        ('nonstring',{'notes':good},'SU-001167'),
        ('out of V09',good,'SU-001101'),
        ('unknown edge prefix','Producer rationale: '+good,'SU-001167'),
        ('wrong nine-unit tail','data/editorial/m5/local-20261030/v09-1459-1466/production-SU1460.md','SU-001460'),
        ('wrong one-unit tail','data/editorial/m5/local-20261030/v09-1467-1467/production-SU1467.md','SU-001467'),
    ]: rejects(name,lambda value=value,uid=uid:q.notes_for_unit(inputs,uid,value))
    assert q.notes_for_unit(inputs,'SU-001467',None) is None
    passed('missing formal unit does not infer writer from neighboring notes')
    with tempfile.TemporaryDirectory(prefix='notes-fixture-',dir=C) as directory:
        fixture=Path(directory);fi=q.v.Inputs(fixture)
        rejects('selected file missing',lambda:q.notes_for_unit(fi,'SU-001167',good+'\n'+good))
        fp=fixture/good;fp.parent.mkdir(parents=True);fp.write_text('Producer: `/root/fixture_author`.\n')
        extra=saved+'\n\n  Additional entire existing annotation. /root/not_a_producer  \n'
        assert q.notes_for_unit(fi,'SU-001167',extra)==good and extra.encode()==(saved+'\n\n  Additional entire existing annotation. /root/not_a_producer  \n').encode()
        passed('complete additional annotation retained verbatim')
        fp2=fixture/good.replace('local-20261030','local-20261031');fp2.parent.mkdir(parents=True);fp2.write_bytes(fp.read_bytes())
        rejects('ambiguous dated selected basename',lambda:q.notes_for_unit(fi,'SU-001167',good))
        fp2.unlink()
        op='data/editorial/m5/local-20261030/v09-1163-1170/owner-test.md';owner=fixture/op
        owner.write_text('# No author\n\nRoot /root/not_an_author dispatches; /root/reviewer read it.\n')
        rejects('arbitrary root mention is NOT authorship',lambda:q.owner_for_notes(q.v.Inputs(fixture),op))
        owner.write_text('# Header\n\ntask_id: /root/fixture_author\nrole: producer\nstage: M5\nProducer: /root/conflicting_author\n')
        rejects('conflicting explicit authors',lambda:q.owner_for_notes(q.v.Inputs(fixture),op))
        owner.write_text('# Header\n\ntask_id: /root/fixture_author\nrole: counter-reviewer\nstage: M5\n')
        rejects('wrong declared role',lambda:q.owner_for_notes(q.v.Inputs(fixture),op))
        owner.write_text('# Header\n\ntask_id: /root/fixture_author\nrole: producer\nstage: M6\n')
        rejects('wrong declared stage',lambda:q.owner_for_notes(q.v.Inputs(fixture),op))
        owner.write_text('# Header\n\nActual producer: `/root/fixture_author`. Predecessor /root/someone_else retains the base.\n')
        assert q.owner_for_notes(q.v.Inputs(fixture),op)['notes_producer_task_id']=='/root/fixture_author'
        passed('explicit signer versus other named predecessor')
        owner.write_text('# Header\n\nProducer: /not_root/invalid\nActual producer: `/root/fixture_author`.\n')
        rejects('malformed explicit author cannot be skipped for a later name',lambda:q.owner_for_notes(q.v.Inputs(fixture),op))
        owner.write_text('# Header\n\ntask_id: /root/fixture_author\nrole: producer\nstage: M5\nformal_target: data/editorial/m5/local-20261030/v09-1171-1178/owner-test.md\n')
        rejects('wrong explicit formal domain',lambda:q.owner_for_notes(q.v.Inputs(fixture),op))
        owner.write_text('# Header\n\ntask_id: /root/fixture_author\nrole: producer\nstage: M5\nformal_target: '+op+'\n')
        assert q.owner_for_notes(q.v.Inputs(fixture),op)['notes_producer_task_id']=='/root/fixture_author'
        passed('exact explicit structured domain')
        # Valid nine-unit tail at 1467 cannot be misread as a new singleton batch.
        tail='data/editorial/m5/local-20261030/v09-1459-1467/production-SU1467.md';tp=fixture/tail;tp.parent.mkdir(parents=True);tp.write_text('Actual producer: `/root/fixture_author`.\n')
        assert q.notes_for_unit(q.v.Inputs(fixture),'SU-001467',tail)==tail
        passed('ninth unit in actual tail domain')
        # Selected explicit path is still first line even when appended text cites alternatives.
        assert q.notes_for_unit(q.v.Inputs(fixture),'SU-001467',tail+'\n'+good)==tail
        passed('never replace first edge with later path')
    with tempfile.TemporaryDirectory(prefix='code-lock-fixture-',dir=C) as directory:
        fixture=Path(directory)
        (fixture/code[1].name).write_bytes(code[1].read_bytes())
        (fixture/code[0].name).write_bytes(code[0].read_bytes()+b'\n# deliberate fixture tamper\n')
        rejected=subprocess.run([sys.executable,'-B',str(fixture/code[1].name),'--help'],capture_output=True,text=True)
        assert rejected.returncode!=0 and 'Exact V09 scoped preview dependency changed' in rejected.stderr
        passed('installer rejects altered exact preview bytes before import')
    deps=dict(q.REUSE_DEPENDENCIES);key=next(iter(deps));q.REUSE_DEPENDENCIES[key]=('0'*64,deps[key][1])
    rejects('inherited-code lock mismatch fails before use',q.verify_code_dependencies)
    q.REUSE_DEPENDENCIES=deps;q.verify_code_dependencies()
    for uid,base,current in [
        ('SU-001310','/root/draft_su228_230_scenes','/root/resume_1307_1314_drafts'),
        ('SU-001312','/root/draft_su228_230_scenes','/root/resume_1307_1314_drafts'),
        ('SU-001313','/root/draft_su228_230_scenes','/root/resume_1307_1314_drafts'),
        ('SU-001318','/root/complete_su219_221_drafts','/root/resume_1315_1322_drafts'),
        ('SU-001322','/root/complete_su219_221_drafts','/root/resume_1315_1322_drafts'),
        ('SU-001323','/root/complete_su220_draft','/root/resume_1323_1330_drafts'),
    ]:
        row=next(x for x in inventory['files'] if x['source_unit_id']==uid);rr=row['production_responsibility']
        assert rr['base_producer_task_id']==base and rr['current_production_task_id']==current
        assert sum(g['paragraphs'] for g in rr['base_source_paragraph_groups'])==row['paragraph_count']
        passed('actual distinct inherited base/current '+uid)
    r1329=next(x for x in inventory['files'] if x['source_unit_id']=='SU-001329')['production_responsibility']
    pg={x['task_id']:x for x in r1329['base_source_paragraph_groups']}
    assert pg['/root/complete_su220_draft']['source_paragraph_ids']==['SU-001329-P0003']
    assert pg['/root/resume_1323_1330_drafts']['paragraphs']==54
    allids=[p for g in inventory['original_source_paragraph_author_groups'] for p in g['source_paragraph_ids']]
    assert len(allids)==len(set(allids))==inventory['installed_source_paragraphs']
    passed('1329 inherited P3/new54 and nonduplicated installed paragraph allocation')
    # Check that native reception mechanisms and unchanged preservation functions
    # remain inherited; this does not execute them or create test receipts.
    old = ast.parse(Path('[historical staging path omitted]').read_bytes())
    new = ast.parse(code[1].read_bytes())
    oldf = {n.name:n for n in old.body if isinstance(n, ast.FunctionDef)}
    newf = {n.name:n for n in new.body if isinstance(n, ast.FunctionDef)}
    inherited = ['frozen_dossier','control_shape','preserved_inputs','validate_scoped_receipts']
    assert all(ast.dump(oldf[k])==ast.dump(newf[k]) for k in inherited)
    source = code[1].read_text()
    for name in ('assemble_task_receipts','_atomic_replace_file_set','_prepare_install_evidence_handoff','verify_inputs','validate_scoped_receipts'):
        assert name in source
    assert 'validate_translation_units' in code[0].read_text() and 'translation_work_package_subject_sha256' in code[0].read_text()
    inputs.verify()
    assert all((root/name).read_bytes()==raw for name,raw in before.items())
    inventory = json.loads((C/'inventory-unfrozen.json').read_bytes())
    assert inventory['expected_units']==345 and inventory['expected_paragraphs']==19134 and inventory['expected_titles']==343
    assert inventory['source_units_without_titles']==['SU-001361','SU-001378']
    assert q.batch_for_unit('SU-001467')==(1459,1467)
    result = {'checked_at_utc':datetime.now(timezone.utc).isoformat(), 'scope':'V09 mechanical preparation only',
        'syntax_import_help':True, 'retained_produced_scopes':list(m.PRESERVED), 'retained_selected_receipts_valid':True,
        'preserved_bindings':m.PRIOR, 'unchanged_inherited_function_asts':inherited, 'notes_cases':note_cases,
        'metadata':inventory['volume_metadata_input'], 'current_inventory_time':inventory['prepared_at_utc'],
        'inventory_formal_units':inventory['formal_draft_units'], 'inventory_formal_source_paragraphs':inventory['installed_source_paragraphs'],
        'snapshot_formal_unit_bytes_and_controls_unchanged':True,'inventory_missing':inventory['missing_formal_source_unit_ids'],'source_paragraph_attribution_unique':True,
        'not_run':['prepare-manifest','content_candidate','installer main/default preflight','receipt assembler','execute/atomic installation','full-volume literary/unit QA','build','ID allocation','Git write','upload'],
        'boundary':'First-line existing dependency and exact declared responsibility only; no literary decision on appended notes or author reading/writing claims. No real volume P/domain/freeze/receipt is assigned here.'}
    out = C/'technical-checks.json'; out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    dependencies=[Path('[historical staging path omitted]')/f for f in ('install_v05_m5_producer.py','install_v01_m5_producer.py','install_v02_m5_producer.py','install_v03_m5_producer.py','install_v04_m5_producer.py','install_metadata_m5_producer.py')]
    identities={'candidate_code':[identity(f) for f in code+[Path(__file__).resolve()]], 'reuse_dependencies':[identity(f) for f in dependencies], 'checks':identity(out)}
    (C/'candidate-code-identities.json').write_text(json.dumps(identities,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'passed':True,'notes_cases':len(note_cases),'preserved_produced':len(m.PRIOR),'inventory_units':inventory['formal_draft_units'],'inventory_paragraphs':inventory['installed_source_paragraphs'],'checks':identity(out)}))

if __name__=='__main__': main()
