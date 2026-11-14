"""Small pure-function fixtures; never import/run the installation wrapper."""
import ast
import copy
from pathlib import Path
import re
from types import SimpleNamespace
import unittest

SCRIPT=Path(__file__).with_name('install_frozen_m5_batch.py')
TREE=ast.parse(SCRIPT.read_text())
FUNCTION=next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name=='_storage_pouch_regression_preflight')
NS={'re':re}
exec(compile(ast.Module(body=[FUNCTION],type_ignores=[]),str(SCRIPT),'exec'),NS)
check=NS['_storage_pouch_regression_preflight']
P1='SU-000001-P0001';P2='SU-000001-P0002'
def doc(en,source_ids=None):
 return {'source_unit_id':'SU-000001','notes':'','segments':[{'source_paragraph_ids':source_ids or [P1],'en':en}]}
def paras(first='他打开储物袋。',second='他转身离开。'):
 return [SimpleNamespace(paragraph_id=P1,zh_critical=first),SimpleNamespace(paragraph_id=P2,zh_critical=second)]

class StoragePouchTests(unittest.TestCase):
 def test_correct_storage_pouch_passes(self):check(doc('He opened his storage pouch.'),paras())
 def test_correct_plural_passes(self):check(doc('The storage pouches lay open.'),paras())
 def test_singular_wrong_rejected(self):
  with self.assertRaisesRegex(ValueError,'SU-000001-P0001'):check(doc('He opened his bag of holding.'),paras())
 def test_plural_wrong_rejected(self):
  with self.assertRaises(ValueError):check(doc('He opened two bags of holding.'),paras())
 def test_case_and_word_boundaries(self):
  with self.assertRaises(ValueError):check(doc('(BAGS OF HOLDING), he said.'),paras())
 def test_whitespace_inside_exact_phrase(self):
  with self.assertRaises(ValueError):check(doc('a bag\nof\tholding'),paras())
 def test_source_without_pouch_passes(self):check(doc('He carried a bag of holding.'),paras(first='他提着一件东西。'))
 def test_plain_bag_is_not_banned(self):check(doc('He opened the bag.'),paras())
 def test_larger_english_words_are_not_exact_phrase(self):
  check(doc('a handbag of holding; a bag of holdings'),paras())
 def test_notes_do_not_trigger(self):
  d=doc('He opened his storage pouch.');d['notes']='bag of holding';d['segments'][0]['notes']='bags of holding';check(d,paras())
 def test_other_segment_does_not_trigger(self):
  d=doc('He carried a bag of holding.');d['segments'].append({'source_paragraph_ids':[P2],'en':'He opened his storage pouch.'})
  check(d,paras(first='他拿起另一个物件。',second='他打开储物袋。'))
 def test_multi_source_segment_exact_mapping(self):
  with self.assertRaises(ValueError):check(doc('two bags of holding',[P1,P2]),paras(first='他走过来。',second='他打开储物袋。'))
 def test_title_outside_explicit_body_scope(self):
  d=doc('He opened his storage pouch.');d['chapter_title_en']='Bag of Holding';check(d,paras())
 def test_no_automatic_mutation(self):
  d=doc('a bag of holding');before=copy.deepcopy(d)
  with self.assertRaises(ValueError):check(d,paras())
  self.assertEqual(d,before)
 def test_both_hooks_precede_atomic_install(self):
  atomic=[n for n in TREE.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='_atomic_replace_file_set']
  self.assertEqual(len(atomic),1)
  loops=[n for n in TREE.body if isinstance(n,ast.For) and any(isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=='_storage_pouch_regression_preflight' for x in ast.walk(n))]
  self.assertEqual(len(loops),2)
  for loop in loops:
   calls=[n for n in loop.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='_storage_pouch_regression_preflight']
   self.assertEqual(len(calls),1)
   self.assertLess(calls[0].lineno,atomic[0].lineno)
   earlier=[n for n in loop.body if n.lineno<calls[0].lineno]
   self.assertTrue(any(isinstance(n,ast.Assert) and 'expected' in ast.unparse(n.test) for n in earlier))
   self.assertTrue(any(isinstance(n,ast.Assert) and 'source_critical_sha256' in ast.unparse(n.test) for n in earlier))
   self.assertTrue(any(isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='validate' for n in earlier))

if __name__=='__main__':unittest.main()
