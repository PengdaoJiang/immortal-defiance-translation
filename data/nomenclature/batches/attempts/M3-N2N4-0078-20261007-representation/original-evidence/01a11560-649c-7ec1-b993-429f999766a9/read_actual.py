"""Read-only views of the locked 0078 bytes; never materializes a candidate."""
import collections
import json
import pathlib
import sys

ROOT = pathlib.Path('.')
AT = ROOT / 'build/cli-construction/m3-0078-confirmed-delta-materialization-20261007-at/job-01'
N = ROOT / 'build/cli-construction/m3-reviewed-representation-20261007-n/job-01'

def jl(path):
    return [json.loads(s) for s in path.read_text('utf-8-sig').splitlines()]

def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items() if k != 'source_record'}
    if isinstance(x, list):
        return [clean(v) for v in x]
    return x

def ranges(nums):
    out = []
    for n in nums:
        if out and out[-1][1] == n - 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ','.join(str(a) if a == b else f'{a}-{b}' for a, b in out)

def use_groups():
    omit = {'source_kind','source_use_id','source_map_path','source_map_line',
            'paragraph_id','source_unit_id','source_critical_sha256',
            'candidate_status','representation_lineage','predecessor_english_surface',
            'predecessor_disposition','producer_anchor_key'}
    groups = collections.OrderedDict()
    for n, row in enumerate(jl(AT/'packages/0078/effective-uses.jsonl'), 1):
        x = clean({k: v for k, v in row.items() if k not in omit})
        for k in ['source_span','consumption_span']:
            if k in x:
                x[k] = x[k]['surface']
        sig = json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
        groups.setdefault(sig, []).append(n)
    return list(groups.items())

def differences(old, new, path=''):
    if type(old) is not type(new):
        return {path: new}
    if isinstance(new, dict):
        out = {}
        for k in old.keys() | new.keys():
            p = path + '/' + k
            if k not in new:
                out[p] = {'REMOVED': True}
            elif k not in old:
                out[p] = new[k]
            else:
                out.update(differences(old[k], new[k], p))
        return out
    if isinstance(new, list) and len(old) == len(new):
        out = {}
        for i, (a, b) in enumerate(zip(old, new)):
            out.update(differences(a, b, path + '/' + str(i)))
        return out
    return {} if old == new else {path: new}

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode in ['uses', 'changes']:
        groups = use_groups()
        start, stop = map(int, sys.argv[2:4])
        print(f'TOTAL_GROUPS={len(groups)} VIEW={start+1}..{min(stop,len(groups))}')
        previous = {}
        for i, (sig, nums) in enumerate(groups, 1):
            row = json.loads(sig)
            old_i, old = previous.get(row['item_id'], (None, {}))
            if start < i <= stop:
                view = sig if mode == 'uses' else json.dumps(differences(old,row),ensure_ascii=False,separators=(',',':'))
                print(f'GROUP {i} LINES {ranges(nums)} PREVIOUS_SAME_ITEM={old_i} {view}')
            previous[row['item_id']] = (i, row)
    elif mode == 'supplement':
        for name in sys.argv[2:]:
            print(name)
            print((N/name).read_text('utf-8-sig'))
