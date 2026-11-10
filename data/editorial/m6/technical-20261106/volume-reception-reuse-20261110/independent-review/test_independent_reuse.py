#!/usr/bin/env python3
"""Independent bounded diagnostic and synthetic apply/recovery checks.

No real final A, prepare, QA or installation is created. Only the selected real
V03 P member/one retained-row shapes are read. All test mutations stay here.
"""
import ast
import copy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
H = HERE.parent
R = H / 'latest-main'
CANDIDATE = Path(sys.argv.pop(1)) if len(sys.argv) > 1 and sys.argv[1].endswith('.py') else H / 'volume-reception-reuse-20261110/receive_volume.py'
spec = importlib.util.spec_from_file_location('independent_receiver', CANDIDATE)
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
ORIGINAL_SHA = '93e969af935933a1dc3cdac3212e2f67d7383c610c3a57c47bcc5b0d620d103e'
CODE = {'scripts_tree': 'fe8ceb9c8743fd8acc4691f8d88d59db8fae5859', 'source_files': 75, 'source_bytes': 3091041}
HEAD = v.git_read(R, 'rev-parse', 'HEAD').strip().decode()


def identity(path, raw=b'synthetic only'):
    import hashlib
    return {'path': path, 'bytes': len(raw), 'sha256': v.sha(raw),
            'git_blob': hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest()}


def docs():
    result = []
    for n in (126, 127):
        result.append({'source_unit_id': 'SU-%06d' % n, 'status': 'draft',
                       'chapter_title_en': 'Synthetic title', 'notes': 'Complete synthetic note',
                       'segments': [{'target_segment_id': 'SU-%06d-T0001' % n,
                                     'source_paragraph_ids': ['SU-%06d-P0001' % n],
                                     'en': 'Synthetic text %d' % n}]})
    result[0]['segments'][0]['notes'] = None
    return result


def contract():
    roles = []
    for role in ('P', 'C', 'A'):
        directory = 'data/editorial/m6/v03/SYNTHETIC-%s/' % role
        roles.append({'task_id': '/root/synthetic_%s' % role.lower(),
                      'output_lock': identity(directory + 'output-locks.json'),
                      'input_lock': identity(directory + 'input-locks.json')})
    return {'format': v.CONTRACT_FORMAT, 'formal_writer_task_id': v.WRITER, 'head': '1' * 40,
            'pipeline_code': copy.deepcopy(CODE),
            'scope': {'scope_id': 'TR-V03', 'kind': 'volume', 'volume_id': 'V03',
                      'source_unit_ids': ['SU-000126', 'SU-000127']},
            'counts': {'units': 2, 'paragraphs': 2, 'changed_en': 0, 'changed_unit_files': 0,
                       'present_segment_notes': 1, 'missing_segment_notes': 1,
                       'retained_installed_afters': 0},
            'base_subject_sha256': 'A' * 64, 'final_subject_sha256': 'A' * 64,
            'roles': roles, 'receipt_ids': ['RCP-20990101-%04d' % n for n in (1, 2, 3)],
            'created_at': '2099-01-01T00:00:00Z', 'contexts': ['full-context'] * 3,
            'stage_notes': 'Synthetic fixture only; no literary assertion.',
            'receipt_notes': ['Synthetic fixture'] * 3,
            'retained_selection': {'role_input_index': 0, 'pointer': '/retained'},
            'superseded_afters': []}


# Authenticate the complete real scripts Python source before any project import.
# The caller must run the external legacy-pyc precheck immediately before launch.
v.require_fresh_external_pycache(R)
v.bootstrap_code(R, HEAD, CODE)
sys.path.insert(0, str(R))
from scripts import novel_pipeline as p
from scripts import pipeline_governance as governance
assert Path(p.ROOT).resolve() == R
assert Path(governance.ROOT).resolve() == R


class FrozenSyntheticSnapshot:
    def __init__(self, repo):
        self.repo = repo
        self.originals = {path.relative_to(repo).as_posix(): path.read_bytes()
                          for path in repo.rglob('*') if path.is_file()}
        self.head_drift = False
    def read(self, rel): return self.originals[rel]
    def ref(self, rel): return identity(rel, self.read(rel))['git_blob']
    def unchanged_head(self):
        v.need(not self.head_drift, 'synthetic explicit HEAD drift')
    def git(self, *args):
        if args[0] == 'status':
            return b''.join(b' M ' + rel.encode() + b'\0' for rel in sorted(self.originals)
                            if (self.repo / rel).read_bytes() != self.read(rel))
        raise AssertionError('Unexpected synthetic Git read: ' + repr(args))


class IndependentReuseTests(unittest.TestCase):
    def setUp(self): v.configure(contract())

    def test_v2_only_expected_AST_delta(self):
        old = ast.parse((H / 'volume-reception-reuse-20261110/receive_volume.py').read_text())
        new = ast.parse(CANDIDATE.read_text())
        old_functions = {n.name: n for n in old.body if isinstance(n, ast.FunctionDef)}
        new_functions = {n.name: n for n in new.body if isinstance(n, ast.FunctionDef)}
        self.assertEqual(set(new_functions) - set(old_functions), {'same_frozen_input_member'})
        self.assertEqual(set(old_functions) - set(new_functions), set())
        changed = [name for name in old_functions if ast.dump(old_functions[name]) != ast.dump(new_functions[name])]
        self.assertEqual(changed, ['prepare'])
        patched = copy.deepcopy(new_functions['prepare'])
        substitutions = 0
        for node in ast.walk(patched):
            if isinstance(node, ast.Name) and node.id == 'same_frozen_input_member':
                node.id = 'same_row'; substitutions += 1
        self.assertEqual(substitutions, 1)
        self.assertEqual(ast.dump(old_functions['prepare']), ast.dump(patched))
        self.assertEqual([ast.dump(n) for n in old.body if not isinstance(n, ast.FunctionDef)],
                         [ast.dump(n) for n in new.body if not isinstance(n, ast.FunctionDef)])

    def test_v2_external_blob_still_enforced_and_unique_membership(self):
        with tempfile.TemporaryDirectory(dir=HERE, prefix='blob-pin-') as temp:
            root = Path(temp); path = root / 'data/input-locks.json'
            path.parent.mkdir(); path.write_bytes(b'{}\n')
            external = identity('data/input-locks.json', path.read_bytes())
            snapshot = SimpleNamespace(verify=lambda row: None,
                ref=lambda rel: external['git_blob'], read=lambda rel: path.read_bytes())
            v.verify_row(snapshot, root, external)
            with self.assertRaisesRegex(RuntimeError, 'external domain Git-blob pin mismatch'):
                v.verify_row(snapshot, root, dict(external, git_blob='0' * 40))
            with self.assertRaises(RuntimeError): v.check_row({k: value for k, value in external.items() if k != 'git_blob'})
            member = {k: value for k, value in external.items() if k != 'git_blob'}
            compare = v.same_frozen_input_member
            self.assertEqual(sum(compare(row, external) for row in [member]), 1)
            self.assertNotEqual(sum(compare(row, external) for row in [member, member]), 1)

    def test_normal_en_with_exact_A_successor_and_retained_guard(self):
        c = contract(); c['counts'].update(changed_en=1, changed_unit_files=1, retained_installed_afters=1)
        delta_path = 'data/editorial/m6/v03/SYNTHETIC-old/changes.json'
        carrier = 'data/editorial/m6/v03/SYNTHETIC-A/disposition.md'
        pointer = '/segments/0/en'
        old = docs(); candidate = copy.deepcopy(old); candidate[0]['segments'][0]['en'] = 'Synthetic exact successor'
        selected_path = 'translation/en/units/SU-000126.json'
        before = old[0]['segments'][0]
        accepted = {'path': selected_path, 'pointer': pointer, 'field_kind': 'en', 'operation': 'replace',
                    'before_present': True, 'after_present': True, 'target': before['target_segment_id'],
                    'source_ids': before['source_paragraph_ids'], 'before_sha256': v.sha(before['en'].encode()),
                    'after_sha256': v.sha(candidate[0]['segments'][0]['en'].encode())}
        delta_raw = v.json_bytes({'changes': [{'path': selected_path, 'pointer': pointer, 'field': 'en',
                        'target_segment_id': before['target_segment_id'],
                        'source_paragraph_ids': before['source_paragraph_ids'], 'after': before['en']}]})
        carrier_raw = b'Synthetic explicit disposition: accept the exact successor at the selected address.\n'
        delta_row = identity(delta_path, delta_raw)
        delta_row.update(array_locator='/changes', selected_array_indices=[0])
        c['superseded_afters'] = [{'delta_path': delta_path, 'change_index': 0,
                                  'a_output_path': carrier, 'excerpt': 'accept the exact successor at the selected address'}]
        v.configure(c)
        raw = {v.ROLE_INPUT_PATHS[0]: v.json_bytes({'retained': [delta_row]}),
               delta_path: delta_raw, carrier: carrier_raw}
        snapshot = SimpleNamespace(doc=lambda path: v.js(raw[path]), read=lambda path: raw[path],
            verify=lambda row: v.need((len(raw[row['path']]), v.sha(raw[row['path']])) ==
                                     (row['bytes'], row['sha256']), 'synthetic row mismatch'),
            ref=lambda path: identity(path, raw[path])['git_blob'])
        aroot = {'outputs': [identity(carrier, carrier_raw)]}
        v.census(old, candidate, [accepted], {selected_path: b'synthetic payload'})
        self.assertEqual(v.verify_retained_afters(snapshot, Path('/unused'), old, candidate, [accepted], aroot),
                         [delta_path, carrier])
        for mutate in [lambda cc: cc.update(superseded_afters=[]),
                       lambda cc: cc['superseded_afters'][0].update(excerpt='not in the A output')]:
            altered = copy.deepcopy(c); mutate(altered); v.configure(altered)
            with self.assertRaises(RuntimeError):
                v.verify_retained_afters(snapshot, Path('/unused'), old, candidate, [accepted], aroot)
        v.configure(c)
        lost = copy.deepcopy(old); lost[0]['segments'][0]['en'] = 'Synthetic lost installed after'
        with self.assertRaisesRegex(RuntimeError, 'lost from current baseline'):
            v.verify_retained_afters(snapshot, Path('/unused'), lost, candidate, [accepted], aroot)

    def test_real_frozen_P_member_ownership_diagnostic(self):
        root_path = R / 'data/editorial/m6/v03/volume-producer-20261110/output-locks.json'
        input_path = root_path.with_name('input-locks.json')
        root_raw, input_raw = root_path.read_bytes(), input_path.read_bytes()
        self.assertEqual((len(root_raw), v.sha(root_raw)),
                         (7461, '297b06cd45a2d59ccb0e6b16617fcfbb7c271f021b29e52ea21d96be81498660'))
        self.assertEqual((len(input_raw), v.sha(input_raw)),
                         (55233, 'd09dd90753584d51a1cad78b54b52c9e6fa8fb322a95e4b4d1afb46887bb2172'))
        rel = input_path.relative_to(R).as_posix()
        external = identity(rel, input_raw)
        v.check_row(external)
        member = next(row for row in v.js(root_raw)['outputs'] if row['path'] == rel)
        self.assertEqual(set(member), {'path', 'bytes', 'sha256'})
        self.assertTrue(all(member[key] == external[key] for key in ('path', 'bytes', 'sha256')))
        compare = getattr(v, 'same_owned_member', None) or getattr(v, 'same_member_row', None)
        # Always evaluate the original mandatory-Git comparison. On the original
        # candidate this is the actual prepare predicate and demonstrates F1.
        same = v.same_row(member, external)
        if v.sha(CANDIDATE.read_bytes()) == ORIGINAL_SHA:
            self.assertFalse(same)
            with self.assertRaisesRegex(RuntimeError, 'one exact frozen role input lock'):
                v.need(sum(v.same_row(row, external) for row in v.js(root_raw)['outputs']) == 1,
                       'one exact frozen role input lock required')
            print('F1 reproduced: authentic real P input member rejected solely because root member omits optional git_blob.')
        else:
            # Name-independent extraction of the actual prepare membership call.
            tree = ast.parse(CANDIDATE.read_text())
            prepare = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'prepare')
            functions = [n.func.id for n in ast.walk(prepare) if isinstance(n, ast.Call)
                         and isinstance(n.func, ast.Name) and n.func.id.startswith('same_')]
            outcomes = [getattr(v, name)(member, external) for name in set(functions)]
            self.assertIn(True, outcomes)
            actual_member = next(getattr(v, name) for name in set(functions)
                                 if getattr(v, name)(member, external))
            self.assertFalse(actual_member(dict(member, bytes=member['bytes'] + 1), external))
            self.assertFalse(actual_member(dict(member, sha256='0' * 64), external))
            self.assertFalse(actual_member(dict(member, git_blob='0' * 40), external))
            self.assertTrue(actual_member(dict(member, git_blob=external['git_blob']), external))
            print('F1 corrected: actual prepare membership accepts authentic no-blob row and rejects conflicting supplied blob.')

    def test_real_V03_selected_retention_address_shape_only(self):
        input_path = R / 'data/editorial/m6/v03/volume-producer-20261110/input-locks.json'
        manifest = v.js(input_path.read_bytes())
        selected = manifest['inherited_complete_fragment_chain']['selected_installed_changes'][6]
        self.assertEqual(selected['path'], 'data/editorial/m6/v03/read-149-156-20261106/job-01/changes.json')
        raw = (R / selected['path']).read_bytes()
        self.assertEqual((len(raw), v.sha(raw)), (selected['bytes'], selected['sha256']))
        delta = v.js(raw)
        change = delta['changes'][selected['selected_array_indices'][0]]
        scope = v.js((input_path.with_name('output-locks.json')).read_bytes())['scope']
        c = contract(); c['scope'] = scope
        c['counts'].update(units=60, paragraphs=4164, present_segment_notes=2,
                           missing_segment_notes=4162)
        v.configure(c)
        real = v.js((R / change['path']).read_bytes())
        documents = [{'segments': []} for _ in range(60)]
        documents[v.UNIT_PATHS.index(change['path'])] = real
        # Only exact current address binding. No final A/candidate/whole-volume
        # prepare or historical target object is fabricated or read.
        path, pointer, index = v.retained_address(change, documents)
        self.assertEqual(path, change['path'])
        self.assertEqual(real['segments'][index]['source_paragraph_ids'], [change['paragraph_id']])
        self.assertEqual(pointer, '/segments/%d/en' % index)

    def test_status_subject_semantics_and_complete_notes(self):
        before = docs(); after = copy.deepcopy(before)
        original = v.subject(p, v.CONTRACT['scope'], before)
        for d in after: d['status'] = 'approved'
        self.assertEqual(v.subject(p, v.CONTRACT['scope'], after), original)
        for mutate in [lambda d: d[0]['segments'][0].pop('notes'),
                       lambda d: d[0]['segments'][0].update(notes=''),
                       lambda d: d[0].update(notes='different full note'),
                       lambda d: d[0].update(chapter_title_en='different title')]:
            altered = copy.deepcopy(before); mutate(altered)
            with self.assertRaises(RuntimeError): v.census(before, altered, [], {})
            self.assertNotEqual(v.subject(p, v.CONTRACT['scope'], altered), original)

    def test_bootstrap_stale_HEAD_and_launch_before_import(self):
        with patch.object(v, 'git_read', return_value=b'9' * 40):
            with self.assertRaisesRegex(RuntimeError, 'stale explicit HEAD'):
                v.bootstrap_code(R, '8' * 40, CODE)
        with patch.object(v, 'require_fresh_external_pycache', side_effect=RuntimeError('launch refused')) as launch, \
             patch.object(v, 'bootstrap_code') as bootstrap:
            with self.assertRaisesRegex(RuntimeError, 'launch refused'): v.load_modules(R)
            bootstrap.assert_not_called(); launch.assert_called_once()
        with patch.object(v, 'bootstrap_code', side_effect=RuntimeError('code refused')):
            with self.assertRaisesRegex(RuntimeError, 'code refused'): v.load_modules(R)

    def apply_fixture(self, directory, *, fail_verify=False, drift=None):
        repo, out = directory / 'synthetic-repo', directory / 'prepared'
        repo.mkdir(); out.mkdir()
        c = contract()
        originals = docs()
        c['base_subject_sha256'] = c['final_subject_sha256'] = v.subject(p, c['scope'], originals)
        v.configure(c)
        stage = {'status': 'approved', 'producer_receipt_id': c['receipt_ids'][0],
                 'review_receipt_id': c['receipt_ids'][1], 'adjudication_receipt_id': c['receipt_ids'][2],
                 'dossier_path': c['roles'][0]['output_lock']['path'],
                 'updated_at': c['created_at'], 'notes': c['stage_notes']}
        control = {'schema_version': 1, 'packages': [{'scope_id': 'TR-V%02d' % n,
                    'm5': {'unchanged': True}, 'm6': {'status': 'not-started'}, 'notes': 'preserve'}
                    for n in range(1, 14)] + [{'scope_id': 'TR-META', 'm5': {}, 'm6': {}}]}
        current = {path: v.json_bytes(d) for path, d in zip(v.UNIT_PATHS, originals)}
        current.update({v.CONTROL: v.json_bytes(control), v.STATUS: b'synthetic alignment draft\n',
                        v.REGISTRY: p._tsv_rows_text(p.TASK_RECEIPT_HEADER, []).encode(),
                        'data/editorial/m5-protected.json': b'{"preserved": true}\n'})
        for path, raw in current.items():
            destination = repo / path; destination.parent.mkdir(parents=True, exist_ok=True); destination.write_bytes(raw)
        snapshot = FrozenSyntheticSnapshot(repo)
        guards = {rel: v.guard(snapshot, repo, rel) for rel in current}
        final = copy.deepcopy(originals)
        for d in final: d['status'] = 'approved'
        final_control = copy.deepcopy(control); final_control['packages'][2]['m6'] = stage
        receipts = []
        for i in range(3):
            receipts.append(dict(zip(p.TASK_RECEIPT_HEADER, [c['receipt_ids'][i], c['roles'][i]['task_id'],
                ('producer', 'counter-reviewer', 'adjudicator')[i], 'M6', 'TR-V03', 'A' * 64,
                c['roles'][i]['output_lock']['path'], 'B' * 64, '' if i == 0 else c['receipt_ids'][i-1],
                'full-context', 'accepted' if i == 2 else 'completed', c['created_at'], 'Synthetic only'], strict=True)))
        payloads = {path: v.json_bytes(d) for path, d in zip(v.UNIT_PATHS, final)}
        payloads.update({v.CONTROL: v.json_bytes(final_control), v.STATUS: b'synthetic alignment approved\n',
                         v.REGISTRY: p._tsv_rows_text(p.TASK_RECEIPT_HEADER, receipts).encode()})
        for rel, raw in payloads.items():
            path = out / 'payloads' / rel; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(raw)
        index_raw = b'{"synthetic": "no real source"}\n'
        (repo.parent / 'pinned-source-index-v2.json').write_bytes(index_raw)
        qa_raw = v.json_bytes({'valid': True, 'translation_files': 2, 'status_counts': {'approved': 2}})
        (out / 'final-approved-qa.json').write_bytes(qa_raw)
        contract_sha = v.sha(v.json_bytes(c))
        manifest = {'format': v.FORMAT, 'contract_sha256': contract_sha, 'repo': str(repo),
            'formal_writer_task_id': v.WRITER, 'formal_installation': False,
            'script_sha256': v.sha(CANDIDATE.read_bytes()), 'head': c['head'], 'scope': c['scope'],
            'receipt_ids': c['receipt_ids'], 'contexts': c['contexts'], 'created_at': c['created_at'],
            'pipeline_code': c['pipeline_code'], 'counts': {**c['counts'], 'receipts': 3, 'formal_payloads': 5},
            'payloads': {rel: {'bytes': len(raw), 'sha256': v.sha(raw)} for rel, raw in payloads.items()},
            'qa_calls': 1, 'subject_sha256': c['final_subject_sha256'], 'qa_report_sha256': v.sha(qa_raw),
            'official_before_sha256': v.sha(current[v.REGISTRY]), 'final_stage': stage,
            'prestate_guards': guards, 'source_index': {'bytes': len(index_raw), 'sha256': v.sha(index_raw)}}
        manifest_raw = v.json_bytes(manifest); (out / 'manifest.json').write_bytes(manifest_raw)
        args = SimpleNamespace(formal_writer_task_id=v.WRITER, manifest_sha256=v.sha(manifest_raw),
                               contract_sha256=contract_sha, head=c['head'])
        calls = {'writer': 0, 'selected_chain': 0, 'source': 0, 'qa': 0}
        def chain(_p, _g, _repo, registry, _ids, _stage):
            calls['selected_chain'] += 1
            if fail_verify and registry == repo / v.REGISTRY:
                raise RuntimeError('synthetic final verifier failure')
            return {}, {}
        def install(payload, **kwargs):
            calls['writer'] += 1
            return p._install_with_evidence_handoff(payload, **kwargs)
        def qa(*_args, **_kwargs):
            calls['qa'] += 1
            raise AssertionError('apply must never run QA')
        def source_read(*_args): calls['source'] += 1
        proxy = SimpleNamespace(TASK_RECEIPT_HEADER=p.TASK_RECEIPT_HEADER,
            _read_exact_tsv_rows=p._read_exact_tsv_rows,
            translation_work_package_subject_sha256=p.translation_work_package_subject_sha256,
            _prepare_install_evidence_handoff=p._prepare_install_evidence_handoff,
            _install_with_evidence_handoff=install, validate_translation_units=qa)
        if drift == 'head': snapshot.head_drift = True
        if drift == 'prestate': (repo / 'data/editorial/m5-protected.json').write_bytes(b'changed\n')
        if drift == 'payload': (out / 'payloads' / v.UNIT_PATHS[0]).write_bytes(b'changed\n')
        if drift == 'qa': (out / 'final-approved-qa.json').write_bytes(b'changed\n')
        with patch.object(v, 'load_pipeline', return_value=(proxy, None)), \
             patch.object(v, 'selected_chain', side_effect=chain), \
             patch.object(v, 'INDEX_SHA', v.sha(index_raw)):
            modules = (SimpleNamespace(Snapshot=lambda *_args: snapshot), None,
                       SimpleNamespace(read=source_read), lambda _s: c['pipeline_code'])
            if fail_verify or drift:
                with self.assertRaises((RuntimeError, json.JSONDecodeError)):
                    v.apply(args, repo, out, modules)
            else:
                v.apply(args, repo, out, modules)
        self.assertEqual(calls['qa'], 0)
        self.assertEqual(calls['writer'], 0 if drift else 1)
        if not drift:
            expected = current if fail_verify else {**current, **payloads}
            self.assertTrue(all((repo / rel).read_bytes() == raw for rel, raw in expected.items()))
            self.assertEqual(set(snapshot.originals), {path.relative_to(repo).as_posix()
                             for path in repo.rglob('*') if path.is_file()})
        return calls

    def test_mock_apply_real_writer_success_zero_QA(self):
        with tempfile.TemporaryDirectory(dir=HERE, prefix='apply-success-') as temp:
            calls = self.apply_fixture(Path(temp))
            self.assertEqual(calls['selected_chain'], 2)
            self.assertEqual(calls['source'], 2)

    def test_mock_apply_real_writer_verifier_Exception_restores_all_bytes(self):
        with tempfile.TemporaryDirectory(dir=HERE, prefix='apply-rollback-') as temp:
            self.apply_fixture(Path(temp), fail_verify=True)

    def test_mock_apply_HEAD_prestate_payload_QA_drift_before_writer(self):
        for kind in ('head', 'prestate', 'payload', 'qa'):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory(dir=HERE, prefix='drift-%s-' % kind) as temp:
                self.apply_fixture(Path(temp), drift=kind)


if __name__ == '__main__':
    print(json.dumps({'candidate': str(CANDIDATE), 'bytes': CANDIDATE.stat().st_size,
                      'sha256': v.sha(CANDIDATE.read_bytes()), 'authenticated_head_at_import': HEAD,
                      'authenticated_pipeline': CODE, 'fresh_pycache_prefix': sys.pycache_prefix}, indent=2))
    unittest.main(verbosity=2)
