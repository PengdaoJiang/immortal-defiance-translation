from pathlib import Path
import sys,time
base=Path(__file__).resolve().parent;sys.path.insert(0,str(base/'perf-prototype'))
from scripts import novel_pipeline as p
root=base/'integration-new';p.ROOT=p.Path(root);p.CONFIG_PATH=p.ROOT/'project.json';p.TASK_RECEIPTS_PATH=p.ROOT/'data/governance/task-receipts.tsv'
t=time.monotonic();*_,c,_=p._current_corpus_for_assembly();print('corpus',time.monotonic()-t,flush=True)
for fn in [p.chinese_alignment_scopes,p.chinese_alignment_scope_evidence,p.chinese_alignment_batches]:
 t=time.monotonic();value=fn(c);print(fn.__name__,time.monotonic()-t,flush=True)
t=time.monotonic();p.chinese_alignment_batch_input_manifest(c,p.chinese_alignment_batches(c)[0]);print('manifest',time.monotonic()-t,flush=True)
