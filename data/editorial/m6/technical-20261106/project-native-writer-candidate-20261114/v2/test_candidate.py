"""Synthetic pure tests only; never invokes accept, real status or preparation."""
import copy
import unittest
import accept_project as w
class Tests(unittest.TestCase):
    def gate(self):return {'schema_version':1,'editorial_decisions':{'full_draft_accepted':True,'bilingual_edit_approved':False,'local_master_accepted':False},'artifact_locks':{'full_draft_accepted':[{'path':'old','sha256':'old'}],'bilingual_edit_approved':[],'local_master_accepted':[]},'notes':'preserve'}
    def test_gate_preserves(self):
        old=self.gate();before=copy.deepcopy(old);new=w.make_gate(old,b'a',b's',b'z')
        self.assertEqual(old,before);self.assertEqual(new['artifact_locks']['full_draft_accepted'],old['artifact_locks']['full_draft_accepted']);self.assertFalse(new['editorial_decisions']['local_master_accepted']);self.assertEqual(new['notes'],'preserve')
    def test_three_hashes(self):
        self.assertEqual(w.make_gate(self.gate(),b'a',b's',b'z')['artifact_locks']['bilingual_edit_approved'],[{'path':p,'sha256':w.sha(b)} for p,b in ((w.APPROVAL,b'a'),(w.SNAPSHOT,b's'),(w.ARCHIVE,b'z'))])
    def test_no_m7(self):
        g=self.gate();g['editorial_decisions']['local_master_accepted']=True
        with self.assertRaises(ValueError):w.make_gate(g,b'',b'',b'')
    def test_no_reaccept(self):
        g=self.gate();g['editorial_decisions']['bilingual_edit_approved']=True
        with self.assertRaises(ValueError):w.make_gate(g,b'',b'',b'')
    def test_no_unaccepted_m5(self):
        g=self.gate();g['editorial_decisions']['full_draft_accepted']=False
        with self.assertRaises(ValueError):w.make_gate(g,b'',b'',b'')
    def test_old_m6_locks_rejected(self):
        g=self.gate();g['artifact_locks']['bilingual_edit_approved']=[{}]
        with self.assertRaises(ValueError):w.make_gate(g,b'',b'',b'')
    def chain(self):
        a=dict(zip(('producer_receipt_id','review_receipt_id','adjudication_receipt_id'),('p','c','a')),status='approved')
        r=[{'receipt_id':x,'task_id':'/root/'+x,'stage':'M6','scope_id':'PROJECT','role':role,'input_sha256':'test'} for x,role in zip(('p','c','a'),('producer','counter-reviewer','adjudicator'))]
        return r,a
    def test_exact_rows(self):
        r,a=self.chain();self.assertEqual(w.check_rows(r,a,'test'),r)
    def test_extra_receipt_rejected(self):
        r,a=self.chain();r.append(r[0])
        with self.assertRaises(ValueError):w.check_rows(r,a,'test')
    def test_same_author_rejected(self):
        r,a=self.chain();r[1]['task_id']=r[0]['task_id']
        with self.assertRaises(ValueError):w.check_rows(r,a,'test')
    def test_wrong_scope(self):
        r,a=self.chain();r[1]['scope_id']='MASTER'
        with self.assertRaises(ValueError):w.check_rows(r,a,'test')
    def test_manifest_edge(self):
        r,a=self.chain()
        with self.assertRaises(ValueError):w.check_rows(r,a,'other')
    def test_not_actual_approval(self):
        r,a=self.chain();a['status']='in-review'
        with self.assertRaises(ValueError):w.check_rows(r,a,'test')
    def test_duplicate_json_rejected(self):
        for raw in ('{"a":1,"a":2}', '{"outer":{"a":1,"a":2}}'):
            with self.assertRaises(ValueError):w.document(raw)
    def test_nonfinite_json_rejected(self):
        for value in ('NaN','Infinity','-Infinity','1e999','-1e999'):
            with self.assertRaises(ValueError):w.document('{"value":'+value+'}')
    def test_finite_json_allowed(self):
        self.assertEqual(w.document('{"value":1.5,"a":[{"x":2}]}'),{'value':1.5,'a':[{'x':2}]})
    def test_request_fail_closed(self):
        with self.assertRaises(ValueError):w.check_request({'format':'m6-native-project-accept/v1'})
    def test_status_called_once_no_prepare(self):
        import inspect
        source=inspect.getsource(w.accept)
        self.assertEqual(source.count('reuse.command_status('),1)
        self.assertNotIn('reuse.prepare(',source)
        self.assertIn('with bounded.output_transaction',source)
if __name__=='__main__':unittest.main()
