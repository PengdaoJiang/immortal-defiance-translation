"""Synthetic selected-source rows; real pinned note identities. Never source I/O."""
from test_combined102 import O,R,need,b
import ast,copy,json,unittest
ns={'need':need,'sha':b.sha}
t=ast.parse((O/'scoped_source.py').read_text());wanted={'_v09_whole_note','candidate_source_anchors'}
body=[x for x in t.body if (isinstance(x,ast.FunctionDef) and x.name in wanted) or (isinstance(x,ast.Assign) and any(isinstance(y,ast.Name) and y.id.startswith('V09_') for y in x.targets))];exec(compile(ast.Module(body=body,type_ignores=[]),'source-pure','exec'),ns)
class Tests(unittest.TestCase):
 def setUp(self):
  self.source={'units':[],'paragraphs':[]};self.plan={'adjudication':copy.deepcopy(ns['V09_A_PIN']),'components':[{'producer_output_lock':copy.deepcopy(ns['V09_P_PIN']),'counter_output_lock':copy.deepcopy(ns['V09_C_PIN'])}],'changes':[]}
  delta=json.loads((R/'data/editorial/m6/v09/volume-producer-final-20261114/changes.json').read_bytes())['changes']
  for i,c in enumerate(delta):
   if c['pointer']=='/notes':continue
   pid=c.get('source_paragraph_ids',[c.get('source_paragraph_id')])[0];h=c.get('source_critical_sha256',c.get('critical_sha256'))
   self.source['paragraphs'].append(dict(paragraph_id=pid,source_unit_id=c['source_unit_id'],critical_sha256=h,source_line=c['source_line'],patch_ids=[]))
   self.plan['changes'].append(dict(field_kind='en',source_ids=[pid],source_critical_sha256=h))
  for path,pin in ns['V09_NOTE_PINS'].items():
   unit=path.split('/')[-1][:-5];uh=b.sha(unit.encode()).upper();self.source['units'].append(dict(source_unit_id=unit,critical_sha256=uh))
   for i in (9001,9002):self.source['paragraphs'].append(dict(paragraph_id=unit+'-P%04d'%i,source_unit_id=unit,critical_sha256=b.sha(str(i).encode()).upper(),source_line=i,patch_ids=[]))
   rows=[r for r in self.source['paragraphs'] if r['source_unit_id']==unit];ids=[r['paragraph_id'] for r in rows];anchors=[dict(source_paragraph_id=r['paragraph_id'],source_line=r['source_line'],critical_sha256=r['critical_sha256'],patch_ids=r['patch_ids']) for r in rows]
   self.plan['changes'].append(dict(field_kind='unit_notes',path=path,pointer='/notes',operation='replace',before_present=True,after_present=True,target=unit,source_unit_id=unit,source_critical_sha256=uh,source_unit_critical_sha256=uh,source_ids=ids,source_anchors=anchors,before_sha256=pin['before_sha256'],after_sha256=pin['after_sha256'],attachment=pin['attachment'],delta_path=ns['V09_P_PIN']['path'].replace('output-locks.json','changes.json'),delta_pointer='/changes/%d'%pin['index'],source_binding='v09-exact-whole-unit-attachment/v1'))
 def run_check(self):return ns['candidate_source_anchors']([self.plan],self.source)
 def test_exact_complete_units(self):self.assertEqual(self.run_check()['candidate_unit_note_anchors_checked'],7)
 def test_missing_anchor(self):
  self.plan['changes'][-1]['source_anchors'].pop()
  with self.assertRaises(ValueError):self.run_check()
 def test_missing_id(self):
  self.plan['changes'][-1]['source_ids'].pop()
  with self.assertRaises(ValueError):self.run_check()
 def test_wrong_unit(self):
  self.plan['changes'][-1]['target']='SU-001122'
  with self.assertRaises(ValueError):self.run_check()
 def test_mismatched_patch(self):
  self.plan['changes'][-1]['source_anchors'][0]['patch_ids']=['invented']
  with self.assertRaises(ValueError):self.run_check()
 def test_changed_attachment(self):
  self.plan['changes'][-1]['attachment']=dict(path='other',bytes=1,sha256='0'*64)
  with self.assertRaises(ValueError):self.run_check()
 def test_arbitrary_note(self):
  self.plan['changes'][-1]['path']='translation/en/units/SU-001443.json'
  with self.assertRaises(ValueError):self.run_check()
 def test_wrong_A_pin(self):
  self.plan['adjudication']['sha256']='0'*64
  with self.assertRaises(ValueError):self.run_check()
 def test_generic_single_anchor_still_valid(self):
  c=self.plan['changes'][-1];c=copy.deepcopy(c);c['source_ids']=c['source_ids'][:1];c['source_anchors']=c['source_anchors'][:1]
  self.assertEqual(ns['candidate_source_anchors']([{'changes':[c]}],self.source)['candidate_unit_note_anchors_checked'],1)
 def test_other_functions_unchanged(self):
  get=lambda s:{x.name:ast.dump(x) for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
  a=get((R/'scripts/optimized_translation/scoped_source.py').read_text());z=get((O/'scoped_source.py').read_text())
  for k in a:
   if k!='candidate_source_anchors':self.assertEqual(a[k],z[k],k)
if __name__=='__main__':unittest.main()
