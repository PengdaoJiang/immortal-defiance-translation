import csv,io,unittest
import status_relations as s
from reuse_kernel import digest,Rejected

def raw(rows):
 out=io.StringIO(newline='');w=csv.DictWriter(out,s.HEADER,delimiter='\t');w.writeheader();w.writerows(rows);return out.getvalue().encode()
class Tests(unittest.TestCase):
 def setUp(self):
  self.uid='SU-000001';self.row=dict(zip(s.HEADER,[self.uid,'V01','1','approved','A'*64,'2026-01-01','']))
  self.docs={self.uid:{'source_unit_id':self.uid,'status':'approved','source_critical_sha256':'A'*64}}
  self.cert={self.uid:self.row}
 def call(self,row):return s.validate(raw([row]),self.cert,self.docs,(self.uid,))
 def test_valid_original_time_semantics(self):
  for time in ('','2026-01-01','2026-01-01T00:00:00Z'):
   self.assertTrue(self.call(dict(self.row,updated_at=time,notes='changed note'))['valid'])
 def test_all_identity_relations(self):
  for field in ('volume_id','declared_chapter','source_critical_sha256','translation_status'):
   with self.assertRaises(Rejected):self.call(dict(self.row,**{field:'wrong'}))
 def test_bad_time(self):
  with self.assertRaises(Rejected):self.call(dict(self.row,updated_at='invalid'))
 def test_global_membership(self):
  for rs in ([],[self.row,self.row],[dict(self.row,source_unit_id='SU-000002')]):
   with self.assertRaises(Rejected):s.validate(raw(rs),self.cert,self.docs,(self.uid,))
 def test_old_status_identity(self):
  b=raw([self.row]);m={'payloads':{'data/alignment/status.tsv':{'bytes':len(b),'sha256':digest(b)}}}
  self.assertEqual(s.admitted_selected_rows(m,b,(self.uid,)),self.cert)
  with self.assertRaises(Rejected):s.admitted_selected_rows(m,b+b'\n',(self.uid,))
 def test_no_draft_inheritance(self):
  with self.assertRaises(Rejected):s.validate(raw([self.row]),{self.uid:dict(self.row,translation_status='draft')},self.docs,(self.uid,))
if __name__=='__main__':unittest.main(verbosity=2)
