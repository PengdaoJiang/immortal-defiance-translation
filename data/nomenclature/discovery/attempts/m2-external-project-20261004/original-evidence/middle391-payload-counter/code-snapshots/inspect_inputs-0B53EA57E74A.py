import json
import runpy
from pathlib import Path
import sys

ROOT = Path('.')
OLD = ROOT / 'build/cli-construction/resume-m2-middle391-payload-20261004-e/job-01/build_payload.py'
ns = runpy.run_path(str(OLD), run_name='inspect_only')
m = ns['read_json'](ns['MAP_MIDDLE'])
f = ns['read_json'](ns['MAP_FIVE'])
ms, fs = ns['source_contexts'](m, f)
rows = ns['input_ids_from_maps'](m, f)
if sys.argv[1] == 'selected':
    for r in rows:
        if len(sys.argv) > 2 and r['batch'] != sys.argv[2]:
            continue
        i, form, full, disposition, candidates = ns['get_disposition_text'](r)
        selected = ns['middle_source_keys'](r, ms) if r['kind']=='middle' else ns['family_source_keys'](r, fs)
        print(i, disposition, '=>', ','.join(selected), 'CAND', ','.join(candidates))
elif sys.argv[1] == 'sources':
    for key in list(ms) + list(fs):
        try:
            s = ns['source_spec'](key, ms, fs)
            print(json.dumps(s, ensure_ascii=False))
        except Exception as e:
            print(key, 'ERROR', str(e))
