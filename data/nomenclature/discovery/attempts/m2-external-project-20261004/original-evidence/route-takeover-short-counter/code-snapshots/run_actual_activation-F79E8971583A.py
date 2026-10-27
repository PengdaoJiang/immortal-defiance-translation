"""Exercise only the job-local full input replica; no project source writes."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

JOB = Path(__file__).resolve().parent
ISO = JOB / 'isolated'
sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest().upper()
canonical = lambda value: hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest().upper()
def write(path, doc):
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
thread = json.loads((JOB / 'stdout.jsonl').read_text(encoding='utf-8').splitlines()[0])
assert thread['type'] == 'thread.started'
task = thread['thread_id']
proof_path = ISO / 'data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json'
proof = json.loads(proof_path.read_text(encoding='utf-8'))
subject = canonical({k: v for k, v in proof.items() if k not in {'technical_evidence', 'notes'}})
assert subject == '57436759759E0200BAC45BC239A1A0E7E2D32A5CCF7443E05477808F5C17FF1B'
assert len(proof['technical_evidence']) == 1
readable = ISO / 'data/governance/incidents/probe-only-counter-review.md'
readable.write_text('隔离探针，非正式交付：本真实反审任务已核对冻结十二文件、全部差分及36项测试（全过）。仅在本job的完整项目输入副本测试独立技术引用的操作承接，未接受M2文学；最终主稿另行冻结。\n', encoding='utf-8')
binding = ISO / 'data/governance/incidents/probe-only-counter-review.json'
write(binding, dict(task_id=task, subject_sha256=subject,
                    producer_output_sha256=proof['technical_evidence'][0]['artifact']['sha256'],
                    disposition='verified-technical-only',
                    readable_evidence=dict(path=readable.relative_to(ISO).as_posix(), sha256=sha(readable))))
proof['technical_evidence'].append(dict(task_id=task, artifact=dict(path=binding.relative_to(ISO).as_posix(), sha256=sha(binding))))
write(proof_path, proof)
assert canonical({k: v for k, v in proof.items() if k not in {'technical_evidence', 'notes'}}) == subject
protected = ['仙逆.txt', 'data/editorial/patches.json', 'data/editorial/gate.json',
             'data/governance/task-receipts.tsv', 'data/editorial/m2-chinese-nomenclature-snapshot.json',
             'data/nomenclature/n0-inventory-coverage.tsv']
before = {name: sha(ISO / name) for name in protected}
started = time.monotonic()
with (JOB / 'actual-build.log').open('w', encoding='utf-8') as log:
    run = subprocess.run([sys.executable, '-B', 'scripts/novel_pipeline.py', 'build'], cwd=ISO, stdout=log, stderr=subprocess.STDOUT)
audit = json.loads((ISO / 'build/reports/source-audit.json').read_text(encoding='utf-8'))
milestones = json.loads((ISO / 'build/reports/milestones.json').read_text(encoding='utf-8'))
result = dict(command='python -B scripts/novel_pipeline.py build', exit_code=run.returncode,
              elapsed_seconds=round(time.monotonic() - started, 3),
              m0_chain=audit['task_receipts']['m0_project_chain'], m1=audit['chinese_alignment'],
              critical_sha256=audit['critical']['sha256'],
              milestones={r['milestone_id']: r['state'] for r in milestones['milestones']},
              nomenclature={k: audit['nomenclature'][k] for k in ('valid', 'chinese_research_complete', 'english_naming_complete', 'external_screening')},
              protected_hashes=before, protected_unchanged=all(sha(ISO / name) == digest for name, digest in before.items()),
              technical_subject_sha256=subject, preliminary_probe_only=True)
write(JOB / 'actual-activation-result.json', result)
assert run.returncode == 0, result
assert result['protected_unchanged']
assert result['milestones']['M0'] == result['milestones']['M1'] == 'accepted', result['milestones']
assert result['milestones']['M2'] != 'accepted' and result['milestones']['M3'] == 'blocked'
assert not result['nomenclature']['chinese_research_complete']
print(json.dumps({k: v for k, v in result.items() if k not in {'m1', 'nomenclature', 'protected_hashes'}}, ensure_ascii=False))
