"""Small five-package compatibility of the frozen actual-C format function.

No opinions/default acceptance are created. The real C must author all decisions,
run this in its still-active job, then confirm the exact resulting bytes itself.
"""
import sys
sys.dont_write_bytecode=True
import argparse, ast, json
from pathlib import Path
from prepare_reading import pipeline, digest, ROOT, JOB, file_ref

SOURCE=ROOT/'build/cli-construction/m3-places-reading-titles-format-sol-20261015/job-01/prepare_titles_format.py'
def encode(v):return (json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode('utf8')
def compare(scope,signed,expected):
 boundary=json.loads((JOB/scope/'reuse-boundary.json').read_bytes())
 raw=Path(signed).read_bytes();assert digest(raw)==expected,'exact delivered signed P hash mismatch'
 p=json.loads(raw);old=json.loads((ROOT/boundary['exact_unsigned_P']['path']).read_bytes())
 assert p.get('producer_task_id') and p['mechanical_preparation']['final_producer_confirmed'] is True,'actual signed P required'
 assert p['producer_task_id']==old['mechanical_preparation']['intended_actual_producer_task_id']
 differences=[]
 for key in ['batch_id','subject_sha256','input_manifest_sha256','item_records']:
  if p[key]!=old[key]:differences.append(key)
 def attachments(xs):
  return [{k:v for k,v in x.items() if k!='candidate_local_path'} for x in xs]
 if attachments(p['attachments'])!=attachments(old['attachments']):differences.append('attachments')
 assert not differences,('literary/attachment drift; main task must deliver exact difference and necessary reading before format',differences)
 return p,old
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--scope',choices=['ARTIFACTS','SPECIES','ABILITIES','MATERIALS','OTHER'],required=True)
 ap.add_argument('--signed-producer',required=True);ap.add_argument('--expected-p-sha256',required=True)
 ap.add_argument('--c-log',required=True);ap.add_argument('--format-existing-review',required=True)
 ap.add_argument('--out-dir',required=True);a=ap.parse_args()
 p,old=compare(a.scope,a.signed_producer,a.expected_p_sha256)
 authored=json.loads(Path(a.format_existing_review).read_bytes())
 assert authored.get('producer_receipt_id'),'actual P receipt must be supplied by main task, never use a reservation as receipt evidence'
 for row in authored['item_reviews']:
  assert isinstance(row.get('reason'),str) and row['reason'].strip(),('real C reason missing',row.get('item_id'))
 cjob=Path(a.c_log).resolve().parent
 assert Path(a.c_log).name=='stdout.jsonl' and cjob!=JOB
 target=Path(a.out_dir).resolve()
 assert target.is_relative_to(cjob) and not target.exists(),'new output within actual C own job only'
 def format_target(path):
  assert Path(path).resolve()==target
  return target
 def checked_producer(path):return compare(a.scope,path,a.expected_p_sha256)
 tree=ast.parse(SOURCE.read_text('utf8'));node=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='format_review')
 code=ast.get_source_segment(SOURCE.read_text('utf8'),node)
 # Scope constants and exact history fields are the only substitutions to the
 # already frozen actual-opinion schema/membership/identity formatting method.
 code=code.replace("json.loads((SOURCE_JOB/'counter-review.predecessor.json').read_bytes())", "json.loads((JOB/scope/'C-format-predecessor.json').read_bytes())")
 begin=code.index('    inherited={');end=code.index('    target.mkdir',begin)
 code=code[:begin]+"""    history=json.loads((JOB/scope/'selected-source-bindings.json').read_bytes())
    r['inherited_records_asset_exact']=file_ref(JOB/scope/'inherited-records.jsonl')
    r['original_complete_chains_exact']=history['chains']
    r['prepared_unsigned_P_exact']=predecessor['producer_output_sha256']
    r['signed_vs_unsigned_root_metadata_difference']={k:{'unsigned':old.get(k),'signed':p.get(k)} for k in set(old)|set(p) if k not in {'item_records','attachments'} and old.get(k)!=p.get(k)}
"""+code[end:]
 env={'format_target':format_target,'checked_producer':checked_producer,'SUBJECT':p['subject_sha256'],
  'MANIFEST':p['input_manifest_sha256'],'json':json,'Path':Path,'JOB':JOB,'scope':a.scope,
  'C_OUTPUT_ROOT':cjob/'unused-fixed-legacy-output-root','digest':digest,'pipeline':pipeline,
  'SOURCE_JOB':JOB/a.scope,'encode':encode,'file_ref':file_ref}
 exec(compile(code,str(SOURCE),'exec'),env);env['format_review'](a)
if __name__=='__main__':main()
