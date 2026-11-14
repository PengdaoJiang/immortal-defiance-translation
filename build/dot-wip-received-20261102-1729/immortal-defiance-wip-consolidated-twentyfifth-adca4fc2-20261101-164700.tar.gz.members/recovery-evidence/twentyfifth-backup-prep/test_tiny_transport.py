"""Bounded retained transport/preservation fixtures only; not an actual25 backup.

Production transport constants are verified, then lowered only on this imported
test module to exercise splitting with 95 bytes. No production source is edited.
All fixtures/reports are new paths inside this preparation; nothing is deleted.
"""
from pathlib import Path
import argparse, copy, hashlib, importlib.util, io, json, shutil, sys, tarfile
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load(name):
    spec = importlib.util.spec_from_file_location('tiny25_' + name, HERE / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_json(path, value):
    with path.open('x') as out:
        json.dump(value, out, indent=2)
        out.write('\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--fixture-dir', type=Path, required=True)
    args = parser.parse_args()
    assert args.report.is_absolute() and args.report.parent == HERE and not args.report.exists()
    root = args.fixture_dir
    assert root.is_absolute() and root.parent == HERE and not root.exists()
    root.mkdir()
    cases = []

    def passed(name, **more):
        cases.append({'case': name, 'passed': True, **more})

    def rejects(name, fn):
        try:
            fn()
        except (AssertionError, ValueError, FileNotFoundError):
            passed(name, expected_rejection=True)
        else:
            raise AssertionError('Unexpected acceptance: ' + name)

    transport = load('archive_transport')
    assert (transport.LIMIT, transport.PART_BYTES) == (33554432, 16777216)
    # Exact production policy validation at 32 MiB requires no payload forest.
    def threshold_meta(size):
        split = size >= transport.LIMIT
        count = (size + transport.PART_BYTES - 1) // transport.PART_BYTES if split else 1
        return {'schema': transport.SCHEMA, 'mode': 'binary-parts' if split else 'single-file',
                'materialization_limit_bytes': transport.LIMIT, 'part_bytes': transport.PART_BYTES,
                'logical_archive': {'name': 'fixture.bundle', 'bytes': size, 'sha256': 'a' * 64},
                'transport_files': [{'index': i, 'name': 'fixture.bundle' + (f'.part{i:03d}' if split else ''),
                    'bytes': min(transport.PART_BYTES, size - (i - 1) * transport.PART_BYTES) if split else size,
                    'sha256': 'b' * 64, 'drive_id': None} for i in range(1, count + 1)]}
    for size in (33554431, 33554432, 33554433):
        meta = threshold_meta(size)
        assert transport.validate_manifest(meta) == meta
        passed('production-threshold-metadata-' + str(size), mode=meta['mode'], no_payload_created=True)
    wrong = threshold_meta(33554432)
    wrong['mode'] = 'single-file'
    rejects('exact32MiB-never-single-file', lambda: transport.validate_manifest(wrong))

    # Small physical binary split/remote-only reconstruction with disclosed scaling.
    transport.LIMIT, transport.PART_BYTES = 64, 32
    payload = bytes(range(95))
    archive = root / 'tiny.bundle'
    archive.write_bytes(payload)
    manifest = root / 'tiny.bundle.transport.json'
    prepared = transport.prepare(archive, manifest)
    assert prepared['mode'] == 'binary-parts' and prepared['transport_file_count'] == 3
    assert archive.read_bytes() == payload
    passed('tiny-physical-split-keeps-original-whole', payload_bytes=len(payload), scaled_test_constants=[64, 32])
    completed = json.loads(manifest.read_bytes())
    for i, row in enumerate(completed['transport_files'], 1):
        row['drive_id'] = 'fixture-only-part-' + str(i)
    remote = root / 'remote-only'
    remote.mkdir()
    completed_path = remote / 'tiny.bundle.complete.transport.json'
    write_json(completed_path, completed)
    for row in completed['transport_files']:
        shutil.copyfile(root / row['name'], remote / row['name'])
    assert not (remote / archive.name).exists()
    reconstructed = remote / 'downloaded-only.bundle'
    completed_hash = sha(completed_path.read_bytes())
    assembled = transport.assemble(completed_path, reconstructed, completed_hash)
    assert assembled['full_archive_verified'] and reconstructed.read_bytes() == payload
    passed('tiny-download-only-completed-manifest-parts-reassembly', no_local_whole_in_remote_directory_before_assembly=True,
           fake_fixture_ids_not_remote_upload_proof=True)
    rejects('completed-manifest-lock-mismatch-rejects', lambda: transport.verify(completed_path, '0' * 64))
    reverse = copy.deepcopy(completed)
    reverse['transport_files'].reverse()
    rejects('out-of-order-parts-rejects', lambda: transport.validate_manifest(reverse))
    absent = root / 'missing-part-proof'
    absent.mkdir()
    absent_manifest = absent / completed_path.name
    write_json(absent_manifest, completed)
    rejects('missing-remote-part-does-not-use-local-original-whole', lambda: transport.assemble(absent_manifest, absent / 'output.bundle', sha(absent_manifest.read_bytes())))
    assert not (absent / 'output.bundle').exists()
    transport.LIMIT, transport.PART_BYTES = 33554432, 16777216
    single = root / 'tiny-single.bundle'
    single.write_bytes(b'fixture-single-only\n')
    single_manifest = root / 'tiny-single.bundle.transport.json'
    assert transport.prepare(single, single_manifest)['mode'] == 'single-file'
    passed('actual-production-constants-small-single-file-prepare-verify')

    # Two tiny authoritative inputs, same path/different bytes and nested prior
    # history. Separate unchanged audit must prove all old byte-version instances.
    audit = load('audit_wip_input_preservation')
    old1, old2, old3 = b'frozen first\n', b'frozen second\n', b'older nested\n'
    def make_tar(path, files, extra):
        rows = []
        for name, (data, provenance) in files.items():
            rows.append({'path': name, 'bytes': len(data), 'sha256': sha(data), 'provenance': provenance})
        meta = {'files': rows, **extra}
        with tarfile.open(path, 'x:gz') as tar:
            for name, (data, _) in files.items():
                info = tarfile.TarInfo(name); info.size = len(data); info.mode = 0o600
                tar.addfile(info, io.BytesIO(data))
            raw = (json.dumps(meta, indent=2) + '\n').encode()
            info = tarfile.TarInfo('RESTORE-WIP.json'); info.size = len(raw); info.mode = 0o600
            tar.addfile(info, io.BytesIO(raw))
        return {'path': str(path), 'bytes': path.stat().st_size, 'sha256': sha(path.read_bytes())}
    base = make_tar(root / 'tiny-base.tar.gz', {'candidate/P.md': (old1, {}), 'prior-wip/previous/P.md': (old3, {})}, {'required_wip_base': None, 'required_wip_deltas': []})
    base['drive_id'] = 'fixture-base'; base['drive_locator_kind'] = 'tar-gz'
    delta = make_tar(root / 'tiny-delta.tar.gz', {'candidate/P.md': (old2, {})}, {'required_wip_base': base['drive_id'], 'required_wip_deltas': []})
    delta['drive_id'] = 'fixture-delta'; delta['drive_locator_kind'] = 'tar-gz'
    config = root / 'tiny-inputs.json'
    write_json(config, {'schema': 'immortal-defiance-consolidation-inputs-v1', 'archives': [base, delta]})
    extra = {'required_wip_base': None, 'required_wip_deltas': [], 'input_archives': [base, delta]}
    files = {'candidate/P.md': (old2, {}), 'prior-wip/20261101-1403/candidate/P.md': (old1, {'kind': 'prior-wip', 'source_path': 'candidate/P.md'}),
             'prior-wip/previous/P.md': (old3, {})}
    whole = make_tar(root / 'tiny-preserved.tar.gz', files, extra)
    summary = root / 'tiny-summary.json'
    write_json(summary, whole)
    result = audit.audit(summary, config)
    assert result['old_member_instances_all_byte_versions_preserved'] == 3 and result['old_archives_independently_read'] == 2
    passed('tiny-unchanged-independent-audit-all-three-old-byte-version-instances', result=result)
    lossy = make_tar(root / 'tiny-lossy.tar.gz', {'candidate/P.md': (old2, {}), 'prior-wip/previous/P.md': (old3, {})}, extra)
    lossy_summary = root / 'tiny-lossy-summary.json'
    write_json(lossy_summary, lossy)
    rejects('missing-old-same-path-version-rejected', lambda: audit.audit(lossy_summary, config))
    kept = [p for p in root.rglob('*') if p.is_file()]
    report = {'candidate_only': True, 'passed': True, 'case_count': len(cases), 'cases': cases,
              'fixture_directory': str(root), 'retained_regular_fixture_files': len(kept),
              'retained_logical_fixture_bytes': sum(p.stat().st_size for p in kept),
              'no_real_backup_restore_upload_delete_or_default_change': True,
              'limits': '95-byte scaled binary-parts exercise; real constants checked through production metadata validation. Tiny preservation audit, not actual25 full archive/recovery or remote proof. All tiny fixtures retained; none deployed or allowlisted as a tree.'}
    write_json(args.report, report)
    print(json.dumps({'report': str(args.report), 'cases': len(cases), 'fixture_bytes': report['retained_logical_fixture_bytes'], 'passed': True}))


if __name__ == '__main__':
    main()
