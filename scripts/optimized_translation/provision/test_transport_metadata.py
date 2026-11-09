"""Exact-byte packaging checks; no novel read, native build or Git write."""
import copy,hashlib,importlib.util,json,pathlib,unittest
from unittest import mock
P=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('transport_metadata',P/'rebuild_capture.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class TransportMetadataTests(unittest.TestCase):
 def test_exact_complete_metadata(self):
  values=m.metadata();pins=json.loads((P/'PINS.json').read_bytes());self.assertEqual(set(values),set(pins))
  for name,raw in values.items():self.assertEqual((len(raw),m.sha(raw)),(pins[name]['bytes'],pins[name]['sha256']))
  self.assertEqual(len(values['owners.jsonl'].splitlines()),2079)
 def test_bad_part_rejected(self):
  original=pathlib.Path.read_bytes
  def read(p):return b'x' if p.name=='001.b64part' else original(p)
  with mock.patch.object(pathlib.Path,'read_bytes',read):
   with self.assertRaisesRegex(ValueError,'exact provision part'):m.metadata()
 def test_missing_part_rejected(self):
  original=pathlib.Path.read_bytes
  def read(p):
   if p.name=='002.b64part':raise FileNotFoundError(p)
   return original(p)
  with mock.patch.object(pathlib.Path,'read_bytes',read):
   with self.assertRaises(FileNotFoundError):m.metadata()
 def test_reordered_valid_parts_rejected_by_whole_identity(self):
  original=pathlib.Path.read_bytes;pins=json.loads(original(P/'PINS.json'));pins['owners.jsonl']['stored_parts'].reverse();raw=json.dumps(pins,sort_keys=True,separators=(',',':')).encode()
  def read(p):return raw if p.name=='PINS.json' else original(p)
  with mock.patch.object(pathlib.Path,'read_bytes',read),mock.patch.object(m,'PINS_SHA',m.sha(raw)):
   with self.assertRaisesRegex(ValueError,'stored provision file'):m.metadata()
 def test_changed_expanded_hash_rejected(self):
  original=pathlib.Path.read_bytes;pins=json.loads(original(P/'PINS.json'));pins['owners.jsonl']['sha256']='0'*64;raw=json.dumps(pins,sort_keys=True,separators=(',',':')).encode()
  def read(p):return raw if p.name=='PINS.json' else original(p)
  with mock.patch.object(pathlib.Path,'read_bytes',read),mock.patch.object(m,'PINS_SHA',m.sha(raw)):
   with self.assertRaisesRegex(ValueError,'expanded provision identity'):m.metadata()
if __name__=='__main__':unittest.main()
