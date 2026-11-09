import copy,unittest
import mainline_bridge as b
class ContentTests(unittest.TestCase):
 def setUp(self):self.doc={'source_unit_id':'SU-000001','status':'draft','segments':[{'target_segment_id':'SU-000001-T0001','source_paragraph_ids':['SU-000001-P0001'],'en':'old'}]}
 def op(self,op='add',pointer='/segments/0/notes',bp=False,before=None,ap=True,after='note'):
  return dict(op=op,pointer=pointer,before_present=bp,before=before,after_present=ap,after=after)
 def test_add_absent_notes(self):
  new=b.apply_content_changes(self.doc,[self.op()]);self.assertNotIn('notes',self.doc['segments'][0]);self.assertEqual(new['segments'][0]['notes'],'note');del new['segments'][0]['notes'];self.assertEqual(new,self.doc)
 def test_replace_empty_notes(self):
  self.doc['segments'][0]['notes']='';new=b.apply_content_changes(self.doc,[self.op('replace',bp=True,before='')]);self.assertEqual(new['segments'][0]['notes'],'note')
 def test_null_distinct_and_preserved(self):
  self.doc['segments'][0]['notes']=None;self.assertEqual(b.apply_content_changes(self.doc,[]),self.doc)
  with self.assertRaises(b.Rejected):b.apply_content_changes(self.doc,[self.op()])
  self.assertEqual(b.apply_content_changes(self.doc,[self.op('replace',bp=True,before=None)])['segments'][0]['notes'],'note')
 def test_remove_notes(self):
  self.doc['notes']='unit';new=b.apply_content_changes(self.doc,[self.op('remove','/notes',True,'unit',False,None)]);self.assertNotIn('notes',new)
 def test_null_new_disallowed(self):
  with self.assertRaises(b.Rejected):b.apply_content_changes(self.doc,[self.op(after=None)])
 def test_binding_disallowed(self):
  for pointer in ('/source_critical_sha256','/segments/0/source_paragraph_ids','/status'):
   with self.subTest(pointer=pointer),self.assertRaises(b.Rejected):b.apply_content_changes(self.doc,[self.op(pointer=pointer)])
 def test_wrong_before_disallowed(self):
  with self.assertRaises(b.Rejected):b.apply_content_changes(self.doc,[self.op('replace','/segments/0/en',True,'different',True,'new')])
 def test_remove_required_en_disallowed(self):
  with self.assertRaises(b.Rejected):b.apply_content_changes(self.doc,[self.op('remove','/segments/0/en',True,'old',False,None)])
 def test_duplicate_disallowed(self):
  with self.assertRaises(b.Rejected):b.apply_content_changes(self.doc,[self.op(),self.op()])
 def test_empty_note_is_real_value(self):
  new=b.apply_content_changes(self.doc,[self.op(after='')]);self.assertTrue('notes' in new['segments'][0]);self.assertEqual(new['segments'][0]['notes'],'')
 def test_stale_projection_never_current(self):
  p=b.projection_policy('new','old');self.assertFalse(p['native_projection_available']);self.assertEqual(p['fallback'],'read_current_exact_Git_domain_original')
if __name__=='__main__':unittest.main(verbosity=2)
