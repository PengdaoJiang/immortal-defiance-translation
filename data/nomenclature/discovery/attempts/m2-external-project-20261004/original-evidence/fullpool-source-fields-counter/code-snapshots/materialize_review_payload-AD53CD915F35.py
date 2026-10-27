"""Materialize this C's decisions; never writes the producer or repository data.

The three input source tables and the P patch are read by exact locks in
reproduce_review.py.  This script consumes the independently written decisions;
it does not make source-qualification or literary decisions.
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

from reproduce_review import (JOB, ROOT, P, L, M, FIELDS, REVIEWER_ID,
                              check_inputs, compare_protected, digest, emit, load,
                              lock, rows)


def main():
    check_inputs()
    compare_protected()
    editorial = load(JOB / 'editorial-decisions.json')
    p_patch = load(P / 'source-fields.patch.json')
    current_links = load(JOB / 'selected-source-links.json')['sources']
    old = rows(L / 'research/sources.tsv')
    proposed = rows(P / 'sources.candidate.tsv')
    counter = rows(JOB / 'sources.counter-proposed.tsv')
    old_bytes = (L / 'research/sources.tsv').read_bytes().splitlines()
    p_bytes = (P / 'sources.candidate.tsv').read_bytes().splitlines()
    c_bytes = (JOB / 'sources.counter-proposed.tsv').read_bytes().splitlines()
    records = []
    minimal = []
    evidence = {}
    for change in p_patch['changes']:
        n, sid = change['line'], change['source_id']
        a, b, c = old[n - 2], proposed[n - 2], counter[n - 2]
        assert a['source_id'] == b['source_id'] == c['source_id'] == sid
        if change['reason_code'] == 'education_dictionary_uses_authoritative_reference_tier':
            assert a['publisher_or_owner'] == '教育部《重编国语辞典修订本》'
            assert a['locator'].startswith('https://dict.revised.moe.edu.tw/dictView.jsp?')
            decision, rationale, refs = 'adopt', editorial['shared_dictionary_rationale'], []
            assert c == b
        else:
            judgment = editorial['heterogeneous'][sid]
            decision, rationale = judgment['decision'], judgment['rationale']
            refs = judgment['evidence']
            if 'counter_kind' in judgment:
                assert c['source_kind'] == judgment['counter_kind']
            else:
                assert c == b
        for path, line in refs:
            assert line > 0 and line <= len((ROOT / path).read_text('utf-8').splitlines())
            evidence[path] = lock(ROOT / path)['sha256']
        assert all(a[k] == b[k] == c[k] for k in a if k not in ('tier', 'source_kind'))
        links = current_links[sid]
        record = {
            'line': n, 'source_id': sid, 'decision': decision,
            'title': a['title'], 'publisher_or_owner': a['publisher_or_owner'],
            'locator': a['locator'], 'accessed_at': a['accessed_at'],
            'before_fields': {k:a[k] for k in FIELDS},
            'producer_after_fields': {k:b[k] for k in FIELDS},
            'counter_after_fields': {k:c[k] for k in FIELDS},
            'before_row_sha256': digest(old_bytes[n - 1]),
            'producer_after_row_sha256': digest(p_bytes[n - 1]),
            'counter_after_row_sha256': digest(c_bytes[n - 1]),
            'counter_changed_fields': [k for k in FIELDS if a[k] != c[k]],
            'active_selection': 'selected' if any(links.values()) else 'unused_no_claim_certification',
            'current_links': links, 'rationale': rationale,
            'qualification_segments_read': [{'path': path, 'line': line, 'sha256':evidence[path]}
                                            for path,line in refs],
            'inherited_evidence_locks': change['source_qualification_evidence'],
            'unchanged_nonprojection_fields': [k for k in a if k not in ('tier', 'source_kind')],
        }
        records.append(record)
        if c != b:
            minimal.append({
                'line': n, 'source_id': sid,
                'before_row_sha256': digest(p_bytes[n - 1]),
                'after_row_sha256': digest(c_bytes[n - 1]),
                'fields': {k: {'before':b[k], 'after':c[k]} for k in b if b[k] != c[k]},
                'decision': decision,
            })
    counts = Counter(r['decision'] for r in records)
    assert counts == {'adopt':89, 'correct':1, 'unresolved_reject_p_label':1}
    emit('source-fields.counter.patch.json', {
        'status': 'counter_proposal_not_accepted_contains_one_explicit_unresolved_mapping',
        'counter_reviewer_task_id': REVIEWER_ID,
        'input_source': lock(L / 'research/sources.tsv'),
        'latest_input_source': lock(M / 'research/sources.tsv'),
        'producer_patch': lock(P / 'source-fields.patch.json'),
        'producer_candidate': lock(P / 'sources.candidate.tsv'),
        'counter_candidate': lock(JOB / 'sources.counter-proposed.tsv'),
        'counts': dict(counts),
        'authority_changes': 0, 'nonprojection_source_field_changes': 0,
        'unresolved_ids': ['SRC-M2-L499B-029'],
        'qualification_evidence_locks': evidence,
        'changes': records,
    })
    emit('p-to-c.minimal.patch.json', {
        'status': 'counter_proposal_not_accepted',
        'before': lock(P / 'sources.candidate.tsv'),
        'after': lock(JOB / 'sources.counter-proposed.tsv'),
        'changes': minimal,
        'unresolved_mapping_preserved_not_repaired': 'SRC-M2-L499B-029',
    })
    columns = ['line', 'source_id', 'decision', 'title', 'publisher_or_owner', 'locator', 'accessed_at',
               *['before_' + k for k in FIELDS], *['p_after_' + k for k in FIELDS],
               *['c_after_' + k for k in FIELDS], 'active_selection', 'required_claim_ids',
               'tp_only_external_positions', 'before_row_sha256', 'p_row_sha256', 'c_row_sha256',
               'rationale', 'qualification_segments_read']
    with (JOB / 'row-decisions.tsv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=columns, delimiter='\t', lineterminator='\n')
        writer.writeheader()
        for r in records:
            row = {k:r[k] for k in columns if k in r}
            row.update({'before_'+k:v for k,v in r['before_fields'].items()})
            row.update({'p_after_'+k:v for k,v in r['producer_after_fields'].items()})
            row.update({'c_after_'+k:v for k,v in r['counter_after_fields'].items()})
            row['required_claim_ids'] = ';'.join(x['claim_id'] for x in r['current_links']['required_claims'])
            row['tp_only_external_positions'] = json.dumps(r['current_links']['member_external_claims'], ensure_ascii=False, separators=(',',':'))
            row['p_row_sha256'], row['c_row_sha256'] = r['producer_after_row_sha256'], r['counter_after_row_sha256']
            row['qualification_segments_read'] = ';'.join(f"{x['path']}:{x['line']}" for x in r['qualification_segments_read'])
            writer.writerow(row)
    assert len(rows(JOB / 'row-decisions.tsv')) == 91
    text = ['# 91行字段逐项判断', '',
            'C任务：`'+REVIEWER_ID+'`。采用均为本C建议，须第三任务裁定。顺序为原表行号。完整事实字段及原文限界留在完整源表；逐行原因、精确字段和行锁见row-decisions.tsv及source-fields.counter.patch.json。', '',
            '| 行 | 来源ID | 判断 | 原tier / kind / authority | P投影 | C建议 |',
            '|---:|---|---|---|---|---|']
    for r in records:
        decision = {'adopt':'采用P', 'correct':'纠正kind', 'unresolved_reject_p_label':'拒P标签／原字段暂留未定'}[r['decision']]
        values = [' / '.join(r[k][f] for f in FIELDS) for k in ('before_fields','producer_after_fields','counter_after_fields')]
        text.append(f"| {r['line']} | {r['source_id']} | {decision} | {' | '.join(values)} |")
    (JOB / 'row-decisions.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
    print(json.dumps({'row_count':len(records), 'decisions':dict(counts),
                      'counter_source_sha256':digest((JOB/'sources.counter-proposed.tsv').read_bytes()),
                      'minimal_p_to_c_edits':len(minimal)},ensure_ascii=False))


if __name__ == '__main__':
    main()
