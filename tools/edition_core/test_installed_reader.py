import copy
import hashlib
import json
import shutil
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path
import test_system_store as fixtures
from edition_outlet import EditionOutlet
from read_edition import InstalledReader
from session import Session
from common import Conflict, Pending, enc, view_identity


class InstalledReaderTests(unittest.TestCase):
    def setUp(self):
        self.f=fixtures.SystemTests();self.f.setUp()
        self.root=Path(self.f.t.name)
        self.out=EditionOutlet.create(self.root/'outlet')
        self.old=Session(self.f.e,True).install_isolated(self.out,expected_edition=None)
        self.archive=self.out.root/'CURRENT.edition.zip'
        self.checkpoint=self.root/'before.zip'
        shutil.copyfile(self.archive,self.checkpoint)

    def tearDown(self):self.f.tearDown()

    def change(self):
        self.f.e.publish(self.f.e.prepare(self.f.plan()))
        return Session(self.f.e,True).install_isolated(self.out,expected_edition=self.old['edition_id'])

    def test_requires_explicit_draft_and_exact_edition(self):
        with self.assertRaises(Pending):InstalledReader(self.archive)
        with self.assertRaises(Conflict):InstalledReader(self.archive,inspect_draft=True,expected_edition='wrong')
        with InstalledReader(self.archive,inspect_draft=True) as reader:
            d=reader.descriptor;d['edition_id']='changed'
            self.assertEqual(reader.descriptor['edition_id'],self.old['edition_id'])
            html=reader.render(chapter='SU-000001')
            self.assertIn(b'INHERITED FROZEN ORIGINAL',html)
            self.assertIn(b'The Seal fell.',html)

    def test_consumes_new_edition_without_source_store_or_repo(self):
        self.change()
        shutil.rmtree(self.f.e.root)
        with InstalledReader(self.archive,inspect_draft=True) as reader:
            self.assertIn(b'The Sigil fell.',reader.render(chapter='SU-000001'))
            self.assertIn(b'UNACCEPTED DRAFT',reader.render(metadata=True))
            self.assertIn(b'Sigil',reader.member('UNACCEPTED/master.en.txt'))
            self.assertIn(b'Sigil',reader.member('UNACCEPTED/dictionary/terms.tsv'))
            with self.assertRaises(Conflict):reader.member('../terms.tsv')

    def test_rollback_cas_and_restores_old_consumer(self):
        newer=self.change()
        with self.assertRaises(Conflict):self.out.restore_archive(self.checkpoint,expected_edition=self.old['edition_id'])
        self.assertEqual(self.out.descriptor()['edition_id'],newer['edition_id'])
        d=self.out.restore_archive(self.checkpoint,expected_edition=newer['edition_id'])
        self.assertEqual(d['edition_id'],self.old['edition_id'])
        with InstalledReader(self.archive,inspect_draft=True) as reader:
            self.assertIn(b'The Seal fell.',reader.render(chapter='SU-000001'))
            self.assertNotIn(b'The Sigil fell.',reader.render(chapter='SU-000001'))

    def test_reader_pins_generation_or_windows_refuses_writer(self):
        with InstalledReader(self.archive,inspect_draft=True) as reader:
            try:
                newer=self.change()
            except Conflict:
                # Windows sharing may refuse replace while a reader is open.
                self.assertEqual(self.out.descriptor()['edition_id'],self.old['edition_id'])
            self.assertIn(b'The Seal fell.',reader.render(chapter='SU-000001'))
            self.assertNotIn(b'Sigil',reader.member('UNACCEPTED/dictionary/terms.tsv'))
        self.out.recover()

    def test_restore_failure_points_and_budget(self):
        new=self.change()
        with self.assertRaises(Pending):self.out.restore_archive(self.checkpoint,expected_edition=new['edition_id'],max_archive_bytes=1)
        self.assertEqual(self.out.descriptor()['edition_id'],new['edition_id']);self.out.recover()
        with self.assertRaises(RuntimeError):self.out.restore_archive(self.checkpoint,expected_edition=new['edition_id'],failpoint='before')
        self.assertEqual(self.out.descriptor()['edition_id'],new['edition_id']);self.out.recover()
        with self.assertRaises(RuntimeError):self.out.restore_archive(self.checkpoint,expected_edition=new['edition_id'],failpoint='after')
        self.assertEqual(self.out.descriptor()['edition_id'],self.old['edition_id'])
        self.assertEqual(self.out.recover()['discarded_uncommitted_stage_bytes'],0)

    def test_corrupt_checkpoint_cannot_replace_current(self):
        with zipfile.ZipFile(self.checkpoint) as z:files={n:z.read(n) for n in z.namelist()}
        files['UNACCEPTED/master.en.txt']+=b'corrupt'
        with zipfile.ZipFile(self.checkpoint,'w') as z:
            for n,b in files.items():z.writestr(n,b)
        with self.assertRaises(Conflict):self.out.restore_archive(self.checkpoint,expected_edition=self.old['edition_id'])
        self.assertEqual(self.out.descriptor()['edition_id'],self.old['edition_id'])
        self.out.recover()

    def test_requested_bilingual_chunk_corruption_detected(self):
        with zipfile.ZipFile(self.archive) as z:files={n:z.read(n) for n in z.namelist()}
        files['UNACCEPTED/master.bilingual.jsonl']=files['UNACCEPTED/master.bilingual.jsonl'].replace(b'The Seal fell.',b'The Fake fell.')
        with zipfile.ZipFile(self.archive,'w') as z:
            for n,b in files.items():z.writestr(n,b)
        with InstalledReader(self.archive,inspect_draft=True) as r:
            with self.assertRaises((Conflict,ValueError)):r.render(chapter='SU-000001')

    def test_cli_does_not_overwrite_and_denies_unmarked_read(self):
        cmd=[sys.executable,'-B',str(Path(__file__).with_name('read_edition.py')),str(self.archive),'--chapter','SU-000001']
        p=subprocess.run(cmd,capture_output=True);self.assertEqual(p.returncode,2);self.assertEqual(p.stdout,b'')
        path=self.root/'existing.html';path.write_bytes(b'KEEP')
        p=subprocess.run(cmd+['--inspect-draft','--output',str(path)],capture_output=True)
        self.assertEqual(p.returncode,2);self.assertEqual(path.read_bytes(),b'KEEP')
        p=subprocess.run(cmd+['--inspect-draft'],capture_output=True)
        self.assertEqual(p.returncode,0,p.stderr);self.assertIn(b'The Seal fell.',p.stdout)
        self.assertIn(self.old['edition_id'].encode(),p.stderr)

    def test_reciprocal_original_note_lookup(self):
        rows=copy.deepcopy(self.f.rows);origin,release=rows[3:5]
        note='Visible note.';original='Exact 原注\nline two.'
        note_sha=hashlib.sha256(note.encode()).hexdigest();original_sha=hashlib.sha256(original.encode()).hexdigest()
        origin['reader_note_refs']=[dict(after_target_id=release['target_segment_id'],after_source_ids=release['source_ids'],reader_sha256=note_sha,original_sha256=original_sha)]
        release['released_reader_notes']=[dict(origins=[dict(target_id=origin['target_segment_id'],source_ids=origin['source_ids'],original_sha256=original_sha)],text=note,reader_sha256=note_sha,originals={original_sha:original})]
        h=self.f.e.snapshot()[0];h['base']=self.f.e._put('base',b''.join((enc(r)+'\n').encode() for r in rows));h['dependencies']=self.f.e._put('deps',enc(self.f.e.graph(rows)).encode());h['status']['view_identity']=view_identity(h)
        (self.f.e.root/'CURRENT').write_bytes(enc(h).encode())
        Session(self.f.e,True).install_isolated(self.out,expected_edition=self.old['edition_id'])
        with InstalledReader(self.archive,inspect_draft=True) as r:
            self.assertEqual(r.render(lookup_original=origin['target_segment_id'],note_sha256=note_sha),original.encode())
            self.assertIn(note.encode(),r.render(lookup_note=origin['target_segment_id'],note_sha256=note_sha))
            with self.assertRaises(ValueError):r.render(lookup_original=origin['target_segment_id'],note_sha256='0'*64)

    def test_no_full_member_read_for_chapter_and_cache_reused(self):
        from unittest.mock import patch
        with InstalledReader(self.archive,inspect_draft=True) as reader:
            with patch.object(reader,'_lines',side_effect=AssertionError('full scan forbidden')):
                first=reader.render(chapter='SU-000001')
                with patch.object(reader._zip,'open',side_effect=AssertionError('second read forbidden')):
                    self.assertEqual(reader.render(chapter='SU-000001'),first)
            self.assertEqual(set(reader._unit_cache),{'SU-000001'})

    def test_wrong_baseline_checkpoint_refused(self):
        with zipfile.ZipFile(self.checkpoint) as z:files={n:z.read(n) for n in z.namelist()}
        descriptor=json.loads(files['EDITION.json'])
        descriptor['source_view']['baseline_object_identity']='another-book'
        files['EDITION.json']=json.dumps(descriptor).encode()
        with zipfile.ZipFile(self.checkpoint,'w') as z:
            for n,b in files.items():z.writestr(n,b)
        with self.assertRaises(Conflict):self.out.restore_archive(self.checkpoint,expected_edition=self.old['edition_id'])
        self.assertEqual(self.out.descriptor()['edition_id'],self.old['edition_id'])
        self.out.recover()
