"""Typed carrier, strict successor and exact plain-text preservation tests."""
import copy
import json
import pathlib
import sys
import tempfile
import types
import unittest
from html.parser import HTMLParser
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from scripts import novel_pipeline as pipeline
from scripts.translation_presentation import CONTRACT, PresentationError, en_hash, render_review, render_segment, validate_presentation
import mainline_bridge as b
import v04_presentation as v


class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.paragraphs = []
        self.in_p = False
        self.in_i = False
        self.runs = []
    def handle_starttag(self, tag, attrs):
        if tag == 'p':
            self.in_p = True
            self.paragraphs.append('')
        if tag == 'i':
            self.in_i = True
            self.runs.append('')
    def handle_endtag(self, tag):
        if tag == 'p': self.in_p = False
        if tag == 'i': self.in_i = False
    def handle_data(self, value):
        if self.in_p: self.paragraphs[-1] += value
        if self.in_i: self.runs[-1] += value


def carrier(text='Title'):
    return {'contract': CONTRACT, 'en_sha256': en_hash(text), 'spans': [{'start': 0, 'end': len(text), 'text': text, 'style': 'italic'}]}


class CarrierTests(unittest.TestCase):
    def test_valid_and_legacy(self):
        self.assertEqual(validate_presentation('Title', carrier())[0]['text'], 'Title')
        self.assertEqual(render_segment({'en': 'plain & <text>'}), 'plain &amp; &lt;text&gt;')
    def test_hashes_and_carrier_types(self):
        for value in [None, [], 'italic', True, {'contract': CONTRACT}, {**carrier(), 'en_sha256': 'A'*64}, {**carrier(), 'en_sha256': '0'*64}, {**carrier(), 'contract': 'next/v2'}, {**carrier(), 'extra': 1}]:
            with self.subTest(value=value), self.assertRaises(PresentationError): validate_presentation('Title', value)
    def test_span_types_bounds_substring_style_and_properties(self):
        cases = [None, {}, [], ['wrong'], [True]]
        base = carrier()['spans'][0]
        cases += [[{**base, **patch}] for patch in [{'start': True}, {'end': False}, {'start': 0.0}, {'end': '5'}, {'start': -1}, {'end': 6}, {'start': 5}, {'end': 0}, {'start': 3, 'end': 2}, {'text': 'title'}, {'text': None}, {'style': 'bold'}, {'style': 1}, {'extra': 1}]]
        cases += [[{key: value for key, value in base.items() if key != 'text'}]]
        for spans in cases:
            with self.subTest(spans=spans), self.assertRaises(PresentationError): validate_presentation('Title', {**carrier(), 'spans': spans})
    def test_overlap_duplicate_and_unsorted(self):
        text = 'abcdef'
        for pairs in [[(0,3),(2,5)],[(0,3),(0,3)],[(3,5),(0,2)]]:
            value = carrier(text); value['spans'] = [{'start': a, 'end': z, 'text': text[a:z], 'style': 'italic'} for a,z in pairs]
            with self.subTest(pairs=pairs), self.assertRaises(PresentationError): validate_presentation(text, value)
    def test_unicode_codepoints_not_bytes_or_utf16(self):
        text = '😀e\u0301中文 title.'
        value = carrier(text); value['spans'] = [{'start':3,'end':5,'text':'中文','style':'italic'}]
        self.assertEqual(validate_presentation(text,value)[0]['text'], '中文')
        with self.assertRaises(PresentationError): validate_presentation(text+'x',value)
        with self.assertRaises(PresentationError): validate_presentation('\ud800',carrier())
    def test_escaping_no_text_or_markup_mutation(self):
        text = ' <script>alert("&")</script> 😀 '
        value = carrier(text)
        html = render_review({'segments':[{'target_segment_id':'a"<','en':text,'presentation':value}]}, ['a"<'], 'a'*64)
        self.assertNotIn(b'<script>', html)
        parser=Parser();parser.feed(html.decode());self.assertEqual(parser.paragraphs,[text]);self.assertEqual(parser.runs,[text])
    def test_exact_four_runs_and_entire_en_preserved(self):
        raw=(pathlib.Path(__file__).resolve().parents[2]/v.UNIT_PATH).read_bytes();doc=b.strict_json(raw)
        new,ops=v.apply_four_spans(doc,b.sha(raw),raw)
        review=render_review(new,v.TARGET_IDS,en_hash('unit'))
        parser=Parser();parser.feed(review.decode())
        self.assertEqual(parser.runs,[text for _,_,runs in v.USES for _,_,text in runs])
        self.assertEqual(parser.paragraphs,[doc['segments'][index]['en'] for index,_,_ in v.USES])
        self.assertEqual(len(ops),2)
        self.assertEqual([segment['en'] for segment in new['segments']], [segment['en'] for segment in doc['segments']])
        self.assertEqual(review,render_review(new,v.TARGET_IDS,en_hash('unit')))
    def test_scoped_operation_rejects_changed_en_bindings_extra_styles(self):
        raw=(pathlib.Path(__file__).resolve().parents[2]/v.UNIT_PATH).read_bytes();doc=b.strict_json(raw)
        with self.assertRaises(b.Rejected): v.apply_four_spans(doc,'0'*64,raw)
        for mutate in [lambda d:d['segments'][37].update(en='changed'),lambda d:d['segments'][37].update(source_paragraph_ids=['wrong']),lambda d:d['segments'][42].update(target_segment_id='wrong'),lambda d:d['segments'][0].update(presentation=carrier())]:
            changed=copy.deepcopy(doc);mutate(changed);other=v.serialize(changed,raw)
            with self.assertRaises(b.Rejected): v.apply_four_spans(changed,b.sha(other),other)
    def test_native_fails_closed_and_generic_en_mutation_refused(self):
        raw=(pathlib.Path(__file__).resolve().parents[2]/v.UNIT_PATH).read_bytes();doc=b.strict_json(raw);oid=v.identity(raw)['git_blob']
        self.assertTrue(b.projection_policy(oid,oid,unit_document=doc,unit_bytes=raw)['native_projection_available'])
        new,_=v.apply_four_spans(doc,b.sha(raw),raw);newraw=v.serialize(new,raw);newoid=v.identity(newraw)['git_blob']
        self.assertFalse(b.projection_policy(newoid,newoid,unit_document=new,unit_bytes=newraw)['native_projection_available'])
        self.assertFalse(b.projection_policy(newoid,newoid,unit_document=doc,unit_bytes=newraw)['native_projection_available'])
        for malformed in [None,[],{}, {'segments':[]}, {'segments':[{}]}, {'segments':None}, {'segments':[None]}]:
            with self.subTest(document=malformed):
                self.assertFalse(b.projection_policy(oid,oid,unit_document=malformed,unit_bytes=raw)['native_projection_available'])
                bad=b.canonical(malformed);badid=v.identity(bad)['git_blob']
                self.assertFalse(b.projection_policy(badid,badid,unit_document=malformed,unit_bytes=bad)['native_projection_available'])
        for absent_or_wrong_bytes in [None,raw.decode(),b'[]',raw+b' ',b'{broken']:
            with self.subTest(raw_type=type(absent_or_wrong_bytes)):
                self.assertFalse(b.projection_policy(oid,oid,unit_document=doc,unit_bytes=absent_or_wrong_bytes)['native_projection_available'])
        unrelated=copy.deepcopy(doc);unrelated['segments'][0]['en']='unrelated'
        for wrong in [(unrelated,raw),(unrelated,b.canonical(unrelated)),(doc,b'{}')]:
            self.assertFalse(b.projection_policy(oid,oid,unit_document=wrong[0],unit_bytes=wrong[1])['native_projection_available'])
        self.assertFalse(b.projection_policy('same','same',unit_document=doc,unit_bytes=raw)['native_projection_available'])
        carrier_doc={'segments':[{'en':'Title','presentation':carrier()}]}
        with self.assertRaises(b.Rejected): b.apply_content_changes(carrier_doc,[dict(op='replace',pointer='/segments/0/en',before_present=True,before='Title',after_present=True,after='New')])
    def test_pipeline_uses_same_strict_validator_legacy_still_valid(self):
        unit=types.SimpleNamespace(source_unit_id='SU-000001',critical_sha256='A'*64,title_zh='',volume_id='V01',declared_start=1,declared_end=1,declared_occurrence=1)
        para=types.SimpleNamespace(source_unit_id='SU-000001',paragraph_id='SU-000001-P0001',ordinal=1)
        corpus=types.SimpleNamespace(units=[unit],paragraphs=[para])
        doc={'schema_version':1,'source_unit_id':unit.source_unit_id,'source_critical_sha256':unit.critical_sha256,'status':'draft','segments':[{'target_segment_id':'SU-000001-T0001','source_paragraph_ids':[para.paragraph_id],'en':'Title'}]}
        with tempfile.TemporaryDirectory() as td:
            path=pathlib.Path(td);folder=path/'units';folder.mkdir()
            (path/'status.tsv').write_text('source_unit_id\tvolume_id\tdeclared_chapter\ttranslation_status\tsource_critical_sha256\tupdated_at\tnotes\nSU-000001\tV01\t1\tdraft\t'+'A'*64+'\t\t\n')
            def check(value):
                (folder/'SU-000001.json').write_text(json.dumps(value))
                return pipeline.validate_translation_units(corpus,translation_dir=folder,status_path=path/'status.tsv',validation_only=True,formal_entry_authorized=False)
            self.assertTrue(check(doc)['valid'], check(doc)['errors'])
            doc['segments'][0]['presentation']=carrier();self.assertTrue(check(doc)['valid'], check(doc)['errors'])
            doc['segments'][0]['presentation']['spans'][0]['end']=True
            result=check(doc);self.assertFalse(result['valid']);self.assertTrue(any('offsets' in error for error in result['errors']))
    def test_schema_structural_compatibility(self):
        import jsonschema
        schema=json.loads((pathlib.Path(__file__).resolve().parents[2]/'schemas/translation-unit.schema.json').read_bytes())
        raw=(pathlib.Path(__file__).resolve().parents[2]/v.UNIT_PATH).read_bytes();doc=b.strict_json(raw)
        jsonschema.validate(doc,schema);new,_=v.apply_four_spans(doc,b.sha(raw),raw);jsonschema.validate(new,schema)
        new['segments'][37]['presentation']['spans'][0]['start']=True
        with self.assertRaises(jsonschema.ValidationError): jsonschema.validate(new,schema)


class MemorySnapshot:
    def __init__(self):
        self.commit='a'*40;self.data={}
    def read(self,path): return self.data[path]
    def doc(self,path): return b.strict_json(self.read(path))
    def put(self,path,value):
        self.data[path]=value if type(value)is bytes else b.canonical(value)
        return self.evidence(path)
    def evidence(self,path): return {'commit':self.commit,'path':path,**v.identity(self.read(path))}
    def ref(self,path): return self.evidence(path)['git_blob']
    def verify(self,row):
        raw=self.read(row['path']);b.need(len(raw)==row['bytes'] and b.sha(raw)==row['sha256'].lower(),'fixture direct identity');return raw
    def unchanged_head(self): pass


class SuccessorTests(unittest.TestCase):
    def setUp(self):
        s=self.s=MemorySnapshot();self.root='fixture/A/output-locks.json'
        old=s.put(v.OLD_A,b'pinned inherited A fixture')
        self.plan={'format':v.FORMAT,'base_commit':s.commit,'direct_inputs':[old],'inherited_text_adjudication':old,'original_SU216':old,'implementation_files':[],'review_html':v.identity(b'review fixture'),'target_outputs':{'fixture':{'sha256':'f'*64}},'inherited_pending_requirement':[{'issue_id':'C-P1','status':'original pending'}],'scope_units':v.SCOPE,'changes':[],'formal_installation':False,'new_approval':False,'native_projection_available':False}
        self.planrow=s.put('fixture/candidate-plan.json',self.plan);self.plansha=self.planrow['sha256'];review=s.put('fixture/review.html',b'review fixture')
        common=[self.planrow,old,review]
        def role(prefix,identity,field,extra={}):
            inp=s.put(prefix+'/input-locks.json',{'selected_direct_inputs':common+extra.get('edges',[])})
            report=s.put(prefix+'/report.md',b'Independent fixture reasoning')
            return s.put(prefix+'/output-locks.json',{field:identity,'status':'completed-P-exact-four-use-presentation-candidate-frozen' if field=='producer_task_id' else 'completed-C-exact-four-use-presentation-accepted','outputs':[inp,report],**{k:x for k,x in extra.items() if k!='edges'}})
        p=role('fixture/P','/root/presentation_p','producer_task_id')
        counter=role('fixture/C','/root/presentation_c','counter_reviewer_task_id',{'producer_task_id':'/root/presentation_p','edges':[p],'pending_requirements':[],'unresolved_holds':[],'presentation_passed':True})
        ai=s.put('fixture/A/input-locks.json',{'selected_direct_inputs':common+[p,counter]})
        self.a={'format':v.SUCCESSOR,'status':'final-A-accepted-exact-four-use-presentation-and-inherited-text-ready-for-root-reception','producer_task_id':'/root/presentation_p','counter_reviewer_task_id':'/root/presentation_c','adjudicator_task_id':'/root/presentation_a','producer_output_lock':p,'counter_output_lock':counter,'outputs':[ai,s.put('fixture/A/report.md',b'Actual fixture A'),s.put('fixture/A/reading.md',b'Actual fixture reading')],'inherited_text_adjudication':old,'candidate_plan':self.planrow,'closes':['C-P1'],'pending_requirements':[],'unresolved_holds':[],'presentation_passed':True,'new_mandatory_revisions':0,'new_local_holds':0,'extra_English_edits':0,'volume_or_M6_accepted':False,'M7_started':False,'author_confirmation':{'confirmed_by':'/root/presentation_a','complete_effective_assigned_P_C_chain_read':True,'actual_final_literary_adjudication':True,'actual_version_bound_rendering_read':True},'acceptance_scope':'four-exact-U088-presentation-uses-plus-inherited-original13-text-only'}
        self.oldsha=b.sha(s.read(v.OLD_A))
    def bind(self):
        self.s.put(self.root,self.a)
        with mock.patch.object(v,'OLD_A_SHA',self.oldsha),mock.patch.object(v,'prepare_exact_candidate',return_value=(copy.deepcopy(self.plan),{'fixture':b'payload'},b'review fixture')):
            return v.bind_successor(self.s,self.plan,self.plansha,self.root,'fixture-index','f'*64)
    def test_complete_successor_preserves_old_limits(self):
        plan,payload=self.bind();self.assertEqual(plan['presentation_closure']['issue_id'],'C-P1');self.assertEqual(plan['inherited_pending_requirement'],self.plan['inherited_pending_requirement']);self.assertFalse(plan['native_projection_available']);self.assertFalse(plan['new_approval']);self.assertFalse(plan['formal_installation']);self.assertEqual(payload,{'fixture':b'payload'})
    def test_unknown_pending_promotions_status_extra_fields_and_boolean_zero_reject(self):
        changes=[{'pending_requirements':[{'issue_id':'other'}]},{'unresolved_holds':['open']},{'closes':['C-P1','other']},{'volume_or_M6_accepted':True},{'M7_started':True},{'presentation_passed':False},{'presentation_passed':1},{'new_mandatory_revisions':False},{'new_local_holds':False},{'extra_English_edits':False},{'acceptance_scope':'full-volume'},{'status':'pending'},{'unknown':True},{'counter_reviewer_task_id':'/root/presentation_p'},{'adjudicator_task_id':'pretend person'}]
        original=copy.deepcopy(self.a)
        for change in changes:
            self.a={**copy.deepcopy(original),**change}
            with self.subTest(change=change),self.assertRaises(b.Rejected): self.bind()
        self.a=copy.deepcopy(original);self.a['author_confirmation']['actual_version_bound_rendering_read']=1
        with self.assertRaises(b.Rejected):self.bind()
    def test_changed_candidate_recompute_hash_and_direct_output_reject(self):
        self.plan['target_outputs']['fixture']['sha256']='0'*64
        with self.assertRaises(b.Rejected):self.bind()
    def test_changed_complete_role_output_reject(self):
        self.s.data['fixture/P/report.md']=b'changed'
        with self.assertRaises(b.Rejected):self.bind()
    def test_missing_review_direct_edge_reject(self):
        path='fixture/P/input-locks.json';manifest=self.s.doc(path);manifest['selected_direct_inputs']=manifest['selected_direct_inputs'][:2];self.s.put(path,manifest)
        # Refresh the lock so this checks the missing edge, not just a stale hash.
        lock=self.s.doc('fixture/P/output-locks.json');lock['outputs'][0]=self.s.evidence(path);self.a['producer_output_lock']=self.s.put('fixture/P/output-locks.json',lock)
        with self.assertRaises(b.Rejected):self.bind()


if __name__=='__main__': unittest.main(verbosity=2)
