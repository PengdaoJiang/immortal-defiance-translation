"""Toy-only test; imports sibling pure kernel, never pipeline or real documents."""
import ast
import copy
import json
import pathlib
import unittest
from dataclasses import replace
import reuse_kernel as k

def raw(x):
    return json.dumps(x,sort_keys=True,separators=(',',':')).encode()

class Tests(unittest.TestCase):
    def setUp(self):
        self.ids=('SU-000001','SU-000002')
        self.payloads={f'translation/en/units/{x}.json':raw({'toy':x}) for x in self.ids}
        self.q={'valid':True,'errors':[],'translation_files':2,'status_counts':{'approved':2},'files':[
            {'source_unit_id':x,'status':'approved','complete_source_coverage':True,
             'empty_english_segments':0,'title_translated':True,'source_paragraphs_total':2,
             'source_paragraphs_covered':2} for x in self.ids]}
        self.m={'format':'reviewed-volume-reception-byte-set/v1',
            'scope':{'scope_id':'TR-V01','kind':'volume','volume_id':'V01','source_unit_ids':list(self.ids)},
            'source_index':{'sha256':'a'*64},'pipeline_code':{'toy':'code'},'subject_sha256':'b'*64,
            'receipt_ids':['toyP','toyC','toyA'],'qa_report_sha256':k.digest(raw(self.q)), 'qa_calls':1,
            'payloads':{p:{'bytes':len(v),'sha256':k.digest(v)} for p,v in self.payloads.items()}}
        self.pins=k.SelectedPins('TR-V01',k.digest(raw(self.m)),k.digest(raw(self.q)),'a'*64,
            raw({'toy':'code'}),self.ids,'b'*64,('toyP','toyC','toyA'))
    def call(self,pins=None,m=None,q=None,payloads=None,ids=None):
        return k.prepare_reuse(self.ids if ids is None else ids,
            [(pins or self.pins,raw(self.m if m is None else m),raw(self.q if q is None else q))],
            self.payloads if payloads is None else payloads,source_index_sha256='a'*64)
    def test_valid_toy_not_acceptance(self):
        result=self.call();self.assertEqual(len(result['files']),2)
        self.assertNotIn('state',result);self.assertNotIn('machine_facts',result)
        self.assertEqual(result['new_qa_calls'],0)
    def test_mutated_report_external_pin(self):
        q=copy.deepcopy(self.q);q['files'][0]['title_translated']=False
        with self.assertRaises(k.Rejected):self.call(q=q)
    def test_changed_target_byte(self):
        p=dict(self.payloads);p[next(iter(p))]+=b' '
        with self.assertRaises(k.Rejected):self.call(payloads=p)
    def test_missing_and_extra_target(self):
        for p in ({},dict(self.payloads,extra=b'x')):
            with self.assertRaises(k.Rejected):self.call(payloads=p)
    def test_duplicate_expected(self):
        with self.assertRaises(k.Rejected):self.call(ids=self.ids+self.ids)
    def test_unknown_expected(self):
        with self.assertRaises(k.Rejected):self.call(ids=('SU-000003',))
    def test_rebound_bad_semantics(self):
        for change in ('draft','coverage','truthy','missing','version','source','code','subject','receipts'):
            with self.subTest(change=change):
                m,q=copy.deepcopy(self.m),copy.deepcopy(self.q)
                if change=='draft':q['status_counts']={'draft':2}
                if change=='coverage':q['files'][0]['source_paragraphs_covered']=1
                if change=='truthy':q['valid']='true'
                if change=='missing':q.pop('files')
                if change=='version':m['format']='new/unknown'
                if change=='source':m['source_index']['sha256']='c'*64
                if change=='code':m['pipeline_code']={'other':'code'}
                if change=='subject':m['subject_sha256']='c'*64
                if change=='receipts':m['receipt_ids']=['toyP']*3
                m['qa_report_sha256']=k.digest(raw(q))
                pins=replace(self.pins,manifest_sha256=k.digest(raw(m)),qa_sha256=k.digest(raw(q)))
                with self.assertRaises(k.Rejected):self.call(pins=pins,m=m,q=q)
    def test_duplicate_scope(self):
        item=(self.pins,raw(self.m),raw(self.q))
        with self.assertRaises(k.Rejected):k.prepare_reuse(self.ids,[item,item],self.payloads,source_index_sha256='a'*64)
    def test_missing_evidence(self):
        with self.assertRaises(k.Rejected):k.prepare_reuse(self.ids,[],self.payloads,source_index_sha256='a'*64)
    def test_wrong_external_pin(self):
        with self.assertRaises(k.Rejected):self.call(pins=replace(self.pins,manifest_sha256='0'*64))
    def test_json_ambiguity(self):
        for blob in (b'{"a":1,"a":2}',b'{"a":NaN}',b'{'):
            with self.assertRaises(k.Rejected):k.document(blob)
    def test_immutable_source_closure(self):
        refs={'project.json':'a'*40,'source.txt':'b'*40}
        self.assertEqual(k.unchanged_objects(refs,dict(refs)),tuple(sorted(refs.items())))
        for current in ({},dict(refs,extra='c'*40),dict(refs,**{'source.txt':'c'*40})):
            with self.assertRaises(k.Rejected):k.unchanged_objects(refs,current)
    def test_no_io_or_heavy_fallback(self):
        tree=ast.parse(pathlib.Path(k.__file__).read_text())
        self.assertEqual({n.names[0].name for n in tree.body if isinstance(n,ast.Import)}, {'hashlib','json'})
        forbidden={'open','exec','eval','__import__','prepare_m6','run_build','validate_translation_units',
                   '_current_corpus_for_assembly','subprocess','freeze','milestones','native','cold'}
        calls={n.func.id for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)}
        self.assertFalse(calls & forbidden)
        self.assertFalse(any(isinstance(n,ast.Attribute) and n.attr in {'read_bytes','write_bytes','read_text','write_text','system','popen'} for n in ast.walk(tree)))

if __name__=='__main__':unittest.main(verbosity=2)
