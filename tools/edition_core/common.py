import json, os, uuid, time, copy, csv, io, hashlib, sys, zlib, shutil
from pathlib import Path
from contextlib import contextmanager
from process_lock import Handle, Busy, locked

def enc(x): return json.dumps(x,ensure_ascii=False,separators=(",",":"))
class Conflict(Exception): pass
class Pending(Exception): pass
class SpaceBudgetExceeded(Conflict): pass

def sha(b):
    return hashlib.sha256(b).hexdigest()

def rowsha(r):
    return sha(enc(r).encode())

def tsv_rows(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')), delimiter='\t'))

def tsv_bytes(rs):
    out = io.StringIO(newline='')
    w = csv.DictWriter(out, fieldnames=list(rs[0]), delimiter='\t', lineterminator='\n')
    w.writeheader()
    w.writerows(rs)
    return out.getvalue().encode()

def same_json_value(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all((same_json_value(a[k], b[k]) for k in a))
    if isinstance(a, list):
        return len(a) == len(b) and all((same_json_value(x, y) for x, y in zip(a, b)))
    if isinstance(a, float):
        return a.hex() == b.hex()
    return a == b

def view_identity(h):
    return sha(enc({k: h[k] for k in ('revision', 'base', 'state', 'glossaries', 'plain', 'volumes', 'dependencies')}).encode())

def checked_status(h, state):
    status = h.get('status')
    if not isinstance(status, dict) or status.get('kind') not in ('imported-frozen-baseline', 'candidate', 'experiment'):
        raise Pending('missing or invalid view status')
    if not isinstance(status.get('unknowns'), list) or status.get('view_identity') != view_identity(h):
        raise Pending('status does not bind this exact view')
    if status['kind'] == 'imported-frozen-baseline':
        if h['revision'] != 0 or state.get('edits') or state.get('corrections') or state.get('field_edits') or state.get('local_questions') or status['unknowns'] or (status.get('literarily_accepted') != 'inherited-not-newly-adjudicated'):
            raise Pending('invalid frozen baseline state')
    elif status.get('literarily_accepted') is not False:
        raise Pending('candidate cannot assert literary acceptance')
    for key,question in state.get('local_questions',{}).items():
        if question.get('status') not in ('open','resolved') or (('local-question:'+key in status['unknowns']) != (question['status']=='open')):raise Pending('local question state/status mismatch')
    return copy.deepcopy(status)
