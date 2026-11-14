"""Damage-and-restore tests in an isolated real-chain candidate. No fake receipts."""
from pathlib import Path
import json,sys
root=Path(sys.argv[1]).resolve(strict=True)
assert root.name=='integration-root' and root.parent.name=='source-successor-tech'
sys.path.insert(0,str(root))
from scripts import novel_pipeline as p
from scripts import source_preserved_successor as bound
assert p.ROOT.resolve()==root
view,refs=bound._load_exact_source_history()
results=[]
def rejects(label,path,change,required):
    target=root/path;original=target.read_bytes()
    try:
        target.write_bytes(change(original))
        try:bound.check_registered_preserved_successor(historical_evidence_view=view,historical_source_inputs=refs)
        except p.PipelineError as exc:
            assert required in str(exc),(label,str(exc));results.append(dict(case=label,rejected=str(exc)));print(label+': rejected',flush=True)
        else:raise AssertionError(label+' was accepted')
    finally:target.write_bytes(original)
domain='data/alignment/batches/attempts/m1-v13-07-recovery-source-issues-20261104/'
rejects('actual new C output drift',domain+'M1-V13-07.counter-review.json',lambda b:b+b' ', 'actual current receipt/output validation failed')
rejects('prior full-scope original altered',domain+'predecessor/zh-review.tsv',lambda b:b.split(b'\n',2)[0]+b'\n'+b.split(b'\n',2)[2], 'missing or drifted')
rejects('invented physical batch responsibility','data/alignment/zh-review.tsv',lambda b:b.replace(b'RCP-20261011-1181',b'MADE-UP-RECEIPT'), 'neither the exact predecessor nor the exact new P projection')
rejects('unrelated retained critical bytes','data/source/history/zh-critical-B180D6461297.txt',lambda b:b+b'x', 'retained critical original does not equal standard reconstruction')
print(json.dumps(dict(kind='Actual candidate rejection checks; no fabricated receipts',results=results,formal_writes=0,all_damaged_candidate_files_restored=True),ensure_ascii=False,indent=2),flush=True)
