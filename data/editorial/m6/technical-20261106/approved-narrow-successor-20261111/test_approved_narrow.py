#!/usr/bin/env python3
"""Tiny synthetic tests only. Never prepares, validates or installs real prose.

The scaled end-to-end fixture has three target identities and one 57-paragraph
synthetic affected carrier. Git Snapshot and code-attestation IO are doubles;
combined A, authenticated range reader, target QA, receipt governance and the
ordinary Exception-rollback writer are the real existing project functions.
Production contract validation remains the fixed 231/13152 V07 contract.
"""
import ast
import argparse
import copy
import csv
import importlib.util
import io
import json
import pathlib
import sys
import tempfile
import types
import unittest
from contextlib import ExitStack, redirect_stdout
from unittest.mock import patch

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('--receiver', type=pathlib.Path, default=HERE / 'receive_volume.py')
parser.add_argument('--repo', type=pathlib.Path, default=HERE.parent / 'latest-main')
parser.add_argument('--baseline', type=pathlib.Path, default=HERE / 'default-function-baseline.json')
options, remaining = parser.parse_known_args()
sys.argv = [sys.argv[0]] + remaining
REPO = options.repo.resolve()
RECEIVER = options.receiver.resolve()
sys.path[:0] = [str(REPO), str(REPO / 'scripts/optimized_translation')]
from scripts import novel_pipeline as p, pipeline_governance as g
import mainline_bridge as bridge
import combined_adjudication as combined
import scoped_source as source
spec = importlib.util.spec_from_file_location('receiver_narrow_test', RECEIVER)
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


def blob(raw):
    import hashlib
    return hashlib.sha1(('blob %d\0' % len(raw)).encode() + raw).hexdigest()


def external_contract():
    """Pure synthetic external identities; never used against the project tree."""
    row = lambda path: {'path': path, 'bytes': 1, 'sha256': 'a' * 64, 'git_blob': 'b' * 40}
    scope = {'scope_id': 'TR-V07', 'kind': 'volume', 'volume_id': 'V07',
             'source_unit_ids': ['SU-%06d' % n for n in range(644, 875)]}
    return {'format': r.NARROW_CONTRACT_FORMAT, 'formal_writer_task_id': r.WRITER, 'head': 'c' * 40,
        'pipeline_code': {'scripts_tree': 'd' * 40, 'source_files': 1, 'source_bytes': 1},
        'scope': scope, 'counts': {'units': 231, 'paragraphs': 13152, 'changed_en': 2,
            'changed_unit_files': 1, 'present_segment_notes': 30, 'missing_segment_notes': 13122,
            'affected_paragraphs': 57}, 'base_subject_sha256': r.NARROW_BASE_SUBJECT,
        'final_subject_sha256': 'E' * 64,
        'roles': [{'task_id': '/root/synthetic_' + name, 'output_lock': row('data/test/' + name + '/output-locks.json'),
                   'input_lock': row('data/test/' + name + '/input-locks.json')} for name in ('p', 'c', 'a')],
        'receipt_ids': ['RCP-20260101-0011', 'RCP-20260101-0012', 'RCP-20260101-0013'],
        'created_at': '2026-01-01T00:00:00Z', 'contexts': ['isolated-context', 'isolated-context', 'full-context'],
        'stage_notes': 'Synthetic narrow successor; unchanged whole judgments inherited.',
        'receipt_notes': ['Synthetic narrow role.'] * 3,
        'approved_prestate': {'commit': r.NARROW_APPROVED_COMMIT, 'stage': {
            'status': 'approved', 'producer_receipt_id': r.NARROW_OLD_IDS[0],
            'review_receipt_id': r.NARROW_OLD_IDS[1], 'adjudication_receipt_id': r.NARROW_OLD_IDS[2],
            'dossier_path': r.NARROW_ROLE_PATHS[0], 'updated_at': '2025-12-31T00:00:00Z', 'notes': 'Synthetic old approved.'},
            'receipt_ids': list(r.NARROW_OLD_IDS), 'roles': [row(path) for path in r.NARROW_ROLE_PATHS],
            'reception_manifest': row(r.NARROW_RECEPTION),
            'qa_report': {**row(r.NARROW_QA), 'sha256': r.NARROW_QA_SHA}},
        'amendment': {'source_unit_ids': ['SU-000874'], 'changes': [
            {'path': 'translation/en/units/SU-000874.json', 'pointer': '/segments/%d/en' % (n - 1),
             'target': 'SU-000874-T%04d' % n, 'source_ids': ['SU-000874-P%04d' % n],
             'before_sha256': 'a' * 64, 'after_sha256': 'b' * 64} for n in (24, 50)]}}


class Fixture:
    def __init__(self, root):
        self.root, self.repo = root, root / 'repo'
        self.repo.mkdir()
        self.raw = {}
        self.head = 'c' * 40
        self.calls = []
        self.contract = external_contract()
        self.units = ['SU-000644', 'SU-000645', 'SU-000874']
        self.paths = ['translation/en/units/' + unit + '.json' for unit in self.units]
        self.scope = {**self.contract['scope'], 'source_unit_ids': self.units}
        self.docs = []
        for unit in self.units:
            count = 57 if unit.endswith('874') else 1
            doc = {'schema_version': 1, 'source_unit_id': unit, 'source_critical_sha256': 'F' * 64,
                'status': 'approved', 'chapter_title_en': 'Synthetic chapter', 'notes': '',
                'segments': [{'target_segment_id': unit + '-T%04d' % n,
                    'source_paragraph_ids': [unit + '-P%04d' % n], 'en': 'Synthetic old sentence %d.' % n}
                    for n in range(1, count + 1)]}
            self.docs.append(doc)
            self.write(self.paths[len(self.docs) - 1], doc)
        self.final = copy.deepcopy(self.docs)
        for n in (24, 50):
            self.final[-1]['segments'][n - 1]['en'] = 'Synthetic new sentence %d.' % n
        self.base = r.subject(p, self.scope, self.docs)
        self.final_subject = r.subject(p, self.scope, self.final)
        self.old_stage = self.contract['approved_prestate']['stage']
        self.control = {'schema_version': 1, 'notes': '', 'packages': [
            {'scope_id': 'TR-V%02d' % n, 'kind': 'volume', 'm5': {'status': 'produced'},
             'm6': copy.deepcopy(self.old_stage) if n == 7 else {'status': 'not-started'}, 'notes': ''}
            for n in range(1, 14)] + [{'scope_id': 'TR-META', 'm5': {}, 'm6': {'status': 'not-started'}}]}
        self.write(r.CONTROL, self.control)
        self.write('仙逆.txt', b'Synthetic source guard\n')
        self.write('data/editorial/patches.json', [])
        source_unit = dict(source_unit_id='SU-000874', ordinal=874, volume_id='V07', volume_number=7,
            volume_title_zh='测试', declared_start=874, declared_end=874, declared_occurrence=1,
            heading_kind='chapter', title_zh='测试', heading_critical='测试', heading_diplomatic='测试',
            source_line_start=1, source_line_end=58, paragraph_count=57, character_count=171,
            source_anchor_sha256='A' * 64, critical_sha256='F' * 64, flags=[], patch_ids=[])
        zh = '测试。'
        paragraphs = [dict(paragraph_id='SU-000874-P%04d' % n, source_unit_id='SU-000874', ordinal=n,
            source_line=n, zh_diplomatic=zh, zh_critical=zh, diplomatic_sha256=r.sha(zh.encode()).upper(),
            critical_sha256=r.sha(zh.encode()).upper(), patch_ids=[]) for n in range(1, 58)]
        files = {}
        for kind, rows in [('units', [source_unit]), ('paragraphs', paragraphs)]:
            path = source.SOURCE_FILES[kind]
            raw = b''.join(json.dumps(x, ensure_ascii=False).encode() + b'\n' for x in rows)
            self.write(path, raw)
            files[kind] = {**self.row(path), 'ranges': {'SU-000874': {'offset': 0, 'bytes': len(raw),
                          'rows': len(rows), 'sha256': r.sha(raw)}}}
        self.index_doc = {'format': 'pinned-source-ranges/v1', 'guards': {
            path: blob(self.raw[path]) for path in ('仙逆.txt', 'data/editorial/patches.json')}, 'files': files}
        self.index = root / 'pinned-source-index-v2.json'
        self.index.write_bytes(r.json_bytes(self.index_doc))
        self.index_sha = r.sha(self.index.read_bytes())
        self.registry_rows = []
        for scope, path, status in [('PROJECT-M4-PILOT', 'data/editorial/pilot-approval.json', 'approved'),
                                     ('PROJECT-M4-STYLE', 'data/editorial/style-freeze.json', 'frozen')]:
            number = 20 if 'PILOT' in scope else 30
            ids = ['RCP-20260101-%04d' % (number + i) for i in range(3)]
            dossier_paths = ['data/test/m4-%d-%d.md' % (number, i) for i in range(3)]
            doc = {'status': status, 'value': scope, 'producer_receipt_id': ids[0], 'review_receipt_id': ids[1],
                   'adjudication_receipt_id': ids[2], 'dossier_path': dossier_paths[0]}
            self.write(path, doc)
            self.chain(ids, dossier_paths, '/root/synthetic_m4_%d_' % number,
                       p.governed_subject_sha256(doc), stage='M4', scope=scope)
        self.write('data/editorial/gate.json', {'editorial_decisions': {'pilot_translation_approved': True,
            'style_guide_frozen': True}, 'artifact_locks': {'pilot_translation_approved': [self.row('data/editorial/pilot-approval.json')],
            'style_guide_frozen': [self.row('data/editorial/style-freeze.json')]}})
        self.chain(r.NARROW_OLD_IDS, r.NARROW_ROLE_PATHS, '/root/synthetic_old_', self.base, json_roots=True)
        old_qa = {'valid': True, 'translation_files': 231, 'status_counts': {'approved': 231}}
        self.write(r.NARROW_QA, old_qa)
        self.qa_sha = r.sha(self.raw[r.NARROW_QA])
        self.write(r.NARROW_RECEPTION, {'format': r.FORMAT, 'scope': self.scope, 'subject_sha256': self.base,
            'receipt_ids': r.NARROW_OLD_IDS, 'final_stage': self.old_stage, 'qa_calls': 1,
            'qa_report_sha256': self.qa_sha, 'payloads': {path: {'bytes': len(self.raw[path]),
                'sha256': r.sha(self.raw[path])} for path in self.paths}})
        c = self.contract
        self.write(r.REGISTRY, p._tsv_rows_text(p.TASK_RECEIPT_HEADER, self.registry_rows).encode())
        self.prior = dict(self.raw)
        changes = []
        for n in (24, 50):
            before, after = self.docs[-1]['segments'][n - 1], self.final[-1]['segments'][n - 1]
            changes.append({'path': self.paths[-1], 'pointer': '/segments/%d/en' % (n - 1),
                'target_segment_id': before['target_segment_id'], 'source_paragraph_ids': before['source_paragraph_ids'],
                'before': before['en'], 'after': after['en'], 'source_critical_sha256': paragraphs[n - 1]['critical_sha256']})
        role_paths = [x['output_lock']['path'] for x in c['roles']]
        input_paths = [x['input_lock']['path'] for x in c['roles']]
        delta_path = 'data/test/p/changes.json'
        self.write(delta_path, {'producer_task_id': c['roles'][0]['task_id'], 'changes': changes})
        source_rows = [self.row(x['path']) for x in files.values()]
        target = self.row(self.paths[-1])
        inherited_rows = [self.row(x) for x in r.NARROW_ROLE_PATHS + [r.NARROW_RECEPTION, r.NARROW_QA]]
        self.write(input_paths[0], {'target_bases': [target], 'source_inputs': source_rows, 'inherited': inherited_rows})
        self.write('data/test/p/reading.md', b'Synthetic producer reasoning.\n')
        self.write(role_paths[0], {'producer_task_id': c['roles'][0]['task_id'], 'subject_sha256': self.final_subject,
            'scope': self.scope, 'current_installed_subject_sha256': self.base,
            'frozen': True, 'producer_confirmation': 'Synthetic producer confirms the exact frozen output.',
            'actual_read_scope': {'changed_carrier_units': ['SU-000874'], 'changed_source_paragraph_ids': r.NARROW_SOURCE_IDS,
                'complete_affected_unit_bilingual_and_final_English_paragraphs': 57, 'other_full_volume_personal_reading': 0},
            'first_frozen_at_utc': c['created_at'], 'outputs': [self.row(x) for x in [input_paths[0], delta_path, 'data/test/p/reading.md']]})
        self.write(input_paths[1], {'upstream': self.row(role_paths[0])})
        self.write('data/test/c/reading.md', b'Synthetic independent counter reasoning.\n')
        self.write(role_paths[1], {'counter_reviewer_task_id': c['roles'][1]['task_id'],
            'producer_task_id': c['roles'][0]['task_id'], 'first_frozen_at_utc': c['created_at'],
            'outputs': [self.row(x) for x in [input_paths[1], 'data/test/c/reading.md']]})
        component = {'component_id': 'synthetic', 'producer_task_id': c['roles'][0]['task_id'],
            'counter_reviewer_task_id': c['roles'][1]['task_id'], 'producer_output_lock': self.row(role_paths[0]),
            'counter_output_lock': self.row(role_paths[1]), 'change_file': self.row(delta_path),
            'accepted_change_pointers': ['/changes/0', '/changes/1']}
        self.write(input_paths[2], {'target_bases': [target], 'source_inputs': source_rows, 'interfaces': [],
            'direct_P_C_inputs': [{'component_id': 'synthetic', 'producer_inputs': [target] + source_rows,
                                 'counter_inputs': [self.row(role_paths[0])]}]})
        self.write('data/test/a/reading.md', b'Synthetic independent final adjudication.\n')
        self.write('data/test/a/disposition.json', {'accepted': True})
        self.write(role_paths[2], {'format': combined.FORMAT, 'adjudicator_task_id': c['roles'][2]['task_id'],
            'first_frozen_at_utc': c['created_at'], 'status': 'completed-final-literary-adjudication; exact selected candidate accepted; not installed',
            'author_confirmation': {'confirmed_by': c['roles'][2]['task_id'], 'actual_final_literary_adjudication': True,
                'complete_effective_assigned_P_C_chain_read': True},
            'outputs': [self.row(x) for x in [input_paths[2], 'data/test/a/reading.md', 'data/test/a/disposition.json']],
            'candidate': {'components': [component], 'new_mandatory_revisions': 0, 'new_local_holds': 0,
                'extra_English_edits': 0, 'pending_requirements': [], 'unresolved_holds': []}})
        c.update(scope=self.scope, base_subject_sha256=self.base, final_subject_sha256=self.final_subject)
        c['counts'].update(units=3, paragraphs=59, present_segment_notes=0, missing_segment_notes=59)
        for role in c['roles']:
            role['output_lock'], role['input_lock'] = self.row(role['output_lock']['path']), self.row(role['input_lock']['path'])
        c['approved_prestate'].update(roles=[self.row(path) for path in r.NARROW_ROLE_PATHS],
            reception_manifest=self.row(r.NARROW_RECEPTION), qa_report=self.row(r.NARROW_QA))
        c['amendment']['changes'] = [{key: (change['target_segment_id'] if key == 'target' else
            change['source_paragraph_ids'] if key == 'source_ids' else
            r.sha(change[key[:-7]].encode()) if key.endswith('_sha256') else change[key])
            for key in ('path', 'pointer', 'target', 'source_ids', 'before_sha256', 'after_sha256')} for change in changes]
        self.initial = dict(self.raw)
        self.args = types.SimpleNamespace(formal_writer_task_id=r.WRITER, head=self.head,
            created_at=c['created_at'], contract_sha256=r.sha(r.json_bytes(c)), manifest_sha256=None)
        self.out = root / 'prepared'

    def write(self, path, value):
        raw = value if type(value) is bytes else r.json_bytes(value)
        self.raw[path] = raw
        file = self.repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(raw)

    def row(self, path):
        raw = self.raw[path]
        return {'path': path, 'bytes': len(raw), 'sha256': r.sha(raw), 'git_blob': blob(raw)}

    def chain(self, ids, paths, task_prefix, subject, *, stage='M6', scope='TR-V07', json_roots=False):
        outputs = []
        for i, path in enumerate(paths):
            self.write(path, {'subject_sha256': subject} if json_roots else ('subject_sha256: ' + subject + '\nSynthetic evidence.\n').encode())
            outputs.append(r.sha(self.raw[path]).upper())
            self.registry_rows.append(dict(zip(p.TASK_RECEIPT_HEADER, [ids[i], task_prefix + str(i),
                ['producer', 'counter-reviewer', 'adjudicator'][i], stage, scope,
                'A' * 64 if i == 0 else outputs[i - 1], path, outputs[i], '' if i == 0 else ids[i - 1],
                'full-context' if i == 2 else 'isolated-context', 'accepted' if i == 2 else 'completed', '2025-12-31T00:00:00Z', 'Synthetic.'], strict=True)))

    def activate(self, stack):
        c = self.contract
        # Explicit scaling is test-only. Strict public configure is separately tested.
        values = {'CONTRACT': c, 'SCOPE_ID': 'TR-V07', 'VOLUME_ID': 'V07', 'UNIT_IDS': self.units,
            'UNIT_PATHS': self.paths, 'ALLOW': {self.paths[-1], r.CONTROL, r.REGISTRY}, 'COUNTS': c['counts'],
            'BASE_SUBJECT': self.base, 'FINAL_SUBJECT': self.final_subject,
            'ROLE_IDS': [x['task_id'] for x in c['roles']], 'ROLE_PATHS': [x['output_lock']['path'] for x in c['roles']],
            'ROLE_INPUT_PATHS': [x['input_lock']['path'] for x in c['roles']],
            'ROLE_SHA': [x['output_lock']['sha256'].upper() for x in c['roles']],
            'P_INPUT_SHA': c['roles'][0]['input_lock']['sha256'].upper(), 'INDEX_SHA': self.index_sha,
            'INDEX_BYTES': self.index.stat().st_size, 'NARROW_QA_SHA': self.qa_sha}
        for key, value in values.items():
            stack.enter_context(patch.object(r, key, value, create=True))
        stack.enter_context(patch.object(p, 'ROOT', self.repo))
        stack.enter_context(patch.object(g, 'ROOT', self.repo))
        stack.enter_context(patch.object(r, 'load_pipeline', lambda _: (p, g)))
        stack.enter_context(patch.object(combined, 'PINNED_SOURCE_INDEX_SHA256', self.index_sha))
        stack.enter_context(patch.object(source, 'KNOWN_BASIS', {path: blob(self.raw[path]) for path in
            ['仙逆.txt', 'data/editorial/patches.json'] + list(source.SOURCE_FILES.values())}))
        fixture = self
        class Snapshot:
            def __init__(self, repo, head, *_):
                self.repo, self.commit, self.read_bytes = repo, head, 0
                self.admitted = {row['path']: row for row in fixture.index_doc['files'].values()}
                self.admission_guards = fixture.index_doc['guards']
            def unchanged_head(self): r.need(fixture.head == self.commit, 'stale synthetic HEAD')
            def ref(self, path): return blob(fixture.initial[path])
            def read(self, path):
                r.need(path not in self.admitted, 'whole source read forbidden')
                self.read_bytes += len(fixture.initial[path])
                return fixture.initial[path]
            def doc(self, path): return r.js(self.read(path))
            def evidence(self, path): return fixture.row(path)
            def identity_ref(self, path): return {'path': path, 'git_blob': self.ref(path), 'commit': self.commit}
            def verify(self, row):
                expected = fixture.row(row['path'])
                r.need(all(expected[k] == row[k] for k in ('bytes', 'sha256')), 'synthetic selected identity drift')
            def git(self, *args):
                if args[0] == 'status':
                    changed = sorted(path for path, raw in fixture.initial.items() if (self.repo / path).read_bytes() != raw)
                    return b''.join(b' M ' + path.encode() + b'\0' for path in changed)
                if args[0] == 'merge-base': return b''
                if args[0] == 'rev-parse':
                    if ':' in args[1]: return blob(fixture.prior[args[1].split(':', 1)[1]]).encode()
                    return fixture.head.encode()
                if args[0] == 'show': return fixture.prior[args[1].split(':', 1)[1]]
                raise AssertionError(args)
        self.snapshot_class = Snapshot
        actual_read = source.read
        def bounded(*args):
            fixture.calls.append(list(args[-1]))
            return actual_read(*args)
        stack.enter_context(patch.object(source, 'read', bounded))
        self.modules = (types.SimpleNamespace(Snapshot=Snapshot), combined, source, lambda _: c['pipeline_code'])

    def prepare(self):
        with redirect_stdout(io.StringIO()): r.prepare_narrow(self.args, self.repo, self.out, self.modules)
        self.args.manifest_sha256 = r.sha((self.out / 'manifest.json').read_bytes())

    def apply(self):
        with redirect_stdout(io.StringIO()): r.apply_narrow(self.args, self.repo, self.out, self.modules)


class NarrowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='m6-narrow-synthetic-')
        self.stack = ExitStack()
        self.f = Fixture(pathlib.Path(self.temp.name))
        self.f.activate(self.stack)
    def tearDown(self):
        self.stack.close()
        self.temp.cleanup()
    def rejected(self, function, message=''):
        with self.assertRaises((RuntimeError, ValueError, KeyError), msg=message): function()
    def test_strict_public_contract(self):
        r.configure_narrow(external_contract())
    def test_unknown_metadata_rejected(self):
        c = external_contract(); c['new_permission'] = True
        self.rejected(lambda: r.configure_narrow(c))
    def test_nonindependent_roles_rejected(self):
        c = external_contract(); c['roles'][1]['task_id'] = c['roles'][0]['task_id']
        self.rejected(lambda: r.configure_narrow(c))
    def test_expanded_contract_scope_rejected(self):
        c = external_contract(); c['amendment']['source_unit_ids'].append('SU-000873')
        self.rejected(lambda: r.configure_narrow(c))
    def test_reused_old_id_rejected(self):
        c = external_contract(); c['receipt_ids'][0] = r.NARROW_OLD_IDS[0]
        self.rejected(lambda: r.configure_narrow(c))
    def test_unauthorized_prepare_and_apply_rejected(self):
        self.f.args.formal_writer_task_id = '/root/other'
        self.rejected(self.f.prepare); self.rejected(self.f.apply)
        self.assertFalse(self.f.out.exists())
    def test_stale_head_rejected_before_source_or_qa(self):
        self.f.head = '0' * 40
        self.rejected(self.f.prepare); self.assertEqual(self.f.calls, [])
    def test_wrong_stage_rejected(self):
        self.f.initial[r.CONTROL] = r.json_bytes({**self.f.control, 'packages': [
            {**row, 'm6': {**row['m6'], 'status': 'draft'}} if row['scope_id'] == 'TR-V07' else row
            for row in self.f.control['packages']]})
        self.rejected(self.f.prepare); self.assertEqual(self.f.calls, [])
    def test_old_chain_scope_rejected(self):
        rows = copy.deepcopy(self.f.registry_rows); rows[-1]['scope_id'] = 'TR-V08'
        raw = p._tsv_rows_text(p.TASK_RECEIPT_HEADER, rows).encode()
        self.f.initial[r.REGISTRY] = self.f.prior[r.REGISTRY] = self.f.raw[r.REGISTRY] = raw
        (self.f.repo / r.REGISTRY).write_bytes(raw)
        self.rejected(self.f.prepare)
    def test_old_chain_subject_rejected(self):
        self.f.initial[r.NARROW_RECEPTION] = r.json_bytes({**r.js(self.f.initial[r.NARROW_RECEPTION]), 'subject_sha256': '0' * 64})
        self.rejected(self.f.prepare)
    def test_old_receipt_immutable_fields_rejected(self):
        rows = r.narrow_receipt_rows(p)
        before = self.f.raw[r.REGISTRY]
        after = r.narrow_registry(p, before, rows)
        changed = list(csv.DictReader(io.StringIO(after.decode()), delimiter='\t'))
        next(row for row in changed if row['receipt_id'] == r.NARROW_OLD_IDS[0])['task_id'] = '/root/changed'
        self.rejected(lambda: r.narrow_registry_invariants(p, before, p._tsv_rows_text(p.TASK_RECEIPT_HEADER, changed).encode(), rows))
    def test_reused_current_id_rejected(self):
        r.CONTRACT['receipt_ids'][0] = self.f.registry_rows[0]['receipt_id']
        self.rejected(lambda: r.narrow_registry(p, self.f.raw[r.REGISTRY], r.narrow_receipt_rows(p)))
    def test_expanded_plan_rejected(self):
        snap = self.f.snapshot_class(self.f.repo, self.f.head)
        plan, patches = combined.prepare_combined_adjudication(snap, r.ROLE_PATHS[2], self.f.index, self.f.index_sha)
        plan['changes'].append({**plan['changes'][0], 'pointer': '/segments/0/en'})
        self.rejected(lambda: r.narrow_plan(plan, patches))
    def test_expanded_a_rejected_before_source_read(self):
        path = r.ROLE_INPUT_PATHS[2]
        inputs = r.js(self.f.initial[path])
        inputs['target_bases'].append(self.f.row(self.f.paths[0]))
        self.f.initial[path] = r.json_bytes(inputs)
        snapshot = self.f.snapshot_class(self.f.repo, self.f.head)
        self.rejected(lambda: r.narrow_source_scope(snapshot))
        self.assertEqual(self.f.calls, [])
    def test_m4_not_accepted_rejected_before_source_or_qa(self):
        path = 'data/editorial/gate.json'
        gate = r.js(self.f.initial[path]); gate['editorial_decisions']['pilot_translation_approved'] = False
        self.f.initial[path] = r.json_bytes(gate)
        self.rejected(self.f.prepare)
        self.assertEqual(self.f.calls, [])
    def test_invalid_new_chain_cannot_authorize_qa(self):
        # Same three outputs but C input does not bind P's exact output hash.
        actual = r.narrow_receipt_rows
        def invalid(pipeline):
            rows = actual(pipeline); rows[1]['input_sha256'] = '0' * 64
            return rows
        with patch.object(r, 'narrow_receipt_rows', invalid), patch.object(p, 'validate_translation_units') as qa:
            self.rejected(self.f.prepare)
            self.assertEqual(qa.call_count, 0)
    def test_unaccepted_qa_does_not_install(self):
        with patch.object(p, 'validate_translation_units', return_value={'valid': False}), \
             patch.object(p, '_install_with_evidence_handoff') as install:
            self.rejected(self.f.prepare)
            install.assert_not_called()
        self.assertTrue(all((self.f.repo / path).read_bytes() == raw for path, raw in self.f.initial.items()))
    def test_outside_en_mutation_rejected(self):
        candidate = copy.deepcopy(self.f.final); candidate[-1]['segments'][0]['notes'] = 'unapproved'
        snap = self.f.snapshot_class(self.f.repo, self.f.head)
        plan, patches = combined.prepare_combined_adjudication(snap, r.ROLE_PATHS[2], self.f.index, self.f.index_sha)
        self.rejected(lambda: r.census(self.f.docs, candidate, plan['changes'], patches))
    def test_real_approved_validator_requires_authority(self):
        snap = self.f.snapshot_class(self.f.repo, self.f.head)
        selected = source.read(snap, self.f.index, self.f.index_sha, ['SU-000874'])
        corpus = p.Corpus([], [p.SourceUnit(**x) for x in selected['units']],
                          [p.Paragraph(**x) for x in selected['paragraphs']], [], {})
        folder = pathlib.Path(self.temp.name) / 'direct-qa'; folder.mkdir()
        (folder / 'SU-000874.json').write_bytes(r.json_bytes(self.f.final[-1]))
        status = folder / 'status.tsv'
        row = dict(zip(r.STATUS_HEADER, ['SU-000874', 'V07', '874', 'approved', 'F' * 64, '', ''], strict=True))
        status.write_text(p._tsv_rows_text(r.STATUS_HEADER, [row]))
        report = p.validate_translation_units(corpus, translation_dir=folder, status_path=status,
            pilot_entry_authorized=False, formal_entry_authorized=False, validation_only=True)
        self.assertFalse(report['valid']); self.assertTrue(any('before M4' in e for e in report['errors']))
    def test_prepare_apply_one_real_qa_and_only_affected_source(self):
        with patch.object(p, 'validate_translation_units', wraps=p.validate_translation_units) as qa:
            self.f.prepare(); self.assertEqual(qa.call_count, 1)
            self.assertTrue(qa.call_args.kwargs['formal_entry_authorized'])
            self.f.apply(); self.assertEqual(qa.call_count, 1)
        self.assertEqual(set(tuple(x) for x in self.f.calls), {('SU-000874',)})
        self.assertEqual(len(self.f.calls), 4)
        changed = {path for path, raw in self.f.initial.items() if (self.f.repo / path).read_bytes() != raw}
        self.assertEqual(changed, r.ALLOW)
        self.assertTrue(all(d['status'] == 'approved' for d in self.f.final))
        self.assertEqual((self.f.repo / r.STATUS).read_bytes(), self.f.initial[r.STATUS])
        rows = p._read_exact_tsv_rows(self.f.repo / r.REGISTRY, p.TASK_RECEIPT_HEADER, label='synthetic installed')
        self.assertEqual([x['status'] for x in rows if x['receipt_id'] in r.NARROW_OLD_IDS], ['superseded'] * 3)
    def test_failed_install_rolls_back_real_writer(self):
        self.f.prepare()
        actual = p._install_with_evidence_handoff
        def fail_after(payloads, *, verify, handoff):
            def rejected_verify():
                verify()
                raise RuntimeError('synthetic post-install failure')
            return actual(payloads, verify=rejected_verify, handoff=handoff)
        with patch.object(p, '_install_with_evidence_handoff', fail_after): self.rejected(self.f.apply)
        self.assertTrue(all((self.f.repo / path).read_bytes() == raw for path, raw in self.f.initial.items()))
    def test_staged_payload_drift_rejected_without_repeat_qa(self):
        self.f.prepare()
        (self.f.out / 'payloads' / self.f.paths[-1]).write_bytes(b'{}\n')
        with patch.object(p, 'validate_translation_units', side_effect=AssertionError('repeat QA forbidden')):
            self.rejected(self.f.apply)
    def test_default_functions_ast_unchanged(self):
        baseline = json.loads(options.baseline.read_text())
        text = RECEIVER.read_text()
        functions = {node.name: {'source_sha256': r.sha(ast.get_source_segment(text, node).encode()),
            'ast_sha256': r.sha(ast.dump(node, include_attributes=False).encode())}
            for node in ast.parse(text).body if isinstance(node, ast.FunctionDef)}
        self.assertEqual(baseline['functions'], {name: functions[name] for name in baseline['functions']})
        self.assertEqual(baseline['unchanged_prefix_sha256'], r.sha(text[:text.index('# This explicit branch')].encode()))



def main():
    # Alignment fixture is created last so no accidental real status reads occur.
    original_init = Fixture.__init__
    def init(self, root):
        original_init(self, root)
        rows = [dict(zip(r.STATUS_HEADER, [unit, 'V07', str(int(unit[3:])), 'approved', 'F' * 64, '', ''], strict=True))
                for unit in self.units]
        self.write(r.STATUS, p._tsv_rows_text(r.STATUS_HEADER, rows).encode())
        self.initial[r.STATUS] = self.prior[r.STATUS] = self.raw[r.STATUS]
    Fixture.__init__ = init
    unittest.main(verbosity=2)


if __name__ == '__main__': main()
