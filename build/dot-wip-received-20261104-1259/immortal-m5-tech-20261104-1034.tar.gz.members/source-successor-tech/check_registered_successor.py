"""Read-only candidate preflight; requires actual independently frozen P/C/A."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'candidate'))
from scripts import novel_pipeline as p
from scripts import editorial_delta as editorial
from scripts import source_preserved_successor as bound
from historical_source_inputs import load_exact_source_history
root=Path(sys.argv[1]).resolve(strict=True)
p.ROOT=p.Path(root);p.CONFIG_PATH=p.ROOT/'project.json';p.TASK_RECEIPTS_PATH=p.ROOT/'data/governance/task-receipts.tsv'
view,refs=load_exact_source_history(root,editorial)
report=bound.check_registered_preserved_successor(historical_evidence_view=view,historical_source_inputs=refs)
print(json.dumps(report,ensure_ascii=False,indent=2))
