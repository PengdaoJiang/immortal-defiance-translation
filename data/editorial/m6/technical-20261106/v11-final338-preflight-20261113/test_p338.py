import ast,copy,hashlib,json,re,types,unittest
from pathlib import Path,PurePosixPath,PureWindowsPath
from datetime import datetime,timedelta,timezone
R=Path(__file__).resolve().parents[5];O=Path(__file__).resolve().parent
P='data/editorial/m6/v11/volume-producer-final-338-20261113/'
raw=(R/(P+'output-locks.json')).read_text();original=json.loads(raw)
names={'_v12_p61_observed_subject','_v11_p338_observed_subject','_parse_dossier_subject_sha256','_parse_timezone_aware_iso8601','is_canonical_codex_task_id','handoff_file_refs','_matches_v07_narrow_confirmation'}
ns=dict(json=json,copy=copy,hashlib=hashlib,re=re,datetime=datetime,timedelta=timedelta,timezone=timezone,Any=object,PurePosixPath=PurePosixPath,PureWindowsPath=PureWindowsPath,CANONICAL_CODEX_TASK_ID_PATTERN=re.compile(r'(?:/root(?:/[a-z0-9_]+)*|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})'))
tree=ast.parse((O/'pipeline_governance.py').read_text())
exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names],type_ignores=[]),'isolated-candidate','exec'),ns)
parse=ns['_parse_dossier_subject_sha256'];observed=ns['_v11_p338_observed_subject'];expected=original['producer_task_id']
class P338(unittest.TestCase):
 def test_actual_root(self):self.assertEqual(parse(raw,suffix='.json',expected_producer_task_id=expected),original['candidate_subject_sha256'])
 def test_wrong_author(self):self.assertIsNone(parse(raw,suffix='.json',expected_producer_task_id='/root/other'))
 def test_order_whitespace(self):self.assertEqual(observed(json.dumps(dict(reversed(list(original.items())))),expected),original['candidate_subject_sha256'])
 def test_every_top_level_mutation(self):
  for k in original:
   changed=copy.deepcopy(original);changed[k]=None
   self.assertIsNone(observed(json.dumps(changed),expected),k)
 def test_fake_readback_extra(self):
  d=copy.deepcopy(original);d['producer_confirmation']['new_claim']=True;self.assertIsNone(observed(json.dumps(d),expected))
 def test_duplicate_nested(self):
  bad=raw.replace('"changed_en": 337','"changed_en": 337, "changed_en": 337');self.assertIsNone(observed(bad,expected));self.assertIsNone(parse(bad,suffix='.json',expected_producer_task_id=expected))
 def test_nan(self):self.assertIsNone(observed(raw[:-2]+',"x": NaN}',expected))
 def test_unchanged_other_functions(self):
  old={x.name:ast.dump(x,include_attributes=False) for x in ast.parse((R/'scripts/pipeline_governance.py').read_text()).body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))}
  new={x.name:ast.dump(x,include_attributes=False) for x in tree.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))}
  self.assertEqual(set(new)-set(old),{'_v11_p338_observed_subject'})
  for k in old:
   if k!='_parse_dossier_subject_sha256':self.assertEqual(old[k],new[k],k)
 def test_current_wrapper_reads_fields(self):
  def need(ok,m):
   if not ok:raise ValueError(m)
  w=ast.parse((R/'../volume-scope-candidate-20261110/receive_volume.py').read_text());fn=next(x for x in w.body if isinstance(x,ast.FunctionDef) and x.name=='producer_freeze_fields');w_ns=dict(json=json,need=need)
  exec(compile(ast.Module(body=[fn],type_ignores=[]),'isolated-unchanged-wrapper','exec'),w_ns)
  got=w_ns['producer_freeze_fields'](original,types.SimpleNamespace(**ns),expected)
  self.assertEqual(got,(original['first_frozen_at_utc'],original['current_installed_subject_sha256'],original['candidate_subject_sha256']))
if __name__=='__main__':unittest.main()
