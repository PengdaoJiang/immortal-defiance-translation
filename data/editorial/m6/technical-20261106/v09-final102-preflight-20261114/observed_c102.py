"""Inactive actual-C identity representation, not approval or arbitrary alias support."""
import hashlib,json
CANONICAL_C_SHA256='d799a7b488fecd023b178afb64faf453e52caaa585318bbb727a21238aee49c9'
COUNTER='/root/resume_translation_work/v09_whole_counter'
PRODUCER='/root/resume_translation_work/v09_whole_producer'
def observed_c102(raw, expected_counter, expected_producer):
    def unique(pairs):
        r={}
        for k,v in pairs:
            if k in r:raise ValueError('duplicate C key')
            r[k]=v
        return r
    try:
        d=json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
        sha=hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()
    except (ValueError,TypeError,UnicodeError):return None
    if sha!=CANONICAL_C_SHA256 or expected_counter!=COUNTER or expected_producer!=PRODUCER:return None
    return (d['reviewer_task_id'],d['producer_root'],d['first_freeze_utc'])
