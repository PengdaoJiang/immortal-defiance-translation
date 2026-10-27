"""Read-only proof probe using candidate code and current formal input files.

The compatibility JSON/history copy is overlaid from this job. No fake review
is supplied. This probe must stop at missing independent technical C.
"""
import json
import sys
from contextlib import ExitStack
from pathlib import Path
from unittest import mock

job = Path(__file__).resolve().parent
candidate = job/'candidate'
root = Path('.')
sys.dont_write_bytecode = True
sys.path.insert(0, str(candidate))
from scripts import novel_pipeline as p
from scripts import m2_recovery_successor as successor

result = {'scope':'Read-only current inputs; no formal write or stage acceptance', 'checks':[]}
with ExitStack() as stack:
    for module in (p, p._pipeline_governance):
        for name, value in list(vars(module).items()):
            if isinstance(value, Path) and value.is_relative_to(candidate):
                stack.enter_context(mock.patch.object(module, name, root/value.relative_to(candidate)))
    receipts = p.validate_task_receipts()
    result['registry_valid'] = receipts['valid']
    result['registry_rows'] = len(receipts['by_id'])
    for mode in ('current-formal-proof', 'candidate-proof-without-independent-C'):
        with ExitStack() as overlay:
            if mode.startswith('candidate'):
                original_load = p.load_json
                original_lock = p._m2_locked_reference
                compatibility = 'data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json'
                def load(path):
                    return original_load(candidate/compatibility if Path(path) == root/compatibility else path)
                def locked(ref):
                    proposed = candidate/ref.get('path','') if isinstance(ref,dict) else candidate
                    if proposed.is_file() and ('history/' in ref['path'] or ref['path'].endswith('.producer.json')):
                        if p.sha256_bytes(proposed.read_bytes()) != ref['sha256']:
                            raise p.PipelineError('Candidate overlay lock differs')
                        return proposed
                    return original_lock(ref)
                overlay.enter_context(mock.patch.object(p,'load_json',side_effect=load))
                overlay.enter_context(mock.patch.object(p,'_m2_locked_reference',side_effect=locked))
            try:
                successor.m0_external_route_compatibility(p, None, receipts)
            except p.PipelineError as exc:
                result['checks'].append({'mode':mode,'blocked_reason':str(exc)})
            else:
                raise AssertionError('Unreviewed candidate must not pass')
    assert 'AGENTS.md' in result['checks'][0]['blocked_reason'], result
    assert 'requires independent technical evidence' in result['checks'][1]['blocked_reason'], result
(job/'current-input-probe.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
