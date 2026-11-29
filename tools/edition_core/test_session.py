from test_system_store import SystemTests
from session import Session
from core import Pending
class SessionTests(SystemTests):
 def test_one_view_and_visible_status(self):
  old=Session(self.e);self.e.publish(self.e.prepare(self.plan()))
  with self.assertRaises(Pending):Session(self.e)
  current=Session(self.e,True)
  self.assertNotEqual(old.descriptor['view_identity'],current.descriptor['view_identity'])
  self.assertIn(b'UNACCEPTED DRAFT',current.chapter('SU-000001').preview_bytes())
  self.assertIn(b'UNACCEPTED DRAFT',current.english().preview_bytes())
  self.assertIn(b'UNACCEPTED DRAFT',current.glossary('terms.tsv').preview_bytes())
  self.assertTrue(next(current.bilingual_lines()).startswith(b'UNACCEPTED'))
  self.assertEqual(current.source_overlay()['descriptor']['view_identity'],current.descriptor['view_identity'])
  self.assertIn(b'Seal',old.english().unsafe_raw_bytes())
  with self.assertRaises(Pending):current.accepted_install()
