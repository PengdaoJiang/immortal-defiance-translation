from pathlib import Path
import difflib
import hashlib

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
P_JOB = ROOT / 'build/cli-construction/resume-m2-m3-stage-view-diagnostic-20261004-r/job-01'
before = (ROOT / 'scripts/novel_pipeline.py').read_bytes()
assert hashlib.sha256(before).hexdigest().upper() == '65A396810D91DA96EEA6533D3044BE4FEBDBF4741CA45C7E0E412A9B2C7D0084'
after = (P_JOB / 'candidate/after/novel_pipeline.py').read_bytes()
assert hashlib.sha256(after).hexdigest().upper() == 'E214F603601CCC9F3A00EB50C7FE05EA1B2CAB1655C58D6284CD2AC73FDBAAC6'
# Retain P's exact bytes except the two reviewed local changes.
def replace_once(old, new):
    global after
    # Preserve the line endings at each original edit location.
    if old.encode() not in after:
        old, new = old.replace('\n', '\r\n'), new.replace('\n', '\r\n')
    old, new = old.encode(), new.encode()
    assert after.count(old) == 1, old
    after = after.replace(old, new)

replace_once('''    current_report = validate_nomenclature(
        corpus, critical_sha256, receipt_path=registry_path
    )
    current_snapshot = validate_m2_nomenclature_snapshot(''', '''    current_report = validate_nomenclature(
        corpus, critical_sha256, receipt_path=registry_path, _chinese_only=True
    )
    current_snapshot = validate_m2_nomenclature_snapshot(''')
replace_once('''    print(
        (
            "M2 Chinese-only repair candidate validated without formal writes: "''', '''    if report.get("acceptance_profile") == M2_EXTERNAL_PROFILE:
        print(
            (
                "M2 v2 Chinese-only repair candidate validated without formal writes: "
                if report["dry_run"]
                else "M2 v2 Chinese-only repair assembled atomically: "
            )
            + f"{report['item_count']} items / "
            f"snapshot complete={report['snapshot_complete']} / "
            f"formal acceptance={report['formal_acceptance']}"
        )
        return 0
    print(
        (
            "M2 Chinese-only repair candidate validated without formal writes: "''')
target = JOB / 'candidate/after/novel_pipeline.py'
target.parent.mkdir(parents=True, exist_ok=True)
target.write_bytes(after)
# Generate a logical-line patch, avoiding a whole-file CRLF/LF diff.
patch = ''.join(difflib.unified_diff(before.decode().replace('\r\n','\n').splitlines(True), after.decode().replace('\r\n','\n').splitlines(True), fromfile='a/scripts/novel_pipeline.py', tofile='b/scripts/novel_pipeline.py'))
(JOB / 'candidate.patch').write_bytes(patch.encode())
compile(after, str(target), 'exec')
print('after_sha256=' + hashlib.sha256(after).hexdigest().upper())
