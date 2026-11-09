"""Read-only/synthetic helper tests; no final A invented or installation invoked."""
import contextlib
import copy
import importlib.util
import io
import pathlib
import sys
import types
import unittest
from unittest import mock

HERE=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('receive_v04',HERE/'receive_v04_presentation_20261110.py')
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)

class HelperTests(unittest.TestCase):
    def setUp(self):
        self.before={path:h.b.strict_json((h.REPO/path).read_bytes())for path in h.v.SCOPE}
        selected=h.REPO/'data/editorial/m6/technical-20261106/v04-presentation-20261110/candidate-v2'
        self.plan=h.b.strict_json((selected/'candidate-plan.json').read_bytes())
        self.after={path:h.b.strict_json((selected/'payloads'/path).read_bytes())if (selected/'payloads'/path).exists()else copy.deepcopy(self.before[path])for path in h.v.SCOPE}
    def test_exact_real_candidate_census(self):
        result=h.census(self.before,self.after,self.plan['changes'])
        self.assertEqual(result['en_changes'],13);self.assertEqual(result['scope_paragraphs'],703);self.assertEqual(result['unchanged_en_paragraphs'],690);self.assertEqual(result['italic_runs'],4)
    def test_changes_to_notes_title_status_source_binding_extra_en_or_span_reject(self):
        path=h.v.UNIT_PATH
        mutators=[lambda d:d.update(notes='changed'),lambda d:d.update(chapter_title_en='changed'),lambda d:d.update(status='approved'),lambda d:d['segments'][0].update(en='extra'),lambda d:d['segments'][0].update(notes=''),lambda d:d['segments'][0].update(source_paragraph_ids=['changed']),lambda d:d['segments'][0].update(presentation={}),lambda d:d['segments'][37]['presentation']['spans'].pop()]
        for change in mutators:
            after=copy.deepcopy(self.after);change(after[path])
            with self.subTest(change=change),self.assertRaises(h.b.Rejected):h.census(self.before,after,self.plan['changes'])
    def test_unknown_or_missing_operation_pointer_reject(self):
        for changed in [self.plan['changes'][:-1],self.plan['changes']+[{'path':h.v.UNIT_PATH,'pointer':'/segments/0/en','field_kind':'en'}]]:
            with self.assertRaises(h.b.Rejected):h.census(self.before,self.after,changed)
    def totals(self,units=307,paragraphs=17398,en=391):
        raw=('本轮本地累计%d单元、%d源段已完成独立终裁并写入当前稿（TR-V01为approved，其余已装片为draft），按全书120697源段计落稿覆盖14.41%%；实际%d处en改动、1处完整notes新增。后文。\n'%(units,paragraphs,en)).encode()
        row={'path':h.CONTINUATION,'bytes':len(raw),'sha256':h.b.sha(raw)}
        snapshot=types.SimpleNamespace(commit='1'*40,read=lambda p:raw,verify=lambda r:h.b.need(r==row,'exact synthetic evidence'))
        totals={'format':'v04-reception-totals/v1','base_commit':snapshot.commit,'units':units,'paragraphs':paragraphs,'en_changes':en,'notes_additions':1,'scope_previously_counted':False,'continuation_evidence':row}
        return snapshot,totals,raw
    def test_requested_307_to315_and_17398_to18101_only_candidate_text(self):
        snapshot,totals,raw=self.totals();new,text=h.checked_totals(snapshot,totals,raw)
        self.assertEqual(new,{'units':315,'paragraphs':18101,'en_changes':404,'notes_additions':1});self.assertIn('累计315单元、18101源段',text);self.assertIn('实际404处en改动',text)
    def test_later_V02_V03_totals_are_respected_not_overwritten(self):
        snapshot,totals,raw=self.totals(323,18400,420);new,text=h.checked_totals(snapshot,totals,raw)
        self.assertEqual(new,{'units':331,'paragraphs':19103,'en_changes':433,'notes_additions':1});self.assertIn('累计331单元',text)
    def test_totals_boolean_stale_count_or_counted_scope_reject(self):
        for patch in [{'units':True},{'units':306},{'en_changes':390},{'scope_previously_counted':True},{'base_commit':'0'*40},{'unknown':1}]:
            snapshot,totals,raw=self.totals();totals.update(patch)
            with self.subTest(patch=patch),self.assertRaises(h.b.Rejected):h.checked_totals(snapshot,totals,raw)
    def qa(self):
        source=h.REPO/'data/editorial/m6/technical-20261106/v04-presentation-20261110/QA-v2.json'
        return h.b.strict_json(source.read_bytes())
    def test_actual_703_paragraph_qa_passes_strict_types(self):
        h.validate_qa(self.qa())
    def test_false_is_not_zero_for_empty_english_segments(self):
        qa=self.qa();qa['files'][0]['empty_english_segments']=False
        with self.assertRaises(h.b.Rejected):h.validate_qa(qa)
    def test_all_file_QA_counts_reject_boolean_float_string_and_null(self):
        for key in ('segments','source_paragraphs_covered','source_paragraphs_total','nonempty_english_segments','empty_english_segments'):
            for value in (False,True,0.0,'0',None):
                qa=self.qa();qa['files'][0][key]=value
                with self.subTest(key=key,value=value),self.assertRaises(h.b.Rejected):h.validate_qa(qa)
    def test_top_QA_counts_and_completeness_flags_are_strict(self):
        for key in ('calls','translation_files','candidate_source_anchors_checked','source_selected_bytes','source_index_bytes'):
            for value in (False,True,0.0,'0',None):
                qa=self.qa();qa[key]=value
                with self.subTest(key=key,value=value),self.assertRaises(h.b.Rejected):h.validate_qa(qa)
        for key,value in [('complete_source_coverage',1),('title_translated',1),('nonempty_english_segments',0),('source_paragraphs_covered',0)]:
            qa=self.qa();qa['files'][0][key]=value
            with self.subTest(key=key,value=value),self.assertRaises(h.b.Rejected):h.validate_qa(qa)
        qa=self.qa();qa['status_counts']['draft']=8.0
        with self.assertRaises(h.b.Rejected):h.validate_qa(qa)
    def test_default_check_mode_does_not_call_install(self):
        state={'proof':{},'totals_before':{},'totals_after':{},'plan':{'role_ids':[]}}
        args=types.SimpleNamespace(mode='check',expected_head='1'*40)
        with mock.patch.object(h,'parser',return_value=types.SimpleNamespace(parse_args=lambda:args)),mock.patch.object(h,'preflight',return_value=state),mock.patch.object(h,'install')as install,contextlib.redirect_stdout(io.StringIO())as output:
            h.main();install.assert_not_called();self.assertIn('NO_INSTALL',output.getvalue())
    def test_parser_defaults_check_and_no_git_mutation_program(self):
        args=[]
        for name in ('expected-head','prepared','prepared-sha256','qa-sha256','plan-sha256','final-a-lock','totals','totals-sha256','output','formal-outlet'):args+=['--'+name,'placeholder']
        self.assertEqual(h.parser().parse_args(args).mode,'check')
        text=(HERE/'receive_v04_presentation_20261110.py').read_text()
        for denied in ["git('add'", "git('commit'", "git('update-ref'", "git('hash-object'", "git('update-index'",'prepare_tree(']:self.assertNotIn(denied,text)

if __name__=='__main__':unittest.main(verbosity=2)
