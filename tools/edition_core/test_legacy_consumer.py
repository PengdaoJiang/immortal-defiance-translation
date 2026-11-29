import hashlib
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import test_system_store as fixtures
from candidate_links import export_links
from edition_outlet import EditionOutlet
from read_edition import InstalledReader
from session import Session
from common import Conflict, Pending

ROOT = Path(__file__).resolve().parent

class LegacyConsumerTests(unittest.TestCase):
    def setUp(self):
        self.f = fixtures.SystemTests(); self.f.setUp()
        self.root = Path(self.f.t.name)
        self.out = EditionOutlet.create(self.root / 'outlet')
        self.old = Session(self.f.e, True).install_isolated(self.out, expected_edition=None)
        self.archive = self.out.root / 'CURRENT.edition.zip'
        self.legacy = self.root / 'frozen.jsonl'
        self.legacy.write_bytes(b''.join(Session(self.f.e, True).unsafe_raw_bilingual_lines()))

    def tearDown(self): self.f.tearDown()

    def cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / 'legacy_consumer.py'), *map(str,args)], capture_output=True)

    def test_old_cli_matches_canonical_bytes(self):
        for flags in (['--unit','SU-000001'], ['--metadata']):
            canonical = subprocess.run([sys.executable, str(ROOT/'reference_reader/read_master_chapter.py'), str(self.legacy), *flags], capture_output=True)
            bridge = self.cli(self.legacy, *flags)
            self.assertEqual(canonical.returncode, 0, canonical.stderr)
            self.assertEqual(bridge.returncode, 0, bridge.stderr)
            self.assertEqual(bridge.stdout, canonical.stdout)

    def test_candidate_cli_and_no_implicit_fallback(self):
        args = ['--edition', self.archive, '--unit','SU-000001']
        for extra in ([], ['--inspect-draft'], ['--expected-edition',self.old['edition_id']]):
            self.assertNotEqual(self.cli(*args,*extra).returncode, 0)
        result = self.cli(*args,'--inspect-draft','--expected-edition',self.old['edition_id'])
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn(b'UNACCEPTED INSTALLED EDITION',result.stdout)
        self.assertNotEqual(self.cli(self.legacy,*args,'--inspect-draft','--expected-edition',self.old['edition_id']).returncode,0)
        self.assertNotEqual(self.cli(self.legacy,'--unit','SU-000001','--inspect-draft').returncode,0)
        self.assertNotEqual(self.cli(*args,'--inspect-draft','--expected-edition','wrong').returncode,0)

    def export(self, target):
        return export_links(self.archive,target,inspect_draft=True,expected_edition=self.old['edition_id'])

    def test_links_self_contained_after_archive_removed_and_moved(self):
        target = self.root/'candidate'; manifest = self.export(target)
        moved = self.root/'搬迁 space'; target.rename(moved)
        shutil.rmtree(self.out.root); shutil.rmtree(self.f.e.root)
        for name, meta in manifest['files'].items():
            data=(moved/name).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(),meta['sha256'])
        result=subprocess.run([sys.executable,str(moved/'snapshot_reader.py'),'--unit','SU-000001'],capture_output=True,cwd=self.root)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn(b'UNACCEPTED candidate snapshot',result.stdout)
        self.assertIn(b'The Seal fell.',result.stdout)
        self.assertFalse((moved/'INCOMPLETE.txt').exists())
        self.assertTrue((moved/'READY.json').exists())
        self.assertIn('UNACCEPTED/master.en.txt',(moved/'index.html').read_text())

    def test_export_refuses_existing_and_status_or_identity_missing(self):
        target=self.root/'candidate'; target.mkdir(); sentinel=target/'keep';sentinel.write_bytes(b'keep')
        with self.assertRaises(FileExistsError):self.export(target)
        self.assertEqual(sentinel.read_bytes(),b'keep')
        with self.assertRaises(Pending):export_links(self.archive,self.root/'none',expected_edition=self.old['edition_id'])
        with self.assertRaises(Conflict):export_links(self.archive,self.root/'none',inspect_draft=True)
        self.assertFalse((self.root/'none').exists())

    def test_failure_does_not_publish_links(self):
        original=InstalledReader.member
        def broken(reader,name):
            if name.endswith('bilingual.jsonl'):raise Conflict('injected failure')
            return original(reader,name)
        target=self.root/'partial'
        with patch.object(InstalledReader,'member',broken), self.assertRaises(Conflict):self.export(target)
        self.assertTrue((target/'INCOMPLETE.txt').exists())
        self.assertFalse((target/'index.html').exists());self.assertFalse((target/'READY.json').exists())

    def test_snapshot_changed_jsonl_and_existing_output_refused(self):
        target=self.root/'candidate';self.export(target)
        output=self.root/'old.html'; output.write_bytes(b'keep')
        cmd=[sys.executable,str(target/'snapshot_reader.py'),'--unit','SU-000001']
        result=subprocess.run(cmd+['--output',str(output)],capture_output=True)
        self.assertNotEqual(result.returncode,0);self.assertEqual(output.read_bytes(),b'keep')
        path=target/'UNACCEPTED/master.bilingual.jsonl'
        path.write_bytes(path.read_bytes().replace(b'The Seal fell.',b'The FAKE fell.'))
        result=subprocess.run(cmd,capture_output=True)
        self.assertNotEqual(result.returncode,0);self.assertEqual(result.stdout,b'')

    def test_rollback_restores_bridge_but_keeps_frozen_snapshot(self):
        checkpoint=self.root/'before.zip';shutil.copyfile(self.archive,checkpoint)
        frozen=self.legacy.read_bytes()
        self.f.e.publish(self.f.e.prepare(self.f.plan()))
        new=Session(self.f.e,True).install_isolated(self.out,expected_edition=self.old['edition_id'])
        target=self.root/'new-candidate'
        export_links(self.archive,target,inspect_draft=True,expected_edition=new['edition_id'])
        self.out.restore_archive(checkpoint,expected_edition=new['edition_id'])
        result=self.cli('--edition',self.archive,'--inspect-draft','--expected-edition',self.old['edition_id'],'--unit','SU-000001')
        self.assertEqual(result.returncode,0,result.stderr);self.assertIn(b'The Seal fell.',result.stdout)
        self.assertIn(b'The Sigil fell.',(target/'UNACCEPTED/master.en.txt').read_bytes())
        self.assertEqual(self.legacy.read_bytes(),frozen)

class SnapshotNoteTests(unittest.TestCase):
    def test_moved_snapshot_exact_original_and_spoiler_navigation(self):
        import os
        from test_reader_fidelity import ReaderFidelityTests
        f=ReaderFidelityTests();f.setUp()
        try:
            reader,session,descriptor=f.install();reader.__exit__()
            target=f.root/'snapshot'
            export_links(f.out.root/'CURRENT.edition.zip',target,inspect_draft=True,expected_edition=descriptor['edition_id'])
            english=(target/'UNACCEPTED/master.en.txt').read_text()
            self.assertNotIn('scripts/read_master_chapter.py',english)
            self.assertIn('python snapshot_reader.py --lookup-original',english)
            moved=f.root/'新 路径';target.rename(moved)
            shutil.rmtree(f.out.root);shutil.rmtree(f.f.e.root)
            env=os.environ.copy();env.pop('PYTHONPATH',None)
            cmd=[sys.executable,str(moved/'snapshot_reader.py')]
            original=subprocess.run(cmd+['--lookup-original',f.origin['target_segment_id'],'--note-sha256',f.digest],capture_output=True,cwd=moved,env=env)
            self.assertEqual(original.returncode,0,original.stderr)
            self.assertEqual(original.stdout,f.original.encode('utf-8'))
            self.assertIn(b'UNACCEPTED',original.stderr)
            before=subprocess.run(cmd+['--unit','SU-000001'],capture_output=True,env=env)
            self.assertEqual(before.returncode,0,before.stderr)
            self.assertNotIn(b'First disclosure',before.stdout)
            after=subprocess.run(cmd+['--unit','SU-000002'],capture_output=True,env=env)
            self.assertEqual(after.returncode,0,after.stderr)
            self.assertIn(b'First disclosure',after.stdout)
        finally:f.tearDown()

class MigrationHarnessTests(unittest.TestCase):
    def test_real_entrypoint_harness_with_synthetic_fixture(self):
        from test_reader_fidelity import ReaderFidelityTests
        from common import enc
        from migration_replay import verify_entrypoints
        f=ReaderFidelityTests();f.setUp()
        try:
            reader,session,descriptor=f.install();reader.__exit__()
            legacy=f.root/'formal-fixture.jsonl'
            legacy.write_text(''.join(enc(row)+'\n' for row in f.rows),encoding='utf-8')
            before=legacy.read_bytes()
            result=verify_entrypoints(f.out.root/'CURRENT.edition.zip',f.root/'snapshot',
                edition_id=descriptor['edition_id'],unit='SU-000001',origin=f.origin['target_segment_id'],
                note_sha256=f.digest,legacy_jsonl=legacy,legacy_script=ROOT/'reference_reader/read_master_chapter.py')
            self.assertEqual(len(result['legacy_cli_views']),4)
            self.assertTrue(result['candidate_cli_views_match'])
            self.assertTrue(result['snapshot_cli_views_match'])
            self.assertFalse(result['formal_switch_performed'])
            self.assertEqual(legacy.read_bytes(),before)
            with self.assertRaises(FileExistsError):
                verify_entrypoints(f.out.root/'CURRENT.edition.zip',f.root/'snapshot',edition_id=descriptor['edition_id'],unit='SU-000001',origin=f.origin['target_segment_id'],note_sha256=f.digest,legacy_jsonl=legacy,legacy_script=ROOT/'reference_reader/read_master_chapter.py')
        finally:f.tearDown()

class ReplayLocationSafetyTests(unittest.TestCase):
    def test_report_and_temp_roots_inside_repository_are_refused(self):
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); repo=root/'repo';repo.mkdir()
            cmd=[sys.executable,'-B',str(ROOT/'run_consumer_replay.py'),'--repo',str(repo),'--legacy-entry-replay']
            output=subprocess.run(cmd+['--report',str(repo/'report.json')],capture_output=True)
            self.assertNotEqual(output.returncode,0)
            self.assertIn(b'report must be outside',output.stderr)
            env=os.environ.copy()
            for key in ('TMPDIR','TMP','TEMP'): env[key]=str(repo)
            output=subprocess.run(cmd+['--report',str(root/'report.json')],capture_output=True,env=env)
            self.assertNotEqual(output.returncode,0)
            self.assertIn(b'temporary directory must be outside',output.stderr)
            self.assertEqual(list(repo.iterdir()),[])
            self.assertFalse((root/'report.json').exists())
