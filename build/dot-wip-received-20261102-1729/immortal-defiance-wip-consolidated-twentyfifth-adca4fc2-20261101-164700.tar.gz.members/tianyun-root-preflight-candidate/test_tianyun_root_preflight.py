"""Bounded pure guards and installer structure; never import/run the installer."""
import ast
import copy
import hashlib
from pathlib import Path
import re
from types import SimpleNamespace
import unittest

HERE=Path(__file__).parent
SCRIPT=HERE/'install_frozen_m5_batch.py'
BEFORE=HERE/'install_frozen_m5_batch.before.py'
TREE=ast.parse(SCRIPT.read_text())
PERSON='_tianyunzi_regression_preflight'
SCHOOL='_tianyun_school_regression_preflight'
ADDED={PERSON,SCHOOL}
OLD=['_storage_pouch_regression_preflight','_thunder_immortal_hall_regression_preflight',
     '_thunder_immortal_realm_regression_preflight']
NS={'re':re}
for node in TREE.body:
 if isinstance(node,ast.FunctionDef) and node.name in ADDED:
  exec(compile(ast.Module(body=[node],type_ignores=[]),str(SCRIPT),'exec'),NS)
person=NS[PERSON];school=NS[SCHOOL]
P1='SU-000981-P0002';P2='SU-000981-P0003'
def doc(en,ids=None):
 return {'source_unit_id':'SU-000981','segments':[{'source_paragraph_ids':ids or [P1],'en':en}]}
def paras(first='天运子含笑点头。',second='众人等候。'):
 return [SimpleNamespace(paragraph_id=P1,zh_critical=first),SimpleNamespace(paragraph_id=P2,zh_critical=second)]
def both(d,ps):
 school(d,ps);person(d,ps)

class TianyunRootTests(unittest.TestCase):
 def test_approved_person_and_school_pass(self):
  both(doc('Tianyunzi smiled.'),paras())
  both(doc('He entered the Tianyun School.'),paras('他进入天运宗。'))
 def test_person_case_whitespace_punctuation_and_possessive_rejected(self):
  for en in ['Heavenly Fortune smiled.','“HEAVENLY FORTUNE,” he said.',
             'Heavenly\nFortune frowned.',"Heavenly Fortune's sleeve",'Heavenly Fortune’s sleeve']:
   with self.subTest(en=en),self.assertRaisesRegex(ValueError,'Tianyunzi regression.*SU-000981-P0002'):
    person(doc(en),paras())
 def test_school_case_whitespace_punctuation_and_possessive_rejected(self):
  for en in ['Heavenly Fortune School','(HEAVENLY FORTUNE SCHOOL).',
             'Heavenly\nFortune\tSchool',"Heavenly Fortune School's disciples",'Heavenly Fortune School’s disciples']:
   with self.subTest(en=en),self.assertRaisesRegex(ValueError,'Tianyun-School regression.*SU-000981-P0002'):
    school(doc(en),paras('他进入天运宗。'))
 def test_normal_planet_and_planet_possessives_always_pass(self):
  for zh in ['天运星上。','天运子遥望远方。','天运子来到天运星。']:
   for en in ['Heavenly Fortune Planet','“HEAVENLY FORTUNE PLANET,”',
              'Heavenly\nFortune\tPlanet',"Heavenly Fortune Planet's sphere",'Heavenly Fortune Planet’s sphere']:
    with self.subTest(zh=zh,en=en):both(doc(en),paras(zh))
 def test_complete_school_is_not_reclassified_as_person(self):
  person(doc('Heavenly Fortune School'),paras())
  person(doc('HEAVENLY\nFORTUNE\tSCHOOL'),paras())
 def test_conditionally_clear_short_place_passes(self):
  for en in ['They returned to Heavenly Fortune.',"Heavenly Fortune's sphere",'“HEAVENLY FORTUNE!”']:
   with self.subTest(en=en):both(doc(en),paras('他们返回天运星。'))
 def test_short_place_in_person_place_segment_is_not_forced_into_person(self):
  both(doc('Tianyunzi returned to Heavenly Fortune.'),paras('天运子回到天运星。'))
 def test_mixed_source_deliberately_misses_person_regression(self):
  for other in ['天运星','天运宗','天运','天运之力']:
   with self.subTest(other=other):person(doc('Heavenly Fortune watched.'),paras('天运子看向'+other+'。'))
 def test_mixed_school_regression_still_detected(self):
  with self.assertRaisesRegex(ValueError,'Tianyun-School regression'):
   both(doc('Heavenly Fortune stood at the Heavenly Fortune School on Heavenly Fortune Planet.'),
        paras('天运子站在天运星上的天运宗。'))
 def test_multiple_person_mentions_do_not_force_ambiguity(self):
  with self.assertRaises(ValueError):person(doc('Heavenly Fortune watched Heavenly Fortune.'),paras('天运子望着天运子。'))
 def test_chinese_noun_extension_substrings_are_not_person_proof(self):
  for suffix in ['弟','孙','女','嗣','民','侄']:
   with self.subTest(suffix=suffix):both(doc('Heavenly Fortune watched.'),paras('天运子'+suffix+'聚集在此。'))
 def test_true_person_plus_ambiguous_extension_also_skips(self):
  person(doc('Heavenly Fortune watched.'),paras('天运子看向天运子弟。'))
 def test_person_followed_by_normal_de_disciple_construction_remains_detectable(self):
  with self.assertRaises(ValueError):person(doc("Heavenly Fortune's disciple"),paras('天运子的弟子。'))
 def test_other_source_owner_without_person_cannot_trigger_person_guard(self):
  for zh in ['天运宗弟子。','天运星上。','天运流转。','众人等候。']:
   with self.subTest(zh=zh):person(doc('Heavenly Fortune watched.'),paras(zh))
 def test_school_guard_requires_its_exact_chinese_owner(self):
  for zh in ['天运子站立。','天运星上。','另一宗门。','天运子弟。']:
   with self.subTest(zh=zh):school(doc('Heavenly Fortune School'),paras(zh))
 def test_unreferenced_same_unit_source_never_triggers(self):
  both(doc('Heavenly Fortune'),paras('众人等候。','天运子站立。'))
  both(doc('Heavenly Fortune School'),paras('众人等候。','天运宗弟子。'))
 def test_different_segment_source_is_not_borrowed(self):
  d=doc('Heavenly Fortune')
  d['segments'].append({'source_paragraph_ids':[P2],'en':'Tianyunzi watched.'})
  both(d,paras('众人等候。','天运子站立。'))
 def test_multi_source_person_place_is_conservatively_skipped(self):
  person(doc('Heavenly Fortune watched.',[P1,P2]),paras('天运子站立。','天运星在前。'))
 def test_multi_source_clear_person_reports_actual_anchor_only(self):
  with self.assertRaises(ValueError) as caught:
   person(doc('Heavenly Fortune watched.',[P1,P2]),paras('众人等候。','天运子站立。'))
  self.assertIn(P2,str(caught.exception));self.assertNotIn(P1,str(caught.exception))
 def test_multi_source_school_reports_actual_anchor_only(self):
  with self.assertRaises(ValueError) as caught:
   school(doc('Heavenly Fortune School',[P1,P2]),paras('众人等候。','天运宗弟子。'))
  self.assertIn(P2,str(caught.exception));self.assertNotIn(P1,str(caught.exception))
 def test_notes_and_title_are_outside_body_scope(self):
  d=doc('Tianyunzi entered the Tianyun School.')
  d['notes']='Heavenly Fortune; Heavenly Fortune School'
  d['chapter_title_en']='Heavenly Fortune School'
  d['segments'][0]['notes']='Heavenly Fortune'
  both(d,paras('天运子进入天运宗。'))
 def test_larger_english_words_are_not_complete_matches(self):
  for en in ['XHeavenly Fortune','Heavenly Fortunes','Heavenly Fortunely']:
   with self.subTest(en=en):person(doc(en),paras())
  for en in ['XHeavenly Fortune School','Heavenly Fortune Schoolhouse','Heavenly Fortune Schools']:
   with self.subTest(en=en):school(doc(en),paras('天运宗。'))
 def test_nonwhitespace_internal_punctuation_is_not_silently_normalized(self):
  person(doc('Heavenly-Fortune'),paras())
  school(doc('Heavenly-Fortune School'),paras('天运宗。'))
 def test_english_match_without_source_is_not_a_global_ban(self):
  both(doc('Heavenly Fortune; Heavenly Fortune School'),paras('这里是另一所学校。'))
 def test_omitted_or_other_rejected_english_names_are_not_new_scope(self):
  person(doc('Tianyun; Master Destiny'),paras())
  school(doc('School of Heavenly Fortune'),paras('天运宗。'))
 def test_no_mutation_and_errors_return_original_producer(self):
  for check,zh,en in [(person,'天运子含笑。','Heavenly Fortune'),
                      (school,'天运宗开启。','Heavenly Fortune School')]:
   d=doc(en);ps=paras(zh);before=copy.deepcopy((d,ps))
   with self.assertRaisesRegex(ValueError,'original producer.*No automatic replacement'):check(d,ps)
   self.assertEqual((d,ps),before)
  d=doc('Tianyunzi');ps=paras();before=copy.deepcopy((d,ps));both(d,ps);self.assertEqual((d,ps),before)
 def test_both_paths_run_new_guards_after_old_three_and_before_atomic(self):
  atomic=[n for n in TREE.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call)
          and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='_atomic_replace_file_set']
  self.assertEqual(len(atomic),1)
  loops=[n for n in TREE.body if isinstance(n,ast.For) and any(isinstance(x,ast.Call)
         and isinstance(x.func,ast.Name) and x.func.id==PERSON for x in ast.walk(n))]
  self.assertEqual(len(loops),2)
  for loop in loops:
   calls=[n for n in loop.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call)
          and isinstance(n.value.func,ast.Name) and n.value.func.id in set(OLD)|ADDED]
   self.assertEqual([n.value.func.id for n in calls],OLD+[SCHOOL,PERSON])
   self.assertTrue(all(n.lineno<atomic[0].lineno for n in calls))
   earlier=[n for n in loop.body if n.lineno<calls[0].lineno]
   self.assertTrue(any(isinstance(n,ast.Assert) and 'expected' in ast.unparse(n.test) for n in earlier))
   self.assertTrue(any(isinstance(n,ast.Assert) and 'source_critical_sha256' in ast.unparse(n.test) for n in earlier))
   self.assertTrue(any(isinstance(n,ast.Expr) and isinstance(n.value,ast.Call)
                       and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='validate' for n in earlier))
 def test_old_three_and_entire_atomic_logic_ast_unchanged(self):
  class StripAdded(ast.NodeTransformer):
   def visit_FunctionDef(self,node):return None if node.name in ADDED else self.generic_visit(node)
   def visit_Expr(self,node):
    if isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id in ADDED:return None
    return self.generic_visit(node)
  self.assertEqual(ast.dump(StripAdded().visit(ast.parse(SCRIPT.read_text())),include_attributes=False),
                   ast.dump(ast.parse(BEFORE.read_text()),include_attributes=False))
 def test_old_three_exact_function_bytes_unchanged(self):
  before=BEFORE.read_text();after=SCRIPT.read_text();bt=ast.parse(before)
  for name in OLD:
   b=next(n for n in bt.body if isinstance(n,ast.FunctionDef) and n.name==name)
   a=next(n for n in TREE.body if isinstance(n,ast.FunctionDef) and n.name==name)
   self.assertEqual(ast.get_source_segment(before,b),ast.get_source_segment(after,a))
 def test_baseline_is_exact_requested_5853_byte_version(self):
  b=BEFORE.read_bytes();self.assertEqual(len(b),5853)
  self.assertEqual(hashlib.sha256(b).hexdigest(),'f234a4c58e12249040fb243ad1b4a322f28808076b8a6926325f459f161455c1')

if __name__=='__main__':unittest.main()
