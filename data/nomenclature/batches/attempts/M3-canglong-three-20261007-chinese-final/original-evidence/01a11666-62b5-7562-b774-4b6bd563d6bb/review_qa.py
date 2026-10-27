"""Read-only source/anchor checks; write only local draft QA evidence before freeze."""
from pathlib import Path
import hashlib
import json
import sys

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
assert ROOT == Path('.')
P_REL = 'build/cli-construction/m3-canglong-three-occurrences-chinese-20261007-cm/job-01'
P_JOB = ROOT / P_REL
EXPECTED_P = '01a1164e-7ba3-7611-9071-9b1cd5a46a7b'
EXPECTED_C = '01a11666-62b5-7562-b774-4b6bd563d6bb'
EXPECTED_HANDOFF = 'EC87144766B88750D996CA1C48790B15DED2F87A2F5EEF0BF3FEB51F20620401'
WINDOWS = {'SU-001253': (1, 55), 'SU-001265': (25, 40), 'SU-001406': (1, 27)}


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_local(name, payload):
    target = JOB / name
    assert target.parent == JOB and name in ('qa.json', 'source-evidence.json')
    if (JOB / 'handoff-locks.json').exists():
        raise RuntimeError('Frozen: no report regeneration allowed in this job')
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def identity(path):
    with path.open('rb') as f:
        first_line = f.readline()
    event = json.loads(first_line)
    assert event['type'] == 'thread.started'
    return {'path': path.relative_to(ROOT).as_posix(), 'event': event,
            'first_line_sha256_including_terminator': digest(first_line),
            'scope': 'first line only; host-owned growing log not whole-file locked'}


def main():
    if (JOB / 'handoff-locks.json').exists():
        raise RuntimeError('Frozen: stop')
    p_identity = identity(P_JOB / 'stdout.jsonl')
    c_identity = identity(JOB / 'stdout.jsonl')
    assert p_identity['event']['thread_id'] == EXPECTED_P
    assert c_identity['event']['thread_id'] == EXPECTED_C
    assert EXPECTED_P != EXPECTED_C
    handoff_path = P_JOB / 'handoff-locks.json'
    assert digest(handoff_path.read_bytes()) == EXPECTED_HANDOFF
    handoff = load(handoff_path)
    checked = []
    for key, base, prefix in [('input_files_relative_to_repository', ROOT, ''),
                              ('output_files_relative_to_job', P_JOB, P_REL + '/')]:
        for item in handoff[key]:
            path = base / item['path']
            actual = digest(path.read_bytes())
            assert actual == item['sha256'], item['path']
            checked.append({'path': prefix + item['path'], 'sha256': actual,
                            'check': 'matches specified P lock; content-read extent in counter-review.md'})
    checked.append({'path': P_REL + '/handoff-locks.json', 'sha256': EXPECTED_HANDOFF,
                    'check': 'matches dispatch'})
    extras = ['data/governance/schema.md', 'scripts/novel_pipeline.py',
              'scripts/m3_m2_validation_reuse.py', 'project.json']
    for relative in extras:
        checked.append({'path': relative, 'sha256': digest((ROOT / relative).read_bytes()),
                        'check': 'current read-only procedural input; no claimed prior dispatch hash'})
    checked.append({'path': (JOB / 'prompt.txt').relative_to(ROOT).as_posix(),
                    'sha256': digest((JOB / 'prompt.txt').read_bytes()),
                    'check': 'host-maintained dispatch provenance; not modified'})
    input_before = {e['path']: e['sha256'] for e in checked}

    sys.path.insert(0, str(ROOT))
    from scripts import novel_pipeline as pipeline
    config, source_text, lines, records, corpus, critical_hash = pipeline._current_corpus_for_assembly()
    critical_bytes = ('\r\n'.join(r.text for r in records) + '\r\n').encode('utf-8')
    assert critical_bytes == (ROOT / 'build/zh-critical.txt').read_bytes()
    assert critical_hash == handoff['source_binding']['current_critical_sha256']
    baseline_raw = (ROOT / '仙逆.txt').read_bytes()
    raw_lines = baseline_raw.splitlines(keepends=True)
    line_offsets = []
    offset = 0
    for row in raw_lines:
        line_offsets.append(offset)
        offset += len(row)
    assert offset == len(baseline_raw)
    by_id = {p.paragraph_id: p for p in corpus.paragraphs}
    critical_index = {r.source_line: i + 1 for i, r in enumerate(records)}
    selected = [p for p in corpus.paragraphs if p.source_unit_id in WINDOWS
                and WINDOWS[p.source_unit_id][0] <= p.ordinal <= WINDOWS[p.source_unit_id][1]]
    assert len(selected) == 98
    source_evidence = {
        'artifact_type': 'continuous_local_chinese_read_evidence', 'counter_reviewer_task_id': EXPECTED_C,
        'critical_sha256': critical_hash,
        'method': 'standard pipeline memory assembly; exact CRLF bytes equal current critical file',
        'windows': [{'source_unit_id': k, 'first_paragraph': a, 'last_paragraph': b}
                    for k, (a, b) in WINDOWS.items()],
        'paragraph_count': len(selected),
        'paragraphs': [{'paragraph_id': p.paragraph_id, 'baseline_source_line': p.source_line,
                        'critical_physical_line': critical_index[p.source_line],
                        'critical_text': p.zh_critical, 'critical_text_sha256_utf8_no_eol': digest(p.zh_critical.encode('utf-8'))}
                       for p in selected]
    }
    proposals = load(P_JOB / 'patch-proposal.json')['proposals']
    diffs = load(JOB / 'diff-review.json')
    assert diffs['counter_reviewer_task_id'] == EXPECTED_C
    assert diffs['reviewed_producer_handoff_sha256'] == EXPECTED_HANDOFF
    assert len(proposals) == len(diffs['differences']) == 3
    ledger = load(ROOT / 'data/editorial/patches.json')['patches']
    anchor_checks = []
    for proposal, review in zip(proposals, diffs['differences']):
        for key in ('proposal_id', 'source_unit_id', 'paragraph_id', 'baseline_source_line',
                    'kind', 'old', 'new', 'expected_occurrences_in_anchor', 'exact_baseline_anchor'):
            assert review[key] == proposal[key], (proposal['proposal_id'], key)
        line_no = proposal['baseline_source_line']
        old_line = proposal['exact_baseline_anchor']
        old_bytes = old_line.encode('utf-8')
        assert len(old_line) - len(old_line.lstrip('\u3000')) == 2
        assert raw_lines[line_no - 1] == old_bytes + b'\r\n'
        paragraph = by_id[proposal['paragraph_id']]
        assert paragraph.source_line == line_no
        assert paragraph.zh_critical == paragraph.zh_diplomatic == old_line
        assert old_line.count(proposal['old']) == proposal['expected_occurrences_in_anchor'] == 1
        assert proposal['old'] == '苍龙' and proposal['new'] == '苍老'
        candidate = old_line.replace(proposal['old'], proposal['new'], 1)
        differences = [i for i, (before, after) in enumerate(zip(old_line, candidate)) if before != after]
        assert len(old_line) == len(candidate) and len(differences) == 1
        assert old_line[differences[0]] == '龙' and candidate[differences[0]] == '老'
        conflicts = [p['patch_id'] for p in ledger if p.get('source_line') == line_no]
        assert not conflicts
        assert not any(p['patch_id'] == proposal['proposal_id'] for p in ledger)
        at = old_line.index(proposal['old'])
        anchor_checks.append({
            'proposal_id': proposal['proposal_id'], 'paragraph_id': paragraph.paragraph_id,
            'baseline_source_line': line_no, 'critical_physical_line': critical_index[line_no],
            'baseline_line_start_byte_offset_zero_based': line_offsets[line_no - 1],
            'baseline_old_phrase_start_byte_offset_zero_based': line_offsets[line_no - 1] + len(old_line[:at].encode('utf-8')),
            'baseline_changed_character_start_byte_offset_zero_based': line_offsets[line_no - 1] + len(old_line[:differences[0]].encode('utf-8')),
            'baseline_anchor_sha256_utf8_no_eol': digest(old_bytes),
            'baseline_line_sha256_including_crlf': digest(raw_lines[line_no - 1]),
            'baseline_line_terminator_hex': '0D0A', 'leading_ideographic_spaces': 2,
            'old_phrase_utf8_hex': proposal['old'].encode('utf-8').hex().upper(),
            'new_phrase_utf8_hex': proposal['new'].encode('utf-8').hex().upper(),
            'same_source_paragraph': True, 'old_phrase_count_in_line': 1,
            'single_character_change_in_locked_proposal': True,
            'existing_line_patch_ids': conflicts, 'proposal_id_conflict': False,
            'counter_disposition': review['counter_disposition'],
            'note': 'verifies only existing baseline and locked P proposal; does not install or preaccept future corpus bytes'
        })
    snapshot = load(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snapshot['source_critical_sha256'] == critical_hash
    projection = snapshot['chinese_projection_sha256']
    assert projection == 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
    assert all(digest((ROOT / p).read_bytes()) == sha for p, sha in input_before.items())
    qa = {
        'schema_version': 1, 'artifact_type': 'limited_read_only_counter_review_qa',
        'status': 'completed_checks_not_literary_acceptance', 'counter_reviewer_task_id': EXPECTED_C,
        'identity_evidence': {'producer': p_identity, 'counter_reviewer': c_identity, 'distinct': True},
        'input_files_relative_to_repository': checked,
        'standard_pipeline_memory_reconstruction_matches_critical_bytes': True,
        'baseline_line_count': len(raw_lines), 'critical_line_count': len(records),
        'critical_sha256': critical_hash,
        'm2_projection': {'sha256': projection, 'check': 'field in locked D82B snapshot; not a new full-table recomputation'},
        'continuous_direct_read_paragraph_count': 98, 'exact_proposal_checks': anchor_checks,
        'source_inputs_unchanged_during_check': True,
        'english_six_tests': {'status': 'not_applicable', 'reason': '中文源字反审，无英语设计'},
        'literary_result_is_in': ['counter-review.md', 'diff-review.json'],
        'limitations': ['No full-project acceptance QA', 'No patch installation or generated corpus write',
                        'No external visit or new access-date claim', 'Mechanical whole-corpus parsing is not full-text literary reading',
                        'Only exact three occurrences; no full-book canglong exclusion review']
    }
    write_local('source-evidence.json', source_evidence)
    write_local('qa.json', qa)
    print(json.dumps({'checked_locked_P_inputs': 14, 'checked_locked_P_outputs': 3,
                      'exact_proposals': 3, 'direct_read_paragraphs': len(selected),
                      'critical_hash': critical_hash, 'qa': 'pass, limited mechanical scope'}, ensure_ascii=False))


if __name__ == '__main__':
    main()
