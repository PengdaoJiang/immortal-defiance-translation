"""Pure global status relation check over exact historically QA-tested rows.

Old selected-status bytes must be authenticated by the external reception loader.
No source lookup, stage acceptance or assignment of literary responsibility.
"""
import csv
import io
from datetime import datetime
try:
    from .reuse_kernel import need,Rejected,digest
except ImportError:
    from reuse_kernel import need,Rejected,digest
HEADER=('source_unit_id','volume_id','declared_chapter','translation_status',
        'source_critical_sha256','updated_at','notes')
IDENTITY=('volume_id','declared_chapter','source_critical_sha256')

def rows(raw):
    need(type(raw) is bytes,'exact TSV bytes')
    try:
        reader=csv.DictReader(io.StringIO(raw.decode('utf-8'),newline=''),delimiter='\t')
        need(tuple(reader.fieldnames or ())==HEADER,'status header mismatch')
        result={}
        for row in reader:
            uid=row['source_unit_id']
            if not uid:continue  # Same empty-ID behavior as original validator.
            need(uid not in result,'duplicate status unit')
            result[uid]=row
        return result
    except (UnicodeError,csv.Error) as exc:
        raise Rejected('unreadable status TSV') from exc

def admitted_selected_rows(manifest,original_status_raw,unit_ids):
    """manifest must already be authenticated by prepare_reuse's caller."""
    pin=manifest['payloads']['data/alignment/status.tsv']
    need(type(pin.get('bytes')) is int and pin['bytes']==len(original_status_raw)
         and pin.get('sha256')==digest(original_status_raw),'original tested status payload changed')
    old=rows(original_status_raw)
    need(len(set(unit_ids))==len(unit_ids) and set(unit_ids)<=set(old),'selected old status membership')
    return {uid:old[uid] for uid in unit_ids}

def validate(current_raw,certified_rows,current_documents,expected_ids):
    expected=set(expected_ids)
    need(len(expected)==len(expected_ids) and set(certified_rows)==expected
         and set(current_documents)==expected,'exact status proof/document scope')
    current=rows(current_raw)
    need(set(current)==expected,'global status missing/unknown unit')
    for uid,row in current.items():
        certified=certified_rows[uid];doc=current_documents[uid]
        need(certified['source_unit_id']==uid and certified['translation_status']=='approved',
             'only actual approved status proof reusable')
        need(doc.get('source_unit_id')==uid and doc.get('status')=='approved', 'current target lifecycle/identity')
        need(row['translation_status']==doc.get('status') and
             row['source_critical_sha256']==doc.get('source_critical_sha256'), 'status-target disagreement')
        need(all(row[k]==certified[k] for k in IDENTITY),'source/volume/chapter differs from tested source relation')
        # Do not require timezone or equality to old notes/updated_at: original
        # predicate permits any datetime.fromisoformat-compatible nonempty time.
        if row['updated_at']:
            try:datetime.fromisoformat(row['updated_at'].replace('Z','+00:00'))
            except (ValueError,TypeError) as exc:raise Rejected('status updated_at is not ISO-8601') from exc
    return {'valid':True,'units':len(current),'scope':'global-status-relations-only'}
