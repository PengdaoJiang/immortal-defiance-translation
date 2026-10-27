"""Supplement: actual guard with all v4 tables routed as formal inputs.

Only file-location globals are routed to read-only candidate inputs. No guard
or validator callback is replaced, no reuse proof is minted here, and no M3
receipt or accepted state is created.
"""
import json
from pathlib import Path
from verify_boundary import ROOT, JOB, CANDIDATE, load_candidate, run_guard, save


def main():
    p = load_candidate('installed-full-path-routing.json')
    p.NOMENCLATURE_DIR = CANDIDATE / 'nomenclature'
    p.NOMENCLATURE_MANIFEST_PATH = p.NOMENCLATURE_DIR / 'manifest.json'
    p.TERMBASE_DIR = CANDIDATE / 'termbase'
    p.RESEARCH_SOURCES_PATH = CANDIDATE / 'research/sources.tsv'
    report = run_guard(p, 'installed-full-v4-real-guard')
    assert report['valid'] and report['chinese_research_complete']
    assert report['chinese_projection_sha256'] == p.load_json(p.M2_NOMENCLATURE_SNAPSHOT_PATH)['chinese_projection_sha256']
    fixtures = JOB / 'fixtures/unaccepted'
    fixtures.mkdir(parents=True, exist_ok=True)
    rejected_snapshot = fixtures / 'm2-chinese-nomenclature-snapshot.json'
    snapshot = p.load_json(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
    snapshot['status'] = 'stale'
    rejected_snapshot.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    p.M2_NOMENCLATURE_SNAPSHOT_PATH = rejected_snapshot
    reads = p.M3M2GuardReadSet()
    try:
        with reads:
            p.require_m2_external_acceptance_for_m3(rejected_snapshot)
    except p.PipelineError as exc:
        assert 'independently accepted current M1 and M2' in str(exc)
        rejection = str(exc)
    else:
        raise AssertionError('unaccepted M2 incorrectly passed its real guard')
    reads.freeze()
    save('installed-full-tests-results.json', {
        'passed': 2, 'failed': 0, 'acceptance_claim': False,
        'tests': [
            {'test': 'true guard with all v4 M3 tables as formal inputs', 'result': 'pass'},
            {'test': 'true guard rejects an explicit stale/unaccepted M2 fixture', 'result': 'pass', 'rejection': rejection},
        ],
    })
    print('PASS full installed path; PASS actual unaccepted M2 rejection', flush=True)


if __name__ == '__main__':
    main()
