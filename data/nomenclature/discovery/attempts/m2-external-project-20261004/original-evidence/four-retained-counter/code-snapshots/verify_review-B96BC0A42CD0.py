"""Read-only audit of the locked four-retained P; emit files for apply_patch.

This is a job-local review aid, not an acceptance gate or an assembly command.
Run with python -B. No files, receipts, or pipeline code are written here.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
PJOB = ROOT / 'build/cli-construction/resume-m2-four-retained-and-m3-list-20261004-i/job-01'
BEFORE = ROOT / 'build/cli-construction/resume-m2-four198-counter-20261004-h/job-01'
CURRENT = ROOT / 'build/staging/m2-external-20261004-current-candidate'
P_ID = '01a1052f-682d-7c23-bc78-dd369746dbf1'
C_ID = '01a10558-5c1f-7841-be0f-f818370bb5fd'
A_ID = '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'
P_LOCKS = {
    'handoff.md': 'AA8AB347A9405C467AC31EECEC80EFF3A8A1F0BBAAF8CE469BB7A58D26ECEC4D',
    'revise_payload.py': 'ACB0DBB1FAD00C3923A758E4596AAAF4F86F3033C40FB91C3348AE8B508DE2EB',
    'payload/chinese-origins.tsv': '961F6FF6DAB15F7C3D2D5191E257858E377342EC4BB41F853BF7BFC70755904C',
    'payload/sources.tsv': '0995B31B2499BA22446B79EE8A0287A584F38A2DFF0FD4F9306B7D6A01AF191A',
    'payload/input-dispositions.fragment.json': '96359817EEDE422FA99076265CB09E04EA5DCC837EEECBEAE71139F9B2C62D04',
    'exact-diff.json': 'EF45C1C7A6F6F678ADBD57C59986E6ADD81D89C3A81AC6DF83BCCCFB58A6BCEF',
    'validation.json': 'C2A8F98F52179B239FEE4B18C7C37354780E343464C86DC492A2E274223A1E27',
    'artifact-hashes.json': '34448AFDB2EB595E54C04AC746828E17B59CAD4D2866B5134E1A5B0EFCA452C9',
}
TARGETS = {
    'NOM-000459': ('M2-SCREEN-F198-0011', 'ZHOR-016892', 'SRC-M2-F198-0044', 24, 23),
    'NOM-000640': ('M2-SCREEN-F198-0026', 'ZHOR-016893', 'SRC-M2-F198-0044', 26, 23),
    'NOM-001309': ('M2-SCREEN-F198-0055', 'ZHOR-016895', 'SRC-MOE-REVISED', 106, 30),
    'NOM-003191': ('M2-SCREEN-F198-0158', 'ZHOR-016894', 'SRC-M2-F198-0047', 44, 25),
}
HISTORICAL_JOBS = {
    '01a10366-3443-7282-a20c-c2edddf320b9': 'resume-m2-literary-geographic-research-20261004-b/job-02',
    '01a10380-8795-7c41-9439-b3a8a43681e9': 'resume-m2-artifacts-geographic-counter-20261004-b/job-02',
    '01a10350-c06d-7153-9a34-a0a5dafcdcdb': 'resume-m2-mythic-remaining-research-20261004-b/job-01',
    '01a10370-8bc0-7182-a5bd-f7b5f053b16d': 'resume-m2-mythic-remaining-counter-20261004-b/job-01',
}


def sha(blob):
    return hashlib.sha256(blob).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def render(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def runtime(job, task_id, completed=True):
    request = read_json(job / 'request.json')
    with (job / 'stdout.jsonl').open(encoding='utf-8-sig') as stream:
        first = json.loads(stream.readline())
    require(first == {'type': 'thread.started', 'thread_id': task_id}, f'identity: {job}')
    if completed:
        require(request['task_id'] == task_id and request['status'] == 'completed'
                and request['exit_code'] == 0, f'completion: {job}')
    # Running request.task_id may still be null; never fall back to owner or env.
    return {'job': job.relative_to(ROOT).as_posix(), 'thread_started': first,
            'completed_request_checked': completed,
            'requested_model': request['requested_model'],
            'requested_effort': request['requested_effort']}


def group_bytes(path):
    text = path.read_bytes().decode('utf-8')
    index = text.index('[', text.index('"dispositions"')) + 1
    decoder, result = json.JSONDecoder(), {}
    while True:
        while text[index].isspace() or text[index] == ',':
            index += 1
        if text[index] == ']':
            return result
        group, end = decoder.raw_decode(text, index)
        require(group['group_id'] not in result, 'duplicate group')
        result[group['group_id']] = text[index:end].encode('utf-8')
        index = end


def field_changes(before, after):
    changes = {}
    for key in sorted(set(before) | set(after)):
        if key not in before:
            changes[key] = {'operation': 'add', 'after': after[key]}
        elif key not in after:
            changes[key] = {'operation': 'remove', 'before': before[key]}
        elif before[key] != after[key]:
            changes[key] = {'operation': 'replace', 'before': before[key], 'after': after[key]}
    return changes


def audit():
    for name, digest in P_LOCKS.items():
        require(sha((PJOB / name).read_bytes()) == digest, f'P lock: {name}')
    spec = importlib.util.spec_from_file_location('locked_four_retained_p', PJOB / 'revise_payload.py')
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    # The reviewed producer helper is read-only. -B prevents import cache writes.
    before_locks = p.verify_locks()
    manifest = read_json(PJOB / 'artifact-hashes.json')
    require(before_locks == manifest['before_inputs'], 'before lock map')
    for name, digest in manifest['outputs'].items():
        require(sha((PJOB / name).read_bytes()) == digest, f'manifest output: {name}')
    reproduced = p.derived_artifacts()
    reproduction = {name: (PJOB / name).read_bytes() == text.encode('utf-8')
                    for name, text in reproduced.items()}
    require(all(reproduction.values()), 'P byte reproduction')
    standard = json.loads(reproduced['validation.json'])

    identities = [runtime(PJOB, P_ID), runtime(JOB, C_ID, completed=False)]
    identities += [runtime(ROOT / 'build/cli-construction' / rel, tid)
                   for tid, rel in HISTORICAL_JOBS.items()]
    require(len({P_ID, C_ID, A_ID}) == 3, 'current P/C/future A identity separation')
    require(identities[0]['requested_model'] == 'gpt-6-luna'
            and identities[0]['requested_effort'] == 'max', 'P requested configuration')
    require(identities[1]['requested_model'] == 'gpt-6-astra'
            and identities[1]['requested_effort'] == 'xhigh', 'C requested configuration')

    bp, ap = BEFORE / 'payload', PJOB / 'payload'
    b, a = read_json(bp / 'input-dispositions.fragment.json'), read_json(ap / 'input-dispositions.fragment.json')
    bg = {g['group_id']: g for g in b['dispositions']}
    ag = {g['group_id']: g for g in a['dispositions']}
    targets = {v[0] for v in TARGETS.values()}
    require(len(bg) == len(ag) == 198 and bg.keys() == ag.keys(), '198 group membership')
    changed = {key for key in bg if bg[key] != ag[key]}
    require(changed == targets, 'only four groups changed')
    raw_b, raw_a = group_bytes(bp / 'input-dispositions.fragment.json'), group_bytes(ap / 'input-dispositions.fragment.json')
    untouched = sorted(set(bg) - targets)
    require(len(untouched) == 194 and all(raw_b[k] == raw_a[k] for k in untouched), '194 raw object byte equality')
    header = field_changes({k:v for k,v in b.items() if k != 'dispositions'},
                           {k:v for k,v in a.items() if k != 'dispositions'})
    require(set(header) == {'notes'}, 'only top-level notes changed')
    group_diff = {gid: field_changes(bg[gid], ag[gid]) for gid in sorted(targets)}
    require(all(set(d) == {'mode', 'required_claim_ids', 'rationale', 'inherited_chain'}
                for d in group_diff.values()), 'four group field scope')

    old_claims, new_claims = rows(bp / 'chinese-origins.tsv'), rows(ap / 'chinese-origins.tsv')
    require(len(old_claims) == 133 and len(new_claims) == 137, 'claim counts')
    require(new_claims[:133] == old_claims, 'original claim fields')
    require((ap / 'chinese-origins.tsv').read_bytes().startswith((bp / 'chinese-origins.tsv').read_bytes()), 'original TSV prefix bytes')
    additions = new_claims[133:]
    require([r['claim_id'] for r in additions] == [f'ZHOR-{i:06d}' for i in range(16892,16896)], 'allocated claim IDs')
    require(len({r['claim_id'] for r in new_claims}) == 137, 'claim uniqueness')
    require((bp / 'sources.tsv').read_bytes() == (ap / 'sources.tsv').read_bytes(), 'source byte equality')
    require(len(rows(ap / 'sources.tsv')) == 74, '74 source rows')

    graph = read_json(ROOT / 'data/nomenclature/discovery/r1-20261004-four-cultural.mechanical-draft.json')
    chain_graph = {x['batch']: x for x in graph['batch_chains']}
    input_graph = {x['input_id']: x for x in graph['inputs'] if x['input_id'] in TARGETS}
    source_rows = p.merge_rows(rows(CURRENT / 'research/sources.tsv'), rows(ap / 'sources.tsv'), 'source_id')
    sources = {r['source_id']:r for r in source_rows}
    names = rows(CURRENT / 'nomenclature/name-analysis.tsv')
    projections = {'chinese-origins': p.merge_rows(rows(CURRENT / 'nomenclature/chinese-origins.tsv'), new_claims, 'claim_id'), 'name-analysis': names}
    pipeline = sys.modules['scripts.novel_pipeline']
    chain_checks = {}
    selected_claims = {r['claim_id']:r for r in additions}
    artifact_locks = {}
    for item, (gid, cid, sid, c_line, a_line) in TARGETS.items():
        group, claim = ag[gid], selected_claims[cid]
        chain, mapping = group['inherited_chain'], chain_graph[input_graph[item]['batch']]
        require(group['mode'] == 'reuse' and group['required_claim_ids'] == [cid], f'selection {item}')
        require(claim['item_id'] == item and claim['source_id'] == sid, f'claim owner/source {item}')
        require(len(chain['members']) == 1, 'one inherited member')
        for role, key in [('producer','P'),('counter_review','C'),('adjudication','A')]:
            actual, origin = chain[role], mapping[key]
            require(actual['task_id'] == origin['task_id'] and actual['artifact'] == {k:origin[k] for k in ['path','sha256']}, f'chain identity/ref {item}/{role}')
            path = ROOT / origin['path']
            require(sha(path.read_bytes()) == origin['sha256'], f'chain artifact lock {path}')
            artifact_locks[origin['path']] = origin['sha256']
        require(len({chain[r]['task_id'] for r in ['producer','counter_review','adjudication']}) == 3, 'old P/C/A distinct')
        require(chain['counter_review']['locks_producer_sha256'] == mapping['P']['sha256'], 'C locks P')
        require(chain['adjudication']['locks_counter_review_sha256'] == mapping['C']['sha256'], 'A locks C')
        member = chain['members'][0]
        require(member['item_id'] == item and member['input_ids'] == group['input_ids']
                and member['claim_ids'] == [cid] and member['source_ids'] == [sid]
                and member['local_anchors'] == group['local_anchors'], f'member ownership {item}')
        expected_names = sorted(r['name_analysis_id'] for r in names if r['item_id'] == item and r['status'] in {'reviewed','approved'})
        require(member['name_analysis_ids'] == expected_names == [], 'actual fixture name membership')
        scope = member['reviewed_scope']
        c_lines = (ROOT / mapping['C']['path']).read_bytes().decode('utf-8').splitlines(keepends=True)
        a_lines = (ROOT / mapping['A']['path']).read_text(encoding='utf-8').splitlines()
        require(scope['artifact'] == chain['counter_review']['artifact']
                and scope['start_line'] == scope['end_line'] == c_line
                and scope['sha256'] == sha(c_lines[c_line-1].encode('utf-8'))
                and item in c_lines[c_line-1], f'C exact member line {item}')
        require(member['adjudication_excerpt'] == chain['adjudication']['disposition_excerpt'] == a_lines[a_line-1], f'A exact excerpt {item}')
        projection = pipeline._m2_external_inherited_member_projection(group, member, tables=projections, source_metadata=sources)
        require(member['projection_sha256'] == pipeline.canonical_payload_sha256(projection), f'member projection {item}')
        chain_checks[item] = {'group_id':gid, 'claim_id':cid, 'source_id':sid,
            'claim_locator':claim['locator'], 'original_claim_accessed_at':claim['accessed_at'],
            'source_registry_accessed_at':sources[sid]['accessed_at'],
            'reviewed_scope':scope, 'adjudication_line':a_line,
            'old_task_ids':{r:chain[r]['task_id'] for r in ['producer','counter_review','adjudication']},
            'member_projection_sha256':member['projection_sha256'], 'fixture_name_analysis_ids':expected_names}

    anchor_checks = {}
    wanted = {ref['anchor']:ref['sha256'] for gid in targets for ref in ag[gid]['local_anchors']}
    for line in (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        row = json.loads(line)
        if row['paragraph_id'] in wanted:
            anchor_checks[row['paragraph_id']] = sha(row['zh_critical'].encode('utf-8'))
    for line in (ROOT / 'build/manifests/volumes.jsonl').open(encoding='utf-8'):
        row = json.loads(line)
        if row['volume_id'] + '#heading' in wanted:
            anchor_checks[row['volume_id'] + '#heading'] = sha(row['heading_critical'].encode('utf-8'))
    require(anchor_checks == wanted, 'four D758 anchors')
    check = standard['standard_pipeline_check']
    comparison = standard['baseline_comparison']
    require(check['valid'] is False and check['complete_within_bounded_scope'] is True
            and check['input_total'] == check['disposed_inputs'] == 198
            and check['external_required_inputs'] == 124
            and check['external_satisfied_inputs'] == 0, 'bounded diagnostic status')
    require(len(check['errors']) == 10 and all('inherited name-analysis membership differs' in e for e in check['errors'])
            and check['errors'] == comparison['baseline_errors']
            and not comparison['introduced_errors'] and not comparison['removed_errors']
            and not comparison['repaired_target_group_errors'], 'unchanged ten errors')

    unchanged = {'other_disposition_groups':194, 'other_group_fields_equal':True,
        'other_raw_JSON_objects_byte_equal':True,
        'other_raw_objects_combined_sha256':sha(b'\n'.join(raw_b[k] for k in untouched)),
        'preexisting_claim_rows':133, 'preexisting_claim_fields_equal':True,
        'preexisting_origins_file_preserved_as_exact_byte_prefix':True,
        'source_rows':74, 'sources_file_byte_equal':True,
        'other_member_projection_changes':[], 'item_form_identity_category_changes':[]}
    diff = {'status':'counter-reviewed-pending-independent-adjudication',
        'comparison':'locked F198 before to locked four-retained P; C payload changes: none',
        'literary_checked_item_ids':sorted(TARGETS), 'top_level_fields':header,
        'group_fields':group_diff, 'added_claim_rows':additions,
        'added_or_modified_source_rows':[], 'unchanged':unchanged,
        'note':'The added inherited_chain fields are new mechanical projections of the old locked literary decisions; the old tasks did not review these future payload bytes.'}
    f198_a = ROOT / 'data/governance/incidents/m2-four198-payload-20261004.adjudication.md'
    artifact_locks[f198_a.relative_to(ROOT).as_posix()] = sha(f198_a.read_bytes())
    report = {'status':'review-evidence-only-not-acceptance', 'checked_item_ids':sorted(TARGETS),
        'web_visits_this_C':0, 'additional_negative_inputs_reviewed':0,
        'replacement_payload_needed':False, 'runtime_identities':identities,
        'historical_A_identity_basis':'Locked A documents and host-supplied canonical root task ID; never request.owner_task_id.',
        'P_declared_and_observed_locks':P_LOCKS, 'P_before_locks_checked':before_locks,
        'additional_chain_artifact_locks':artifact_locks,
        'P_artifacts_reproduced_byte_for_byte':reproduction,
        'chain_members':chain_checks, 'D758_anchor_hashes_checked':anchor_checks,
        'field_and_byte_unchanged_checks':unchanged,
        'bounded_standard_pipeline_replay':check, 'baseline_comparison':comparison,
        'validation_fixture_limits':'Reuses locked P read-only fixture: census limited to declared 198, sources registry unioned in memory, actual before fixture names supplied. No root-k2 name/PROJECT verification; no validator condition changed on disk.',
        'current_project_counts_from_this_host_entry':{'covered':3669,'total':3765,'missing':96,'independently_recounted_by_C':False},
        'P_documentary_correction':{'files':['handoff.md','validation.json'], 'old_covered':3027,'old_missing':738,'action':'superseded by current host entry; leave locked P bytes intact'},
        'formal_receipts_created':False, 'M2_accepted':False, 'M3_started':False}
    return {'field-diff.json':render(diff), 'verification.json':render(report)}


def main():
    artifacts = audit()
    if sys.argv[1:] == ['emit']:
        print(json.dumps(artifacts, ensure_ascii=False))
    elif sys.argv[1:] == ['verify']:
        for name, content in artifacts.items():
            require((JOB / name).read_bytes() == content.encode('utf-8'), f'C output reproduction: {name}')
        print(render({'review_artifacts_reproduced':True, 'bounded_standard_pipeline_valid':False,
            'checked_item_ids':sorted(TARGETS), 'outputs':{n:sha(t.encode('utf-8')) for n,t in artifacts.items()}}))
    else:
        raise SystemExit('usage: python -B verify_review.py emit | verify')


if __name__ == '__main__':
    main()
