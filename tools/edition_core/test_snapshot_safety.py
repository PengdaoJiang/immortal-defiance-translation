"""Independent synthetic review regressions; not production migration evidence."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
import test_system_store as fixtures
import candidate_links
from edition_outlet import EditionOutlet
from session import Session


class SnapshotSafetyTests(unittest.TestCase):
    def setUp(self):
        self.f=fixtures.SystemTests();self.f.setUp()
        self.root=Path(self.f.t.name)
        self.out=EditionOutlet.create(self.root/'outlet')
        self.descriptor=Session(self.f.e,True).install_isolated(self.out,expected_edition=None)
        self.archive=self.out.root/'CURRENT.edition.zip'

    def tearDown(self):
        self.f.tearDown()

    def export(self,target):
        return candidate_links.export_links(self.archive,target,inspect_draft=True,
                                            expected_edition=self.descriptor['edition_id'])

    def read(self,target):
        return subprocess.run([sys.executable,'-B',str(target/'snapshot_reader.py'),
                               '--unit','SU-000001'],capture_output=True)

    def test_ready_creation_failure_keeps_incomplete_and_hides_index(self):
        target=self.root/'creation-failure';old_open=Path.open
        def fail_ready(path,*args,**kwargs):
            if path==target/'READY.json':
                raise OSError('injected READY create failure')
            return old_open(path,*args,**kwargs)
        with patch.object(Path,'open',fail_ready),self.assertRaises(OSError):
            self.export(target)
        self.assertTrue((target/'INCOMPLETE.txt').is_file())
        self.assertFalse((target/'index.html').exists())
        self.assertFalse((target/'READY.json').exists())
        result=self.read(target)
        self.assertNotEqual(result.returncode,0)
        self.assertEqual(result.stdout,b'')

    def test_partial_ready_write_keeps_incomplete_and_is_unreadable(self):
        target=self.root/'write-failure';old_dump=json.dump
        def fail_ready(obj,out,*args,**kwargs):
            if Path(out.name)==target/'READY.json':
                out.write('{"edition_id":')
                raise OSError('injected READY write failure')
            return old_dump(obj,out,*args,**kwargs)
        with patch.object(candidate_links.json,'dump',fail_ready),self.assertRaises(OSError):
            self.export(target)
        self.assertTrue((target/'INCOMPLETE.txt').is_file())
        self.assertFalse((target/'index.html').exists())
        result=self.read(target)
        self.assertNotEqual(result.returncode,0)
        self.assertEqual(result.stdout,b'')

    def test_mixed_manifest_and_acceptance_claims_are_rejected(self):
        target=self.root/'snapshot';manifest=self.export(target)
        variants=[]
        altered=copy.deepcopy(manifest)
        altered['archive_descriptor']['edition_id']='a'*32
        variants.append(altered)
        altered=copy.deepcopy(manifest);altered['literarily_accepted']=True
        variants.append(altered)
        altered=copy.deepcopy(manifest);altered['archive_descriptor']['literarily_accepted']=True
        variants.append(altered)
        altered=copy.deepcopy(manifest)
        altered['archive_descriptor']['source_view']['new_literary_acceptance']=True
        variants.append(altered)
        altered=copy.deepcopy(manifest)
        altered['files']['UNACCEPTED/master.bilingual.jsonl']['sha256']='0'*64
        variants.append(altered)
        for index,altered in enumerate(variants):
            with self.subTest(case=index):
                (target/'SNAPSHOT.json').write_text(json.dumps(altered),encoding='utf-8')
                result=self.read(target)
                self.assertNotEqual(result.returncode,0)
                self.assertEqual(result.stdout,b'')
        (target/'SNAPSHOT.json').write_text(json.dumps(manifest),encoding='utf-8')
        result=self.read(target)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_incomplete_marker_blocks_otherwise_valid_snapshot(self):
        target=self.root/'snapshot';self.export(target)
        (target/'INCOMPLETE.txt').write_text('incomplete',encoding='utf-8')
        result=self.read(target)
        self.assertNotEqual(result.returncode,0)
        self.assertEqual(result.stdout,b'')
        self.assertIn(b'incomplete',result.stderr)

    def test_existing_directory_symlink_and_dangling_symlink_refused(self):
        real=self.root/'real';real.mkdir();(real/'keep').write_bytes(b'KEEP')
        links=[(self.root/'linked',real),(self.root/'dangling',self.root/'missing')]
        for link,destination in links:
            try:
                link.symlink_to(destination,target_is_directory=True)
            except (OSError,NotImplementedError) as exc:
                self.skipTest('host cannot create directory symlink: '+str(exc))
            with self.assertRaises(FileExistsError):
                self.export(link)
            self.assertTrue(link.is_symlink())
        self.assertEqual((real/'keep').read_bytes(),b'KEEP')
        self.assertEqual([p.name for p in real.iterdir()],['keep'])
        self.assertFalse((self.root/'missing').exists())

    def test_legacy_bridge_exact_original_and_note_match_canonical(self):
        import test_reader_fidelity
        source=test_reader_fidelity.ReaderFidelityTests();source.setUp()
        try:
            path=self.root/'synthetic-originals.jsonl'
            path.write_text('\n'.join(source.legacy_lines())+'\n',encoding='utf-8')
            code_root=Path(__file__).resolve().parent
            for mode in ('--lookup-original','--lookup-note'):
                flags=[str(path),mode,source.origin['target_segment_id'],
                       '--note-sha256',source.digest]
                canonical=subprocess.run([sys.executable,'-B',str(code_root/'reference_reader/read_master_chapter.py'),*flags],capture_output=True)
                bridge=subprocess.run([sys.executable,'-B',str(code_root/'legacy_consumer.py'),*flags],capture_output=True)
                self.assertEqual(canonical.returncode,0,canonical.stderr)
                self.assertEqual(bridge.returncode,0,bridge.stderr)
                self.assertEqual(bridge.stdout,canonical.stdout)
                if mode=='--lookup-original':
                    self.assertEqual(bridge.stdout,source.original.encode('utf-8'))
                else:
                    self.assertIn(b'First disclosure &lt;&amp;&gt;.',bridge.stdout)
        finally:
            source.tearDown()
