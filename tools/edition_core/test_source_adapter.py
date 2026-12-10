import unittest,tempfile
from pathlib import Path
from source_adapter import SourceBookAdapter
from common import Conflict,Pending
from small_book_adapter import SmallBookAdapter
from session import Session
class SourceCoverageTests(unittest.TestCase):
    def rows(self):return [dict(source_ids=['s1'],zh_critical=['one'])]
    def test_coverage(self):SourceBookAdapter.require_complete_source_coverage(self.rows(),{'s1':'one'})
    def test_missing(self):
        with self.assertRaises(Pending):SourceBookAdapter.require_complete_source_coverage(self.rows(),{'s1':'one','s2':'two'})
    def test_duplicate(self):
        with self.assertRaises(Conflict):SourceBookAdapter.require_complete_source_coverage(self.rows()*2,{'s1':'one'})
    def test_wrong_source(self):
        with self.assertRaises(Conflict):SourceBookAdapter.require_complete_source_coverage(self.rows(),{'s1':'different'})
    def test_alignment_length(self):
        with self.assertRaises(Conflict):SourceBookAdapter.require_complete_source_coverage([dict(source_ids=['s1'],zh_critical=[])],{'s1':'one'})
class SourceBasisTests(unittest.TestCase):
    def test_reuse_matching_basis(self):
        SourceBookAdapter.require_target_basis({'source_unit_id':'u','source_critical_sha256':'abc'},'u','abc')
    def test_reuse_changed_source_requires_decision(self):
        with self.assertRaises(Pending):SourceBookAdapter.require_target_basis({'source_unit_id':'u','source_critical_sha256':'old'},'u','new')
    def test_wrong_unit(self):
        with self.assertRaises(Conflict):SourceBookAdapter.require_target_basis({'source_unit_id':'v','source_critical_sha256':'abc'},'u','abc')
    def test_changed_metadata(self):
        with self.assertRaises(Pending):SourceBookAdapter.require_target_basis({'source_metadata_sha256':'old'},'metadata','new',metadata=True)

class SourceOverlayTests(unittest.TestCase):
    def test_import_and_followup_preserve_source_baseline(self):
        import json,copy
        from core import Core,rowsha
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);book=root/'book';book.mkdir()
            (book/'book.json').write_text(json.dumps(dict(title='Fixture',paragraphs=[dict(id='p1',unit='u',source_id='s1',source='corrected',target='Corrected.') ])),encoding='utf-8')
            (book/'vocabulary.tsv').write_text('id\tsource\ttarget\na\ta\ta\n',encoding='utf-8')
            a=SmallBookAdapter(book)
            a.initial_corrections={'s1':dict(before='raw',after='corrected',baseline='raw',source_line=7,patch_ids=['fixture'])}
            a.source_basis={'main_start':'corrected-source','baseline_sha256':'fixture'}
            e=Core(root/'store',adapter=a);e.import_project()
            s=Session(e,True);self.assertEqual(s.source_overlay()['source_basis'],a.source_basis)
            h,st,b,rows,t,v=e.snapshot();new=copy.deepcopy(rows['p1']);new['zh_critical']=['next']
            e.publish(e.prepare(dict(expected_revision=0,experiment=True,unknowns=['fixture'],decision='fixture',patches=[dict(id='p1',before_sha256=rowsha(rows['p1']),after=new)],source_corrections={'s1':dict(before='corrected',after='next')},reviewed={'p1':rowsha(new)})))
            c=Session(e,True).source_overlay()['corrections']['s1']
            self.assertEqual(c['baseline'],'raw');self.assertEqual(c['after'],'next');self.assertEqual(c['patch_ids'],['fixture'])
# Integration check for scoped loader injection, without any repository writes.
METADATA_TRANSLATION_PATH=Path('metadata.json')
def _fixture_renderer(corpus,*,critical_sha256,translation_snapshot,artifact_dir,preview=False):
    assert artifact_dir == 'translation/en/master'
    return load_json(METADATA_TRANSLATION_PATH)
class RendererBindingTests(unittest.TestCase):
    def adapter(self,basis):
        from types import SimpleNamespace
        a=object.__new__(SourceBookAdapter)
        a.corpus=SimpleNamespace(units=[]);a.critical_sha256='critical'
        a.pipeline=SimpleNamespace(build_expected_master_artifacts=_fixture_renderer,load_json=lambda path:{'source_metadata_sha256':basis},METADATA_TRANSLATION_PATH=METADATA_TRANSLATION_PATH,TRANSLATION_DIR=Path('units'),build_metadata_source=lambda corpus:{'source_metadata_sha256':'current'})
        return a
    def test_renderer_receives_checked_document(self):
        self.assertEqual(self.adapter('current').render_reused_targets(),{'source_metadata_sha256':'current'})
    def test_renderer_rejects_stale_document(self):
        with self.assertRaises(Pending):self.adapter('old').render_reused_targets()
