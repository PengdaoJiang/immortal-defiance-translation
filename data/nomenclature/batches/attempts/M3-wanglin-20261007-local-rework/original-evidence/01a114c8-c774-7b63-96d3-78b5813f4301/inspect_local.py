import json, sys, hashlib
from pathlib import Path

ROOT = Path(r'.')
HERE = Path(__file__).resolve().parent

def read_specs(spec):
    targets = set()
    for part in spec.split(','):
        unit, nums = part.split(':')
        for ns in nums.split('+'):
            ends = [int(n) for n in ns.split('-')]
            for n in range(ends[0], ends[-1] + 1):
                targets.add(f'SU-{int(unit):06d}-P{n:04d}')
    return targets

if sys.argv[1] == 'source':
    ids = read_specs(sys.argv[2])
    found = []
    for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'):
        rec = json.loads(line)
        if rec['paragraph_id'] in ids:
            found.append(rec)
            print(rec['paragraph_id'], rec['zh_critical'])
    assert len(found) == len(ids), ids - {r['paragraph_id'] for r in found}
    out = HERE/'local-source-lock.jsonl'
    prior = {r['paragraph_id']: r for r in map(json.loads, out.read_text(encoding='utf-8').splitlines())} if out.exists() else {}
    for r in found:
        assert r['paragraph_id'] not in prior or prior[r['paragraph_id']] == r
        prior[r['paragraph_id']] = r
    out.write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for _,r in sorted(prior.items())), encoding='utf-8')
elif sys.argv[1] == 'lines':
    path = ROOT/sys.argv[2]
    nums = set()
    for part in sys.argv[3].split(','):
        ends = [int(n) for n in part.split('-')]
        nums.update(range(ends[0], ends[-1]+1))
    for n,line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        if n in nums:
            print(f'L{n} {line}')
elif sys.argv[1] == 'map':
    path = ROOT/sys.argv[2]
    ids = read_specs(sys.argv[3])
    omit = {'source_metadata','prior_review_status','prior_literary_use_resolution','read_state','read_basis','this_job_reading_status','this_job_disposition','route_status','mapping_source','read_basis_path','voice_at_anchor','source_candidate_row'}
    for n,line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(), 1):
        rec = json.loads(line)
        if rec.get('anchor', rec.get('paragraph_id')) in ids:
            print(f'L{n}',json.dumps({k:v for k,v in rec.items() if k not in omit},ensure_ascii=False))
