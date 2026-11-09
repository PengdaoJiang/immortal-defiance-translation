"""Exact V04 original13-en plus four-title presentation preparation/successor.

No installation, Git object/index/ref write, native projection or literary
judgment. The ordinary combined-A reader still rejects the old pending C-P1 A.
"""
import copy
import hashlib
import json
import pathlib
import re
import sys

import mainline_bridge as b
import combined_adjudication as c
import scoped_source as source

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from scripts.translation_presentation import CONTRACT, validate_presentation, render_review

FORMAT = 'technical-v04-original13-four-spans-candidate/v1'
SUCCESSOR = 'exact-v04-presentation-successor-A/v1'
OLD_A = 'data/editorial/m6/v04/adjudication-209-216-20261109/output-locks.json'
OLD_A_SHA = '6c086fd6ccfe0205a3faf5cc3b8ba9dac7a4c2c60717cda79a171d4915b08ce2'
UNIT_PATH = 'translation/en/units/SU-000216.json'
SCOPE = ['translation/en/units/SU-%06d.json' % n for n in range(209, 217)]
# Exact U088 occurrences, never a global title replacement.
USES = (
    (37, 'ad8bdbefe1dd47c93dc8fa53d2e7c57ee6759b8219231f5a265ac93ad7511ad0', (
        (13, 52, 'Illustrated Catalogue of Ancient Beasts'),
        (66, 106, 'Secrets of the Ancient Cultivation World'),
        (121, 176, 'Structural Diagrams of Ancient Teleportation Formations'))),
    (42, 'a3f1ec01d91c69aace48385d7e193e4dcf4a961b60bc844e80278de269ba2267', (
        (14, 69, 'Structural Diagrams of Ancient Teleportation Formations'),)),
)
IMPLEMENTATION_PATHS = ('schemas/translation-unit.schema.json', 'scripts/translation_presentation.py', 'scripts/novel_pipeline.py', 'scripts/optimized_translation/v04_presentation.py', 'scripts/optimized_translation/mainline_bridge.py', 'scripts/optimized_translation/combined_adjudication.py', 'scripts/optimized_translation/entry.py')
TARGET_IDS = tuple('SU-000216-T%04d' % (index + 1) for index, _, _ in USES)


def serialize(document, before):
    newline = '\r\n' if b'\r\n' in before else '\n'
    return (json.dumps(document, ensure_ascii=False, indent=2) + '\n').replace('\n', newline).encode('utf-8')


def identity(raw):
    return {'bytes': len(raw), 'sha256': b.sha(raw), 'git_blob': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def apply_four_spans(document, selected_sha256, selected_raw):
    """Pure, separately scoped carrier operation; no arbitrary property route."""
    b.need(type(selected_sha256) is str and b.sha(selected_raw) == selected_sha256, 'exact selected post-text unit identity')
    b.need(b.strict_json(selected_raw) == document and document.get('source_unit_id') == 'SU-000216', 'selected SU216 document correspondence')
    b.need(document.get('source_critical_sha256') == 'E196AB4D2FD59C8287AFEBB98FA8089388BC71069F674ECCB0EE31B3C76E3E1E', 'exact SU216 source binding')
    b.need(all('presentation' not in segment for segment in document['segments']), 'carrier must be absent before exact four-use addition')
    output = copy.deepcopy(document)
    operations = []
    for index, digest, runs in USES:
        segment = output['segments'][index]
        b.need(segment['target_segment_id'] == 'SU-000216-T%04d' % (index + 1) and segment['source_paragraph_ids'] == ['SU-000216-P%04d' % (index + 1)], 'exact four-use source/target binding')
        b.need(b.sha(segment['en'].encode('utf-8')) == digest, 'four-use en changed')
        value = {'contract': CONTRACT, 'en_sha256': digest, 'spans': [{'start': start, 'end': end, 'text': text, 'style': 'italic'} for start, end, text in runs]}
        validate_presentation(segment['en'], value)
        segment['presentation'] = value
        operations.append({'op': 'add', 'pointer': '/segments/%d/presentation' % index, 'before_present': False, 'before': None, 'after_present': True, 'after': copy.deepcopy(value), 'target': segment['target_segment_id'], 'source_ids': segment['source_paragraph_ids']})
    stripped = copy.deepcopy(output)
    for index, _, _ in USES:
        del stripped['segments'][index]['presentation']
    b.need(stripped == document, 'presentation operation changed plain text or other fields')
    return output, operations


def prepare_exact_candidate(snapshot, index_path, index_sha256):
    """Mechanically reproduce the pinned text A, retaining its pending limits.

    This candidate cannot be installed on its own authority. Only a real new
    successor A selecting these exact bytes can close the outstanding condition.
    """
    c._index(snapshot, index_path, index_sha256)
    b.need(b.sha(snapshot.read(OLD_A)) == OLD_A_SHA, 'exact inherited V04 text A required')
    a = snapshot.doc(OLD_A)
    outputs = c._rows(snapshot, a['outputs'], 'inherited A output')
    ai_path = next(path for path in outputs if path.endswith('/input-locks.json'))
    ai = snapshot.doc(ai_path)
    bases = c._rows(snapshot, ai['target_bases'], 'inherited A target bases')
    b.need(list(bases) == SCOPE, 'exact inherited eight-unit scope')
    c._rows(snapshot, ai['source_inputs'], 'inherited source')
    interfaces = c._rows(snapshot, ai['interfaces'], 'inherited interface', nonempty=False)
    paths = {OLD_A, *outputs, *bases, *interfaces, *(row['path'] for row in ai['source_inputs'])}
    originals = {path: snapshot.doc(path) for path in bases}
    result = copy.deepcopy(originals)
    selected_source = source.read(snapshot, index_path, index_sha256, [pathlib.PurePosixPath(path).stem for path in SCOPE])
    paragraphs = {row['paragraph_id']: row for row in selected_source['paragraphs']}
    units = {row['source_unit_id']: row for row in selected_source['units']}
    for path, document in originals.items():
        unit = document['source_unit_id']
        b.need(document['source_critical_sha256'].lower() == units[unit]['critical_sha256'].lower(), 'current target source basis')
    direct = {row['component_id']: row for row in ai['direct_P_C_inputs']}
    normalized = []
    occupied = set()
    components = a['candidate']['components']
    b.need([row['component_id'] for row in components] == ['original12', 'subjectRepair1'], 'exact inherited text components')
    for component in components:
        producer = component['producer_task_id']
        counter = component['counter_reviewer_task_id']
        b.need(len({producer, counter, a['adjudicator_task_id']}) == 3, 'distinct inherited P/C/A')
        _, po, pi = c._role(snapshot, component['producer_output_lock'], producer, 'producer_task_id')
        cl, co, ci = c._role(snapshot, component['counter_output_lock'], counter, 'counter_reviewer_task_id')
        b.need(cl['producer_task_id'] == producer and any(c._same(component['producer_output_lock'], row) for row in b.collect_rows(ci)), 'inherited C exact P freeze')
        selected = direct[component['component_id']]
        pe = c._selected_edges(snapshot, selected['producer_inputs'], pi)
        ce = c._selected_edges(snapshot, selected['counter_inputs'], ci)
        row = component['change_file']
        c._rows(snapshot, [row], 'exact inherited delta')
        b.need(row['path'] in po and c._same(row, po[row['path']]), 'delta is frozen P output')
        changes = snapshot.doc(row['path'])['changes']
        b.need(component['accepted_change_pointers'] == ['/changes/%d' % n for n in range(len(changes))], 'exact complete text delta selection')
        paths.update([component['producer_output_lock']['path'], component['counter_output_lock']['path'], *po, *co, *pe, *ce])
        for change in changes:
            path, pointer = change['path'], change['pointer']
            match = re.fullmatch(r'/segments/(0|[1-9][0-9]*)/en', pointer)
            b.need(path in result and match and (path, pointer) not in occupied, 'exact disjoint inherited en operation')
            occupied.add((path, pointer))
            segment = result[path]['segments'][int(match[1])]
            source_ids = change.get('source_paragraph_ids', [change['paragraph_id']] if 'paragraph_id' in change else change.get('sourceIDs'))
            b.need(segment['target_segment_id'] == change.get('target_segment_id', change.get('target')) and segment['source_paragraph_ids'] == source_ids and len(source_ids) == 1, 'inherited exact segment binding')
            paragraph = paragraphs[source_ids[0]]
            source_hash = change.get('source_critical_sha256', change.get('source_paragraph_sha256'))
            if source_hash is None:
                source_hash = change['source_anchors'][0]['critical_sha256']
            b.need(source_hash.lower() == paragraph['critical_sha256'].lower(), 'inherited paragraph source hash')
            operation = {'op': 'replace', 'pointer': pointer, 'before_present': True, 'before': change['before'], 'after_present': True, 'after': change['after']}
            result[path] = b.apply_content_changes(result[path], [operation])
            normalized.append({'path': path, 'pointer': pointer, 'target': segment['target_segment_id'], 'source_ids': source_ids, 'source_critical_sha256': source_hash, 'field_kind': 'en', 'before_sha256': b.sha(change['before'].encode()), 'after_sha256': b.sha(change['after'].encode()), 'native_mutation_supported': False})
    b.need(len(normalized) == 13 and sum(row['path'] == UNIT_PATH for row in normalized) == 4, 'exact inherited13 and four SU216 text edits')
    selected_raw = serialize(result[UNIT_PATH], snapshot.read(UNIT_PATH))
    final_document, span_ops = apply_four_spans(result[UNIT_PATH], b.sha(selected_raw), selected_raw)
    result[UNIT_PATH] = final_document
    for operation in span_ops:
        paragraph = paragraphs[operation['source_ids'][0]]
        normalized.append({'path': UNIT_PATH, 'pointer': operation['pointer'], 'target': operation['target'], 'source_ids': operation['source_ids'], 'source_critical_sha256': paragraph['critical_sha256'], 'field_kind': 'presentation', 'operation': operation, 'native_mutation_supported': False})
    payloads = {path: serialize(document, snapshot.read(path)) for path, document in result.items() if document != originals[path]}
    implementation = [{'path': path, **identity((snapshot.repo / path).read_bytes())} for path in IMPLEMENTATION_PATHS]
    plan = {'format': FORMAT, 'implementation_files': implementation, 'base_commit': snapshot.commit, 'inherited_text_adjudication': snapshot.evidence(OLD_A), 'scope_units': SCOPE, 'changes': normalized, 'span_count': 4, 'carrier_contract': CONTRACT, 'original_SU216': snapshot.evidence(UNIT_PATH), 'post_text_SU216': identity(selected_raw), 'final_SU216': identity(payloads[UNIT_PATH]), 'direct_inputs': [snapshot.evidence(path) for path in sorted(paths)] + [snapshot.identity_ref(path) for path in sorted(snapshot.admission_guards)], 'target_outputs': {path: {'before_git_blob': snapshot.ref(path), **identity(raw)} for path, raw in payloads.items()}, 'inherited_pending_requirement': copy.deepcopy(a['candidate']['pending_requirements']), 'inherited_text_limits': {key: copy.deepcopy(a[key]) for key in ('limits', 'presentation_conformance_passed', 'volume_or_M6_accepted', 'M7_started')}, 'presentation_successor_required': True, 'formal_installation': False, 'new_approval': False, 'native_projection_available': False}
    review = render_review(final_document, TARGET_IDS, plan['final_SU216']['sha256'])
    plan['review_html'] = identity(review)
    snapshot.unchanged_head()
    return plan, payloads, review


def _has_edge(manifest, expected):
    return any(c._same(row, expected) for row in b.collect_rows(manifest))


def bind_successor(snapshot, candidate_plan, expected_candidate_sha256, successor_lock, index_path, index_sha256):
    """Bind a real new four-use P/C/A to exact candidate, retaining old A facts.

    Caller still supplies authenticated code, source QA and sole-writer authority.
    No generic pending acceptance, status promotion or responsibility invention.
    """
    b.need(b.sha(b.canonical(candidate_plan)) == expected_candidate_sha256 and candidate_plan.get('format') == FORMAT, 'exact technical candidate plan identity')
    # Code/evidence commits may advance HEAD while identical literary inputs stay
    # selected. Authenticate every exact direct blob; never re-sign old role bytes.
    for row in candidate_plan['direct_inputs']:
        b.need(snapshot.ref(row['path']) == row['git_blob'], 'prepared candidate direct input changed')
    recomputed, payloads, review = prepare_exact_candidate(snapshot, index_path, index_sha256)
    expected = copy.deepcopy(candidate_plan)
    expected['base_commit'] = recomputed['base_commit']
    for row in expected['direct_inputs']:
        row['commit'] = snapshot.commit
    expected['original_SU216']['commit'] = snapshot.commit
    expected['inherited_text_adjudication']['commit'] = snapshot.commit
    b.need(b.canonical(expected) == b.canonical(recomputed), 'candidate no longer exactly reproduces original13 plus four spans')
    for row in candidate_plan['implementation_files']:
        b.need(snapshot.evidence(row['path'])['sha256'] == row['sha256'], 'candidate implementation is not this authenticated committed code')
    a = snapshot.doc(successor_lock)
    required = {'format', 'status', 'producer_task_id', 'counter_reviewer_task_id', 'adjudicator_task_id', 'producer_output_lock', 'counter_output_lock', 'outputs', 'inherited_text_adjudication', 'candidate_plan', 'closes', 'pending_requirements', 'unresolved_holds', 'presentation_passed', 'new_mandatory_revisions', 'new_local_holds', 'extra_English_edits', 'volume_or_M6_accepted', 'M7_started', 'author_confirmation', 'acceptance_scope'}
    b.need(type(a) is dict and set(a) == required, 'exact V04 successor root properties')
    b.need(a['format'] == SUCCESSOR and a['status'] == 'final-A-accepted-exact-four-use-presentation-and-inherited-text-ready-for-root-reception', 'final exact V04 successor disposition')
    ids = [a[key] for key in ('producer_task_id', 'counter_reviewer_task_id', 'adjudicator_task_id')]
    b.need(all(type(value) is str and value for value in ids) and len(set(ids)) == 3, 'three distinct actual successor P/C/A IDs')
    # Same canonical task-id grammar as the existing project governance, not names.
    from scripts.pipeline_governance import is_canonical_codex_task_id
    b.need(all(is_canonical_codex_task_id(value) for value in ids), 'canonical actual Codex task identities required')
    b.need(a['closes'] == ['C-P1'] and a['pending_requirements'] == [] and a['unresolved_holds'] == [], 'only exact witnessed C-P1 closure with no pending/holds')
    for key in ('new_mandatory_revisions', 'new_local_holds', 'extra_English_edits'):
        b.need(type(a[key]) is int and a[key] == 0, 'integer zero successor limits')
    b.need(a['presentation_passed'] is True and a['volume_or_M6_accepted'] is False and a['M7_started'] is False, 'no volume/M6/M7 status promotion')
    b.need(a['acceptance_scope'] == 'four-exact-U088-presentation-uses-plus-inherited-original13-text-only', 'bounded successor acceptance scope')
    b.need(b.canonical(a['author_confirmation']) == b.canonical({'confirmed_by': ids[2], 'complete_effective_assigned_P_C_chain_read': True, 'actual_final_literary_adjudication': True, 'actual_version_bound_rendering_read': True}), 'successor A author confirmation')
    b.need(c._same(a['inherited_text_adjudication'], candidate_plan['inherited_text_adjudication']) and a['inherited_text_adjudication']['sha256'] == OLD_A_SHA, 'unchanged exact inherited text A')
    candidate_row = a['candidate_plan']
    c._rows(snapshot, [candidate_row], 'successor exact candidate plan')
    b.need(candidate_row['sha256'] == expected_candidate_sha256 and b.canonical(snapshot.doc(candidate_row['path'])) == b.canonical(candidate_plan), 'successor selects exact technical candidate')
    pl, po, pi = c._role(snapshot, a['producer_output_lock'], ids[0], 'producer_task_id')
    cl, co, ci = c._role(snapshot, a['counter_output_lock'], ids[1], 'counter_reviewer_task_id')
    b.need(cl['producer_task_id'] == ids[0] and _has_edge(ci, a['producer_output_lock']), 'successor C reads exact locked P')
    b.need(pl.get('status') == 'completed-P-exact-four-use-presentation-candidate-frozen' and cl.get('status') == 'completed-C-exact-four-use-presentation-accepted', 'completed frozen presentation P/C status required')
    b.need(cl.get('pending_requirements') == [] and cl.get('unresolved_holds') == [] and cl.get('presentation_passed') is True, 'successor C must explicitly close presentation without pending/holds')
    if 'input_freeze_ref' in cl:
        b.need(c._same(cl['input_freeze_ref'], a['producer_output_lock']), 'successor C explicit P freeze')
    review_row = None
    # A/P/C must each explicitly select the exact witnessed review, not an
    # unrelated screenshot or the same text without carrier semantics.
    for manifest in (pi, ci):
        selected_reviews = [row for row in b.collect_rows(manifest.get('selected_direct_inputs')) if row.get('sha256') == candidate_plan['review_html']['sha256'] and row.get('bytes') == candidate_plan['review_html']['bytes']]
        b.need(len(selected_reviews) == 1, 'P/C must select exact version-bound review HTML')
        if review_row is None:
            review_row = selected_reviews[0]
        b.need(c._same(review_row, selected_reviews[0]), 'P/C review identity correspondence')
    for label, manifest in [('P', pi), ('C', ci)]:
        b.need(_has_edge(manifest, candidate_row) and _has_edge(manifest, a['inherited_text_adjudication']), label + ' selects exact candidate and inherited text A')
    outputs = c._rows(snapshot, a['outputs'], 'successor A outputs')
    inputs = [path for path in outputs if path.endswith('/input-locks.json')]
    b.need(len(outputs) >= 3 and len(inputs) == 1 and successor_lock not in outputs, 'successor A complete outputs')
    ai = snapshot.doc(inputs[0])
    edges = [a['producer_output_lock'], a['counter_output_lock'], candidate_row, a['inherited_text_adjudication'], review_row]
    b.need(all(_has_edge(ai, row) for row in edges), 'successor A exact direct selection')
    # Explicit bounded direct edges only; no recursive inherited history walk.
    for manifest, label in [(pi, 'P'), (ci, 'C'), (ai, 'A')]:
        direct = manifest.get('selected_direct_inputs')
        b.need(type(direct) is list and direct, label + ' selected_direct_inputs required')
        c._selected_edges(snapshot, direct, manifest)
        required_edges = [candidate_row, a['inherited_text_adjudication'], review_row]
        if label in ('C', 'A'):
            required_edges.append(a['producer_output_lock'])
        if label == 'A':
            required_edges.append(a['counter_output_lock'])
        b.need(all(any(c._same(row, selected) for selected in direct) for row in required_edges), label + ' complete selected direct chain edges')
    plan = copy.deepcopy(recomputed)
    plan.update(format='exact-v04-presentation-successor-plan/v1', adjudicator=ids[2], role_ids=ids, adjudication=snapshot.evidence(successor_lock), presentation_successor_required=False, presentation_closure={'issue_id': 'C-P1', 'successor': snapshot.evidence(successor_lock), 'scope': a['acceptance_scope'], 'presentation_passed': True}, inherited_pending_requirement=candidate_plan['inherited_pending_requirement'])
    paths = {successor_lock, *outputs, *po, *co, *(row['path'] for row in edges)}
    for manifest in (pi, ci, ai):
        paths.update(row['path'] for row in manifest['selected_direct_inputs'])
    known = {row['path'] for row in plan['direct_inputs']}
    plan['direct_inputs'].extend(snapshot.evidence(path) for path in sorted(paths - known))
    snapshot.unchanged_head()
    return plan, payloads


def write_candidate(output, plan, payloads, review):
    output = pathlib.Path(output)
    b.need(not output.exists(), 'new technical evidence directory only')
    b.need('build/master' not in output.as_posix(), 'not a master export')
    output.mkdir(parents=True)
    for path, raw in payloads.items():
        target = output / 'payloads' / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    (output / 'candidate-plan.json').write_bytes(b.canonical(plan))
    (output / 'review.html').write_bytes(review)
    return {'candidate_plan_sha256': b.sha(b.canonical(plan)), 'review': identity(review), 'final_SU216': plan['final_SU216'], 'formal_installation': False, 'presentation_successor_required': True}


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repository', 'expected-head', 'source-index', 'source-index-sha256', 'output'):
        parser.add_argument('--' + name, required=True)
    args = parser.parse_args()
    snapshot = b.Snapshot(args.repository, args.expected_head, args.source_index, args.source_index_sha256)
    plan, payloads, review = prepare_exact_candidate(snapshot, args.source_index, args.source_index_sha256)
    print(json.dumps(write_candidate(args.output, plan, payloads, review)))
