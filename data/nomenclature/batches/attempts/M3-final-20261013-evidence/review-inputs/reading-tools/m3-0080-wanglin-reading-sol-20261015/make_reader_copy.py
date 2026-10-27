"""Necessary parameter/structure compatibility; preserve the existing reader."""
import difflib
from pathlib import Path
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
SOURCE=ROOT/'build/cli-construction/m3-places-reading-titles-format-sol-20261015/job-01/prepare_places.py'
assert not (JOB/'output-locks.json').exists()
original=SOURCE.read_text('utf8');s=original
start=s.index('from places_scope import');end=s.index('def file_ref',start)
s=s[:start]+"from task_scopes import prepare_scope, scoped_checks, SPECS, CONFIG, walk, make_inherited\nSCOPED_VIEWS = {}\nleaf_walk = walk\n\n"+s[end:]
s=s.replace('prepare_scope(lock, read_object, file_ref)','prepare_scope(scope, lock, read_object, file_ref)')
s=s.replace("for k,x in members: yield from empty(x,pointer+'/'+str(k))", "for k,x in members: yield from empty(x,pointer+'/'+str(k).replace('~','~0').replace('/','~1'))")
start=s.index('        handoff = read_object(prefix+');end=s.index('        emit(scope+\'/inherited-records.jsonl\'',start)
s=s[:start]+"        inherited = make_inherited(scope, p, prefix, sources, read_object)\n"+s[end:]
s=s.replace("'batch_id':p['batch_id'], 'producer_receipt_id':None,", "'batch_id':p['batch_id'], 'producer_receipt_id':next(x['reserved_receipt_id'] for x in p['reserved_receipts_only'] if x['role']=='producer'),")
s=s.replace("assert skeleton['counter_reviewer_task_id'] is None and skeleton['producer_receipt_id'] is None", "assert skeleton['counter_reviewer_task_id'] is None\n        assert skeleton['producer_receipt_id'] == next(x['reserved_receipt_id'] for x in p['reserved_receipts_only'] if x['role']=='producer')")
s=s.replace('All new C identity/reason/recommendation and actual receipt remain null. C6041/A6042 are existing reservations only; no allocation or signature is generated.', 'All new C identity/reason/recommendation remain null. producer_receipt_id is the existing P reservation binding only; no receipt allocation, issuance, adoption or signature is generated.')
# Keep every technical relationship visible too, not just literary leaves.
s=s.replace("                if technical_pointer(row['pointer']): continue", "                # Every source/path/pointer and scalar remains directly navigable.")
s=s.replace("                    if isinstance(v,str) and mechanical(v) and not context_only(v): continue", "                    # Exact paths and hashes are retained in field context.")
# Expand JSON and JSONL carriers regardless of length. Recursion is handled by
# the original raw-value mapping plus separately addressable parsed containers.
s=s.replace("if not embedded and len(value) > 2000 and value.lstrip().startswith(('{', '[')):", "if value.lstrip().startswith(('{', '[')):")
s=s.replace("                            exrows = mapped(parsed, source+'#'+pointer+'@embedded', True)\n                            expansions.append({'source': source, 'pointer': pointer, 'kind': kind, 'mapping': exrows})", "                            expansion_source = source+'#'+pointer+'@embedded'\n                            expansions.append({'source': source, 'pointer': pointer, 'kind': kind, 'parsed_source': expansion_source, 'mapping': []})\n                            ex = expansions[-1]\n                            ex['mapping'] = mapped(parsed, expansion_source, True)")
s=s.replace("            parsed = helpers['embedded'](raw)[0]\n            for row", "            parsed = helpers['embedded'](raw)[0]\n            cache[expansion['parsed_source']] = parsed\n            for row")
# Context of nested expansion is located through its full carrier source path.
s=s.replace("                if ex['source'] == source['path']:", "                if ex['source'].split('#',1)[0] == source['path']:")
s=s.replace("ex['pointer']+'@embedded'+r['pointer']", "ex['source'].removeprefix(source['path'])+'#'+ex['pointer']+'@embedded'+r['pointer']")
s=s.replace("technical_pointer(row['pointer'])", "technical_pointer(row['pointer'])")
# Existing equality verification now also reconstructs every container, using
# original key order and types; no leaf count substitutes for that comparison.
s=s.replace("    for scope in SPECS:\n", "    from verify_handoff import verify_structures\n    for scope in SPECS:\n",1)
s=s.replace("        units = m['values']", "        verify_structures(scope, m, read_object, at)\n        units = m['values']",1)
s=s.replace("        emit(scope+'/lossless-view-map.json', view)", "        from task_scopes import container_shapes\n        view['containers'] = {x['path']:container_shapes(read_object(x['path'])) for x in sources}\n        view['embedded_containers'] = {}\n        parsed_cache = {x['path']:read_object(x['path']) for x in sources}\n        for ex in expansions:\n            parsed = helpers['embedded'](at(parsed_cache[ex['source']],ex['pointer']))[0]\n            parsed_cache[ex['parsed_source']] = parsed\n            view['embedded_containers'][ex['parsed_source']] = container_shapes(parsed)\n        emit(scope+'/lossless-view-map.json', view)")
s=s.replace("ASSEMBLY/'output-locks.json',", "ASSEMBLY/'output-locks.json', ROOT/'data/governance/schema.md', SOURCE_READER,")
s=s.replace("from task_scopes import prepare_scope", "SOURCE_READER = ROOT / 'build/cli-construction/m3-places-reading-titles-format-sol-20261015/job-01/prepare_places.py'\nfrom task_scopes import prepare_scope",1)
s=s.replace("and not p.name.startswith('request.json.')", "and not p.name.startswith(('request.json.', 'prompt.txt.'))")
s=s.replace("'reading_claim': 'Prepared full display", "'reading_claim': 'Prepared full display")
(JOB/'prepare_reading.py').write_text(s,'utf8',newline='')
(JOB/'reader-compatibility.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),s.splitlines(True),fromfile=SOURCE.relative_to(ROOT).as_posix(),tofile='prepare_reading.py')),'utf8',newline='')
