"""Pure, non-authoritative reuse mechanics. No I/O and no acceptance writer.

SelectedPins MUST come from separately admitted real reception evidence, not from
report contents. This kernel cannot authenticate the selection's literary origin.
It deliberately never returns M5/M6 accepted, six facts or a PROJECT approval.
"""
import hashlib
import json
from dataclasses import dataclass

class Rejected(ValueError):
    pass

def need(value, message):
    if not value:
        raise Rejected(message)

def digest(raw):
    need(type(raw) is bytes, 'exact bytes required')
    return hashlib.sha256(raw).hexdigest()

def document(raw):
    def pairs(xs):
        out = {}
        for k, v in xs:
            need(k not in out, 'duplicate JSON key')
            out[k] = v
        return out
    try:
        return json.loads(raw, object_pairs_hook=pairs,
            parse_constant=lambda _: (_ for _ in ()).throw(Rejected('nonfinite JSON')))
    except (ValueError, TypeError, UnicodeError) as exc:
        raise Rejected('invalid JSON') from exc

def exact(raw, expected):
    need(type(expected) is str and len(expected) == 64 and
         all(x in '0123456789abcdef' for x in expected), 'external lowercase SHA256')
    need(digest(raw) == expected, 'external evidence identity mismatch')
    return document(raw)

@dataclass(frozen=True)
class SelectedPins:
    scope_id: str
    manifest_sha256: str
    qa_sha256: str
    source_index_sha256: str
    pipeline_identity_json: bytes
    source_ids: tuple
    # Selected independently from the real installed reception. A caller cannot
    # substitute a new candidate merely by supplying its own computed hashes.
    subject_sha256: str
    receipt_ids: tuple


def unchanged_objects(admitted, current):
    """Compare already verified immutable Git refs, NOT mutable worktree bytes."""
    need(type(admitted) is dict and admitted and type(current) is dict,
         'nonempty admitted source closure required')
    need(set(current) == set(admitted), 'source closure keys differ')
    for path, oid in admitted.items():
        need(type(path) is str and path and not path.startswith('/') and
             all(x not in ('', '.', '..') for x in path.split('/')) and '\\' not in path,
             'unsafe source path')
        need(type(oid) is str and len(oid) == 40 and
             all(x in '0123456789abcdef' for x in oid), 'immutable Git blob identity')
        need(current[path] == oid, 'source closure changed: ' + path)
    return tuple(sorted(admitted.items()))


def prepare_reuse(expected_ids, selected, current_payloads, *, source_index_sha256, amendments=None):
    """Validate exact whole reception QA inputs. Return summaries, NOT acceptance.

    selected: iterable of (SelectedPins, exact_manifest_bytes, exact_qa_bytes).
    current_payloads: immutable capture of unit file bytes, no disk reads here.
    Full current status/issue/package/PROJECT validation is NOT implemented here.
    No whole/narrow amendment inference; unsupported scope or format rejects.
    """
    need(type(expected_ids) is tuple and expected_ids and
         len(set(expected_ids)) == len(expected_ids), 'unique ordered expected units')
    need(all(type(x) is str and x.startswith('SU-') for x in expected_ids), 'unit IDs')
    paths = {f'translation/en/units/{x}.json' for x in expected_ids}
    need(set(current_payloads) == paths, 'current unit file set differs')
    by_unit = {}
    scope_ids = set()
    amendments = {} if amendments is None else amendments
    used_amendments = set()
    for pins, manifest_raw, qa_raw in selected:
        need(type(pins) is SelectedPins, 'explicit selected pins required')
        need(pins.scope_id not in scope_ids, 'duplicate whole scope')
        scope_ids.add(pins.scope_id)
        need(type(pins.source_ids) is tuple and pins.source_ids and
             len(set(pins.source_ids)) == len(pins.source_ids), 'scope units missing/duplicate')
        m, q = exact(manifest_raw, pins.manifest_sha256), exact(qa_raw, pins.qa_sha256)
        if m.get('format') == 'reviewed-v01-reception-byte-set/v1':
            need(pins.scope_id == 'TR-V01' and m.get('status') == 'PASS_EXACT_FORMAL_V01_RECEPTION'
                 and m.get('formal_installation') is True, 'exact V01 reception required')
        else:
            need(m.get('format') == 'reviewed-volume-reception-byte-set/v1', 'unsupported reception format')
        scope = m.get('scope')
        need(type(scope) is dict and set(scope) == {'scope_id','kind','volume_id','source_unit_ids'}
             and scope['kind'] == 'volume' and scope['scope_id'] == pins.scope_id
             and scope['scope_id'] == 'TR-' + scope['volume_id']
             and scope['source_unit_ids'] == list(pins.source_ids), 'exact whole scope required')
        need(m.get('source_index', {}).get('sha256') == source_index_sha256 == pins.source_index_sha256,
             'source index drift')
        need(m.get('pipeline_code') == document(pins.pipeline_identity_json), 'validator identity drift')
        need(m.get('subject_sha256') == pins.subject_sha256 and
             m.get('receipt_ids') == list(pins.receipt_ids) and len(set(pins.receipt_ids)) == 3,
             'selected whole subject/receipt identity drift')
        need(m.get('qa_report_sha256') == pins.qa_sha256 and type(m.get('qa_calls')) is int
             and m['qa_calls'] == 1, 'exact retained QA binding')
        need(q.get('valid') is True and q.get('errors') == [] and
             q.get('translation_files') == len(pins.source_ids) and
             q.get('status_counts') == {'approved':len(pins.source_ids)}, 'approved whole QA required')
        rows = q.get('files')
        need(type(rows) is list and [r.get('source_unit_id') for r in rows] == list(pins.source_ids),
             'ordered QA scope differs')
        effective_payloads = m.get('payloads', {})
        if pins.scope_id in amendments:
            rows, effective_payloads = approved_successor(pins, m, q, amendments[pins.scope_id])
            used_amendments.add(pins.scope_id)
        for uid, row in zip(pins.source_ids, rows):
            need(uid in expected_ids and uid not in by_unit, 'unknown/overlapping unit')
            path = f'translation/en/units/{uid}.json'
            payload = effective_payloads.get(path)
            need(type(payload) is dict and set(payload) == {'bytes','sha256'} and
                 type(payload['bytes']) is int and payload['bytes'] == len(current_payloads[path])
                 and payload['sha256'] == digest(current_payloads[path]), 'current target differs from QA input')
            need(row.get('status') == 'approved' and row.get('complete_source_coverage') is True
                 and type(row.get('empty_english_segments')) is int and row['empty_english_segments'] == 0
                 and row.get('title_translated') is True, 'incomplete approved unit')
            total, covered = row.get('source_paragraphs_total'), row.get('source_paragraphs_covered')
            need(type(total) is int and total >= 0 and type(covered) is int and covered == total,
                 'incomplete source paragraph coverage')
            by_unit[uid] = dict(row)
    need(used_amendments == set(amendments), 'unused or unknown successor scope')
    need(set(by_unit) == set(expected_ids), 'missing final approved unit proof')
    return {'kind':'validated-reuse-partition-only', 'files':[by_unit[x] for x in expected_ids],
            'scope_ids':sorted(scope_ids), 'new_qa_calls':0,
            'remaining_required': ['authenticated selection provenance','global status relations',
                'current subjects and all 13 whole/META chains','issue ledger',
                'final 2083 capture and ZIP integrity','PROJECT chain and delivery locks']}


def approved_successor(base_pins, base, whole_qa, selected_amendment):
    """Only the observed approved V07 one-carrier successor dialect.

    Whole scope remains whole; only affected-carrier QA replaces that unit's
    report. Original whole proof and exact unchanged payload identities remain.
    Selected amendment pins require the same external provenance admission as
    whole pins. This function never creates or edits a historical QA report.
    """
    pins, manifest_raw, qa_raw = selected_amendment
    need(type(pins) is SelectedPins and pins.scope_id == base_pins.scope_id == 'TR-V07',
         'only explicitly selected V07 successor supported')
    m,q=exact(manifest_raw,pins.manifest_sha256),exact(qa_raw,pins.qa_sha256)
    need(m.get('format') == 'reviewed-approved-narrow-amendment-byte-set/v1' and
         m.get('scope') == base['scope'] and pins.source_ids == base_pins.source_ids,
         'successor must retain exact whole membership')
    need(m.get('base_subject_sha256') == base_pins.subject_sha256 and
         m.get('subject_sha256') == pins.subject_sha256 and
         m.get('retired_receipt_ids') == list(base_pins.receipt_ids) and
         m.get('receipt_ids') == list(pins.receipt_ids) and len(set(pins.receipt_ids)) == 3,
         'successor original/current subject and role binding')
    need(m.get('source_index',{}).get('sha256') == pins.source_index_sha256 == base_pins.source_index_sha256
         and m.get('pipeline_code') == document(pins.pipeline_identity_json), 'successor source/code binding')
    need(m.get('inherited_whole_qa_sha256') == base_pins.qa_sha256 and
         m.get('qa_report_sha256') == pins.qa_sha256 and type(m.get('qa_calls')) is int and m['qa_calls'] == 1,
         'successor must inherit original whole QA and exact single affected QA')
    affected=m.get('amendment',{}).get('source_unit_ids')
    need(affected == ['SU-000874'] and 'SU-000874' in pins.source_ids, 'only real one-carrier successor dialect')
    old=m.get('old_approved_target_identities')
    expected={f'translation/en/units/{x}.json' for x in pins.source_ids}
    need(type(old) is dict and set(old)==expected,'complete inherited old approved target identities')
    for path in expected:
        identity=old[path];original=base['payloads'][path]
        need(identity.get('bytes')==original['bytes'] and identity.get('sha256')==original['sha256'],
             'successor before differs from exact old whole QA payload')
    changed='translation/en/units/SU-000874.json'
    need(set(m.get('payloads',{})) == {changed,'data/editorial/translation-work-packages.json',
         'data/governance/task-receipts.tsv'}, 'successor cannot silently alter status or other units')
    need(q.get('valid') is True and q.get('errors')==[] and q.get('translation_files')==1
         and q.get('status_counts')=={'approved':1} and type(q.get('files')) is list
         and len(q['files'])==1 and q['files'][0].get('source_unit_id')=='SU-000874',
         'narrow QA must be exactly one approved carrier, not full231 claim')
    effective_rows=[dict(q['files'][0]) if r['source_unit_id']=='SU-000874' else dict(r) for r in whole_qa['files']]
    payloads=dict(base['payloads']);payloads[changed]=m['payloads'][changed]
    return effective_rows,payloads
