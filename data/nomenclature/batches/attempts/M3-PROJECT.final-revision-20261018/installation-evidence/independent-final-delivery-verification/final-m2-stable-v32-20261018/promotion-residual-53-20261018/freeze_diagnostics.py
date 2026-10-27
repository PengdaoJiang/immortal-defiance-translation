"""Lock the bounded read view and current inputs, without modifying project."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def entry(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'bytes': path.stat().st_size, 'sha256': sha(path)}


def main():
    source = json.loads((OUT / 'trace-input-locks.json').read_text(encoding='utf-8'))['files']
    inputs = {row['path']: row for row in source}
    extras = ['AGENTS.md', 'data/governance/task-receipts.tsv', 'data/nomenclature/manifest.json',
              'data/editorial/m2-chinese-nomenclature-snapshot.json', 'data/editorial/gate.json',
              'build/native-construction/m3-p-places-materials-20261013/final-v6-carrier-return-20261013/producer.md']
    for relative in extras:
        inputs[relative] = entry(ROOT / relative)
    assert sha(ROOT / 'scripts/novel_pipeline.py') == '564C2A2EA6C7C198521B5E6A69D4FDF2150497AE17B03B18A2C1DBB767B77094'
    expected = {'data/governance/task-receipts.tsv': 'C8EB5A5AD585C3C9D331E3851E5A832A65E5AF6C1838B31A5739202C0DF0B4A2',
        'data/nomenclature/manifest.json': 'DCA6017B221DA507038CA48D9E5BF4604111A298CC90069DA62566A946A28B23',
        'data/editorial/m2-chinese-nomenclature-snapshot.json': '4D4DC08565F74F1E07C38214E16FADFD005F968DC0DD60CC5DE67DEEF9DD5418',
        'data/editorial/gate.json': 'E6F6266D36D20F9D815EFC848D26FC08EE947A7CF63D018712A0A5F774747DE7'}
    for relative, digest in expected.items():
        assert sha(ROOT / relative) == digest
    for row in inputs.values():
        assert entry(ROOT / row['path']) == row
    matrix = json.loads((OUT / 'residual-interface-matrix.json').read_text(encoding='utf-8'))
    groups = json.loads((OUT / 'group-responsibilities.json').read_text(encoding='utf-8'))
    assert len(matrix) == 53 and sum(group['count'] for group in groups) == 53
    assert all(group['current_P']['task_id'] == group['prior_P_actual_author'] == '/root/m3_p_places_materials' for group in groups)
    assert all(row['actual_owner_equals_current_P_projection'] and row['actual_alias_equals_current_P_projection'] for row in matrix)
    (OUT / 'input-locks.json').write_text(json.dumps({'canonical_task_id': '/root/m3_final_delivery_verification_sol',
        'files': [inputs[key] for key in sorted(inputs)]}, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    outputs = [entry(path) for path in sorted(OUT.iterdir()) if path.is_file() and path.name not in ('input-locks.json', 'output-locks.json')]
    (OUT / 'output-locks.json').write_text(json.dumps({'canonical_task_id': '/root/m3_final_delivery_verification_sol',
        'diagnostic_only_not_literary_disposition_or_acceptance': True, 'no_code_patch_or_formal_changes': True,
        'files': outputs}, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'inputs': len(inputs), 'outputs': len(outputs), 'read_view_sha256': sha(OUT / 'READ-VIEW.md'),
        'matrix_sha256': sha(OUT / 'residual-interface-matrix.json'), 'groups_sha256': sha(OUT / 'group-responsibilities.json'),
        'report_sha256': sha(OUT / 'REPORT.md'), 'input_lock_sha256': sha(OUT / 'input-locks.json'), 'output_lock_sha256': sha(OUT / 'output-locks.json')}))


if __name__ == '__main__':
    main()
