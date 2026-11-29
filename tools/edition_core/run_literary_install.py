"""Replay an actual locally reviewed two-sentence experiment, never formal acceptance."""
import json,time,tempfile,subprocess,sys,hashlib,zipfile,os,argparse
from pathlib import Path
from core import Core,rowsha,same_json_value,enc
from session import Session
from edition_outlet import EditionOutlet
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--repo',type=Path,required=True,help='Read-only input checkout; never modified')
parser.add_argument('--report',type=Path,required=True,help='New report path; never overwrite prior evidence')
args=parser.parse_args()
if args.report.exists():parser.error('report already exists; choose a new path')
REPO=args.repo.resolve();HERE=Path(__file__).resolve().parent
case=json.loads((HERE/'literary_case/case.json').read_text(encoding='utf-8'))
def payload(root):return sum(p.stat().st_size for p in root.rglob('*') if p.is_file())
report={'scope':'real locally reviewed two-sentence preference; isolated full-edition installation, NOT formal production acceptance','literary_decision_seconds_prior_trial':74,'decision_context':'warm known candidate; previous recovery/research excluded, fresh-context challenge not randomized','propagation_timing_boundary':'starts with decision JSON already loaded and preflight original-file hashes completed; includes fresh fact import, basis checking/plan, preparation, publication, capture and complete archive install; excludes one-off full oracle and recovery trials (separately timed)','touched_rows':[x['before']['target_segment_id'] for x in case],'unchanged':'all other text; all three dictionaries; all source/reader notes; no new source corrections (inherited ledger retained by source-first default)','limitations':['global semantic recall unproved','maximum-power issue deliberately unchanged','no new literary acceptance','compressed edition is not a legacy in-place tree installation','not cold/cloud or general 5+2 acceptance']}
# Provenance only, outside timed propagation; no historical admission/replay.
report['input_checkout']=str(REPO)
try: report['input_git_head']=subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip()
except (OSError,subprocess.CalledProcessError): report['input_git_head']=None
watched=[REPO/'translation/en/master/immortal-defiance.bilingual.jsonl',REPO/'translation/en/master/immortal-defiance.en.txt']+[REPO/'data/termbase'/n for n in ('terms.tsv','entities.tsv','aliases.tsv')]
before_hash={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in watched}
with tempfile.TemporaryDirectory(prefix='literary-full-install-') as td:
 root=Path(td);start=time.perf_counter();e=Core(root/'store',REPO);t=time.perf_counter();e.import_project();report['initial_import_seconds']=time.perf_counter()-t;report['initial_store_bytes']=payload(root/'store');e.set_budget(125400135)
 t=time.perf_counter();h,state,base,rows,terms,v=e.snapshot();patch=[];review={}
 for item in case:
  old=item['before'];new=item['after'];i=old['target_segment_id'];assert same_json_value(rows[i],old),'actual current basis drift'
  patch.append({'id':i,'before_sha256':rowsha(old),'after':new});review[i]=rowsha(new)
 plan={'expected_revision':h['revision'],'experiment':True,'unknowns':['Only two sentences locally reviewed; global semantic coverage unproved','No formal literary acceptance; separate maximum-power issue unchanged'],'decision':'literary_case/DECISION.md: isolated local preference','patches':patch,'reviewed':review}
 report['decision_input_loading_and_plan_seconds']=time.perf_counter()-t;del base,rows
 t=time.perf_counter();prepared=e.prepare(plan);report['fact_prepare_seconds']=time.perf_counter()-t;report['prepared_fact_bytes']=payload(root/'store');t=time.perf_counter();e.publish(prepared);report['fact_publish_seconds']=time.perf_counter()-t
 t=time.perf_counter();session=Session(e,True);report['session_capture_seconds']=time.perf_counter()-t;out=EditionOutlet.create(root/'edition');t=time.perf_counter();descriptor=session.install_isolated(out,expected_edition=None);report['complete_output_install_seconds']=time.perf_counter()-t;report['decision_to_complete_output_seconds_including_import']=time.perf_counter()-start
 report['edition_archive_bytes']=(out.root/'CURRENT.edition.zip').stat().st_size;report['installed_total_payload_bytes']=payload(root);report['first_install_bound_fact_plus_archive']=max(report['prepared_fact_bytes'],report['installed_total_payload_bytes'])
 # One benchmark oracle, not a routine full revalidation chain in publication.
 t=time.perf_counter();count=0;notes=0
 with zipfile.ZipFile(out.root/'CURRENT.edition.zip') as z:
  for name,meta in descriptor['members'].items():
   digest=hashlib.sha256();size=0
   with z.open(name) as f:
    while block:=f.read(1024*1024):digest.update(block);size+=len(block)
   assert digest.hexdigest()==meta['sha256'] and size==meta['bytes']
  with z.open('UNACCEPTED/master.bilingual.jsonl') as f:
   assert f.readline().startswith(b'UNACCEPTED DRAFT')
   for line in f:
    row=json.loads(line);assert same_json_value(row,session._rows[row['target_segment_id']]);count+=1;notes+=any('note' in key for key in row)
  assert count==len(session._rows)
  assert z.read('UNACCEPTED/master.en.txt')==session.english().preview_bytes()
  for name in session._terms:assert z.read('UNACCEPTED/dictionary/'+name)==session.glossary(name).preview_bytes()
  assert json.loads(z.read('UNACCEPTED/source-corrections.json'))==session.source_overlay()
 report['full_oracle_seconds']=time.perf_counter()-t;report['matched_records']=count;report['records_with_note_fields_preserved']=notes
 code="""import sys,os,json
from pathlib import Path
from core import Core
from session import Session
from edition_outlet import EditionOutlet
root=Path(sys.argv[1]);e=Core(root/'store',sys.argv[2]);o=EditionOutlet(root/'edition');previous=o.descriptor()['edition_id'];old=os.replace;mode=sys.argv[3]
def replace(src,dst):
 if Path(dst).name=='CURRENT.edition.zip':
  print(json.dumps({'pre_replace_total_bytes':sum(p.stat().st_size for p in root.rglob('*') if p.is_file())}),flush=True)
  if mode=='before':os._exit(81)
  old(src,dst);os._exit(82)
 return old(src,dst)
os.replace=replace
Session(e,True).install_isolated(o,expected_edition=previous)
"""
 report['recovery_trials']=[]
 for mode in ('before','after'):
  old_id=out.descriptor()['edition_id'];t=time.perf_counter();proc=subprocess.run([sys.executable,'-B','-c',code,str(root),str(REPO),mode],capture_output=True,text=True,check=False);assert proc.returncode==(81 if mode=='before' else 82),proc.stderr;observation=json.loads(proc.stdout.strip());current=out.descriptor()['edition_id'];assert (current==old_id)==(mode=='before');recovery=out.recover();elapsed=time.perf_counter()-t
  report['recovery_trials'].append({'kill_point':mode,'process_and_recovery_seconds':elapsed,'pre_replace_total_bytes':observation['pre_replace_total_bytes'],'discarded_stage_bytes':recovery['discarded_uncommitted_stage_bytes'],'old_or_new_complete':True})
 report['observed_peak_payload_bytes']=max([report['first_install_bound_fact_plus_archive']]+[r['pre_replace_total_bytes'] for r in report['recovery_trials']]);report['peak_vs_initial_fact_store']=report['observed_peak_payload_bytes']/report['initial_store_bytes'];report['peak_vs_ready_installed_total']=report['observed_peak_payload_bytes']/report['installed_total_payload_bytes']
 report['source_status']=descriptor['source_view']['status'];report['installed_member_sizes']={k:v['bytes'] for k,v in descriptor['members'].items()}
report['watched_formal_files_unchanged']=before_hash=={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in watched};assert report['watched_formal_files_unchanged']
with args.report.open('x',encoding='utf-8') as out:out.write(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps(report,ensure_ascii=True,indent=2))
