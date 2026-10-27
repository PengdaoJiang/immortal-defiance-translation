"""Read-only, bounded review checks; never assembles or approves an M3 package."""
import collections
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path('.')
JOB = pathlib.Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-0079-literary-producer-20261006-m/job-01'
A = ROOT / 'build/cli-construction/m3-first-production-20261006-a/job-05'

def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8-sig').splitlines() if line.strip()]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def main():
    manifest = json.loads((P / 'handoff-locks.json').read_text(encoding='utf-8-sig'))
    locks = []
    for kind in ('inputs', 'outputs'):
        for record in manifest[kind]:
            actual = digest(ROOT / record['path'])
            locks.append(dict(record, kind=kind, actual_sha256=actual, matches=actual == record['sha256']))
    choices = rows(P / 'item-choices.jsonl')
    usages = rows(A / 'n4-usage-map.jsonl')
    derived = rows(P / 'derived-use-routing.jsonl')
    paras = {x['paragraph_id']: x for x in rows(ROOT / 'build/manifests/paragraphs.jsonl')}
    units = {x['source_unit_id']: x for x in rows(ROOT / 'build/manifests/source-units.jsonl')}
    errors = []
    counts = collections.Counter()
    for row in usages:
        if row['location'] == 'paragraph':
            text = paras[row['source_anchor']]['zh_critical']
        else:
            text = units[row['source_unit_id']]['heading_critical']
        if text[row['span_start']:row['span_end']] != row['surface']:
            errors.append(['registered-anchor',row['source_anchor'],row['surface']])
        counts.update(row['candidate_item_ids'])
    for choice in choices:
        if counts[choice['item_id']] != choice['exact_use_binding']['exact_assignment_count']:
            errors.append(['assignment-count',choice['item_id']])
    for row in derived[1:]:
        if paras[row['a']]['zh_critical'][slice(*row['x'])] != row['s']:
            errors.append(['derived-anchor',row['src'],row['n'],row['a']])
    d2 = [x for x in derived[1:] if x['src']=='d2']
    d1_source = rows(ROOT / 'build/cli-construction/m3-realms-uses-continue-20261006-d/job-01/derivation-review.jsonl')
    d1_keys = collections.Counter((x['source_anchor'],tuple(x['span']),x['surface']) for x in d1_source)
    p_d1_keys = collections.Counter((x['a'],tuple(x['x']),x['s']) for x in derived[1:] if x['src']=='d1')
    if d1_keys != p_d1_keys:
        errors.append(['d1-source-coverage'])
    d2_source = [x for x in rows(A/'derivation-candidates.jsonl') if x.get('candidate_type')=='step_ordinal' and x.get('surface') in ('第二步','第三步')]
    for number,(source,route) in enumerate(zip(d2_source,d2),1):
        if (route['n']!=number or source['source_anchor']!=route['a']
                or source['surface']!=route['s']
                or [source['span_start'],source['span_end']]!=route['x']):
            errors.append(['d2-source-order',number])
    if len(d2_source)!=len(d2):
        errors.append(['d2-source-coverage'])
    short_uses = []
    for para in paras.values():
        for match in re.finditer(r'(?<!第)三步(?:大能|修士)',para['zh_critical']):
            short_uses.append({'anchor':para['paragraph_id'],'span':[match.start(),match.end()],
                              'surface':match.group(),'paragraph_sha256':para['critical_sha256']})
    expansion = []
    for para in paras.values():
        for match in re.finditer('涅空',para['zh_critical']):
            expansion.append({'anchor':para['paragraph_id'],'span':[match.start(),match.end()],
                              'surface':match.group(),'paragraph_sha256':para['critical_sha256'],
                              'context':para['zh_critical']})
    forms = [dict(item_id=x['item_id'], **f) for x in choices for f in x['current_forms']]
    output = {
        'reviewer_task_id':'01a11058-3e2f-78f0-9133-bb4b26b7880e',
        'identity_basis':'own stdout.jsonl thread.started',
        'producer_manifest_sha256':digest(P/'handoff-locks.json'),
        'locks':locks,
        'counts':{'items':len(choices),'unique_items':len({x['item_id'] for x in choices}),
                  'forms':len(forms),'registered_rows':len(usages),'assignments':sum(counts.values()),
                  'routes':len(derived)-1,'d1':len(derived)-1-len(d2),'d2':len(d2),
                  'd2_routes':dict(collections.Counter(x['r'] for x in d2))},
        'mechanical_errors':errors,
        'forms':forms,
        'bounded_unprefixed_third_step_discovery':short_uses,
        'bounded_niekong_discovery':expansion,
        'scope_limit':'Hashes, counts and exact-span checks only. No literary acceptance and no full Chinese entry rerun.'
    }
    if (JOB/'counter-review.json').exists():
        review=json.loads((JOB/'counter-review.json').read_text(encoding='utf-8-sig'))
        actual={x['item_id'] for x in review['items']}
        expected={x['item_id'] for x in choices}
        output['review_check']={'rows':len(review['items']),'missing':sorted(expected-actual),
            'extra':sorted(actual-expected),'duplicates':len(review['items'])-len(actual),
            'recommendations':dict(collections.Counter(x['recommendation'] for x in review['items']))}
    print(json.dumps(output,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
