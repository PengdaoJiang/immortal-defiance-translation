"""Pure capture/ZIP mechanics. Not a filesystem guard, QA or acceptance."""
import hashlib
import io
import json
import zipfile
from types import MappingProxyType
try:
    from .reuse_kernel import need, digest, Rejected
except ImportError:
    from reuse_kernel import need, digest, Rejected
CONTROLS = ('data/alignment/status.tsv','data/editorial/translation-issues.tsv',
    'data/editorial/translation-work-packages.json','translation/en/metadata.json')

def capture(unit_ids, payloads):
    need(type(unit_ids) is tuple and unit_ids and len(set(unit_ids)) == len(unit_ids), 'unique source membership')
    for uid in unit_ids:
        need(type(uid) is str and len(uid) == 9 and uid[:3] == 'SU-' and uid[3:].isascii() and uid[3:].isdigit(), 'canonical unit ID')
    expected = set(CONTROLS) | {f'translation/en/units/{u}.json' for u in unit_ids}
    need(set(payloads) == expected, 'exact target member set')
    need(all(type(v) is bytes for v in payloads.values()), 'immutable bytes required')
    copied = dict(payloads)
    entries = [{'path':p,'sha256':digest(copied[p]).upper()} for p in sorted(copied)]
    tree_digest = hashlib.sha256(json.dumps(entries,ensure_ascii=False,sort_keys=True,
        separators=(',',':')).encode()).hexdigest().upper()
    return MappingProxyType(copied), entries, tree_digest

def build_archive(captured):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for path, raw in sorted(captured.items()):
            info=zipfile.ZipInfo(path,date_time=(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o100644 << 16
            z.writestr(info,raw)
    result=stream.getvalue()
    verify_archive(result,captured)
    return result

def verify_archive(raw,captured):
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            names=z.namelist()
            need(len(names)==len(set(names)) and set(names)==set(captured), 'archive member set mismatch')
            for path in names:
                need(z.read(path)==captured[path], 'archive member bytes mismatch')
    except (OSError,ValueError,zipfile.BadZipFile,RuntimeError) as exc:
        raise Rejected('invalid final target archive') from exc
    return digest(raw).upper()
