"""One-root pure-function fixtures: never import or execute the installer."""
import ast
import copy
from pathlib import Path
import re
from types import SimpleNamespace
import unittest

SCRIPT=Path(__file__).with_name('install_frozen_m5_batch.py')
BEFORE=Path(__file__).with_name('install_frozen_m5_batch.before.py')
TREE=ast.parse(SCRIPT.read_text())
NAME='_thunder_immortal_hall_regression_preflight'
FUNCTION=next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name==NAME)
NS={'re':re}
exec(compile(ast.Module(body=[FUNCTION],type_ignores=[]),str(SCRIPT),'exec'),NS)
check=NS[NAME]
P1='SU-000852-P0031';P2='SU-000852-P0032'
def doc(en,ids=None):
 return {'source_unit_id':'SU-000852','segments':[{'source_paragraph_ids':ids or [P1],'en':en}]}
def paras(first='封仙的战场，则是定在了雷仙殿内殿，那千丈雷池广场！',second='在广场外，他们等候着。'):
 return [SimpleNamespace(paragraph_id=P1,zh_critical=first),SimpleNamespace(paragraph_id=P2,zh_critical=second)]

class ThunderImmortalHallTests(unittest.TestCase):
 def test_already_approved_root_passes(self):
  check(doc('The inner hall of the Hall of the Thunder Immortals.'),paras())
 def test_complete_old_root_rejected(self):
  with self.assertRaisesRegex(ValueError,'SU-000852-P0031'):
   check(doc('The inner hall of the Thunder Immortal Hall.'),paras())
 def test_error_returns_original_producer_no_automatic_replacement(self):
  with self.assertRaisesRegex(ValueError,'original producer.*No automatic replacement'):
   check(doc('Thunder Immortal Hall'),paras())
 def test_case_insensitive(self):
  with self.assertRaises(ValueError):check(doc('THUNDER IMMORTAL HALL'),paras())
 def test_whitespace_within_complete_name(self):
  with self.assertRaises(ValueError):check(doc('Thunder\nImmortal\tHall'),paras())
 def test_possessive_after_complete_name_rejected(self):
  with self.assertRaises(ValueError):check(doc("the Thunder Immortal Hall's envoy"),paras())
 def test_ordinary_hall_is_not_banned(self):check(doc('He entered the hall.'),paras())
 def test_other_thunder_or_immortal_hall_is_not_banned(self):
  check(doc('Thunder filled an immortal hall.'),paras())
 def test_no_same_chinese_root_passes(self):
  check(doc('Thunder Immortal Hall'),paras(first='他看了一眼远方。'))
 def test_different_segment_source_does_not_trigger(self):
  d=doc('Thunder Immortal Hall')
  d['segments'].append({'source_paragraph_ids':[P2],'en':'Hall of the Thunder Immortals'})
  check(d,paras(first='他看了一眼远方。',second='他看向雷仙殿。'))
 def test_unreferenced_paragraph_same_unit_does_not_trigger(self):
  check(doc('Thunder Immortal Hall'),paras(first='他转过身。',second='雷仙殿就在前方。'))
 def test_multi_source_segment_reports_only_actual_root_anchor(self):
  with self.assertRaises(ValueError) as caught:
   check(doc('Thunder Immortal Hall',[P1,P2]),paras(first='他站住了。',second='他进入雷仙殿。'))
  self.assertIn(P2,str(caught.exception));self.assertNotIn(P1,str(caught.exception))
 def test_larger_word_boundaries_pass(self):
  check(doc('Thunder Immortal Hallway; XThunder Immortal Hall'),paras())
 def test_similar_but_not_exact_phrase_passes(self):
  check(doc('Thunder Hall; Thunder-Immortal Hall; Thunder Immortals Hall'),paras())
 def test_notes_do_not_trigger(self):
  d=doc('He entered the hall.');d['notes']='Thunder Immortal Hall';d['segments'][0]['notes']='Thunder Immortal Hall'
  check(d,paras())
 def test_title_outside_explicit_body_scope(self):
  d=doc('He entered the hall.');d['chapter_title_en']='Thunder Immortal Hall';check(d,paras())
 def test_old_name_alone_is_not_a_global_english_ban(self):
  check(doc('A scholar called another place Thunder Immortal Hall.'),paras(first='学者谈及另一处宫殿。'))
 def test_qualified_source_root_still_detected(self):
  with self.assertRaises(ValueError):check(doc("the Thunder Immortal Hall's envoy"),paras(first='雷仙殿的使者走来。'))
 def test_no_automatic_mutation_on_rejection_or_pass(self):
  for en in ['Thunder Immortal Hall','Hall of the Thunder Immortals']:
   d=doc(en);ps=paras();before=copy.deepcopy((d,ps))
   try:check(d,ps)
   except ValueError:pass
   self.assertEqual((d,ps),before)
 def test_both_new_and_replacement_hooks_precede_atomic_install(self):
  atomic=[n for n in TREE.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='_atomic_replace_file_set']
  self.assertEqual(len(atomic),1)
  loops=[n for n in TREE.body if isinstance(n,ast.For) and any(isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id==NAME for x in ast.walk(n))]
  self.assertEqual(len(loops),2)
  for loop in loops:
   calls=[n for n in loop.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id==NAME]
   self.assertEqual(len(calls),1);self.assertLess(calls[0].lineno,atomic[0].lineno)
   earlier=[n for n in loop.body if n.lineno<calls[0].lineno]
   self.assertTrue(any(isinstance(n,ast.Assert) and 'expected' in ast.unparse(n.test) for n in earlier))
   self.assertTrue(any(isinstance(n,ast.Assert) and 'source_critical_sha256' in ast.unparse(n.test) for n in earlier))
   self.assertTrue(any(isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='validate' for n in earlier))
 def test_prior_storage_and_atomic_ast_unchanged(self):
  class RemoveAdded(ast.NodeTransformer):
   def visit_FunctionDef(self,node):return None if node.name=='_thunder_immortal_realm_regression_preflight' else self.generic_visit(node)
   def visit_Expr(self,node):
    if isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id=='_thunder_immortal_realm_regression_preflight':return None
    return self.generic_visit(node)
  self.assertEqual(ast.dump(RemoveAdded().visit(ast.parse(SCRIPT.read_text())),include_attributes=False),ast.dump(ast.parse(BEFORE.read_text()),include_attributes=False))

if __name__=='__main__':unittest.main()
