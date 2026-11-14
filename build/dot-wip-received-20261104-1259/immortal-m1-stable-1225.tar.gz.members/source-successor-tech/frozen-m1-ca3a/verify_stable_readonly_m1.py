"""One actual read-only standard validation of the frozen performance candidate."""
from pathlib import Path
import sys, time, json, hashlib
base=Path(__file__).resolve().parent
source=base/'candidate'
sys.path.insert(0,str(source))
from scripts import novel_pipeline as p
root=(base/'integration-new').resolve()
old=p.ROOT
for name,value in list(vars(p).items()):
    if isinstance(value,Path):
        try: relative=value.relative_to(old)
        except ValueError: continue
        setattr(p,name,p.Path(root/relative))
p.ROOT=p.Path(root)
names=['data/governance/task-receipts.tsv','data/alignment/zh-review.tsv',*p.M1_ALIGNMENT_INPUT_PATHS]
def hashes():
    return {str(path):hashlib.sha256(path.read_bytes()).hexdigest().upper() for path in [
        source/'scripts/novel_pipeline.py',source/'scripts/source_preserved_successor.py',*[root/n for n in names]]}
before=hashes()
assert before[str(source/'scripts/novel_pipeline.py')]=='CA3A0EE223C0DE799FBAD2A411319FFA473FA69721491D3C87D107E95114C927'
assert before[str(source/'scripts/source_preserved_successor.py')]=='A935650C37FBE99E8B5ABE289A3EC05926EB1B9DC0B6E13E4DBE54BABFD38455'
print(json.dumps({'before':before,'unix_time':time.time()}),flush=True)
started=time.monotonic()
*_,corpus,_=p._current_corpus_for_assembly()
report=p.validate_chinese_alignment(corpus,status_path=p.ROOT/'data/alignment/zh-review.tsv')
after=hashes()
assert after==before,'source or six current data files drifted'
result=dict(valid=report['valid'],complete=report['complete_for_translation'],scopes=report['final_scope_count'],batches=report['final_batch_count'],errors=report['errors'],elapsed=time.monotonic()-started,hashes_unchanged=True)
print(json.dumps(result),flush=True)
assert result['valid'] and result['complete'] and result['scopes']==2093 and result['batches']==182
