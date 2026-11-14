"""Exercise actual historical signed M2 input checks, never produce a receipt."""
import csv,io,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; sys.path[:0]=[str(HERE/'domain-s5-frozen'),str(HERE.parent/'source-successor-tech')]
from scripts import novel_pipeline as p
from scripts import editorial_delta as editorial
root=(HERE/'new-m1-fixture').resolve();old=p.ROOT
for name,value in list(vars(p).items()):
 if isinstance(value,Path):
  try:relative=value.relative_to(old)
  except ValueError:continue
  setattr(p,name,p.Path(root/relative))
p.ROOT=p.Path(root)
def git(commit,path):return subprocess.check_output(['git','--no-replace-objects','-C',str(root),'show',f'{commit}:{path}'])
commit='981dc05ba1107551270a3ad3f05d25d1cedb414f'; doc=json.loads(git(commit,'data/editorial/m2-chinese-nomenclature-snapshot.json')); registry=git(commit,'data/governance/task-receipts.tsv')
rows=list(csv.DictReader(io.StringIO(registry.decode()),delimiter='\t')); ids={r['receipt_id'] for r in rows if r['stage']=='M1' and r['role']=='adjudicator' and r['status']=='accepted'}; ids.add(doc['adjudication_receipt_id'])
def reader(logical):
 if logical=='data/governance/task-receipts.tsv':return registry
 if logical=='data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/counter-review.json':return git(commit,logical)
 return (root/logical).read_bytes()
report=p._pipeline_governance.validate_selected_task_receipts(ids,workspace_root=p.ROOT,byte_reader=reader,include_review_ancestors=True)
if not report['valid']:raise RuntimeError('selected output check: '+repr(report['errors'][:8]))
row=report['by_id'][doc['producer_receipt_id']]; producer=json.loads((root/row['output_path']).read_bytes()); candidate=p.ROOT/producer['candidate_root']
ref=producer['candidate_output_locks']
view=editorial.GitPinnedEditorialView(root,[{'path':ref['path'],'sha256':ref['sha256'],'storage_path':'data/editorial/history/m5-local-successors-20261023/eight-source-successor-combination/m3-final-combination-astra-20261013/physical-m2/output-locks.json'}],commit_oid='d87ca7881adb59d9269a7d08a58112b113168153')
manifest=json.loads((root/'data/nomenclature/discovery/attempts/m2-eight-source-successor-20261023/PROJECT-input-manifest.json').read_bytes())
entries=[{'path':e['path'],'sha256':e['sha256'],'storage_path':e['path']} for e in manifest['candidate_files']]
candidate_view=editorial.GitPinnedEditorialView(root,entries,commit_oid='afe9f2b85748cb128efae2f58e2c5e86e0b7b8d8')
originals,candidates=p._m2_signed_successor_inputs(row,doc,candidate,predecessor_commit_oid='1209bce40ed63ce9882b3f33212520af29b0c653',output_locks_view=view,candidate_input_view=candidate_view)
print('exact real selected receipt count',len(ids),'signed 24 old files',len(originals),'signed candidate files',len(candidates),flush=True)

from historical_source_inputs import load_exact_source_history
source_view,source_refs=load_exact_source_history(root,editorial)
prior=manifest['accepted_successor']['source_predecessor']
prior_view=editorial.GitPinnedEditorialView(root,[{'path':prior[k]['path'],'sha256':prior[k]['sha256'],'storage_path':v} for k,v in [('registry','data/governance/task-receipts.tsv'),('gate','data/editorial/gate.json')]],commit_oid='5b65c8b33dd3abee21ef546be266d420b0ac7553')
alignment=None  # reproduce from actual signed registry/P/C/A in the source domain
oldmeta={'build/manifests/paragraphs.jsonl':{'path':'data/source/history/critical-D9A4BA1E983D/paragraphs.jsonl','sha256':'EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204'},'build/manifests/source-units.jsonl':{'path':'data/source/history/critical-D9A4BA1E983D/source-units.jsonl','sha256':'EA5035101542553EB03324434E023E7B57A21A11868B577740519E84A03FAB64'}}
curmeta={'build/manifests/paragraphs.jsonl':{'path':'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl','sha256':'BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD'},'build/manifests/source-units.jsonl':{'path':'data/source/history/source-units-8E0A7047DCB2.jsonl','sha256':'8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141'}}
meta_view=editorial.GitPinnedEditorialView(root,[dict(v,storage_path=v['path']) for v in [*oldmeta.values(),*curmeta.values()]],commit_oid='d87ca7881adb59d9269a7d08a58112b113168153')
*_,corpus,critical=p._current_corpus_for_assembly()

ids=[doc[key] for key in ('producer_receipt_id','review_receipt_id','adjudication_receipt_id')]
regpath=producer['candidate_root']+'/task-receipts.tsv'
refs=[{'path':regpath,'storage_path':regpath,'sha256':p.sha256_bytes(registry)}]
for rid in ids:
    rr=report['by_id'][rid];refs.append({'path':rr['output_path'],'storage_path':rr['output_path'],'sha256':rr['output_sha256']})
project_view=editorial.GitPinnedEditorialView(root,refs,commit_oid='981dc05ba1107551270a3ad3f05d25d1cedb414f')
print('current domain slots different from old P prestate:',sum(path.read_bytes()!=raw for path,raw in originals.items()),flush=True)
original_open=p.Path.open
with editorial._editorial_read_scope(root):
    with p._m2_explicit_source_history_reads(corpus,critical,doc,report,
     candidate_root=candidate,originals=originals,predecessor_commit_oid='1209bce40ed63ce9882b3f33212520af29b0c653',
     source_evidence_view=source_view,output_locks_view=view,candidate_input_view=candidate_view,project_chain_view=project_view,
     pre_source_view=prior_view,old_alignment_bytes=alignment,metadata_view=meta_view,metadata_refs=oldmeta,current_metadata_refs=curmeta,
     input_manifest_view=editorial.GitPinnedEditorialView(root,[dict(producer['input_manifest'],storage_path=producer['input_manifest']['path'])],commit_oid=commit)) as context:
     oldcorpus,oldsha,src,aligned,domain=context
     assert all(p._m2_explicit_predecessor_read(domain,path)==raw for path,raw in originals.items())
     assert p.sha256_bytes(p._m2_explicit_predecessor_read(domain,p.TASK_RECEIPTS_PATH))=='C70E2E1959A47F7BB1AA6BB18633A561555E875A40FF27E8FBADCDBA5E0D9517'
     assert p.sha256_bytes(p._m2_explicit_source_read(domain,p.TASK_RECEIPTS_PATH))=='4EC3FA60925C7C06F7607B86AF2A1879728A72C1AE98D8FD765153F0AE39B2B1'
     print('24 signed base reads match; source registry override separately exact',flush=True)
     try:p._m2_explicit_source_require_transaction(domain)
     except p.PipelineError:pass
     else:raise AssertionError('history domain authorized transaction')
     result=p._m2_validate_pre_source_alignment(oldcorpus,oldsha,domain)
     assert result['historical_only'] and result['valid'] and result['historical_complete'] and not result['complete_for_translation']
     assert result['scope_total']==2093 and result['final_batch_count']==182
     assert p.Path.open is original_open
     print('REAL historical-only M1 2093/182:',result['status_counts'],flush=True)
     try:p._m2_explicit_source_check_corpus(domain,p.Corpus([],[],[],[],{}),oldsha)
     except p.PipelineError:pass
     else:raise AssertionError('wrong corpus accepted')
print('no Path.open hook installed, no historical acceptance, 24 current domain slots untouched',flush=True)
try:p._m2_explicit_source_read(domain,p.ROOT/'build/zh-critical.txt')
except p.PipelineError:print('closed history domain rejected',flush=True)
else:raise AssertionError('closed domain accepted')
