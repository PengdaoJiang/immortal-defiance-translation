"""Byte-preserving transport only: never extract a part as a tar archive.

At >=32 MiB preserve the complete archive and create ordered 16 MiB parts.
The small transport manifest is the logical Drive base locator; its Drive ID is
not a part ID. Fill each transport_files[].drive_id after upload, then upload
the completed manifest. This module performs no upload or credential access.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
from portable_paths import safe_name, validate_names, destination

LIMIT = 32 * 1024 * 1024
PART_BYTES = 16 * 1024 * 1024
SCHEMA = 'immortal-defiance-archive-transport-v1'
BLOCK = 1024 * 1024


def require(ok, message):
    if not ok:
        raise ValueError(message)


def file_info(path):
    require(path.is_file() and not path.is_symlink(), 'Not a regular local file: ' + str(path))
    before = path.stat()
    h = hashlib.sha256()
    size = 0
    with path.open('rb') as f:
        while block := f.read(BLOCK):
            h.update(block)
            size += len(block)
    after = path.stat()
    keys = ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
    require(all(getattr(before, k) == getattr(after, k) for k in keys) and size == after.st_size,
            'File changed during transport read: ' + str(path))
    return {'bytes': size, 'sha256': h.hexdigest()}


def basename(name):
    safe_name(name)
    require('/' not in name, 'Unsafe transport filename')
    return name


def validate_manifest(meta):
    require(meta.get('schema') == SCHEMA, 'Wrong transport schema')
    logical = meta['logical_archive']
    basename(logical['name'])
    require(type(logical['bytes']) is int and logical['bytes'] >= 0, 'Invalid whole archive length')
    require(re.fullmatch('[0-9a-f]{64}', logical['sha256']) is not None, 'Invalid whole archive SHA256')
    require(meta['materialization_limit_bytes'] == LIMIT and meta['part_bytes'] == PART_BYTES,
            'Unexpected transport size policy')
    mode = 'binary-parts' if logical['bytes'] >= LIMIT else 'single-file'
    require(meta['mode'] == mode, 'Threshold/mode mismatch (32 MiB itself must be split)')
    rows = meta['transport_files']
    expected_count = (logical['bytes'] + PART_BYTES - 1) // PART_BYTES if mode == 'binary-parts' else 1
    require(len(rows) == expected_count, 'Missing/extra/duplicate transport entries')
    names = set()
    for i, row in enumerate(rows, 1):
        expected_name = logical['name'] + f'.part{i:03d}' if mode == 'binary-parts' else logical['name']
        require(row['index'] == i and basename(row['name']) == expected_name,
                'Noncanonical, duplicate, or out-of-order transport entry')
        require(row['name'] not in names, 'Duplicate transport filename')
        names.add(row['name'])
        expected_bytes = min(PART_BYTES, logical['bytes'] - PART_BYTES * (i - 1)) if mode == 'binary-parts' else logical['bytes']
        require(type(row['bytes']) is int and row['bytes'] == expected_bytes and row['bytes'] < LIMIT,
                'Invalid part length or download limit exceeded')
        require(re.fullmatch('[0-9a-f]{64}', row['sha256']) is not None, 'Invalid part SHA256')
        require(row.get('drive_id') is None or isinstance(row['drive_id'], str) and bool(row['drive_id']),
                'Invalid optional Drive ID')
    require(sum(r['bytes'] for r in rows) == logical['bytes'], 'Total length differs')
    remote_ids = [r['drive_id'] for r in rows if r.get('drive_id')]
    require(len(remote_ids) == len(set(remote_ids)), 'Duplicate remote transport file ID')
    return meta


def prepare(archive, manifest):
    require(archive.is_absolute() and manifest.is_absolute(), 'Use explicit absolute paths')
    require(manifest.parent.resolve() == archive.parent.resolve(), 'Keep manifest beside archive/parts')
    require(not manifest.exists(), 'Refusing existing manifest')
    basename(manifest.name)
    logical = {'name': basename(archive.name), **file_info(archive)}
    mode = 'binary-parts' if logical['bytes'] >= LIMIT else 'single-file'
    count = (logical['bytes'] + PART_BYTES - 1) // PART_BYTES if mode == 'binary-parts' else 1
    destinations = [archive.parent / (archive.name + f'.part{i:03d}') for i in range(1, count + 1)]
    validate_names([archive.name, manifest.name] + ([p.name for p in destinations] if mode == 'binary-parts' else []))
    if mode == 'binary-parts':
        require(not any(p.exists() for p in destinations), 'Refusing existing part (no overwrite or deletion)')
    rows = []
    if mode == 'single-file':
        rows.append({'index': 1, **logical, 'drive_id': None})
    else:
        with archive.open('rb') as source:
            for i, dest in enumerate(destinations, 1):
                remaining = min(PART_BYTES, logical['bytes'] - PART_BYTES * (i - 1))
                with dest.open('xb') as out:
                    while remaining:
                        block = source.read(min(BLOCK, remaining))
                        require(bool(block), 'Archive shrank while splitting')
                        out.write(block)
                        remaining -= len(block)
                rows.append({'index': i, 'name': dest.name, **file_info(dest), 'drive_id': None})
            require(source.read(1) == b'', 'Archive grew while splitting')
    require(file_info(archive) == {k: logical[k] for k in ('bytes', 'sha256')}, 'Archive changed during split')
    meta = validate_manifest({
        'schema': SCHEMA, 'mode': mode, 'logical_archive': logical,
        'materialization_limit_bytes': LIMIT, 'part_bytes': PART_BYTES,
        'transport_files': rows,
        'restore': 'Verify this manifest lock and each listed file, concatenate in index order, verify whole bytes/SHA256, then inspect/extract the single reconstructed tar.gz. A .partNNN is NOT an independent tar.',
        'lineage': 'The completed manifest Drive ID is the opaque logical required_wip_base locator. --base and --base-sha256 still mean the complete reconstructed tar.gz and its whole SHA256, never part001.',
        'upload_state': 'Not uploaded by this tool. Fill every transport_files[].drive_id, upload the completed manifest, record its returned Drive ID separately. No self-referential manifest hash/ID.',
    })
    with manifest.open('x', encoding='utf-8', newline='\n') as out:
        json.dump(meta, out, ensure_ascii=False, indent=2)
        out.write('\n')
    return verify(manifest)


def verify(manifest, expected_sha256=None):
    info = file_info(manifest)
    if expected_sha256 is not None:
        require(info['sha256'] == expected_sha256, 'Transport manifest SHA256 differs')
    raw = manifest.read_bytes()
    require(len(raw) == info['bytes'] and hashlib.sha256(raw).hexdigest() == info['sha256'], 'Manifest changed during read')
    meta = validate_manifest(json.loads(raw))
    whole = hashlib.sha256()
    size = 0
    for row in meta['transport_files']:
        path = destination(manifest.parent, row['name'])
        require(file_info(path) == {k: row[k] for k in ('bytes', 'sha256')}, 'Missing/changed transport file: ' + row['name'])
        with path.open('rb') as source:
            while block := source.read(BLOCK):
                whole.update(block)
                size += len(block)
    require(size == meta['logical_archive']['bytes'] and whole.hexdigest() == meta['logical_archive']['sha256'],
            'Ordered concatenation whole archive SHA256/length differs')
    return {'manifest': str(manifest), 'manifest_sha256': info['sha256'],
            'mode': meta['mode'], 'transport_file_count': len(meta['transport_files']),
            'whole_archive': meta['logical_archive'], 'ordered_bytes_verified': True,
            'remote_ids_complete': all(bool(r['drive_id']) for r in meta['transport_files'])}


def assemble(manifest, output, expected_sha256):
    result = verify(manifest, expected_sha256)
    require(output.is_absolute() and not output.exists(), 'Use a NEW explicit absolute reconstruction path')
    raw = manifest.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected_sha256, 'Manifest changed before assembly')
    meta = validate_manifest(json.loads(raw))
    with output.open('xb') as out:
        for row in meta['transport_files']:
            with destination(manifest.parent, row['name']).open('rb') as source:
                while block := source.read(BLOCK):
                    out.write(block)
    require(file_info(output) == {k: meta['logical_archive'][k] for k in ('bytes', 'sha256')},
            'Reconstructed archive differs; incomplete output is untrusted (not deleted)')
    return {**result, 'reconstructed_archive': str(output), 'full_archive_verified': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('prepare'); p.add_argument('--archive', type=Path, required=True); p.add_argument('--manifest', type=Path, required=True)
    p = sub.add_parser('verify'); p.add_argument('--manifest', type=Path, required=True); p.add_argument('--manifest-sha256')
    p = sub.add_parser('assemble'); p.add_argument('--manifest', type=Path, required=True); p.add_argument('--manifest-sha256', required=True); p.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.command == 'prepare':
        result = prepare(args.archive, args.manifest)
    elif args.command == 'verify':
        result = verify(args.manifest, args.manifest_sha256)
    else:
        result = assemble(args.manifest, args.output, args.manifest_sha256)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
