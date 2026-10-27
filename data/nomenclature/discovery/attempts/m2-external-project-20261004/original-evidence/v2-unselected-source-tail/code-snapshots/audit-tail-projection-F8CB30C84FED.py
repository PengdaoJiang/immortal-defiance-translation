"""Read-only ID/status/source audit; never prints historical claim prose.

The candidate source TSV is filtered in memory, retaining raw TSV records.
This is a mechanical projection, not a validated/accepted M2 candidate.
"""
import csv
import hashlib
import io
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
C_JOB = ROOT / 'build/cli-construction/resume-m2-v2-source-installation-counter-20261004-k/job-01'
DRAFT = ROOT / 'build/cli-construction/root-m2-combined-20261004-m'


def digest(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def sha(path):
    return digest(path.read_bytes())


def rows(path, fields):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return [{key: row[key] for key in fields} for row in csv.DictReader(stream, delimiter='\t')]


def raw_tsv_records(raw):
    # csv.reader.line_num handles quoted multiline cells without reserialization.
    lines = raw.decode('utf-8').splitlines(keepends=True)
    reader = csv.reader(io.StringIO(raw.decode('utf-8'), newline=''), delimiter='\t')
    previous = 0
    result = []
    for values in reader:
        end = reader.line_num
        result.append((values, ''.join(lines[previous:end]).encode('utf-8')))
        previous = end
    assert b''.join(raw_record for _, raw_record in result) == raw
    return result


def audit():
    audit_path = C_JOB / 'current-source-audit.json'
    assert sha(audit_path) == '66232C8A87A50D39FB7F04A84F6C19A8F4D4A9BC586BC01F78AA8D8368974C95'
    prior = json.loads(audit_path.read_text(encoding='utf-8'))
    for relative, expected in prior['input_hashes'].items():
        assert sha(ROOT / relative) == expected, relative
    claims_path = DRAFT / 'nomenclature/chinese-origins.tsv'
    claims = rows(claims_path, ('claim_id', 'item_id', 'source_id', 'status'))
    by_claim = {row['claim_id']: row for row in claims}
    assert len(by_claim) == len(claims)
    document = json.loads((DRAFT / 'nomenclature/input-dispositions.json').read_text(encoding='utf-8'))
    groups = document['dispositions']
    # Only structural fields are consumed below; no evidence links are opened.
    selected_claims = {key for group in groups for key in group['required_claim_ids']}
    nom_sources = {by_claim[key]['source_id'] for key in selected_claims}
    tp_sources = {claim['source_id'] for group in groups
                  for member in group.get('inherited_chain', {}).get('members', [])
                  for claim in member['external_claims']}
    selected_sources = nom_sources | tp_sources
    for group in groups:
        for member in group.get('inherited_chain', {}).get('members', []):
            expected = {by_claim[key]['source_id'] for key in member['claim_ids']}
            expected.update(claim['source_id'] for claim in member['external_claims'])
            assert set(member['source_ids']) == expected
            assert set(member['claim_ids']) <= set(group['required_claim_ids'])
    source_path = DRAFT / 'research/sources.tsv'
    raw = source_path.read_bytes()
    records = raw_tsv_records(raw)
    header = records[0][0]
    source_column = header.index('source_id')
    source_records = [(values[source_column], block) for values, block in records[1:]]
    assert len(source_records) == len({key for key, _ in source_records}) == 840
    formal_raw = (ROOT / 'data/research/sources.tsv').read_bytes()
    formal_records = raw_tsv_records(formal_raw)
    formal_count = len(formal_records) - 1
    assert formal_count == 74
    assert records[:len(formal_records)] == formal_records
    remove_ids = [entry['source_id'] for entry in prior['unselected_additions']]
    assert len(remove_ids) == len(set(remove_ids)) == 17
    formal_ids = {values[source_column] for values, _ in formal_records[1:]}
    appended_ids = {key for key, _ in source_records[formal_count:]}
    assert set(remove_ids) == appended_ids - selected_sources
    assert not set(remove_ids) & (selected_sources | formal_ids)
    kept = records[:1] + [(values, block) for values, block in records[1:]
                          if values[source_column] not in set(remove_ids)]
    candidate_bytes = b''.join(block for _, block in kept)
    assert candidate_bytes.startswith(formal_raw)
    assert selected_sources <= {values[source_column] for values, _ in kept[1:]}
    removals = []
    for key in remove_ids:
        references = [{k: row[k] for k in ('claim_id', 'item_id', 'status')}
                      for row in claims if row['source_id'] == key]
        expected = next(entry for entry in prior['unselected_additions'] if entry['source_id'] == key)
        assert references == expected['existing_origin_id_status_references']
        assert not {ref['claim_id'] for ref in references} & selected_claims
        raw_record = next(block for source_id, block in source_records if source_id == key)
        removals.append(dict(source_id=key, before_raw_record_sha256=digest(raw_record),
                             historical_references=references, selected_references=[]))
    assert sum(ref['status'] == 'supported' for row in removals for ref in row['historical_references']) == 16
    extra = ['AGENTS.md', 'scripts/novel_pipeline.py',
             'scripts/research/translation-preparation/assemble_current_m2_draft.py',
             'data/governance/incidents/m2-v2-source-installation-20261004.adjudication.md']
    before = dict(prior['input_hashes'])
    before.update({rel: sha(ROOT / rel) for rel in extra})
    return dict(kind='unaccepted mechanical in-memory source-tail projection',
                input_hashes=before, current_selection=dict(groups=len(groups), selected_claims=len(selected_claims),
                nom_sources=len(nom_sources), tp_sources=len(tp_sources), union_sources=len(selected_sources)),
                before_source_rows=840, formal_prefix_rows=74, before_appended_rows=766,
                removed_rows=17, after_source_rows=len(kept)-1, after_appended_rows=len(kept)-1-74,
                formal_prefix_raw_bytes_unchanged=True, selected_sources_removed=[],
                claims_rewritten=0, historical_status_changes=0, selected_links_rewritten=0,
                candidate_sources_sha256=digest(candidate_bytes), removals=removals,
                limits='Real-candidate structural audit only; no full-pool validator, literary acceptance, or installation. Existing saved report remains invalid with 388 errors.')


if __name__ == '__main__':
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
