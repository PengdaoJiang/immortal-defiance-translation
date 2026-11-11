#!/usr/bin/env python3
"""Independent r3 bounded delta/metadata tests; never prepare/source/QA/apply."""
import ast
import copy
import difflib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
R = REVIEW.parents[4]
AUTHOR = REVIEW.parent / 'v08-combined-reception-candidate-r3-20261111'
FIXED = '1a149cd53d30496828f51dfa7c93657607959961'

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj

def identity(path):
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

fixture = module('r3_author_metadata_fixture_only', AUTHOR / 'test_r3.py')
v = fixture.v

def selected_case():
    snapshot = fixture.FiniteMetadata()
    contract = fixture.contract(snapshot)
    v.configure_v08_successor(contract)
    roots = [snapshot.doc(row['output_lock']['path']) for row in contract['roles']]
    return snapshot, contract, roots

class IndependentR3(unittest.TestCase):
    def test_exact_delta_identity_fixed_tree_and_preserved_functions(self):
        self.assertEqual(identity(AUTHOR / 'identity.json'), {'bytes': 5723,
            'sha256': 'b8f2284828045b6d3d585d5b4ed6d3eb1cc20e15ddf43696a89a46c309646b46'})
        lock = json.loads((AUTHOR / 'identity.json').read_bytes())
        for row in lock['outputs']:
            self.assertEqual(identity(R / row['path']), {k: row[k] for k in ('bytes', 'sha256')})
        base = R.parent / 'volume-scope-candidate-20261110/receive_volume.py'
        self.assertEqual(identity(base), lock['baseline'])
        self.assertEqual(identity(fixture.CANDIDATE), lock['candidate_receiver'])
        left, right = base.read_text(), fixture.CANDIDATE.read_text()
        expected = ''.join(difflib.unified_diff(left.splitlines(True), right.splitlines(True),
            fromfile='volume-scope-candidate-20261110/receive_volume.py',
            tofile='volume-scope-candidate-20261110/receive_volume.py'))
        self.assertEqual((AUTHOR / 'receiver-v08-r3.patch').read_text(), expected)
        old_f = {n.name: n for n in ast.parse(left).body if isinstance(n, ast.FunctionDef)}
        new_f = {n.name: n for n in ast.parse(right).body if isinstance(n, ast.FunctionDef)}
        changed = {k for k in old_f if ast.dump(old_f[k]) != ast.dump(new_f[k])}
        self.assertEqual(changed, {'configure', 'is_v08_combined', 'prepare', 'main'})
        for name in old_f.keys() - changed:
            self.assertEqual(ast.get_source_segment(left, old_f[name]),
                             ast.get_source_segment(right, new_f[name]), name)
        self.assertEqual(set(new_f) - set(old_f),
            {'configure_v08_successor', 'v08_successor_roles', 'v08_successor_plan'})
        core = 'scripts/optimized_translation/combined_adjudication.py'
        self.assertEqual(identity(R / core), {'bytes': 74278,
            'sha256': '8e7b4257ee51c1e4e2630caeacef2b1205b104cc83370b9267031b913fb19fde'})
        # Bounded read-only tree metadata at the supplied commit, never HEAD or
        # source blobs. Establish selected root/child/code/candidate membership.
        snapshot = fixture.FiniteMetadata()
        raw_by_path = dict(snapshot.data)
        for row in lock['outputs']:
            raw_by_path[row['path']] = (R / row['path']).read_bytes()
        own_identity = str((AUTHOR / 'identity.json').relative_to(R))
        raw_by_path[own_identity] = (R / own_identity).read_bytes()
        raw_by_path[core] = (R / core).read_bytes()
        env = {k: x for k, x in os.environ.items() if not k.startswith('GIT_')}
        env.update(GIT_NO_REPLACE_OBJECTS='1', GIT_CONFIG_NOSYSTEM='1',
            GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0')
        proc = subprocess.run(['git', '-C', str(R), 'ls-tree', '-r', '-z', FIXED, '--',
            *sorted(raw_by_path)], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        observed = {}
        for line in proc.stdout.split(b'\0'):
            if line:
                meta, path = line.split(b'\t', 1)
                mode, kind, oid = meta.decode().split()
                self.assertEqual((mode, kind), ('100644', 'blob'))
                observed[path.decode()] = oid
        self.assertEqual(set(observed), set(raw_by_path))
        for path, raw in raw_by_path.items():
            self.assertEqual(observed[path], hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest(), path)

    def test_actual_shape_guards_eighteen_addresses_and_direct_metadata_membership(self):
        snapshot, contract, roots = selected_case()
        protected = v.v08_successor_roles(snapshot, R, fixture.governance, roots)
        wanted = set()
        for suffix, _, _ in v.V08_SUCCESSOR_HISTORY_PINS:
            path = v.V08_PREFIX + suffix
            wanted.add(path)
            wanted.update(row['path'] for row in snapshot.doc(path)['outputs'])
        self.assertEqual(protected, wanted)
        for root in roots:
            fixture.governance.verify_handoff_files(root, kind='outputs', workspace_root=R)
        self.assertEqual(v.v08_producer_fields(roots[0], fixture.governance)[1:], (v.V08_BASE, v.V08_EIGHTEEN))
        sys.path.insert(0, str(R / 'scripts/optimized_translation'))
        combined = module('r3_independent_metadata_core', R / 'scripts/optimized_translation/combined_adjudication.py')
        a, _, ai = combined._role(snapshot, contract['roles'][2]['output_lock'], v.ROLE_IDS[2], 'adjudicator_task_id')
        self.assertEqual(a['format'], combined.FORMAT)
        self.assertIn(a['status'], combined.FINAL_STATUSES)
        conf = a['author_confirmation']
        self.assertIs(conf['actual_final_literary_adjudication'], True)
        self.assertIs(conf['actual_independent_final_literary_adjudication'], True)
        self.assertIs(conf['complete_effective_assigned_P_C_chain_read'], True)
        components = a['candidate']['components']
        addresses = []
        normalized = []
        for component, direct in zip(components, ai['direct_P_C_inputs']):
            self.assertEqual(component['component_id'], direct['component_id'])
            plock, _, pi = combined._role(snapshot, component['producer_output_lock'], component['producer_task_id'], 'producer_task_id')
            clock, _, ci = combined._role(snapshot, component['counter_output_lock'], component['counter_reviewer_task_id'], 'counter_reviewer_task_id')
            combined._counter_producer(snapshot, clock, component['producer_task_id'], component['producer_output_lock'])
            # Execute the selected-edge correspondence predicate on declared
            # identity rows ONLY. Do not invoke _selected_edges, which would
            # dereference target/source bodies forbidden to this review.
            for field, manifest in (('producer_inputs', pi), ('counter_inputs', ci)):
                available = list(combined.b.collect_rows(manifest))
                self.assertTrue(direct[field])
                for row in direct[field]:
                    self.assertTrue(any(combined._same(row, candidate) for candidate in available), row['path'])
            delta = snapshot.doc(component['change_file']['path'])
            for row in delta['changes']:
                addresses.append((row['path'], row.get('pointer', row.get('field'))))
                normalized.append({'component_id': component['component_id'],
                    'producer_task_id': component['producer_task_id'],
                    'counter_reviewer_task_id': component['counter_reviewer_task_id'],
                    'delta_path': component['change_file']['path'], 'source_ids': row['source_paragraph_ids']})
        self.assertEqual(len(addresses), 18)
        self.assertEqual(len(set(addresses)), 18)
        self.assertEqual(len({p for p, _ in addresses}), 13)
        self.assertEqual(sum(len(row['selected_array_indices']) for row in ai['retained_en_selection']), 254)
        nonen = ai['independently_retained_non_en']
        self.assertEqual(len(nonen), 4)
        self.assertEqual(len({(x['target_path'], x['target_pointer']) for x in nonen}), 4)
        self.assertTrue(all(x['target_pointer'].endswith('/notes') or x['target_pointer'] == '/chapter_title_en' for x in nonen))
        plan = {'scope_units': v.UNIT_PATHS, 'role_ids': v.V08_OLD_IDS + v.ROLE_IDS,
            'adjudicator': v.ROLE_IDS[2], 'components': components, 'changes': normalized}
        v.v08_successor_plan(plan)
        self.assertTrue(all(path.startswith(v.V08_PREFIX) for path in snapshot.reads))

    def test_cross_directory_exception_cannot_escape_actual_A_role_or_paths(self):
        _, contract, _ = selected_case()
        ordinary = copy.deepcopy(contract)
        ordinary.pop('v08_successor')
        ordinary['format'] = v.CONTRACT_FORMAT
        with self.assertRaisesRegex(RuntimeError, 'same exact role domain directory'):
            v.configure(ordinary)
        for field in ('input_path', 'input_hash', 'view_path', 'role_identity', 'producer_role'):
            altered = copy.deepcopy(ordinary)
            if field == 'input_path': altered['roles'][2]['input_lock']['path'] = 'data/editorial/m6/v08/other/input-locks.json'
            elif field == 'input_hash': altered['roles'][2]['input_lock']['sha256'] = '0' * 64
            elif field == 'view_path': altered['roles'][2]['output_lock']['path'] = 'data/editorial/m6/v08/other/output-locks.json'
            elif field == 'role_identity': altered['roles'][2]['task_id'] = '/root/unrelated_adjudicator'
            else:
                altered['roles'][0]['output_lock'] = copy.deepcopy(altered['roles'][2]['output_lock'])
                altered['roles'][0]['input_lock'] = copy.deepcopy(altered['roles'][2]['input_lock'])
            with self.subTest(field=field), self.assertRaisesRegex(RuntimeError, 'same exact role domain directory'):
                v.configure(altered, v08_successor_A=True)

    def test_A_view_unknown_fields_confirmation_and_outputs_fail_closed(self):
        snapshot, contract, original_roots = selected_case()
        for field in ('unknown_top', 'confirmation', 'outputs', 'blocked_status', 'literary_time', 'wrong_author'):
            roots = copy.deepcopy(original_roots)
            if field == 'unknown_top': roots[2]['new_unreviewed_acceptance'] = True
            elif field == 'confirmation': roots[2]['author_confirmation']['actual_independent_final_literary_adjudication'] = False
            elif field == 'outputs': roots[2]['outputs'].pop(0)
            elif field == 'blocked_status': roots[2]['status'] = 'needs-revision'
            elif field == 'literary_time': roots[2]['literary_first_frozen_at_utc'] = roots[2]['first_frozen_at_utc']
            else: roots[2]['adjudicator_task_id'] = v.WRITER
            with self.subTest(field=field), self.assertRaises(RuntimeError):
                v.v08_successor_roles(snapshot, R, fixture.governance, roots)

if __name__ == '__main__':
    unittest.main(verbosity=2)
