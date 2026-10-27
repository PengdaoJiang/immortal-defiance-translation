from pathlib import Path
import hashlib, json, subprocess, difflib

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/legacy-assets-G-consumer-compat-20261004-a/job-01/candidate'
EXPECTED = {
    P / 'handoff.md': '72AF0CDFE9186A5599B90BA3640D71713C0A86F4EE132D6CD76297EB380A9F67',
    P / 'novel_pipeline.py': '896C88E934C53438C7CB6B57BF59931FA8B200DBF959AD324414B928961496BF',
    P / 'tests/test_termbase.py': '92761142A2E1B6461F5EE63E3317D7B886027D5F7B58BE744EC4C47677084F25',
    P / 'tests/test_g_compat.py': '01C7282ED4E12302A010273A6B37008236195D6D01D910060C968CECD015A144',
    ROOT / 'build/cli-construction/legacy-assets-G-counter-20261004-a/job-01/counter-review.md': 'D771A33084E70B3338E8F9C4A7137361724BD1F6F713060FFF2BC38EB95788DC',
    ROOT / 'data/governance/incidents/legacy-assets-G-20261004.adjudication.md': '133CADF78D6C87134E65C35D7BF35E6557196C4C11DA3A5D8EEA79DE3B86AD9B',
    ROOT / 'scripts/novel_pipeline.py': '8D79D793A01BAA231C41CEFCFC4DDC3B2ACE096CA220BDC648D7B6917FE48E54',
    ROOT / 'scripts/m2_recovery_successor.py': 'FF7A7BA093B6A19129E753EE58FC23574F4F60D924242CB111146CDB9E08DC81',
    ROOT / 'data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json': '2D632F3B3AECED562E16214B0519ED969B76738C9778E5338B852DE49DB3E1E7',
    ROOT / 'data/editorial/milestones.json': '02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E',
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def main():
    evidence = JOB / 'evidence'
    evidence.mkdir(exist_ok=True)
    rows = [{'path': p.relative_to(ROOT).as_posix(), 'expected': s, 'actual': sha(p), 'match': s == sha(p)} for p, s in EXPECTED.items()]
    assert all(r['match'] for r in rows[:6]), rows[:6]
    identity = None
    with (JOB / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
        for line in f:
            try:
                item = json.loads(line)
            except ValueError:
                continue
            if item.get('type') == 'thread.started':
                identity = item
                break
    assert identity and identity['thread_id'] == '01a10499-5c6f-7fd1-b33a-60d134002101'
    basesha = '8A68D1C1BB4BFCB54CCF26177B80B47204363550564B6B3BF4053045AA5C6951'
    # The earlier bytes are attested in P's locked handoff; no matching local
    # baseline copy was found. Do not relabel a reconstruction as that lock.
    assert sha(evidence / 'mainline-before.py') == 'FAE7B1BED207134FA1D0E07C92F3A2BC2F800C10ECF68C01983A4572855FD07B'
    (evidence / 'successor-before.py').write_bytes((ROOT / 'scripts/m2_recovery_successor.py').read_bytes())
    (evidence / 'milestones-before.json').write_bytes((ROOT / 'data/editorial/milestones.json').read_bytes())
    record = {'counter_thread_started': identity, 'locks': rows, 'baseline_sha256_declared_by_P': basesha, 'baseline_bytes_independently_rehashed': False, 'review_base_sha256': sha(evidence / 'mainline-before.py'), 'legacy_files': [{'path': f'data/termbase/{n}', 'sha256': sha(ROOT / 'data/termbase' / n)} for n in ('candidates.tsv', 'candidate-links.tsv', 'corpus-manifest.json')]}
    (evidence / 'input-locks.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'locks_verified': sum(r['match'] for r in rows), 'identity': identity, 'parallel_mainline_sha256': rows[6]['actual']}, ensure_ascii=False))

if __name__ == '__main__':
    main()
