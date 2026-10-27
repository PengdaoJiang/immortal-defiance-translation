from pathlib import Path
import hashlib, difflib, json, shutil

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/legacy-assets-G-consumer-compat-20261004-a/job-01/candidate'

def main():
    for target in ('producer-replay', 'candidate'):
        folder = JOB / target
        (folder / 'tests').mkdir(parents=True, exist_ok=True)
        for n in ('test_termbase.py', 'test_g_compat.py'):
            shutil.copyfile(P / 'tests' / n, folder / 'tests' / n)
        if target == 'producer-replay':
            shutil.copyfile(P / 'novel_pipeline.py', folder / 'novel_pipeline.py')
        else:
            document = json.loads((JOB / 'g-edits.json').read_text(encoding='utf-8'))
            raw = (JOB / 'evidence/mainline-before.py').read_bytes()
            assert hashlib.sha256(raw).hexdigest().upper() == document['before_sha256']
            for edit in document['edits']:
                old, new = edit['old'].encode(), edit['new'].encode()
                assert raw.count(old) == 1
                raw = raw.replace(old, new, 1)
            assert hashlib.sha256(raw).hexdigest().upper() == document['after_sha256']
            (folder / 'novel_pipeline.py').write_bytes(raw)
    before = (JOB / 'evidence/mainline-before.py').read_bytes()
    after = (JOB / 'candidate/novel_pipeline.py').read_bytes()
    assert hashlib.sha256(before).hexdigest().upper() == 'FAE7B1BED207134FA1D0E07C92F3A2BC2F800C10ECF68C01983A4572855FD07B'
    (JOB / 'evidence/g-rebase.diff').write_text(''.join(difflib.unified_diff(before.decode().splitlines(True), after.decode().splitlines(True), fromfile='a/scripts/novel_pipeline.py', tofile='b/scripts/novel_pipeline.py')), encoding='utf-8', newline='')
    # Exact data candidate only. No new compatibility implementation is asserted.
    old = (JOB / 'evidence/milestones-before.json').read_bytes()
    document = json.loads(old)
    removed = ['data/termbase/corpus-manifest.json', 'data/termbase/candidates.tsv', 'data/termbase/candidate-links.tsv']
    assert document['milestones'][3]['milestone_id'] == 'M3'
    new = old
    for value in removed:
        line = ('        "' + value + '",\r\n').encode()
        assert new.count(line) == 1
        new = new.replace(line, b'')
    expected = json.loads(old)
    expected['milestones'][3]['deliverables'] = [v for v in expected['milestones'][3]['deliverables'] if v not in removed]
    assert json.loads(new) == expected
    (JOB / 'candidate/milestones-G-only.json').write_bytes(new)
    print('P replay and G-only rebase prepared; milestone candidate removes exactly three lines.')

if __name__ == '__main__': main()
