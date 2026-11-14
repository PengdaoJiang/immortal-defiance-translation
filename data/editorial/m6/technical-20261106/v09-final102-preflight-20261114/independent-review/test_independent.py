import sys,copy,json,hashlib,unittest,ast
from pathlib import Path
D=Path(__file__).resolve().parent;O=D.parent;sys.path.insert(0,str(O));import test_combined102 as c;import test_source102 as s;import test_integrated102 as i
class Independent(unittest.TestCase):
 def source(self):
  t=s.Tests('test_exact_complete_units');t.setUp();return t
 def test_total_pins(self):
  b=(O/'TOTAL_FROZEN.json').read_bytes();self.assertEqual((len(b),hashlib.sha256(b).hexdigest()),(9501,'c4139de24ad142ebc1acf22b620facb9a30bc485d118e217753084c753a1978e'))
  for row in json.loads(b)['files']:
   raw=(c.R/row['path']).read_bytes();self.assertEqual((len(raw),hashlib.sha256(raw).hexdigest()),(row['bytes'],row['sha256']))
 def test_whole_unit_each_pin_and_anchor_mutation(self):
  for key,val in [('delta_pointer','/changes/1'),('before_sha256','0'*64),('after_sha256','0'*64),('source_binding','generic'),('source_unit_critical_sha256','0'*64),('source_unit_id','SU-001123')]:
   t=self.source();t.plan['changes'][-1][key]=val
   with self.assertRaises(ValueError):t.run_check()
  for field in ['source_line','critical_sha256','source_paragraph_id','patch_ids']:
   t=self.source();t.plan['changes'][-1]['source_anchors'][0][field]='corrupt'
   with self.assertRaises(ValueError):t.run_check()
 def test_provenance_component_changes(self):
  for name in ['producer_output_lock','counter_output_lock']:
   t=self.source();t.plan['components'][0][name]['sha256']='0'*64
   with self.assertRaises(ValueError):t.run_check()
 def test_whole_unit_complete_not_subset(self):
  t=self.source();row=copy.deepcopy(t.source['paragraphs'][-1]);row['paragraph_id']+='new';t.source['paragraphs'].append(row)
  with self.assertRaises(ValueError):t.run_check()
 def test_binding_derives_every_real_fixture_row(self):
  t=self.source();note=t.plan['changes'][-1];unit=note['source_unit_id'];source=next(x for x in t.source['units'] if x['source_unit_id']==unit);paras={x['paragraph_id']:x for x in t.source['paragraphs']};change={'source_unit_id':unit,'before':'old'};doc={'source_unit_id':unit,'source_critical_sha256':source['critical_sha256'],'notes':'old'}
  ids,anchors,h=c.n['_v09_note_binding'](change,source,paras,doc);self.assertEqual(ids,note['source_ids']);self.assertEqual(anchors,note['source_anchors']);doc['notes']='drift'
  with self.assertRaises(ValueError):c.n['_v09_note_binding'](change,source,paras,doc)
 def test_historical_revisions_and_object_preservation(self):
  snap=c.Snapshot();delta=snap.doc(c.n['V09_P']+'changes.json')['changes'];bases={x['path']:x for x in snap.doc(c.n['V09_BASE'])['target_bases']};roots=set()
  for x in delta:
   original=x['inherited_object_provenance'];roots.add(original['root']['path']);actual=snap.doc(original['changes']['path'])['changes'][int(original['pointer'].rsplit('/',1)[1])];self.assertEqual(actual,original['original_object']);self.assertTrue(all(x[k]==v for k,v in actual.items()));v=c.n['_v09_change_view'](x,bases);self.assertEqual(v['base_git_revision'],x.get('base_git_revision',x.get('base',{}).get('commit')))
  self.assertEqual(len(roots),21) # 22 input components includes zero-delta1190
 def test_actual_integrated_hard_boundary(self):
  t=i.Tests('test_real_wrapper_and_combined_to_payload_boundary');t.test_real_wrapper_and_combined_to_payload_boundary()
 def test_no_source_read_or_qa_function_change(self):
  def funcs(p):return {x.name:ast.dump(x) for x in ast.parse(p.read_text()).body if isinstance(x,ast.FunctionDef)}
  a=funcs(c.R/'scripts/optimized_translation/scoped_source.py');b=funcs(O/'scoped_source.py')
  self.assertEqual({name for name in a if a[name]!=b[name]},{'candidate_source_anchors'})
 def test_backup_exact_source_transition_no_scope_expansion(self):
  ns={'__name__':'inactive'};exec(compile((O/'backup-admission-v09/next.py').read_text(),'inactive-backup','exec'),ns)
  pairs=json.loads((O/'CODE_BEFORE_AFTER.json').read_bytes())[:3]
  for pair in pairs:
   path=pair['before']['path'];before=(c.R/path).read_bytes();after=(c.R/pair['after']['path']).read_bytes()
   self.assertTrue(ns['reader_transition'](path,'M',before,after))
   for bad in ('./'+path,path+'.bak','../'+path):self.assertFalse(ns['reader_transition'](bad,'M',before,after))
   self.assertFalse(ns['reader_transition'](path,'M',after,after))
   for other in pairs:
    if other is not pair:self.assertFalse(ns['reader_transition'](path,'M',before,(c.R/other['after']['path']).read_bytes()))
  for path in ('translation/en/metadata.json','data/editorial/translation-issues.tsv','scripts/optimized_translation/scoped_source_extra.py'):
   self.assertFalse(ns['allowed'](path))
if __name__=='__main__':unittest.main(verbosity=2)
