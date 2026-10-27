"""Record the actual bounded reading attribution after the excerpts were read."""
import json
from collections import Counter
from prepare_evidence import JOB, W, P, C, write_json

assert not (JOB / 'handoff-locks.json').exists()
rows = [json.loads(x) for x in (JOB/'source-rereads.jsonl').read_text(encoding='utf-8').splitlines()]
groups = {}
for row in rows:
    unit = row['anchor'].split('-P')[0]
    groups.setdefault(unit, []).append(row)
write_json('reading-scope.json', {
    'task_id': '01a115ea-4433-7bd2-bcae-6aa360ae4624',
    'source': 'build/manifests/paragraphs.jsonl, zh_critical only',
    'source_windows_actually_read': [{'first_anchor':v[0]['anchor'], 'last_anchor':v[-1]['anchor'], 'paragraph_count':len(v), 'issue':v[0]['issue']} for v in groups.values()],
    'unique_continuous_paragraphs': len(rows),
    'by_issue': dict(Counter(x['issue'] for x in rows)),
    'source_read_notes': '1335 was read continuously in the direct manifest output before extraction; the other twelve windows were then read in full from source-rereads.jsonl. Earlier keyword outputs were navigation and isolated-paragraph readings, not additional chapter-completion claims.',
    'full_documents_read': ['AGENTS.md', 'data/nomenclature/batches/attempts/M3-artifacts-20261007-local-issues/adjudication.md', C+'review.md', 'data/governance/schema.md'],
    'dispatch_read': 'Host-supplied current execution entry and this short assignment in the user message; no historical continuation-page reread.',
    'selected_upstream_passages_read': [
        {'path':W+'artifact-naming.md','lines':[358,374,380,397],'purpose':'R1 final name, earlier live backlink, source limits, inherited mirror exclusions'},
        {'path':P+'artifact-naming.md','line_ranges':[[144,173],[184,185]],'additional_lines':[105,132,195,205,290,328],'purpose':'R2 source-label error, surrounding object boundaries, prior use coverage and inherited Vermilion Bird source'},
        {'path':C+'forms-review.md','lines':[68,69,84],'purpose':'all three registered R2 forms'},
        {'path':C+'n2-review.md','lines':[19,31],'purpose':'mirror and Vermilion Bird inherited source limits'},
        {'path':C+'literary-tradeoffs.md','lines':[12,19,30],'purpose':'R1 grammar, R2 no invented sacred component and adjacent token distinction'},
        {'path':W+'artifact-inputs.json','selection':'both item rows; all three R2 forms; ZHOR-011325 and ZHOR-011326 plus their source IDs, dates and limitations; selected R2 adjudication attachment'},
    ],
    'inherited_not_newly_reread': {
        'producer_chain':['01a1146c-1b29-79a3-9173-53f6d0323b1d','01a1154b-0640-72b3-b212-bcfdd2a063ce'],
        'effective_order':'W first ten batches and valid N2, AY batches 11-18 and explicit effective overrides; old W batch 11 remains superseded.',
        'coverage':'All other artifact decisions and the complete prior actual-use surveys retain their original authors, evidence and limits. The three new literal operations do not claim a second 316-object production.',
        'specific_limits':['W374 other mirror exclusions, including 1318/1814/1867-1869, inherited without rereading those source units','AY multi-instance/lineage and adjacent cloak/token/statue boundaries inherited, not a new exhaustive object history','N2 web sources and M2 dictionary-source access retained at original dates; no fresh external access'],
        'counter_review':'BR complete C read as direct repair input; its source-reread counts and independent-review status are not attributed to this P.',
    },
    'mechanical_navigation': 'surface-navigation.json performs exact substring detection in current generated paragraphs. Overlapping 朱雀铠 inside 朱雀铠甲 is not a second independent form. All fifteen hit paragraphs fall within the continuous windows. No-hit 朱雀圣甲 does not prove absence of every semantically related use; 1193-P0039 圣铠 is retained explicitly.',
    'external_source_access_this_task': [],
    'not_performed':['whole-book reread','316-object re-production','exhaustive negative/background review','U1 root choice','formal project assembly or receipts','pilot/full translation'],
})
print('Recorded thirteen actual reading windows and inherited limits.')
