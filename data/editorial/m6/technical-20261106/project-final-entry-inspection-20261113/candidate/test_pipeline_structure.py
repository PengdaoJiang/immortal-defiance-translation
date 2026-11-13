"""AST-only candidate integration checks; no pipeline import, real QA or writes."""
import ast,pathlib,unittest
ROOT=pathlib.Path(__file__).resolve().parents[6]
HERE=pathlib.Path(__file__).resolve().parent
OLD=ast.parse((ROOT/'scripts/novel_pipeline.py').read_text())
NEW=ast.parse((HERE/'novel_pipeline.py').read_text())
def fun(tree,name):return next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
def dump(x):return ast.dump(x,include_attributes=False)
class Tests(unittest.TestCase):
 def test_only_selected_functions_changed(self):
  old={x.name:x for x in OLD.body if isinstance(x,ast.FunctionDef)}
  new={x.name:x for x in NEW.body if isinstance(x,ast.FunctionDef)}
  self.assertEqual(set(old),set(new))
  changed={n for n in old if dump(old[n])!=dump(new[n])}
  self.assertEqual(changed,{'validate_metadata_translation','validate_translation_work_packages',
   'validate_translation_issues','validate_target_stage_snapshot','_command_bounded_m6_status',
   'command_milestones','command_freeze_stage','build_parser'})
 def test_nonfunction_definitions_unchanged(self):
  self.assertEqual([dump(x) for x in OLD.body if not isinstance(x,ast.FunctionDef)],
                   [dump(x) for x in NEW.body if not isinstance(x,ast.FunctionDef)])
 def test_issue_predicates_identical(self):
  a,b=fun(OLD,'validate_translation_issues'),fun(NEW,'validate_translation_issues')
  # From first ledger read try onward: exact original validation, errors and result.
  def tail(n):
   i=next(i for i,x in enumerate(n.body) if isinstance(x,ast.Try) and 'issues_path.open' in ast.unparse(x))
   return [dump(x) for x in n.body[i:]]
  self.assertEqual(tail(a),tail(b))
 def test_package_predicates_identical(self):
  def tail(n):
   i=next(i for i,x in enumerate(n.body) if isinstance(x,ast.Assign) and ast.unparse(x).startswith('receipts = _validate_document_receipts'))
   return [dump(x) for x in n.body[i:]]
  self.assertEqual(tail(fun(OLD,'validate_translation_work_packages')),tail(fun(NEW,'validate_translation_work_packages')))
 def test_metadata_predicates_identical(self):
  def tail(n):
   i=next(i for i,x in enumerate(n.body) if isinstance(x,ast.Assign) and ast.unparse(x).startswith('allowed_keys ='))
   return [dump(x) for x in n.body[i:]]
  self.assertEqual(tail(fun(OLD,'validate_metadata_translation')),tail(fun(NEW,'validate_metadata_translation')))
 def test_both_dispatchers_use_same_adapter(self):
  self.assertIn('m6_final_reuse.command_status',ast.unparse(fun(NEW,'_command_bounded_m6_status')))
  freeze=fun(NEW,'command_freeze_stage');branch=freeze.body[1]
  self.assertIsInstance(branch,ast.If);self.assertIn('m6_final_reuse.command_freeze',ast.unparse(branch))
  self.assertNotIn('run_build',ast.unparse(branch));self.assertIn('raise PipelineError',ast.unparse(branch))
 def test_original_stage_fact_and_row_untouched(self):
  for name in ('_stage_machine_facts','_milestone_row','validate_delivery_approval'):
   self.assertEqual(dump(fun(OLD,name)),dump(fun(NEW,name)))
 def test_no_heavy_calls_in_adapter(self):
  t=ast.parse((HERE/'m6_final_reuse.py').read_text())
  attrs={x.func.attr for x in ast.walk(t) if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute)}
  self.assertFalse(attrs & {'prepare_m6','_current_corpus_for_assembly','run_build','validate_translation_units','build','qa'})
if __name__=='__main__':unittest.main(verbosity=2)
