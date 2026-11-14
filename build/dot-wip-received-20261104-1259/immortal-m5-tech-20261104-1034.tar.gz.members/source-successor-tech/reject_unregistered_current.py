"""Check that the real old registry cannot stand in for the new source chain."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent/'candidate'))
from scripts import novel_pipeline as p
from scripts import source_preserved_successor as bound
p.ROOT=p.Path(Path(sys.argv[1]).resolve(strict=True));p.CONFIG_PATH=p.ROOT/'project.json'
try:
    bound.check_registered_preserved_successor(historical_evidence_view=None,historical_source_inputs=())
except p.PipelineError as exc:
    assert 'actual new P lacks the frozen preserved-source declaration' in str(exc),str(exc)
    print(json.dumps(dict(expected_rejection=str(exc),formal_writes=0,new_receipts=0),indent=2))
else:
    raise AssertionError('Old registry falsely accepted as the new chain')
