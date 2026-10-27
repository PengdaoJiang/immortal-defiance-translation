"""Replay the final immutable review reference on the full isolated inputs."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

JOB = Path(__file__).resolve().parent
ISO = JOB / 'isolated'
ROOT = Path('.')
PACKAGE = ROOT / 'build/cli-construction/root-m2-route-adoption-20261004-a'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ISO))
from scripts import novel_pipeline as p
from scripts import m2_recovery_successor as successor
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest().upper()
canonical = lambda value: p.canonical_payload_sha256(value)

binding = json.loads((JOB / 'review-binding.json').read_text(encoding='utf-8'))
assert binding['readable_evidence']['sha256'] == sha(JOB / 'technical-review.md')
prefix = 'data/governance/incidents/m2-external-route-20261004'
shutil.copyfile(JOB / 'technical-review.md', ISO / binding['readable_evidence']['path'])
shutil.copyfile(JOB / 'review-binding.json', ISO / (prefix + '.counter-review.json'))
proof_relative = 'data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json'
proof = json.loads((PACKAGE / 'candidate' / proof_relative).read_text(encoding='utf-8'))
proof['technical_evidence'].append(dict(task_id=binding['task_id'], artifact=dict(
    path=prefix + '.counter-review.json', sha256=sha(JOB / 'review-binding.json'))))
assert canonical({k: v for k, v in proof.items() if k not in {'technical_evidence', 'notes'}}) == binding['subject_sha256']
(ISO / proof_relative).write_text(json.dumps(proof, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
audit = p.load_json(ISO / 'build/reports/source-audit.json')
receipts = p.validate_task_receipts()
compatibility = successor.m0_external_route_compatibility(p, audit, receipts)
assert compatibility['valid']
audit['task_receipts']['m0_project_chain'] = compatibility
state = p.compute_pretranslation_milestones(audit, p.validate_milestone_contract(), audit['translation_volume_plan'])
states = {name: row['state'] for name, row in state['rows'].items()}
assert states['M0'] == states['M1'] == 'accepted' and states['M2'] != 'accepted' and states['M3'] == 'blocked', states
try:
    p.m3_n2n4_batch_input_manifest_sha256('M3-N2N4-TECHNICAL-PROBE', [], item_owners={}, tables={})
except p.PipelineError as exc:
    m3_blocker = str(exc)
else:
    raise AssertionError('actual stale M2 unexpectedly allowed an M3 input manifest')
inventory = p.load_json(JOB / 'input-integrity.json')
assert all(sha(ROOT / row['path']) == row['sha256'] for row in inventory['source_input_records'])
frozen = p.load_json(PACKAGE / 'freeze.json')
assert sha(PACKAGE / 'freeze.json') == binding['reviewed_freeze_sha256']
assert all(sha(PACKAGE / 'candidate' / row['path']) == row['sha256'] for row in frozen['files'])
assert all(sha(ISO / row['path']) == row['sha256'] for row in frozen['files'] if row['path'] != proof_relative)
adopted = [dict(path=row['path'], sha256=sha(ISO / row['path'])) for row in frozen['files']]
adopted += [dict(path=prefix + '.counter-review.md', sha256=sha(JOB / 'technical-review.md')),
            dict(path=prefix + '.counter-review.json', sha256=sha(JOB / 'review-binding.json'))]
result = dict(final_review_sha256=sha(JOB / 'technical-review.md'),
              final_binding_sha256=sha(JOB / 'review-binding.json'),
              technical_subject_sha256=binding['subject_sha256'], compatibility=compatibility,
              milestones=states, actual_m3_input_rejected=m3_blocker,
              mainline_input_files_unchanged=len(inventory['source_input_records']),
              original_freeze_unchanged=True, final_adopted_files=adopted,
              final_adopted_combination_sha256=canonical(adopted))
(JOB / 'final-verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in result.items() if k not in {'compatibility', 'final_adopted_files'}}, ensure_ascii=False))
