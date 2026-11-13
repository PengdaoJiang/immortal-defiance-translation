"""Independent synthetic/AST review only; no wrapper import or real receive/QA."""
import ast,copy,importlib.util,pathlib,unittest
HERE=pathlib.Path(__file__).resolve().parent;P=HERE.parent/'producer'
spec=importlib.util.spec_from_file_location('producer_test_factories',P/'test_scope_notes.py');factory=importlib.util.module_from_spec(spec);spec.loader.exec_module(factory)
T=factory.new
class Tests(unittest.TestCase):
 def test_note_only_complete_replacement_with_unicode_full_hash(self):
  for volume in ('V11','V12'):
   e,b,a,c,p=factory.toy_census(volume);a[0]['segments'][0]['en']=b[0]['segments'][0]['en'];c=c[1:];e['COUNTS']['changed_en']=0
   e['census'](b,a,c,p)
   a[0]['segments'][-1]['notes']+='\nUNAPPROVED TAIL'
   with self.assertRaises(RuntimeError):e['census'](b,a,c,p)
 def test_separate_EN_and_note_files_union_counted_once(self):
  e,b,a,c,p=factory.toy_census('V11');note_path=e['UNIT_PATHS'][0];other='translation/en/units/SU-001769.json'
  second=copy.deepcopy(b[0]);changed=copy.deepcopy(second);changed['segments'][0]['en']='second-file change'
  a[0]['segments'][0]['en']=b[0]['segments'][0]['en'];c[0].update(path=other,after_sha256=e['sha'](changed['segments'][0]['en'].encode()))
  e['UNIT_PATHS'].append(other);e['COUNTS'].update(units=2,changed_unit_files=2);b.append(second);a.append(changed);p[other]=b'toy'
  e['census'](b,a,c,p)
  e['COUNTS']['changed_unit_files']=1
  with self.assertRaises(RuntimeError):e['census'](b,a,c,p)
 def test_notes_cannot_use_EN_label_or_escape_scope(self):
  for mutation in ('label','leadingzero','path','target-new','source-new','presentation','reorder'):
   e,b,a,c,p=factory.toy_census('V12')
   if mutation=='label':c[-1]['field_kind']='en'
   if mutation=='leadingzero':c[-1]['pointer']='/segments/011/notes'
   if mutation=='path':c[-1]['path']='translation/en/units/SU-001788.json'
   if mutation=='target-new':a[0]['segments'][-1]['target_segment_id']='changed'
   if mutation=='source-new':a[0]['segments'][-1]['source_paragraph_ids']=['changed']
   if mutation=='presentation':a[0]['segments'][-1]['presentation']={'unapproved':True}
   if mutation=='reorder':a[0]['segments'][0],a[0]['segments'][1]=a[0]['segments'][1],a[0]['segments'][0]
   with self.assertRaises(RuntimeError,msg=mutation):e['census'](b,a,c,p)
 def test_exact_interior_membership_and_counts_not_endpoints_only(self):
  for volume in ('V09','V11','V12'):
   for mode in ('swap','duplicate','gap','bool-count'):
    e=factory.namespace(T);c=factory.contract(e,volume);u=c['scope']['source_unit_ids']
    if mode=='swap':u[2],u[3]=u[3],u[2]
    if mode=='duplicate':u[3]=u[2]
    if mode=='gap':u[3]='SU-999999'
    if mode=='bool-count':c['counts']['units']=True
    with self.assertRaises(RuntimeError):e['configure'](c)
 def test_nonfunction_existing_definitions_unchanged(self):
  def assignments(t):return {ast.unparse(n.targets[0]):ast.dump(n.value) for n in t.body if isinstance(n,ast.Assign)}
  a,b=assignments(factory.old),assignments(T);self.assertEqual(a,{k:b[k] for k in a});self.assertEqual(set(b)-set(a),{'FINAL_WHOLE_SCOPES','EXISTING_NOTE_REPLACEMENTS'})
  a=[ast.dump(n) for n in factory.old.body if not isinstance(n,(ast.Assign,ast.FunctionDef))];b=[ast.dump(n) for n in T.body if not isinstance(n,(ast.Assign,ast.FunctionDef))];self.assertEqual(a,b)
 def test_real_PCA_QA_guard_rollback_controlflow_retained(self):
  funcs={n.name:n for n in T.body if isinstance(n,ast.FunctionDef)};old={n.name:n for n in factory.old.body if isinstance(n,ast.FunctionDef)}
  for name in set(old)-{'configure','census'}:self.assertEqual(ast.dump(old[name]),ast.dump(funcs[name]),name)
  prepare=funcs['prepare'];calls=[(n.lineno,ast.unparse(n.func)) for n in ast.walk(prepare) if isinstance(n,ast.Call)]
  self.assertEqual(sum(name=='p.validate_translation_units' for _,name in calls),1)
  pos=lambda name:min(line for line,n in calls if n==name)
  self.assertLess(pos('combined.prepare_combined_adjudication'),pos('census'))
  self.assertLess(pos('census'),pos('verify_retained_afters'));self.assertLess(pos('verify_retained_afters'),pos('p.validate_translation_units'))
  apply=ast.unparse(funcs['apply']);self.assertNotIn('validate_translation_units(',apply);self.assertIn('p._install_with_evidence_handoff(payloads, verify=verify_exact_install, handoff=handoff)',apply)
 def test_joint_retention_is_not_waived_by_new_note_permission(self):
  e,b,a,c,p=factory.toy_census('V11')
  for n in T.body:
   if isinstance(n,ast.FunctionDef) and n.name in {'json_pointer','unambiguous','verify_joint_retention'}:
    exec(compile(ast.Module(body=[n],type_ignores=[]),'<pure-original-retention>','exec'),e)
  path=e['UNIT_PATHS'][0];seg=b[0]['segments'][-1];idx=len(b[0]['segments'])-1;ep='/segments/%d/en'%idx;np='/segments/%d/notes'%idx
  en={'operation':'retain','before_present':True,'after_present':True,'before':seg['en'],'after':seg['en'],'pointer':ep}
  notes={'operation':'add','before_present':False,'before':None,'after_present':True,'after':seg['notes'],'pointer':np}
  delta={'changes':[dict(path=path,target_segment_id=seg['target_segment_id'],source_paragraph_ids=seg['source_paragraph_ids'],en=en,notes=notes)]}
  declaration={'selector':'/changes/0','en_selector':'/changes/0/en/after','notes_selector':'/changes/0/notes/after','target_path':path,'target_segment_id':seg['target_segment_id'],'target_en_pointer':ep,'target_notes_pointer':np,'complete_note_bytes':len(seg['notes'].encode()),'complete_note_sha256':e['sha'](seg['notes'].encode()),'disposition':'keep complete joint object'}
  e['verify_joint_retention'](delta,[declaration],b,copy.deepcopy(b),[],set())
  # The new census admits this accepted note address, but a mandatory joint
  # keep claim must still reject its replacement; no implicit supersession.
  e['census'](b,a,c,p)
  with self.assertRaises(RuntimeError):e['verify_joint_retention'](delta,[declaration],b,a,[],set())
if __name__=='__main__':unittest.main(verbosity=2)
