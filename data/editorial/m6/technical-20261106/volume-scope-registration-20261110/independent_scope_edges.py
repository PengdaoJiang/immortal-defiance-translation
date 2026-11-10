#!/usr/bin/env python3
"""Independent AST-only edge checks. No receiver/project import or real reception."""
import ast
import copy
import csv
import hashlib
import io
import json
import re
import sys
import time
import unittest
from pathlib import Path

START = time.perf_counter()
ROOT = Path(__file__).resolve().parents[5]
DOMAIN = Path(__file__).resolve().parent
PREFIX = sys._xoptions.get('pycache_prefix')
assert '-B' in sys.orig_argv and PREFIX and not Path(PREFIX).exists()
reads = []
def read(path):
    raw = path.read_bytes()
    reads.append(dict(path=str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else '../volume-scope-candidate-20261110/receive_volume.py', bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()))
    return raw

old = read(ROOT / 'data/editorial/m6/technical-20261106/v05-retained-format-compat-20261110/receive_volume.py')
new = read(ROOT.parent / 'volume-scope-candidate-20261110/receive_volume.py')
manifest_raw = read(DOMAIN / 'MANIFEST.json')
assert hashlib.sha256(manifest_raw).hexdigest() == 'ce81b21caa8f02c1f60582e6c40df1861ca49ba55e58dd22235877fedfadf7ff'
manifest = json.loads(manifest_raw)
for row in manifest['artifacts']:
    raw = read(ROOT / row['path'])
    assert len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256']
assert (len(old), hashlib.sha256(old).hexdigest()) == (67257, 'ceda2fe0e1b4b22217072ab1151894718d686194448bcf0497d71b14be5c98da')
assert (len(new), hashlib.sha256(new).hexdigest()) == (67274, '12be9a167e6724c7b363adea0b6eae647efe687d5b8c61b98ff790f3b5b4788c')
reverted = new
for after, before in ((b"WRITER = '/root/advance_translation_m6'", b"WRITER = '/root/continue_m6_reading'"), (b"scope['volume_id'] in ('V02', 'V03', 'V04', 'V05', 'V06')", b"scope['volume_id'] in ('V02', 'V03', 'V05')")):
    assert reverted.count(after) == old.count(before) == 1
    reverted = reverted.replace(after, before)
assert reverted == old
assert ast.dump(ast.parse(reverted)) == ast.dump(ast.parse(old))
tree = ast.parse(new)
functions = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
allowed = ('need', 'sha', 'json_pointer', 'unambiguous', 'retained_address', 'verify_retained_afters')
ns = dict(copy=copy, hashlib=hashlib, re=re)
exec(compile(ast.Module(body=[functions[name] for name in allowed], type_ignores=[]), '<receiver-selected-functions>', 'exec'), ns)
assert not any(name.startswith('scripts.') or name in ('mainline_bridge', 'scoped_source', 'combined_adjudication', 'entry') for name in sys.modules)

def guard(message):
    found = [node for node in ast.walk(functions['prepare']) if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name) and node.value.func.id == 'need' and len(node.value.args) == 2 and isinstance(node.value.args[1], ast.Constant) and node.value.args[1].value == message]
    assert len(found) == 1
    return compile(ast.Module(body=found, type_ignores=[]), '<receiver-selected-guard>', 'exec')
SOURCE = guard('selected source coverage')
PLAN = guard('controlled volume plan membership/count mismatch')
plan_raw = read(ROOT / 'data/editorial/translation-volume-plan.tsv')
plan_rows = list(csv.DictReader(io.StringIO(plan_raw.decode()), delimiter='\t'))

def retention(volume='V04'):
    path = 'translation/en/units/SU-000186.json'
    pinput = 'synthetic/p/input-locks.json'
    delta_path = 'synthetic/old.json'
    carrier = 'synthetic/a/decision.md'
    old_after = 'FULL old after\nwith exact ending.'
    new_after = 'FULL accepted successor\nwith exact ending.'
    base = [dict(segments=[dict(en=old_after, target_segment_id='T', source_paragraph_ids=['P'])])]
    final = copy.deepcopy(base); final[0]['segments'][0]['en'] = new_after
    delta = {'changes': [dict(path=path, pointer='/segments/0/en', target_segment_id='T', source_paragraph_ids=['P'], after=old_after)]}
    raw = json.dumps(delta).encode()
    row = dict(path=delta_path, bytes=len(raw), sha256=ns['sha'](raw), array_locator='/changes', selected_array_indices=[0])
    excerpt = 'Explicit final synthetic A disposition accepting the full successor.'
    disposition = dict(delta_path=delta_path, change_index=0, a_output_path=carrier, excerpt=excerpt)
    ns.update(VOLUME_ID=volume, UNIT_PATHS=[path], ROLE_INPUT_PATHS=[pinput], COUNTS={'retained_installed_afters': 1}, CONTRACT=dict(retained_selection=dict(role_input_index=0, pointer='/retained'), superseded_afters=[disposition]))
    class Snapshot:
        def __init__(self):
            self.rows = [row]
            self.text = excerpt.encode()
            self.verified = []
        def doc(self, target): return {'retained': self.rows} if target == pinput else delta
        def verify(self, identity):
            self.verified.append(identity['path'])
            if identity['path'] == delta_path: assert identity['bytes'] == len(raw) and identity['sha256'] == ns['sha'](raw)
        def read(self, target): assert target == carrier; return self.text
    change = dict(path=path, pointer='/segments/0/en', before_sha256=ns['sha'](old_after.encode()), after_sha256=ns['sha'](new_after.encode()))
    return Snapshot(), base, final, [change], {'outputs': [dict(path=carrier)]}

def verify(case): return ns['verify_retained_afters'](case[0], None, *case[1:])

class IndependentEdges(unittest.TestCase):
    def test_extracted_source_and_controlled_plan_guards(self):
        for volume, first, last, units, paragraphs in (('V04',186,390,205,14276), ('V06',458,643,186,11434)):
            ids = ['SU-%06d' % n for n in range(first,last+1)]
            rows = [row for row in plan_rows if row['checkpoint_id'] == 'TR-'+volume]
            env = dict(ns, VOLUME_ID=volume, UNIT_IDS=ids, COUNTS={'units':units, 'paragraphs':paragraphs}, volume_plan=rows)
            env['selected'] = {'units':[dict(source_unit_id=unit,volume_id=volume) for unit in ids], 'paragraphs':[None]*paragraphs}
            exec(SOURCE, env); exec(PLAN, env)
            for kind in ('foreign_volume', 'missing_unit', 'wrong_paragraph_count', 'wrong_endpoint', 'wrong_plan_count'):
                bad = dict(env, selected=copy.deepcopy(env['selected']), volume_plan=copy.deepcopy(rows))
                if kind == 'foreign_volume': bad['selected']['units'][0]['volume_id']='V05'
                elif kind == 'missing_unit': bad['selected']['units'].pop()
                elif kind == 'wrong_paragraph_count': bad['selected']['paragraphs'].pop()
                elif kind == 'wrong_endpoint': bad['volume_plan'][0]['last_source_unit']='SU-%06d'%(last+1)
                else: bad['volume_plan'][0]['expected_units']=str(units-1)
                with self.subTest(volume=volume,damage=kind), self.assertRaises(RuntimeError): exec(PLAN if kind.startswith('wrong_') and kind != 'wrong_paragraph_count' else SOURCE, bad)

    def test_flat_successor_needs_exact_accepted_en_and_own_A_output(self):
        for volume in ('V04','V06'):
            case = retention(volume)
            self.assertEqual(verify(case), ['synthetic/old.json','synthetic/a/decision.md'])
            self.assertIn('synthetic/a/decision.md', case[0].verified)
            for kind in ('no_disposition','no_accepted_change','truncated_after_hash','foreign_A_output','missing_A_excerpt','unused_disposition'):
                case=retention(volume)
                if kind == 'no_disposition': ns['CONTRACT']['superseded_afters']=[]
                elif kind == 'no_accepted_change': case[3].clear()
                elif kind == 'truncated_after_hash': case[3][0]['after_sha256']=ns['sha'](case[2][0]['segments'][0]['en'][:-1].encode())
                elif kind == 'foreign_A_output': case[4]['outputs']=[]
                elif kind == 'missing_A_excerpt': case[0].text=b'unrelated decision'
                else: ns['CONTRACT']['superseded_afters'].append(dict(delta_path='synthetic/unused.json',change_index=0,a_output_path='synthetic/a/decision.md',excerpt='unused'))
                with self.subTest(volume=volume,damage=kind), self.assertRaises(RuntimeError): verify(case)

    def test_V05_nested_selection_is_not_admitted_for_new_volumes(self):
        for volume in ('V04','V06'):
            case=retention(volume)
            ns['CONTRACT']['retained_selection']['pointer']='/installed_delta_preservation_checks'
            case[0].doc = lambda target: {'installed_delta_preservation_checks':[{'delta_file':{'path':'synthetic/old.json'},'retained_change_pointers':['/changes/0']}]}
            with self.subTest(volume=volume), self.assertRaisesRegex(RuntimeError,'retained exact delta row'): verify(case)

result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(IndependentEdges))
assert not Path(PREFIX).exists()
print(json.dumps(dict(verdict='pass' if result.wasSuccessful() else 'reject', groups=result.testsRun, failures=len(result.failures), errors=len(result.errors), total_measured_seconds=round(time.perf_counter()-START,6), input_file_reads=reads, input_bytes=sum(row['bytes'] for row in reads), project_imports=0, real_source_reader_calls=0, real_prepare_calls=0, real_QA_calls=0, real_install_calls=0, dependency_changes=0, prefix_never_created=True, pycache_prefix=PREFIX), ensure_ascii=False, sort_keys=True))
sys.exit(not result.wasSuccessful())
