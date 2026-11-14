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
    actual = {uid:json.loads(before[f'translation/en/units/{uid}.json']) for uid in ('SU-001167','SU-001166')}
    note_cases = []
    for uid, doc in actual.items():
        saved = doc['notes']; saved_bytes = saved.encode()
        expected = 'data/editorial/m5/local-20261030/v09-1163-1170/production-notes.md'
        assert q.notes_for_unit(inputs, uid, saved)==expected
        assert saved.encode()==saved_bytes
        assert unit_map[uid]['critical_sha256']==doc['source_critical_sha256']
        note_cases.append({'case':'actual '+uid, 'passed':True, 'unit':identity(root/f'translation/en/units/{uid}.json'),
            'saved_notes_sha256':hashlib.sha256(saved_bytes).hexdigest().upper(), 'saved_notes_bytes':len(saved_bytes),
            'resolved_dependency':expected, 'saved_notes_unchanged':True})
    assert '\n\n' in actual['SU-001167']['notes'] and '\n' not in actual['SU-001166']['notes']
    good = 'data/editorial/m5/local-20261030/v09-1163-1170/production-notes.md'
    def rejects(name, reader, saved, uid='SU-001167'):
        try: q.notes_for_unit(reader, uid, saved)
        except (RuntimeError, ValueError): note_cases.append({'case':name, 'rejected':True}); return
        raise AssertionError('Accepted invalid notes edge: '+name)
    rejects('wrong batch, even when correct path occurs later', inputs, good.replace('1163-1170','1171-1178')+'\n\n'+good)
    rejects('path traversal', inputs, good.replace('/production-notes.md','/../v09-1163-1170/production-notes.md'))
    rejects('traversal after md prefix', inputs, good+'/../production-notes.md')
    rejects('leading whitespace not normalized', inputs, ' '+good)
    rejects('absolute path', inputs, str(root/good))
    rejects('not a string', inputs, {'notes':good})
    rejects('out of volume scope', inputs, good, 'SU-001101')
    with tempfile.TemporaryDirectory(prefix='notes-fixture-', dir=C) as directory:
        fixture = Path(directory); fi = q.v.Inputs(fixture)
        rejects('missing file', fi, good)
        fp = fixture/good; fp.parent.mkdir(parents=True); fp.write_bytes(b'fixture only\n')
        saved = actual['SU-001167']['notes']+'\n\n  Additional existing annotation retained verbatim.  \n'
        old = saved.encode(); assert q.notes_for_unit(fi, 'SU-001167', saved)==good and saved.encode()==old
        note_cases.append({'case':'additional annotation retained without strip', 'passed':True})
        fp2 = fixture/good.replace('local-20261030','local-20261031'); fp2.parent.mkdir(parents=True); fp2.write_bytes(b'fixture only\n')
        rejects('ambiguous dated domain', fi, good)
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
    for uid in actual:
        row = next(r for r in inventory['files'] if r['source_unit_id']==uid)
        assert row['saved_notes']==actual[uid]['notes'] and row['sha256']==hashlib.sha256(before[f'translation/en/units/{uid}.json']).hexdigest().upper()
    result = {'checked_at_utc':datetime.now(timezone.utc).isoformat(), 'scope':'V09 mechanical preparation only',
        'syntax_import_help':True, 'retained_produced_scopes':list(m.PRESERVED), 'retained_selected_receipts_valid':True,
        'preserved_bindings':m.PRIOR, 'unchanged_inherited_function_asts':inherited, 'notes_cases':note_cases,
        'metadata':inventory['volume_metadata_input'], 'original_inventory_time':inventory['prepared_at_utc'],
        'inventory_formal_units':inventory['formal_draft_units'], 'inventory_formal_source_paragraphs':inventory['installed_source_paragraphs'],
        'sampled_formal_bytes_and_controls_unchanged':True,
        'not_run':['prepare-manifest','content_candidate','installer main/default preflight','receipt assembler','execute/atomic installation','full-volume literary/unit QA','build','ID allocation','Git write','upload'],
        'boundary':'Notes parsing extracts an existing dependency; it makes no literary decision on appended notes. No real volume P/domain/freeze/receipt is assigned here.'}
    out = C/'technical-checks.json'; out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    dependencies=[Path('[historical staging path omitted]')/f for f in ('install_v05_m5_producer.py','install_v01_m5_producer.py','install_v02_m5_producer.py','install_v03_m5_producer.py','install_v04_m5_producer.py','install_metadata_m5_producer.py')]
    identities={'candidate_code':[identity(f) for f in code+[Path(__file__).resolve()]], 'reuse_dependencies':[identity(f) for f in dependencies], 'checks':identity(out)}
    (C/'candidate-code-identities.json').write_text(json.dumps(identities,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'passed':True,'notes_cases':len(note_cases),'preserved_produced':len(m.PRIOR),'inventory_units':inventory['formal_draft_units'],'inventory_paragraphs':inventory['installed_source_paragraphs'],'checks':identity(out)}))

if __name__=='__main__': main()
