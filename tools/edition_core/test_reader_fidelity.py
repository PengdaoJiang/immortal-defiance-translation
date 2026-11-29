"""Synthetic differential consumer tests. Not real-book literary acceptance."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from common import enc
from edition_outlet import EditionOutlet
from read_edition import InstalledReader
from session import Session, Artifact
from reference_reader import read_master_chapter as legacy
from reference_reader.master_note_text import note_digest
from reference_reader.translation_presentation import en_hash
import test_system_store as fixtures


class ReaderFidelityTests(unittest.TestCase):
    def setUp(self):
        self.f=fixtures.SystemTests();self.f.setUp()
        self.root=Path(self.f.t.name);self.out=EditionOutlet.create(self.root/'outlet')
        self.rows=copy.deepcopy(self.f.rows)
        self.rows.extend([
            dict(kind='chapter-heading',target_segment_id='SU-000002-H',source_ids=['SU-000002'],zh_critical=['第二章'],en='Chapter 2'),
            dict(kind='paragraph',target_segment_id='SU-000002-T0001',source_ids=['second.a'],zh_critical=['一'],en='The revelation came.'),
            dict(kind='paragraph',target_segment_id='SU-000002-T0002',source_ids=['second.b'],zh_critical=['二'],en='The next event.'),
            dict(kind='chapter-heading',target_segment_id='SU-000003-H',source_ids=['SU-000003'],zh_critical=['第三章'],en='Chapter 3'),
            dict(kind='paragraph',target_segment_id='SU-000003-T0001',source_ids=['third.a'],zh_critical=['终'],en='The unrelated ending.')])
        self.origin=self.rows[3];self.release=self.rows[6]
        self.original='  原注：é与e\u0301，😀\r\n第二行\n尾行  '
        self.note={'paragraphs':['First disclosure <&>.','Second explanatory paragraph.']}
        self.digest=note_digest(self.note)
        self.orig_digest=hashlib.sha256(self.original.encode()).hexdigest()
        self.origin['reader_note_refs']=[dict(after_target_id=self.release['target_segment_id'],after_source_ids=self.release['source_ids'],reader_sha256=self.digest,original_sha256=self.orig_digest)]
        self.release['released_reader_notes']=[dict(origins=[dict(target_id=self.origin['target_segment_id'],source_ids=self.origin['source_ids'],original_sha256=self.orig_digest)],text=self.note,reader_sha256=self.digest,originals={self.orig_digest:self.original})]

    def tearDown(self):self.f.tearDown()

    def install(self):
        # Deliberately construct synthetic archive members, including malformed
        # cases. This does NOT bypass a production Core importer/acceptance gate.
        session=Session(self.f.e,True)
        session._rows={r['target_segment_id']:r for r in self.rows}
        session._plain=self.f.e.adapter.plain(self.rows,{'SU-000001':'V01','SU-000002':'V01','SU-000003':'V01'})
        d=session.install_isolated(self.out,expected_edition=None)
        return InstalledReader(self.out.root/'CURRENT.edition.zip',inspect_draft=True),session,d

    def legacy_lines(self):return (enc(r) for r in self.rows)

    def test_deferred_release_and_spoiler_boundary_differential(self):
        with self.install()[0] as reader:
            before=reader.render(chapter='SU-000001').decode()
            self.assertNotIn('First disclosure',before)
            self.assertNotIn(self.original,before)
            self.assertIn('Optional early lookup (spoilers)',before)
            self.assertIn('--lookup-note '+self.origin['target_segment_id'],before)
            after=reader.render(chapter='SU-000002').decode()
            self.assertGreater(after.index('First disclosure'),after.index('The revelation came.'))
            self.assertLess(after.index('First disclosure'),after.index('The next event.'))
            self.assertIn('Read the original note',after)
            for unit,actual in [('SU-000001',before),('SU-000002',after)]:
                expected=legacy.render_master_chapter(self.legacy_lines(),unit).decode()
                self.assertTrue(actual.endswith(expected.split('<body>',1)[1]))
            early=reader.render(lookup_note=self.origin['target_segment_id'],note_sha256=self.digest).decode()
            self.assertIn('Deliberate reader-note lookup (spoilers)',early)
            self.assertIn('First disclosure &lt;&amp;&gt;.',early)
            self.assertNotIn('原注',early)
            self.assertEqual(set(reader._unit_cache),{'SU-000001','SU-000002'})

    def test_exact_original_bytes_unicode_whitespace_and_line_endings(self):
        with self.install()[0] as reader:
            result=reader.render(lookup_original=self.origin['target_segment_id'],note_sha256=self.digest)
            self.assertEqual(result,self.original.encode('utf-8'))
            self.assertEqual(result,legacy.lookup_master_original(self.legacy_lines(),self.origin['target_segment_id'],self.digest))
            self.assertNotIn(b'UNACCEPTED',result)

    def test_wrong_reciprocal_origin_source_is_rejected(self):
        self.release['released_reader_notes'][0]['origins'][0]['source_ids']=['wrong-source']
        with self.install()[0] as reader:
            with self.assertRaisesRegex(ValueError,'missing or mismatched lookup release'):
                reader.render(lookup_original=self.origin['target_segment_id'],note_sha256=self.digest)

    def test_wrong_release_source_binding_is_rejected(self):
        self.origin['reader_note_refs'][0]['after_source_ids']=['wrong-release-source']
        with self.install()[0] as reader:
            with self.assertRaisesRegex(ValueError,'lookup release source mismatch'):
                reader.render(lookup_note=self.origin['target_segment_id'],note_sha256=self.digest)

    def test_changed_original_bytes_with_old_hash_rejected(self):
        self.release['released_reader_notes'][0]['originals'][self.orig_digest]+='changed'
        with self.install()[0] as reader:
            with self.assertRaisesRegex(ValueError,'invalid released original bytes or hash'):
                reader.render(lookup_original=self.origin['target_segment_id'],note_sha256=self.digest)

    def test_multiple_originals_require_explicit_selection(self):
        other='Another original';other_note='Another disclosure';digest=note_digest(other_note);original_sha=hashlib.sha256(other.encode()).hexdigest()
        self.origin['reader_note_refs'].append(dict(after_target_id=self.release['target_segment_id'],after_source_ids=self.release['source_ids'],reader_sha256=digest,original_sha256=original_sha))
        self.release['released_reader_notes'].append(dict(origins=[dict(target_id=self.origin['target_segment_id'],source_ids=self.origin['source_ids'],original_sha256=original_sha)],text=other_note,reader_sha256=digest,originals={original_sha:other}))
        with self.install()[0] as reader:
            with self.assertRaisesRegex(ValueError,'several notes'):
                reader.render(lookup_original=self.origin['target_segment_id'])
            self.assertEqual(reader.render(lookup_original=self.origin['target_segment_id'],note_sha256=digest),other.encode())

    def test_hidden_origin_marker_does_not_leak_disclosure(self):
        self.origin['reader_note_refs'][0]['origin_marker']=False
        with self.install()[0] as reader:
            html=reader.render(chapter='SU-000001')
            self.assertNotIn(b'First disclosure',html)
            self.assertNotIn(b'Optional early lookup',html)
            self.assertNotIn(b'Reader note follows',html)
            self.assertIn(b'First disclosure',reader.render(lookup_note=self.origin['target_segment_id'],note_sha256=self.digest))

    def test_chapter_end_note_after_last_paragraph_and_explicit_early_lookup(self):
        note='Only at the chapter end <&>.'
        self.origin['chapter_end_reader_notes']=[note]
        with self.install()[0] as reader:
            html=reader.render(chapter='SU-000001').decode()
            self.assertGreater(html.index('Only at the chapter end'),html.index('Seal the gate.'))
            self.assertGreater(html.index('Only at the chapter end'),html.index('<h2>Chapter notes</h2>'))
            self.assertEqual(html.count('Only at the chapter end'),1)
            self.assertIn('Optional early lookup (spoilers)',html)
            early=reader.render(lookup_note=self.origin['target_segment_id'],note_sha256=note_digest(note))
            self.assertIn(b'normally at chapter end',early)
            self.assertIn(b'Only at the chapter end &lt;&amp;&gt;.',early)
            self.assertEqual(set(reader._unit_cache),{'SU-000001'})

    def test_style_preserves_plain_en_unicode_and_escaped_markup(self):
        row=self.rows[4];row['en']='é <title> & e\u0301 stays.';text='<title>';start=row['en'].index(text)
        row['presentation']=dict(contract='segment-presentation/v1',en_sha256=en_hash(row['en']),spans=[dict(start=start,end=start+len(text),text=text,style='italic')])
        with self.install()[0] as reader:
            html=reader.render(chapter='SU-000001')
            self.assertIn(b'<i data-start="2" data-end="9">&lt;title&gt;</i>',html)
            self.assertNotIn(b'<title> &',html)
            self.assertIn(row['en'].encode(),reader.member('UNACCEPTED/master.en.txt'))
            self.assertIn('e\u0301 stays.'.encode(),html)

    def test_stale_presentation_binding_rejected(self):
        row=self.rows[4];row['presentation']=dict(contract='segment-presentation/v1',en_sha256='0'*64,spans=[dict(start=0,end=4,text='Seal',style='italic')])
        with self.install()[0] as reader:
            with self.assertRaisesRegex(ValueError,'presentation en hash mismatch'):
                reader.render(chapter='SU-000001')

    def test_explicit_note_selection_avoids_unrelated_release_chapter(self):
        other='Other original';text='Other disclosure';digest=note_digest(text);original_sha=note_digest(other)
        release=self.rows[9]
        self.origin['reader_note_refs'].append(dict(after_target_id=release['target_segment_id'],after_source_ids=release['source_ids'],reader_sha256=digest,original_sha256=original_sha))
        release['released_reader_notes']=[dict(origins=[dict(target_id=self.origin['target_segment_id'],source_ids=self.origin['source_ids'],original_sha256=original_sha)],text=text,reader_sha256=digest,originals={original_sha:other})]
        with self.install()[0] as reader:
            self.assertEqual(reader.render(lookup_original=self.origin['target_segment_id'],note_sha256=self.digest),self.original.encode())
            self.assertEqual(set(reader._unit_cache),{'SU-000001','SU-000002'})
