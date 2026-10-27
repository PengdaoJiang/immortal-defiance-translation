"""Freeze the completed bounded delta, with no project mutation."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def entry(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size}


def main():
    inputs = json.loads((OUT / 'input-locks.json').read_text(encoding='utf-8'))['files']
    for row in inputs:
        assert entry(ROOT / row['path']) == row
    chain = json.loads((OUT / 'checks.json').read_text(encoding='utf-8'))
    final = json.loads((OUT / 'final-checks.json').read_text(encoding='utf-8'))
    assert chain['new_archive_mapping_rows_checked'] == 80
    assert chain['C_current_confirmation_checked'] and chain['A_current_confirmation_checked']
    assert final['incoming69_standard_receipt_errors'] == [] and final['accepted_chains'] == 18
    assert final['DOS_rows'] == final['approved_REND_C_receipt_only'] == 626 and final['DOS_cells'] == 3130
    protected = {'scripts/novel_pipeline.py': '564C2A2EA6C7C198521B5E6A69D4FDF2150497AE17B03B18A2C1DBB767B77094',
        'data/governance/task-receipts.tsv': 'C8EB5A5AD585C3C9D331E3851E5A832A65E5AF6C1838B31A5739202C0DF0B4A2',
        'data/nomenclature/manifest.json': 'DCA6017B221DA507038CA48D9E5BF4604111A298CC90069DA62566A946A28B23',
        'data/editorial/m2-chinese-nomenclature-snapshot.json': '4D4DC08565F74F1E07C38214E16FADFD005F968DC0DD60CC5DE67DEEF9DD5418',
        'data/editorial/gate.json': 'E6F6266D36D20F9D815EFC848D26FC08EE947A7CF63D018712A0A5F774747DE7'}
    for relative, digest in protected.items(): assert sha(ROOT / relative) == digest
    outputs = [entry(path) for path in sorted(OUT.iterdir()) if path.is_file() and path.name not in ('input-locks.json', 'output-locks.json')]
    (OUT / 'output-locks.json').write_text(json.dumps({'canonical_task_id': '/root/m3_final_delivery_verification_sol',
        'scope': 'Actual five successors, current54/history15, governance-only delta and53 local representation interface; not full QA, installation, PROJECT or M3 acceptance',
        'files': outputs}, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'inputs': len(inputs), 'outputs': len(outputs), 'report_sha256': sha(OUT / 'REPORT.md'),
        'input_lock_sha256': sha(OUT / 'input-locks.json'), 'output_lock_sha256': sha(OUT / 'output-locks.json'),
        'map53_sha256': sha(OUT / 'accepted-map-53.json')}))


if __name__ == '__main__': main()
