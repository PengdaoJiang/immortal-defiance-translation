"""Materialize this fixed correction inside this job; never install it."""
from pathlib import Path
import difflib
import hashlib
import json

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
PJOB = ROOT / 'build/cli-construction/resume-m2-four-retained-and-m3-list-20261004-i/job-02'
REL_JOB = JOB.relative_to(ROOT).as_posix()
MILESTONE = 'data/editorial/milestones.json'
SUCCESSOR = 'scripts/m2_recovery_successor.py'
PARENT = 'data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json'
LOCKS = {
    MILESTONE: '02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E',
    SUCCESSOR: 'FF7A7BA093B6A19129E753EE58FC23574F4F60D924242CB111146CDB9E08DC81',
    'scripts/novel_pipeline.py': '31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294',
    PARENT: '2D632F3B3AECED562E16214B0519ED969B76738C9778E5338B852DE49DB3E1E7',
}
P_LOCKS = {
    'handoff.md': 'BC56E5038EEE9FEA076F0BC5EDFCD7FD10547E90D2F8B9009229FDABD6BC72F0',
    'milestones.json': 'F555E653AA9E1C334D3D6AFCDF638EF8BB0FF23AB4C214FF735D6DDA5E27B767',
    'milestones.diff': 'CF2062D35D46D2B964A2D32FD0FD96ECD3B159F9ADE95ECBCA6FC15C98434608',
    'm2_recovery_successor.py.patch': 'DDFDA70857F6D1E0E1EE60450434400747EB1EC96B51401E880E7A916419C12E',
    'technical-evidence-proposal.md': '04F2EB7823D95ED6E808833F3CB175FF7F17512817D1984CE14239ED7BF6AD36',
}
AFTER_SHA = '431772D89BB829A2677E6D07E2D11908C0DDEAA4568310F73B30C05B96FA4C72'
RETIRED = ('corpus-manifest.json', 'candidates.tsv', 'candidate-links.tsv')


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def write(rel, raw):
    path = JOB / rel
    assert path.resolve().is_relative_to(JOB)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == raw, f'refusing to overwrite {path}'
    else:
        path.write_bytes(raw)


HELPER = '''def _legacy_m3_list_after(p: Any, root: Path, parent_path: Path, before: bytes) -> bytes:
    """One fixed three-line successor, with this review's actual P/C evidence."""
    parent = _legacy_locked_ref(p, root, {
        "path": "data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json",
        "sha256": "2D632F3B3AECED562E16214B0519ED969B76738C9778E5338B852DE49DB3E1E7",
    })
    if parent != parent_path or _legacy_sha256(before) != "02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E":
        raise p.PipelineError("M3 list cleanup parent/before differs")
    producer_job = root / "build/cli-construction/resume-m2-four-retained-and-m3-list-20261004-i/job-02"
    reviewer_job = root / "@C_JOB@"
    for job, name, digest in (
        (producer_job, "candidate/handoff.md", "BC56E5038EEE9FEA076F0BC5EDFCD7FD10547E90D2F8B9009229FDABD6BC72F0"),
        (producer_job, "candidate/milestones.diff", "CF2062D35D46D2B964A2D32FD0FD96ECD3B159F9ADE95ECBCA6FC15C98434608"),
        (reviewer_job, "technical-review.md", "@C_HASH@"),
    ):
        _legacy_locked_ref(p, root, {"path": (job / name).relative_to(root).as_posix(), "sha256": digest})
    producer_id = "01a1052f-6829-7372-8b01-6fa93db337a8"
    if (_legacy_thread_id(p, producer_job) != producer_id
        or _legacy_thread_id(p, reviewer_job) != "01a10554-e400-7440-8bca-b92be55b6848"):
        raise p.PipelineError("M3 list cleanup actual P/C identities differ")
    request = p.load_json(producer_job / "request.json")
    if request.get("status") != "completed" or request.get("exit_code") != 0 or request.get("task_id") != producer_id:
        raise p.PipelineError("M3 list cleanup producer is not the completed host task")
    after = before
    for name in ("corpus-manifest.json", "candidates.tsv", "candidate-links.tsv"):
        line = ('        "data/termbase/' + name + '",\\r\\n').encode("utf-8")
        if after.count(line) != 1:
            raise p.PipelineError("M3 list cleanup exact line is not unique")
        after = after.replace(line, b"", 1)
    if _legacy_sha256(after) != "431772D89BB829A2677E6D07E2D11908C0DDEAA4568310F73B30C05B96FA4C72":
        raise p.PipelineError("M3 list cleanup exact after differs")
    return after


'''


def main():
    for path, digest in LOCKS.items():
        assert sha((ROOT / path).read_bytes()) == digest, path
    for path, digest in P_LOCKS.items():
        assert sha((PJOB / 'candidate' / path).read_bytes()) == digest, path
    for job, task in ((PJOB, '01a1052f-6829-7372-8b01-6fa93db337a8'),
                      (JOB, '01a10554-e400-7440-8bca-b92be55b6848')):
        with (job / 'stdout.jsonl').open(encoding='utf-8') as f:
            assert json.loads(f.readline()) == {'type': 'thread.started', 'thread_id': task}
    request = json.loads((PJOB / 'request.json').read_text(encoding='utf-8'))
    assert request['status'] == 'completed' and request['exit_code'] == 0
    before = (ROOT / MILESTONE).read_bytes()
    after = before
    for name in RETIRED:
        line = f'        "data/termbase/{name}",\r\n'.encode()
        assert after.count(line) == 1
        after = after.replace(line, b'', 1)
    assert sha(after) == AFTER_SHA
    expected = json.loads(before)
    for name in RETIRED:
        expected['milestones'][3]['deliverables'].remove('data/termbase/' + name)
    assert expected == json.loads(after) == json.loads((PJOB / 'candidate/milestones.json').read_bytes())
    write('before/milestones.json', before)
    write('corrected/milestones.json', after)
    write('corrected/milestones.diff', (PJOB / 'candidate/milestones.diff').read_bytes())
    source_raw = (ROOT / SUCCESSOR).read_bytes()
    write('before/m2_recovery_successor.py', source_raw)
    source = source_raw.decode('utf-8')
    edits = [
        ('def validate_legacy_asset_successor(', HELPER.replace('@C_JOB@', REL_JOB).replace('@C_HASH@', sha((JOB / 'technical-review.md').read_bytes())) + 'def validate_legacy_asset_successor('),
        ('    actual_after: dict[str, bytes] = {}\n', '    actual_after: dict[str, bytes] = {}\n    m3_list_after = None\n'),
        ('            if not live_path.is_file() or _legacy_sha256(live_path.read_bytes()) != row["after_sha256"]:\n',
         '            live_expected = after\n'
         '            if path == "data/editorial/milestones.json" and live_path.read_bytes() != after:\n'
         '                m3_list_after = _legacy_m3_list_after(p, root, candidate_path, after)\n'
         '                live_expected = m3_list_after\n'
         '            if not live_path.is_file() or live_path.read_bytes() != live_expected:\n'),
        ('    if verify_live:\n        live_payload = p.m0_foundation_payload(audit if audit is not None else _legacy_rebuild_audit(p))\n',
         '    if verify_live:\n'
         '        if m3_list_after is not None:\n'
         '            expected_payload = {**expected_payload, "milestone_contract_sha256": _legacy_sha256(m3_list_after)}\n'
         '        live_payload = p.m0_foundation_payload(audit if audit is not None else _legacy_rebuild_audit(p))\n'),
        ('"binding": "exact-seven-reviewed-legacy-asset-transition",\n',
         '"binding": "exact-seven-reviewed-legacy-asset-transition" + ("-and-three-M3-list-deletions" if m3_list_after is not None else ""),\n'),
    ]
    for old, new in edits:
        assert source.count(old) == 1, repr(old)
        source = source.replace(old, new, 1)
    compile(source, '<corrected-successor>', 'exec')
    write('corrected/m2_recovery_successor.py', source.encode('utf-8'))
    diff = ''.join(difflib.unified_diff(source_raw.decode('utf-8').splitlines(True), source.splitlines(True),
                                       fromfile='a/' + SUCCESSOR, tofile='b/' + SUCCESSOR))
    write('corrected/m2_recovery_successor.py.patch', diff.encode('utf-8'))
    locked = {**LOCKS, **{(PJOB / 'candidate' / name).relative_to(ROOT).as_posix(): digest for name, digest in P_LOCKS.items()}}
    for path in ('仙逆.txt', 'data/editorial/patches.json', 'data/governance/task-receipts.tsv', 'data/editorial/gate.json'):
        locked[path] = sha((ROOT / path).read_bytes())
    write('input-locks.json', (json.dumps(locked, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
    print(json.dumps({'before': sha(before), 'after': sha(after), 'after_bytes': len(after),
                      'code': sha(source.encode()), 'code_added_lines': len(source.splitlines()) - len(source_raw.splitlines()),
                      'c_evidence': sha((JOB / 'technical-review.md').read_bytes())}, indent=2))


if __name__ == '__main__':
    main()
