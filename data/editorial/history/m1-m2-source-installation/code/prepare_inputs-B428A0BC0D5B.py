"""Build-only candidate projection of seven already-adjudicated M1 repairs.

Never writes the production repository. Normal novel_pipeline validation and
generation follow this mechanical projection; no acceptance is issued here.
"""
import copy
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PROJECT = Path('.')
assert HERE == PROJECT / 'build/staging/m1-source-merge-20261003-a'
sys.path.insert(0, str(HERE / 'scripts'))
import novel_pipeline as pipeline
assert pipeline.ROOT == HERE

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

proposal_path = PROJECT / 'build/cli-construction/resume-sol-20261003-a/job-04/merge-proposal.json'
assert sha(proposal_path) == 'BBD61020B20B072ECA624EFC2E57C5A5D857FC2494EAE10FCA22C263A4A16085'
proposal = json.loads(proposal_path.read_text(encoding='utf-8'))
protected = ['仙逆.txt', 'data/editorial/patches.json', 'data/editorial/issues.tsv',
             'data/editorial/issue-scopes.tsv', 'data/editorial/typo-candidates.tsv',
             'data/governance/task-receipts.tsv', 'data/editorial/gate.json',
             'data/alignment/zh-review.tsv']
before = {p: sha(PROJECT / p) for p in protected}
assert all(sha(HERE / p) == h for p, h in before.items())
for group in proposal['authorities']:
    for f in group['artifacts']:
        assert sha(PROJECT / f['path']) == f['sha256'], f['path']
        assert sha(HERE / f['path']) == f['sha256'], f['path']

patch_path = HERE / 'data/editorial/patches.json'
old_patch_doc = json.loads(patch_path.read_text(encoding='utf-8'))
patch_doc = copy.deepcopy(old_patch_doc)
baseline_lines = (HERE / '仙逆.txt').read_text(encoding='utf-8').splitlines()
old_patch_ids = {r['patch_id'] for r in patch_doc['patches']}
operations = proposal['exact_line_operations']
assert len(operations) == 25
for op in operations:
    patch = copy.deepcopy(op['patch_template'])
    assert patch['expected'] == baseline_lines[op['source_line'] - 1]
    assert hashlib.sha256(patch['expected'].encode()).hexdigest().upper() == op['before_sha256']
    assert hashlib.sha256(patch['replacement'][0].encode()).hexdigest().upper() == op['after_sha256']
    patch['patch_id'] = op['suggested_patch_id_not_assigned']
    patch['issue_id'] = op['suggested_issue_id_not_assigned']
    assert patch['patch_id'] not in old_patch_ids
    patch['status'] = 'approved'
    patch['reason'] = ('候选定本实施已裁限定：data/nomenclature/discovery/' +
                       op['authority_group'] + '.adjudication.md；发现键 ' + op['local_question_key'] +
                       '。本次不是新校字裁定或全批验收。')
    patch_doc['patches'].append(patch)
assert patch_doc['patches'][:370] == old_patch_doc['patches']
assert len(old_patch_doc['patches']) == 370

def table(path):
    with path.open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f, delimiter='\t')
        return list(reader.fieldnames), list(reader)

def tsv(fields, rows):
    out = io.StringIO(newline='')
    w = csv.DictWriter(out, fieldnames=fields, delimiter='\t', lineterminator='\n')
    w.writeheader(); w.writerows(rows)
    return out.getvalue()

issue_path = HERE / 'data/editorial/issues.tsv'
scope_path = HERE / 'data/editorial/issue-scopes.tsv'
issue_fields, issues = table(issue_path)
scope_fields, links = table(scope_path)
old_issues = copy.deepcopy(issues)
old_links = copy.deepcopy(links)
old_issue_ids = {r['issue_id'] for r in issues}
new_issue_ids = []
for q in proposal['issue_registration_proposals']:
    key = q['local_key']
    iid = q['suggested_issue_id_not_assigned']
    assert iid not in old_issue_ids
    new_issue_ids.append(iid)
    fact = q.get('locked_question_fields', {})
    preview = q.get('locked_preview', fact.get('issue_row_proposal', {}))
    ops = [x for x in operations if x['local_question_key'] == key]
    unresolved = q['disposition_from_adjudication'] == 'accepted-preserve-unresolvable'
    assert unresolved or ops, key
    local_anchors = fact.get('source_anchor_ids', fact.get('affected_paragraphs', []))
    uncertainty = fact.get('remaining_uncertainty', fact.get('uncertainty', ''))
    authority = 'data/nomenclature/discovery/' + q['authority_group'] + '.adjudication.md'
    observed = preview.get('observed') or ('原文具体留疑：' + uncertainty if unresolved else
                '已裁称名／指代异常，精确位置：' + ';'.join(x['paragraph_id'] for x in ops))
    row = {f: '' for f in issue_fields}
    row.update(issue_id=iid, severity=preview.get('severity', 'high'),
               category=preview.get('category', fact.get('category', 'continuity')),
               status='accepted' if unresolved else 'approved',
               source_location=';'.join(local_anchors) if unresolved else ';'.join(str(x['source_line']) for x in ops),
               observed=observed,
               proposal=('保留来源形态；' + uncertainty if unresolved else
                         preview.get('proposal', '只实施对应裁定与精确行补丁，不扩同名或全局替换。')),
               confidence=preview.get('confidence', 'unresolved' if unresolved else 'high'),
               evidence_or_next_action='已裁依据：' + authority + '；局部键：' + key,
               notes=('候选实施；继承原P/C/A及其全部限定，不重新署名为文学发现。' + uncertainty))
    issues.append(row)
    scope_rows = q.get('scope_links_locked_preview', [])
    if not scope_rows:
        ids = fact.get('affected_scopes', []) or sorted({a.split('-P')[0] for a in local_anchors})
        ids = sorted(set(ids) | {x['scope_id'] for x in ops})
        scope_rows = [{'scope_id': s} for s in ids]
    repaired_scopes = {x['scope_id'] for x in ops}
    for s in scope_rows:
        relation = ('unresolved-source-condition' if unresolved else
                    'repair-applied' if s['scope_id'] in repaired_scopes else 'review-context')
        links.append({'issue_id': iid, 'scope_id': s['scope_id'], 'relation': relation,
                      'notes': '候选后继沿 ' + authority + ' 的局部键 ' + key +
                               '；原文学责任与未决限定不变。'})
assert len(new_issue_ids) == len(set(new_issue_ids)) == 13
assert issues[:len(old_issues)] == old_issues
assert links[:len(old_links)] == old_links

# The mirror is disposable generated output; the production files above remain locked.
pipeline.atomic_write_text(issue_path, tsv(issue_fields, issues))
pipeline.atomic_write_text(scope_path, tsv(scope_fields, links))
pipeline.write_json(patch_path, patch_doc)
approved = pipeline.validate_patch_ledger(patch_doc, pipeline.load_config())
assert all(sha(PROJECT / p) == h for p, h in before.items())
pipeline.write_json(HERE / 'candidate-inputs.json', {
    'status': 'unaccepted staged implementation',
    'source_proposal_sha256': sha(proposal_path),
    'production_prestate': before,
    'candidate_input_hashes': {p: sha(HERE / p) for p in protected},
    'added_patch_count': 25, 'added_issue_count': 13,
    'old_patch_records_unchanged': True,
    'approved_patch_count_in_candidate': len(approved),
    'scope_acceptance_or_registry_changes': False,
    'next': 'Standard pipeline build, exact paragraph diff, controlled dependency migration and independent review before any production merge.'
})
print(json.dumps({'staged_patches': 25, 'staged_issues': 13, 'production_unchanged': True}))
