"""Third guard only; pure AST fixtures, never execute the installation wrapper."""
import ast
import copy
from pathlib import Path
import re
from types import SimpleNamespace
import unittest

SCRIPT=Path(__file__).with_name('install_frozen_m5_batch.py')
BEFORE=Path(__file__).with_name('install_frozen_m5_batch.before.py')
TREE=ast.parse(SCRIPT.read_text())
NAME='_thunder_immortal_realm_regression_preflight'
FUNCTION=next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name==NAME)
NS={'re':re}
exec(compile(ast.Module(body=[FUNCTION],type_ignores=[]),str(SCRIPT),'exec'),NS)
check=NS[NAME]
P1='SU-000852-P0053';P2='SU-000852-P0041'
def doc(en,ids=None):
 return {'source_unit_id':'SU-000852','segments':[{'source_paragraph_ids':ids or [P1],'en':en}]}
def paras(first='可是远古仙域留在雷之仙界的那块封仙石？',second='她自从雷仙界回来后。'):
 return [SimpleNamespace(paragraph_id=P1,zh_critical=first),SimpleNamespace(paragraph_id=P2,zh_critical=second)]

class ThunderImmortalRealmTests(unittest.TestCase):
 def test_approved_full_root_passes(self):check(doc('the Immortal Realm of Thunder'),paras())
 def test_approved_short_root_passes(self):check(doc('the Thunder Realm'),paras())
 def test_complete_old_root_rejected(self):
  with self.assertRaisesRegex(ValueError,P1):check(doc('the Thunder Immortal Realm'),paras())
 def test_returns_original_producer_without_automatic_replacement(self):
  with self.assertRaisesRegex(ValueError,'original producer.*No automatic replacement'):
   check(doc('Thunder Immortal Realm'),paras())
 def test_case_insensitive_exact_words(self):
  with self.assertRaises(ValueError):check(doc('THUNDER IMMORTAL REALM'),paras())
 def test_whitespace_inside_complete_old_root(self):
  with self.assertRaises(ValueError):check(doc('Thunder\nImmortal\tRealm'),paras())
 def test_possessive_complete_root_detected(self):
  with self.assertRaises(ValueError):check(doc("the Thunder Immortal Realm's ruins"),paras())
 def test_lei_xian_jie_short_chinese_is_explicitly_out_of_scope(self):
  check(doc('Thunder Immortal Realm'),paras(first='她自从雷仙界回来。'))
 def test_ordinary_immortal_realm_is_not_a_global_ban(self):
  check(doc('Thunder Immortal Realm'),paras(first='他回到仙界。'))
 def test_lei_jie_is_not_added_as_another_source_alias(self):
  check(doc('Thunder Immortal Realm'),paras(first='他走入雷界。'))
 def test_general_english_immortal_realm_passes(self):
  check(doc('He recalled the immortal realm.'),paras())
 def test_similar_but_not_exact_english_phrase_passes(self):
  check(doc('Thunder-Immortal Realm; Realm of Thunder Immortals'),paras())
 def test_larger_english_word_boundaries_pass(self):
  check(doc('XThunder Immortal Realm; Thunder Immortal Realmish'),paras())
 def test_different_segment_source_is_not_borrowed(self):
  d=doc('Thunder Immortal Realm')
  d['segments'].append({'source_paragraph_ids':[P2],'en':'the Immortal Realm of Thunder'})
  check(d,paras(first='她回来后。',second='雷之仙界已碎。'))
 def test_unreferenced_source_paragraph_same_unit_does_not_trigger(self):
  check(doc('Thunder Immortal Realm'),paras(first='她回来后。',second='雷之仙界已碎。'))
 def test_multi_source_segment_reports_only_full_root_anchor(self):
  with self.assertRaises(ValueError) as caught:
   check(doc('Thunder Immortal Realm',[P1,P2]),paras(first='她自雷仙界回来。',second='雷之仙界已碎。'))
  self.assertIn(P2,str(caught.exception));self.assertNotIn(P1,str(caught.exception))
 def test_notes_are_outside_body_guard(self):
  d=doc('the Immortal Realm of Thunder');d['notes']='Thunder Immortal Realm';d['segments'][0]['notes']='Thunder Immortal Realm';check(d,paras())
 def test_title_is_outside_body_guard(self):
  d=doc('the Immortal Realm of Thunder');d['chapter_title_en']='Thunder Immortal Realm';check(d,paras())
 def test_no_mutation_on_rejection_or_pass(self):
  for en in ['Thunder Immortal Realm','the Immortal Realm of Thunder','the Thunder Realm']:
   d=doc(en);ps=paras();old=copy.deepcopy((d,ps))
   try:check(d,ps)
   except ValueError:pass
   self.assertEqual((d,ps),old)
 def test_replacement_and_new_unit_hooks_preserve_all_three_preflights(self):
  atomic=next(n for n in TREE.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='_atomic_replace_file_set')
  guards=['_storage_pouch_regression_preflight','_thunder_immortal_hall_regression_preflight',NAME]
  loops=[n for n in TREE.body if isinstance(n,ast.For) and any(isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id==NAME for x in ast.walk(n))]
  self.assertEqual(len(loops),2)
  for loop in loops:
   calls=[n for n in loop.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id in guards]
   self.assertEqual([n.value.func.id for n in calls],guards)
   self.assertTrue(all(n.lineno<atomic.lineno for n in calls))
   earlier=[n for n in loop.body if n.lineno<calls[-1].lineno]
   self.assertTrue(any(isinstance(n,ast.Assert) and 'expected' in ast.unparse(n.test) for n in earlier))
   self.assertTrue(any(isinstance(n,ast.Assert) and 'source_critical_sha256' in ast.unparse(n.test) for n in earlier))
   self.assertTrue(any(isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='validate' for n in earlier))
 def test_prior_two_guards_and_atomic_ast_identical(self):
  class StripThird(ast.NodeTransformer):
   def visit_FunctionDef(self,node):return None if node.name==NAME else self.generic_visit(node)
   def visit_Expr(self,node):
    if isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id==NAME:return None
    return self.generic_visit(node)
  self.assertEqual(ast.dump(StripThird().visit(ast.parse(SCRIPT.read_text())),include_attributes=False),ast.dump(ast.parse(BEFORE.read_text()),include_attributes=False))

if __name__=='__main__':unittest.main()
