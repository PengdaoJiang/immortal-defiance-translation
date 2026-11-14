"""Real read-only Chinese nomenclature diagnostic; wrapper counts evidence calls only."""
import sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H/'s5-candidate'));from scripts import novel_pipeline as p
root=H/'cli-s10-fixture';old=p.ROOT
for name,value in list(vars(p).items()):
 if isinstance(value,Path):
  try:rel=value.relative_to(old)
  except ValueError:continue
  setattr(p,name,p.Path(root/rel))
p.ROOT=p.Path(root);source=p._m2_screening_evidence_reader;op=p.Path.open

def traced(*args,**kwargs):
 read,verify=source(*args,**kwargs);n=0
 def counted(ref):
  nonlocal n
  n+=1
  if n%1000==0:print('screening evidence read count',n,flush=True)
  return read(ref)
 return counted,verify
p._m2_screening_evidence_reader=traced
*_,corpus,critical=p._current_corpus_for_assembly()
with p._m2_exact_current_receipt_originals():
 print('starting actual Chinese nomenclature; no acceptance',flush=True)
 result=p.validate_nomenclature(corpus,critical,_chinese_only=True)
 print('actual nomenclature valid',result['valid'],'chinese_complete',result['chinese_research_complete'],'error count',len(result['errors']),flush=True)
 for e in result['errors'][:15]:print('ERROR',e[:600],flush=True)
 print('screening',result['external_screening']['valid'],result['external_screening']['complete'],'disposed',result['external_screening']['disposed_inputs'],'errors',len(result['external_screening']['errors']),flush=True)
 for e in result['external_screening']['errors'][:10]:print('SCREEN_ERROR',e[:400],flush=True)
 assert p.Path.open is op
print('read-only diagnostic finished; no acceptance',flush=True)
