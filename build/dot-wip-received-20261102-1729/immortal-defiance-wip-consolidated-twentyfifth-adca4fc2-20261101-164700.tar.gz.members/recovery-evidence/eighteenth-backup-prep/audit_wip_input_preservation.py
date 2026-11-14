"""Independent coverage audit, NOT a recovery prerequisite.

Read the authoritative explicit old-input list and the new tar independently.
Never supplement, rewrite or extract the new archive from those old inputs.
"""
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import json
import tarfile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verified_tar(archive, expected_hash, expected_bytes):
    raw = archive.read_bytes()
    assert len(raw) == expected_bytes and sha(raw) == expected_hash
    rows = {}
    origins = {}
    with tarfile.open(archive, 'r:gz') as t:
        members = t.getmembers()
        assert len(members) == len({m.name for m in members})
        meta = json.load(t.extractfile('RESTORE-WIP.json'))
        expected = {r['path']: r for r in meta['files']}
        assert len(expected) == len(meta['files']) and {m.name for m in members} == set(expected) | {'RESTORE-WIP.json'}
        for member in members:
            assert member.isfile() and not member.issym() and not member.islnk()
            assert not PurePosixPath(member.name).is_absolute() and all(x not in ('', '.', '..') for x in member.name.split('/')) and '\\' not in member.name
            if member.name == 'RESTORE-WIP.json':
                continue
            row = expected[member.name]
            data = t.extractfile(member).read()
            assert len(data) == row['bytes'] and sha(data) == row['sha256'].lower()
            rows[member.name] = (row['sha256'].lower(), row['bytes'])
            origin = row.get('provenance', {})
            if origin.get('kind') == 'prior-wip':
                origins[(origin['source_path'], row['sha256'].lower(), row['bytes'])] = member.name
    return meta, rows, origins


def audit(summary_path, input_config_path):
    summary = json.loads(summary_path.read_bytes())
    config = json.loads(input_config_path.read_bytes())
    assert config['schema'] == 'immortal-defiance-consolidation-inputs-v1'
    inputs = config['archives']
    assert len({r['path'] for r in inputs}) == len(inputs) and len({r['drive_id'] for r in inputs}) == len(inputs)
    meta, new_rows, origins = verified_tar(Path(summary['path']), summary['sha256'], summary['bytes'])
    assert meta['required_wip_base'] is None and meta['required_wip_deltas'] == []
    # Inputs come from the separately frozen config, not the builder's own list.
    assert [(r['path'], r['drive_id'], r['sha256'], r['bytes']) for r in meta['input_archives']] == [(r['path'], r['drive_id'], r['sha256'], r['bytes']) for r in inputs]
    count = 0
    for i, source in enumerate(inputs):
        old, rows, _ = verified_tar(Path(source['path']), source['sha256'], source['bytes'])
        assert (old.get('required_wip_base') is None and old.get('required_wip_deltas') == []) if i == 0 else (old.get('required_wip_base') == inputs[0]['drive_id'] and old.get('required_wip_deltas') == [r['drive_id'] for r in inputs[1:i]])
        for path, (h, size) in rows.items():
            assert new_rows.get(path) == (h, size) or (path, h, size) in origins, ('OLD_UNIQUE_VERSION_LOST', source['path'], path, h)
            count += 1
    return {'new_archive': summary['path'], 'new_archive_sha256': summary['sha256'],
            'authoritative_inputs_json': str(input_config_path), 'authoritative_inputs_sha256': sha(input_config_path.read_bytes()),
            'old_archives_independently_read': len(inputs), 'old_member_instances_all_byte_versions_preserved': count,
            'not_a_restore_dependency': True, 'no_missing_new_archive_bytes_supplied_from_old_inputs': True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--summary', type=Path, required=True)
    p.add_argument('--inputs-json', type=Path, required=True)
    p.add_argument('--report', type=Path, required=True)
    args = p.parse_args()
    assert not args.report.exists()
    result = audit(args.summary, args.inputs_json)
    with args.report.open('x') as f:
        json.dump(result, f, indent=2)
        f.write('\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
