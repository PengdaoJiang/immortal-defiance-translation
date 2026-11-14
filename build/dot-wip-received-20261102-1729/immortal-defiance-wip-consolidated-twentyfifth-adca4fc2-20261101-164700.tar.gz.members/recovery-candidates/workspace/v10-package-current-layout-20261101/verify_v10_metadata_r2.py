#!/usr/bin/env python3
"""Metadata-r2 narrow tests only. No native QA/233 rerun, prepare or installer main."""
from pathlib import Path
from copy import deepcopy
from types import SimpleNamespace
import argparse,ast,hashlib,importlib.util,json,subprocess,sys,tempfile
sys.dont_write_bytecode=True
C=Path(__file__).resolve().parent

def identity(path):
 raw=path.read_bytes();return {'path':str(path),'sha256':hashlib.sha256(raw).hexdigest().upper(),'bytes':len(raw)}
def load(path):
 spec=importlib.util.spec_from_file_location('v10_r2_narrow_test',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--repo',required=True);a=ap.parse_args();root=Path(a.repo).resolve()
 before={str(path):identity(path) for path in C.iterdir() if path.is_file() and not path.name.endswith('_r2.py') and not path.name.startswith('R2-') and path.name!=Path(__file__).name}
 protected=[root/'data/editorial/m5/local-20261031/v10-1596-1603/volume-input-manifest.json',root/'data/governance/task-receipts.tsv',root/'data/editorial/translation-work-packages.json']
 before.update({str(path):identity(path) for path in protected})
 checks=[]
 def passed(name,**extra):checks.append({'case':name,'passed':True,**extra})
 def rejects(name,call,contains=None):
  try:call()
  except (RuntimeError,ValueError) as e:
   if contains:assert contains in str(e),(name,str(e))
   passed(name,rejected=True,message=str(e)[:220]);return
  raise AssertionError('Invalid metadata accepted: '+name)
 code=[C/'preview_v10_m5_inputs_r2.py',C/'install_v10_m5_producer_r2.py']
 for path in code:
  compile(path.read_bytes(),str(path),'exec')
  result=subprocess.run([sys.executable,'-B',str(path),'--help'],capture_output=True,text=True,check=True);assert 'usage:' in result.stdout
 passed('r2 syntax/help/exact sibling import only; no preparation or installer main')
 m=load(code[1]);q=m.q
 raw=(root/q.R1_MANIFEST).read_bytes();baseline=json.loads(raw)
 assert (q.digest(raw),len(raw))==(q.R1_SHA256,q.R1_BYTES)
 assert q.DOMAIN==q.R1_MANIFEST.replace('.json','-r2.json')
 assert q.MECHANICAL_PREPARER=='/root' and q.TECHNICAL_TOOL_AUTHOR_TASK_ID=='/root/prepare_v10_package_layout'
 class MemoryInputs:
  """Only exact current r1 bytes and optional fixture r2, never a file write."""
  def __init__(self,r1=raw,r2=None):self.r1=r1;self.r2=r2
  def read(self,name):
   if name==q.R1_MANIFEST:return self.r1
   if name==q.DOMAIN and self.r2 is not None:return self.r2
   raise RuntimeError('Unexpected metadata fixture edge: '+name)
 memory=MemoryInputs();assert q.read_exact_r1_manifest(memory)==baseline
 corrected=q.exact_r2_metadata(baseline)
 assert corrected['prepared_at_utc']==q.R1_PREPARED_AT_UTC and corrected['m5_subject_sha256']==q.R1_SUBJECT
 assert corrected['prepared_by']==corrected['mechanical_preparer_task_id']=='/root'
 assert corrected['technical_tool_author_task_id']==q.TECHNICAL_TOOL_AUTHOR_TASK_ID and corrected['proposed_domain_path']==q.DOMAIN
 changed={k for k in set(corrected)|set(baseline) if k not in baseline or corrected[k]!=baseline[k]}
 assert changed==q.R2_ALLOWED_FIELDS and q.validate_r2_manifest(memory,corrected)==corrected
 passed('exact r1 to r2 four-field metadata correction; real original time/subject and all unlisted values unchanged',changed_fields=sorted(changed))
 current=deepcopy(baseline);current.update(prepared_by='/root',mechanical_preparer_task_id='/root',proposed_domain_path=q.DOMAIN,prepared_at_utc='2026-11-01T06:25:00+00:00')
 assert q.r2_manifest_for_current(memory,current,q.DOMAIN)==corrected
 passed('current native-candidate bridge preserves original actual preparation time, never uses rerun time')
 for name,value in [('r1 path',q.R1_MANIFEST),('arbitrary revision',q.DOMAIN.replace('-r2','-r3')),('different batch',q.DOMAIN.replace('1596-1603','1588-1595')),('different date',q.DOMAIN.replace('20261031','20261101')),('path traversal',q.DOMAIN.replace('/volume-','/../volume-')),('absolute path',str(root/q.DOMAIN))]:
  rejects('bridge rejects '+name,lambda value=value:q.r2_manifest_for_current(memory,current,value))
 for key,value in [('prepared_by',q.TECHNICAL_TOOL_AUTHOR_TASK_ID),('mechanical_preparer_task_id',q.TECHNICAL_TOOL_AUTHOR_TASK_ID),('technical_tool_author_task_id','/root'),('proposed_domain_path',q.R1_MANIFEST),('prepared_at_utc','2026-11-01T06:25:00Z'),('m5_subject_sha256','0'*64),('schema_version',True),('artifact','changed'),('extra_unlisted','not allowed')]:
  bad=deepcopy(corrected);bad[key]=value;rejects('r2 rejects changed '+key,lambda bad=bad:q.validate_r2_manifest(memory,bad))
 for key in ('prepared_by','mechanical_preparer_task_id','technical_tool_author_task_id','proposed_domain_path'):
  bad=deepcopy(corrected);del bad[key];rejects('r2 rejects missing '+key,lambda bad=bad:q.validate_r2_manifest(memory,bad))
 for key in ('inputs','files','summary','scoped_status_evidence','scope','production_responsibility','volume_metadata_input','current_required_successors','final_current_successors','metadata_boundary','limits'):
  bad=deepcopy(corrected);bad[key]={'SYNTHETIC_STALE':key};rejects('r2 rejects altered substantive '+key,lambda bad=bad:q.validate_r2_manifest(memory,bad))
 bad=deepcopy(current);bad['files']=[];rejects('current bridge rejects changed native current files',lambda:q.r2_manifest_for_current(memory,bad,q.DOMAIN))
 bad=deepcopy(current);bad['extra']='unexpected';rejects('current bridge rejects extra substantive schema field',lambda:q.r2_manifest_for_current(memory,bad,q.DOMAIN))
 bad=deepcopy(current);bad['prepared_by']=q.TECHNICAL_TOOL_AUTHOR_TASK_ID;rejects('current bridge rejects wrong actual preparer',lambda:q.r2_manifest_for_current(memory,bad,q.DOMAIN))
 rejects('retained r1 whitespace drift',lambda:q.read_exact_r1_manifest(MemoryInputs(raw+b' ')))
 rejects('retained r1 value drift',lambda:q.read_exact_r1_manifest(MemoryInputs(raw.replace(b'06:20:05',b'06:20:06',1))))
 args=SimpleNamespace(producer_task_id=q.ACTUAL_PRODUCER,input_manifest_path=q.DOMAIN,dossier_path=str(Path(q.DOMAIN).parent/'volume-producer-dossier.md'),input_sha256='A'*64,dossier_sha256='B'*64,receipt_id='RCP-20000101-9999',confirmed_at='2000-01-01T00:00:00Z')
 m.frozen_arguments(args)
 for path in (q.R1_MANIFEST,q.DOMAIN.replace('-r2','-r3')):
  wrong=deepcopy(args);wrong.input_manifest_path=path;rejects('installer frozen args rejects non-r2 path '+Path(path).name,lambda wrong=wrong:m.frozen_arguments(wrong))
 serialized=(json.dumps(corrected,ensure_ascii=False,indent=2)+'\n').encode();args.input_sha256=q.digest(serialized)
 assert m.compare_frozen_manifest(MemoryInputs(r2=serialized),args,corrected)==corrected
 passed('installer comparison accepts exact r2 parsed content and actual frozen SHA; no actual manifest written')
 wrong=deepcopy(corrected);wrong['prepared_by']=q.TECHNICAL_TOOL_AUTHOR_TASK_ID;badraw=json.dumps(wrong).encode();badargs=deepcopy(args);badargs.input_sha256=q.digest(badraw)
 rejects('installer rejects wrong preparer even with matching caller-supplied new SHA',lambda:m.compare_frozen_manifest(MemoryInputs(r2=badraw),badargs,corrected))
 wrong=deepcopy(corrected);wrong['inputs']=[];badraw=json.dumps(wrong).encode();badargs=deepcopy(args);badargs.input_sha256=q.digest(badraw)
 rejects('installer rejects changed input payload even with matching caller-supplied new SHA',lambda:m.compare_frozen_manifest(MemoryInputs(r2=badraw),badargs,corrected))
 # Static equivalence is narrow evidence, not another run of native/current QA.
 def functions(path):return {x.name:x for x in ast.parse(path.read_bytes()).body if isinstance(x,ast.FunctionDef)}
 prior=functions(C/'preview_v10_m5_inputs_final.py');now=functions(code[0])
 for name in set(prior)-{'content_candidate'}:assert ast.dump(prior[name])==ast.dump(now[name]),name
 amended=deepcopy(now['content_candidate']);removed=[x for x in amended.body if isinstance(x,ast.Assign) and isinstance(x.value,ast.Call) and isinstance(x.value.func,ast.Name) and x.value.func.id=='r2_manifest_for_current'];assert len(removed)==1
 amended.body.remove(removed[0]);assert ast.dump(amended)==ast.dump(prior['content_candidate'])
 passed('all prior source/notes/scoped-native-QA/subject functions unchanged; content_candidate adds only exact r2 conversion after native work')
 prior=functions(C/'install_v10_m5_producer_final.py');now=functions(code[1])
 for name in set(prior)-{'compare_frozen_manifest','main'}:assert ast.dump(prior[name])==ast.dump(now[name]),name
 amended_main=deepcopy(now['main'])
 summaries=[node for node in ast.walk(amended_main) if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='summary' for t in node.targets)]
 assert len(summaries)==1 and isinstance(summaries[0].value,ast.Dict)
 summary=summaries[0].value;positions={key.value:i for i,key in enumerate(summary.keys) if isinstance(key,ast.Constant)}
 author=summary.values[positions['tooling_author_task_id']];executor=summary.values[positions['actual_executor_task_id_declared']]
 assert isinstance(author,ast.Attribute) and author.value.id=='q' and author.attr=='TECHNICAL_TOOL_AUTHOR_TASK_ID'
 assert isinstance(executor,ast.Attribute) and executor.value.id=='args' and executor.attr=='executor_task_id'
 output={key:eval(compile(ast.Expression(summary.values[positions[key]]),'<synthetic summary field>','eval'),{'q':q,'args':SimpleNamespace(executor_task_id='/root')}) for key in ('tooling_author_task_id','actual_executor_task_id_declared')}
 assert output=={'tooling_author_task_id':'/root/prepare_v10_package_layout','actual_executor_task_id_declared':'/root'}
 passed('summary output distinguishes technical tool author from actual root executor',output_fields=output)
 author.attr='MECHANICAL_PREPARER'
 assert ast.dump(amended_main)==ast.dump(prior['main'])

 amended=deepcopy(now['compare_frozen_manifest']);removed=[x for x in amended.body if isinstance(x,ast.Expr) and isinstance(x.value,ast.Call) and isinstance(x.value.func,ast.Attribute) and x.value.func.attr=='validate_r2_manifest'];assert len(removed)==1
 amended.body.remove(removed[0]);assert ast.dump(amended)==ast.dump(prior['compare_frozen_manifest'])
 passed('native receipt/assembler/atomic verification/rollback and frozen-dossier functions unchanged; only comparator exact r2 guard and summary author-value correction differ')
 with tempfile.TemporaryDirectory(prefix='r2-code-lock-',dir=C) as td:
  f=Path(td);(f/code[1].name).write_bytes(code[1].read_bytes());(f/code[0].name).write_bytes(code[0].read_bytes()+b'\n# SYNTHETIC tamper\n')
  result=subprocess.run([sys.executable,'-B',str(f/code[1].name),'--help'],capture_output=True,text=True);assert result.returncode and 'Exact V10 scoped preview dependency changed' in result.stderr
 passed('r2 installer exact sibling SHA rejects modified r2 preview before import')
 assert all(identity(Path(path))==value for path,value in before.items())
 passed('r1 formal manifest, prior tools/artifacts, registry and package control unchanged')
 report={'scope':'Only exact r2 metadata/path inheritance; not another233 or literary review','passed_cases':len(checks),'checks':checks,'r1':{'path':q.R1_MANIFEST,'sha256':q.R1_SHA256,'bytes':q.R1_BYTES},'real_prepared_at_utc':q.R1_PREPARED_AT_UTC,'unchanged_subject':q.R1_SUBJECT,'allowed_changed_fields':sorted(q.R2_ALLOWED_FIELDS),'preserved_before_after':list(before.values()),'not_run':['actual prepare/r2 generation','actual installer/default preflight','native/current-volume QA rerun','233 rerun','literary review','formal writes/install','receipt allocation/assembly/registration','Git writes','upload']}
 out=C/'R2-narrow-tests.json';out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'passed':True,'cases':len(checks),'report':identity(out)}))
if __name__=='__main__':main()
