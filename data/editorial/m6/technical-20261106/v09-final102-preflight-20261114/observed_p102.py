"""Inactive exact observed-P representation probe, not a generic role admission."""
import json,hashlib
CANONICAL_ROOT_SHA256 = '73005eddbdcb4a5cc33f92d1e118ad84bb3087efecf14dfb073bbb67580dec8e'
PRODUCER = '/root/resume_translation_work/v09_whole_producer'
def observed_p102(raw, expected_producer):
    def unique(pairs):
        result={}
        for key,value in pairs:
            if key in result:raise ValueError('duplicate P102 key')
            result[key]=value
        return result
    try:
        doc=json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
        value=hashlib.sha256(json.dumps(doc,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()
    except (ValueError,TypeError,UnicodeError):return None
    if value!=CANONICAL_ROOT_SHA256 or expected_producer!=PRODUCER:return None
    # Read existing values without rewriting raw root or inventing confirmations.
    return (doc['first_freeze_utc'],doc['current_installed_subject_sha256'],doc['candidate_subject_sha256'])
