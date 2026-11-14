from pathlib import Path
import sys,time,json
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'perf-prototype'))
from scripts import novel_pipeline as p
root=(base/'integration-new').resolve()
old=p.ROOT
for name,value in list(vars(p).items()):
 if isinstance(value,Path):
  try:relative=value.relative_to(old)
  except ValueError:continue
  setattr(p,name,p.Path(root/relative))
p.ROOT=p.Path(root)
started=time.monotonic();print('begin',time.time(),flush=True)
*_,corpus,_=p._current_corpus_for_assembly()
report=p.validate_chinese_alignment(corpus,status_path=p.ROOT/'data/alignment/zh-review.tsv')
print(json.dumps(dict(valid=report['valid'],complete=report['complete_for_translation'],scopes=report['final_scope_count'],batches=report['final_batch_count'],errors=report['errors'],elapsed=time.monotonic()-started)),flush=True)
