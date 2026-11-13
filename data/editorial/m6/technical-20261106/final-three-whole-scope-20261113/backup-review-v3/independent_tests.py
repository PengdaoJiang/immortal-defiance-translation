"""Pure extracted backup predicates/AST; never build or upload."""
import ast,hashlib,importlib.util,json,pathlib,unittest
HERE=pathlib.Path(__file__).resolve().parent;P=HERE.parent/'backup-admission-v3';ROOT=P.parents[5]
spec=importlib.util.spec_from_file_location('factories',P/'test_admission.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class Tests(unittest.TestCase):
 def test_all_frozen_members_and_pinned_reader_successors(self):
  for e in json.loads((P/'FROZEN.json').read_bytes())['files']:
   b=(P/e['path']).read_bytes();self.assertEqual(len(b),e['bytes']);self.assertEqual(hashlib.sha256(b).hexdigest(),e['sha256'])
  reviewed={e['path']:e for e in json.loads((HERE.parent/'producer-v2/FROZEN.json').read_bytes())['files']}
  for path,rule in f.ns['READER_TRANSITIONS'].items():
   row=reviewed[pathlib.Path(path).name];self.assertEqual(rule['after'],{'bytes':row['bytes'],'sha256':row['sha256']})
 def test_live_base_only_operational_anchor_changes_from_reviewed_v2(self):
  approved=ROOT/'data/editorial/m6/technical-20261106/project-final-entry-inspection-20261113/backup-admission-v2/next.py'
  a=ast.parse(approved.read_bytes());b=ast.parse(f.old)
  def stripped(t):return [ast.dump(n) for n in t.body if not isinstance(n,ast.Assign) or not any(isinstance(x,ast.Name) and x.id in {'BASE','PREV','PREVSHA'} for x in n.targets)]
  self.assertEqual(stripped(a),stripped(b))
 def test_unknown_paths_cannot_be_reader_transitions(self):
  for p in ('scripts/unreviewed.py','scripts/../pipeline_governance.py','scripts//pipeline_governance.py','scripts/optimized_translation/scoped_source.py'):
   self.assertFalse(f.ns['allowed'](p));self.assertFalse(f.ns['reader_transition'](p,'M',b'old',b'new'))
 def test_reverse_reapply_type_change_or_add_cannot_use_transition(self):
  for p in f.ns['READER_TRANSITIONS']:
   old=(ROOT/p).read_bytes();new=(HERE.parent/'producer-v2'/pathlib.Path(p).name).read_bytes()
   for status,b,a in [('M',new,old),('M',new,new),('A',None,new),('R100',old,new),('T',old,new),('M',old[:-1],new),('M',old,bytes([new[0]^1])+new[1:])]:
    self.assertFalse(f.ns['reader_transition'](p,status,b,a))
 def test_other_caps_and_final_boundary_still_reject(self):
  tree=ast.parse(f.new);build=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='build')
  calls=[n for n in ast.walk(build) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='require']
  def evaluate(label,**values):
   n=next(n for n in calls if len(n.args)>1 and isinstance(n.args[1],ast.Constant) and n.args[1].value==label)
   return eval(compile(ast.Expression(n.args[0]),'<pure-require>','eval'),dict(f.ns,**values))
  self.assertFalse(evaluate('final boundary needs separately reviewed adaptation',approved=list(range(13))))
  for gate in ({'bilingual_edit_approved':True,'local_master_accepted':False},{'bilingual_edit_approved':False,'local_master_accepted':True}):self.assertFalse(evaluate('PROJECT/M7 boundary',gate=gate))
  self.assertFalse(evaluate('changed-path cap',touched=set(range(f.ns['MAX_PATHS']+1))))
  self.assertFalse(evaluate('object-count cap',ids=list(range(10001))))
  self.assertFalse(evaluate('object-size cap',sizes=[f.ns['MAX_OBJECT']+1]))
  self.assertFalse(evaluate('object-size cap',sizes=[f.ns['MAX_OBJECT']]*5))
if __name__=='__main__':unittest.main(verbosity=2)
