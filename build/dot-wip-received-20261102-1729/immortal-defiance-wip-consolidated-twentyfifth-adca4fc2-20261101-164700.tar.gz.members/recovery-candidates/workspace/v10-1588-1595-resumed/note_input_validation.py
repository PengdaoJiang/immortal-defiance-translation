"""Candidate-only note shape checks; not literary review or independent acceptance."""
import re

def normalize_segment_notes(raw, counts):
    if not isinstance(raw, dict):
        raise ValueError('note input must be an object')
    out = {}
    def put(uid, ordinal, value):
        if uid not in counts or not 1 <= ordinal <= counts[uid]:
            raise ValueError(f'note anchor outside assigned source: {uid}/{ordinal}')
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f'empty/non-string note for {uid}/{ordinal}; omit a key for a null-note carrier')
        key = f'{uid}-P{ordinal:04d}'
        if key in out and out[key] != value:
            raise ValueError(f'conflicting flat/nested note for {key}')
        out[key] = value
    for key, value in raw.items():
        flat = re.fullmatch(r'(SU-\d{6})-P(\d{4})', key)
        if flat:
            put(flat[1], int(flat[2]), value)
        elif key.isdigit() and isinstance(value, dict):
            uid = f'SU-{int(key):06d}'
            for ordinal, note in value.items():
                if not ordinal.isdigit():
                    raise ValueError(f'invalid nested paragraph {ordinal}')
                put(uid, int(ordinal), note)
        else:
            raise ValueError(f'invalid note input key/type: {key}')
    return out
