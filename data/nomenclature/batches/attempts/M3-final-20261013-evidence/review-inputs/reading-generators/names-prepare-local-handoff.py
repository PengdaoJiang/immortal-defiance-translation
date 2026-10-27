"""Bounded PERSONS successor interface preparation; never writes a candidate root.

All writes are confined to this job. Literary strings are copied from the exact
original P packet; this script neither chooses names nor grants acceptance.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
BASE = 'build/native-construction/m3-final-combination-astra-20261013'
PACK = BASE + '/standard-packages-names-places-v8'
CAND = BASE + '/all-scopes-v7/candidate-root'
PDIR = 'build/native-construction/m3-p-names-titles-20261013/final-v8-local-successor-20261013'
FORMAL = 'data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.final-20261013'
PRODUCER = PACK + '/installation-root/' + FORMAL + '.producer.json'
ASSET = PACK + '/installation-root/' + FORMAL + '/'
ITEMS = ('NOM-000463', 'NOM-003087')
LABEL = 'candidate mechanical preparation only; not original P/C/A signature or acceptance'
EXPECTED = {
    PDIR + '/output-locks.json': '341614584B78D17A0CB3699DB11899FD4D93E7F91FB26959B09254869B8DDDDB',
    PDIR + '/input-locks.json': '2851B083D68ADC5827263B4A4B53FCAD22BCF9020189ECA75B8EDED0F2821725',
    PDIR + '/producer-successor.md': 'FFB738910A762A528E75B2ECF8838D65E3B49C2B49F93DF484072D7F594D2CA4',
    BASE + '/handoff-names-places-v8-20261013.json': '5D8A175EF531A2F0D5844ACC5613E85F8FBBE5BF3F225642A0754DF39DE67B5E',
    BASE + '/all-scopes-v7/output-locks.json': '79DA83C93F0F350B12BBB9337A3D1807AA0D8E1D1759F9F6FF9E08C58E116E3E',
    PRODUCER: '48A1FEDEDA417200D918C8DF4F8C2497CECFAC991E89484124842935D0B59FFF',
    PACK + '/M3-N2N4-20261011-PERSONS.output-locks.json': 'EF08969B334C28E8ACAB7A1D55F45B1584E8D2EA20826CD82B241012EA478FE9',
}
JOBS = [
    ('BV', 'm3-qianfeng-english-producer-20261007-bv/job-01', '01a115d1-179b-70e2-831d-c61edc1fca81', 'A16A87C6ABA1A857C7D0CB5D0209AA631C40F7156C578BE338B4F835840D02C6'),
    ('BW', 'm3-three-local-counters-20261007-bw/job-03', '01a115e5-73f1-7573-89f5-ca537a74cc96', '1089B92657320DF9E1739EAB5CEA228F6CC502144ED831100BAF18D72428DC73'),
    ('BZ', 'm3-local-final-and-long-resume-20261007-bz/job-02', '01a11600-c19f-7ff1-9af2-6d840d08d298', 'BD7D8E91B02FF52D2C3632290E5E3472B20706B405BF62DE5A43E60849F9EDE4'),
    ('CC', 'm3-six-ready-counters-20261007-cc/job-03', '01a11617-30eb-7152-8085-185f3fded77f', '26B91EFA0CF4EBE0B315DAC16D3D3E62DB7E8B82F3E5FD264249181E92F40A64'),
    ('BQ', 'm3-four-local-closures-20261007-bq/job-03', '01a115aa-f931-7c80-aeea-3a3058da0a62', '0095DB520B08151C97B42BF73C22EFCA9505B30F46AD83D4B05C99AF068BD32F'),
    ('BR', 'm3-three-local-and-artifacts-counters-20261007-br/job-02', '01a115c1-c2af-7643-935c-9c004d7aa7ff', '48B1A69F1C5A523A2F45E37B8DFA5452606729F05A229DC49C7C098B3ED96716'),
]


def digest(b):
    return hashlib.sha256(b).hexdigest().upper()


def encode(x):
    return (json.dumps(x, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def jsonl_bytes(xs):
    return ''.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) + '\n' for x in xs).encode('utf-8')


def esc(x):
    return str(x).replace('~', '~0').replace('/', '~1')


def leaves(d, pointer=''):
    if isinstance(d, dict):
        for k, v in d.items():
            yield from leaves(v, pointer + '/' + esc(k))
    elif isinstance(d, list):
        for i, v in enumerate(d):
            yield from leaves(v, pointer + '/' + str(i))
    else:
        yield pointer, d


def get(d, pointer):
    for s in pointer.strip('/').split('/'):
        s = s.replace('~1', '/').replace('~0', '~')
        d = d[int(s)] if isinstance(d, list) else d[s]
    return d


def prepare():
    inputs, cache, output = {}, {}, {}
    def read(path, expected=None):
        if path not in cache:
            b = (ROOT / path).read_bytes()
            cache[path] = b
            inputs[path] = {'path': path, 'sha256': digest(b), 'bytes': len(b)}
        b = cache[path]
        if expected:
            assert digest(b) == expected.upper(), ('input hash mismatch', path)
        return b

    def js(path, expected=None):
        return json.loads(read(path, expected).decode('utf-8-sig'))

    def jl(path):
        return [json.loads(l) for l in read(path).decode('utf-8-sig').splitlines() if l.strip()]

    def tsv(path):
        return list(csv.DictReader(io.StringIO(read(path).decode('utf-8-sig')), delimiter='\t'))

    for path, sha in EXPECTED.items():
        read(path, sha)
    read('AGENTS.md')
    first = (JOB / 'stdout.jsonl').open('rb').readline().rstrip(b'\r\n')
    event = json.loads(first)
    assert event['type'] == 'thread.started'
    task = event['thread_id']
    assert task not in {j[2] for j in JOBS} | {'01a133b0-8bc0-7952-a8bd-56d19851f4a2', '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'}
    request = json.loads((JOB / 'request.json').read_text(encoding='utf-8-sig'))
    assert request['requested_model'] == 'gpt-6.1-sol' and request['requested_effort'] == 'xhigh'
    args = request['args']
    assert args[args.index('--model') + 1] == 'gpt-6.1-sol'
    assert 'model_reasoning_effort="xhigh"' in args
    identity = {'task_id': task, 'status': LABEL, 'source': str((JOB / 'stdout.jsonl').relative_to(ROOT)).replace('\\', '/'),
                'thread_started_record': event, 'first_line_sha256_without_line_ending': digest(first),
                'launch_model': request['requested_model'], 'launch_effort': request['requested_effort'],
                'model_evidence_limit': 'Exact host launch and this invocation; stdout thread.started itself does not report an independent backend model identifier. No fallback was requested or used by this script.'}
    output['thread-identity-witness.json'] = encode(identity)

    plock = js(PDIR + '/output-locks.json')
    pilock = js(PDIR + '/input-locks.json')
    for f in plock['files'] + pilock['files']:
        read(f['path'], f['sha256'])
        assert len(cache[f['path']]) == f['bytes']
    block = js(BASE + '/all-scopes-v7/output-locks.json')
    bl = {x['path']: x for x in block['files']}
    splock = js(PACK + '/M3-N2N4-20261011-PERSONS.output-locks.json')
    for f in splock['files']:
        read(f['path'], f['sha256'])

    p = js(PRODUCER)
    irs = {x['item_id']: (i, x) for i, x in enumerate(p['item_records']) if x['item_id'] in ITEMS}
    assert set(irs) == set(ITEMS)
    pops = jl(PDIR + '/qian-feng-exact-fields.jsonl') + jl(PDIR + '/second-double-exact-condition-fields.jsonl')
    uses = jl(PDIR + '/qian-feng-effective-uses.jsonl')
    overlays = jl(PDIR + '/inherited-textual-overrides.jsonl')
    assert (len(pops), len(uses), len(overlays)) == (30, 14, 11)
    assert len({(x['table'], tuple(x['row_key'].items()), x['field']) for x in pops}) == 30

    # Read only tables and carriers that are concrete interfaces for these two items.
    table_cache = {t: tsv(CAND + '/' + t) for t in {x['table'] for x in pops}}
    matfiles = ['exact-scope-P-handoffs.jsonl', 'm3-package-membership-after-reservations.tsv',
                'current-use-payloads.jsonl', 'actual-use-payloads.jsonl', 'raw-use/actual-use-payloads.jsonl',
                'source-association-index.jsonl', 'additional-current-use-projections.jsonl',
                'conditional-forms-and-local-limits.jsonl', 'current-use-projection-deltas.jsonl',
                'current-P-priority-requirements.json', 'current-scope-clarifications.jsonl']
    for fn in matfiles:
        path = CAND + '/materialization/' + fn
        read(path, bl[path]['sha256'])
    for t in table_cache:
        path = CAND + '/' + t
        read(path, bl[path]['sha256'])
    hpath = CAND + '/materialization/exact-scope-P-handoffs.jsonl'
    hlist = jl(hpath)
    hh = {x['item_id']: (i + 1, x) for i, x in enumerate(hlist) if x['item_id'] in ITEMS}
    phpath = ASSET + 'exact-P-scope-handoffs.jsonl'
    phlist = jl(phpath)
    ph = {x['item_id']: (i + 1, x) for i, x in enumerate(phlist) if x['item_id'] in ITEMS}
    membership = CAND + '/materialization/m3-package-membership-after-reservations.tsv'
    ml = tsv(membership)
    mm = {x['item_id']: (i + 2, x) for i, x in enumerate(ml) if x['item_id'] in ITEMS}

    destinations = []
    def dest(path, pointer, before, after, line=None, key=None, reason='exact current duplicate of the stated P field'):
        d = {'path': path, 'file_sha256': inputs[path]['sha256'], 'json_pointer': pointer,
             'before': before, 'after': after, 'current_equals_asserted_before': True, 'reason': reason}
        if line is not None:
            d['line_1_based'] = line
        if key is not None:
            d['row_key'] = key
        return d

    for n, op in enumerate(pops, 1):
        rows = table_cache[op['table']]
        found = [(i + 2, row) for i, row in enumerate(rows) if all(row[k] == v for k, v in op['row_key'].items())]
        assert len(found) == 1, ('row not unique', op)
        line, row = found[0]
        assert row[op['field']] == op['before'], ('table before conflict', op)
        ds = [dest(CAND + '/' + op['table'], None, op['before'], op['after'], line, op['row_key'])]
        i, rec = irs[op['item_id']]
        proj = rec['exact_current_projection']
        table = op['table']
        if table.endswith('english-main-selections.tsv'):
            pointer = '/selection/' + op['field']
        elif table.endswith('entities.tsv'):
            ri = next(j for j, a in enumerate(proj['promotion']['owner_rows']) if all(a.get(k) == v for k, v in op['row_key'].items()))
            pointer = '/promotion/owner_rows/' + str(ri) + '/' + op['field']
        else:
            pk = {'nomenclature/rendering-candidates.tsv': 'rendering_candidates',
                  'nomenclature/name-analysis.tsv': 'name_analysis',
                  'nomenclature/english-precedents.tsv': 'english_precedents'}[table]
            ri = next(j for j, a in enumerate(proj[pk]) if all(a.get(k) == v for k, v in op['row_key'].items()))
            pointer = '/' + pk + '/' + str(ri) + '/' + op['field']
        assert get(proj, pointer) == op['before'], ('projection before conflict', op)
        ds.append(dest(PRODUCER, '/item_records/' + str(i) + '/exact_current_projection' + pointer, op['before'], op['after']))
        for path, hd in [(hpath, hh), (phpath, ph)]:
            hn, hr = hd[op['item_id']]
            pointers = []
            if table.endswith('english-main-selections.tsv') and 'exact_current_selection' in hr:
                pointers.append(('/exact_current_selection/' + op['field'], op['after']))
            if table.endswith('english-main-selections.tsv') and op['field'] in ('conditional_constructions', 'conditional_limit'):
                pointers.append(('/conditions/' + op['field'], op['after']))
            if op['item_id'] == ITEMS[0] and table.endswith('english-main-selections.tsv') and op['field'] == 'english_main':
                pointers.append(('/proposed_main', op['after']))
            if table.endswith('entities.tsv') and 'current_owner_row' in hr:
                pointers.append(('/current_owner_row/' + op['field'], op['after']))
            if table.endswith('name-analysis.tsv') and 'current_NAME_English_carriers' in hr:
                ri = next(j for j, a in enumerate(hr['current_NAME_English_carriers']) if all(a.get(k) == v for k, v in op['row_key'].items()))
                pointers.append(('/current_NAME_English_carriers/' + str(ri) + '/' + op['field'], op['after']))
            for ptr, after in pointers:
                assert get(hr, ptr) == op['before'], ('handoff before conflict', path, ptr)
                ds.append(dest(path, ptr, op['before'], after, hn))
        if op['item_id'] == ITEMS[0] and table.endswith('english-main-selections.tsv'):
            if op['field'] == 'english_main':
                assert rec['n4_system_review']['canonical_rendering'] == op['before']
                ds.append(dest(PRODUCER, '/item_records/' + str(i) + '/n4_system_review/canonical_rendering', op['before'], op['after'], reason='P expressly requires rebuilding canonical_rendering from this exact selected head'))
            mapped = {'english_main': 'selected_english_main', 'selection_locator': 'selection_locator', 'selection_source_sha256': 'selection_source_sha256'}
            if op['field'] in mapped:
                fld = mapped[op['field']]
                assert mm[op['item_id']][1][fld] == op['before']
                ds.append(dest(membership, None, op['before'], op['after'], mm[op['item_id']][0], {'item_id': op['item_id']}, 'current membership selection interface; retain old effective_package_A as historical package authority'))
                ds[-1]['field'] = fld
        destinations.append({'status': LABEL, 'original_P_operation_file': PDIR + ('/qian-feng-exact-fields.jsonl' if n <= 27 else '/second-double-exact-condition-fields.jsonl'),
                             'original_P_operation_line_1_based': n if n <= 27 else n - 27,
                             'full_original_P_operation': op, 'exact_current_destinations': ds})

    # Necessary archive inventory is finite and direct, not recursive history recovery.
    archives = []
    archive_files = [p['complete_literary_evidence_archive']['candidate_local_path'],
                     BASE + '/evidence-archive-v8/installation-root/data/nomenclature/batches/attempts/M3-final-20261013-evidence/archive-index-v7.json',
                     BASE + '/evidence-archive-v9/installation-root/data/nomenclature/batches/attempts/M3-final-20261013-evidence/archive-index-v8.json']
    seen_index = set()
    for ap in archive_files:
        if ap in seen_index:
            continue
        seen_index.add(ap)
        ad = js(ap)
        if ap == p['complete_literary_evidence_archive']['candidate_local_path']:
            read(ap, p['complete_literary_evidence_archive']['sha256'])
        archives.extend((ap, entry) for entry in ad['files'])
    needed = {}
    def need(path, reason, expected=None):
        read(path, expected)
        needed.setdefault(path, []).append(reason)

    for f in pilock['files']:
        if f['path'] not in {PRODUCER, PDIR + '/prepare.ps1'}:
            need(f['path'], 'explicit original P input: direct effective payload/prose/source responsibility', f['sha256'])
    for f in plock['files']:
        need(f['path'], 'exact current original P successor packet', f['sha256'])
    identities = []
    for label, job, tid, sha in JOBS:
        jp = 'build/cli-construction/' + job
        lockpath = jp + '/handoff-locks.json'
        lock = js(lockpath, sha)
        assert lock['identity']['record']['thread_id'] == tid
        identities.append({'chain_role': label, 'task_id': tid, 'lock_path': lockpath, 'lock_sha256': sha,
                           'identity_source': lock['identity'], 'status': 'inherited actual identity; this Sol does not sign for it'})
        need(lockpath, 'direct P/C locked identity and exact delivery binding', sha)
        # Keep full directly needed literary/source evidence and local delivery explanation.
        # QA is selected only when it carries BQ/BR bounded source-anchor witnesses.
        filenames = ['producer.md', 'counter-review.md', 'sources.md', 'sources-review.md', 'old-new-payload.json',
                     'precise-delta.json', 'source-evidence.json', 'input-manifest.json', 'handoff.md']
        if label == 'BQ':
            filenames.append('verification.json')
        if label == 'BR':
            filenames.append('limited-qa.json')
        refs = {f['path']: f['sha256'] for f in lock['outputs']}
        if isinstance(lock.get('input_manifest'), dict):
            refs[lock['input_manifest']['path']] = lock['input_manifest']['sha256']
        for fn in filenames:
            path = jp + '/' + fn
            if (ROOT / path).is_file():
                assert path in refs, ('selected direct output is not locked', path)
                need(path, label + ' direct full literary payload/source evidence (no recursively imported inputs)', refs[path])

    # Original target lines are immutable. Current reading gets separately keyed overlays.
    text_interfaces = []
    for n, over in enumerate(overlays, 1):
        ch = over['exact_inherited_change']
        path = ch.get('path', ch.get('target_path'))
        sha = ch.get('input_sha256', ch.get('target_sha256'))
        need(path, 'immutable original target of exact textual overlay', sha)
        text = read(path).decode('utf-8-sig')
        assert text.count(ch['old']) == 1, ('textual before not unique', n, path)
        pos = text.index(ch['old'])
        line = text.count('\n', 0, pos) + 1
        declared = ch.get('locator', {}).get('line_1_based', ch.get('target_line_1based'))
        assert line == declared
        start = text.rfind('\n', 0, pos) + 1
        end = text.find('\n', pos)
        if end < 0:
            end = len(text)
        exact_line = text[start:end].rstrip('\r')
        off = pos - start
        current_line = exact_line[:off] + ch['new'] + exact_line[off + len(ch['old']):]
        assert current_line.replace(ch['new'], ch['old'], 1) == exact_line
        text_interfaces.append({'status': LABEL, 'original_P_packet_line_1_based': n, 'full_original_P_overlay': over,
                                'original_target': {'path': path, 'sha256': sha, 'line_1_based': line,
                                                    'character_span_zero_based_in_line': [off, off + len(ch['old'])],
                                                    'source_line_exact': exact_line, 'exact_old_occurrences': 1},
                                'current_line_overlay': current_line,
                                'candidate_current_matches': []})
    assert len(text_interfaces) == 11

    # Cross-check all BV records and the exact BZ precedence without literary rewriting.
    bvpath = uses[0]['source']['path']
    bv = js(bvpath, uses[0]['source']['sha256'])
    bzpath = uses[0]['effective_chain']['final_P']['path']
    bz = js(bzpath, uses[0]['effective_chain']['final_P']['sha256'])
    for n, u in enumerate(uses):
        assert get(bv, u['source']['json_pointer']) == u['before_original_BV_record']
        applied = u['before_original_BV_record']
        for ch in u['local_override']:
            assert applied == ch['old']
            assert ch in bz['changes']
            applied = ch['new']
        assert applied == u['after_effective_record']
    effective_uses = [x['after_effective_record'] for x in uses]
    assert sum(len(x['local_override']) for x in uses) == 2
    qforms = next(x for x in pops if x['item_id'] == ITEMS[0] and x['field'] == 'conditional_constructions')
    qderiv = next(x for x in pops if x['item_id'] == ITEMS[0] and x['field'] == 'derivatives')
    assert json.loads(qforms['after']) == effective_uses
    assert json.loads(qderiv['after'])['conditional_uses'] == effective_uses
    sforms = next(x for x in pops if x['item_id'] == ITEMS[1] and x['field'] == 'conditional_constructions')
    slimit = next(x for x in pops if x['item_id'] == ITEMS[1] and x['field'] == 'conditional_limit')
    sderiv = next(x for x in pops if x['item_id'] == ITEMS[1] and x['field'] == 'derivatives')
    assert json.loads(sderiv['after'])['conditional_forms'] == json.loads(sforms['after'])
    assert json.loads(sderiv['after'])['conditional_limit'] == slimit['after']

    # Index by actual pre-existing structural source keys. No assignment by name match.
    association = jl(CAND + '/materialization/source-association-index.jsonl')
    existing = {item: [x for x in association if item in x['linked_item_ids']] for item in ITEMS}
    assert all(not x for x in existing.values())
    direct_source_pairs = {(u['source']['path'], u['source']['sha256'].upper()) for u in uses}
    direct_source_pairs.update((o['source']['path'], o['source']['sha256'].upper()) for o in overlays)
    exact_source_tuple_matches = [x for x in association
        if (x['source_tuple'][1], x['source_tuple'][2].upper()) in direct_source_pairs]
    assert not exact_source_tuple_matches, 'existing exact original source key requires explicit reuse rather than a new wrapper'
    extras = jl(CAND + '/materialization/additional-current-use-projections.jsonl')
    for item in ITEMS:
        assert not [x for x in extras if item in x.get('linked_item_ids', [])]
    exact_additional_source_matches = [x for x in extras
        if (x.get('original_source', {}).get('path'), x.get('original_source', {}).get('sha256', '').upper()) in direct_source_pairs]
    assert not exact_additional_source_matches, 'an existing original-source wrapper requires exact current pointer reuse'
    aggregate = jl(CAND + '/materialization/current-use-payloads.jsonl')
    for path in [CAND + '/materialization/current-use-payloads.jsonl', ASSET + 'actual-use-current.jsonl',
                 CAND + '/materialization/additional-current-use-projections.jsonl', ASSET + 'additional-current-use-projections.jsonl']:
        for line, record in enumerate(jl(path), 1):
            for ptr, value in leaves(record):
                if isinstance(value, str):
                    for oi in text_interfaces:
                        old = oi['full_original_P_overlay']['exact_inherited_change']['old']
                        if old in value:
                            oi['candidate_current_matches'].append({'path': path, 'line_1_based': line,
                                'json_pointer': ptr, 'source_key_sha256': record.get('source_key_sha256'),
                                'record_number': record.get('record_number'), 'disposition': 'preserve original/source-line testimony; only consume the separately bound exact P overlay'})
    # Actual current scope handoff D01 is the one explicit repeated text to update.
    d01 = text_interfaces[0]['full_original_P_overlay']['exact_inherited_change']
    for path, hd in [(hpath, hh), (phpath, ph)]:
        ln, record = hd[ITEMS[0]]
        assert record['effective_sources']['complete_selection_source_record'] == d01['old']
        text_interfaces[0]['candidate_current_matches'].append(dest(path, '/effective_sources/complete_selection_source_record', d01['old'], d01['new'], ln,
              reason='the original P explicitly covers this repeated effective selection; preserve any separate raw old record'))

    wrappers = []
    for n, u in enumerate(uses, 1):
        wrappers.append({'status': LABEL, 'wrapper_kind': 'complete original-P conditional-use successor', 'item_id': ITEMS[0],
            'linked_item_ids': [ITEMS[0]], 'packages': ['persons'],
            'original_source': u['source'], 'source_key_sha256': None,
            'source_key_state': 'not present in specified current source index; sole outlet must use its existing source-key algorithm, no source ID allocated here',
            'record_number': None, 'existing_exact_destinations': [],
            'proposed_new_location': {'all_scope_asset': 'materialization/additional-current-use-projections.jsonl',
              'PERSONS_asset': FORMAL + '/additional-current-use-projections.jsonl',
              'unique_record_selector': {'original_source': u['source']}, 'json_pointer': '/current_projection'},
            'raw_original_record': u['before_original_BV_record'], 'current_projection': u['after_effective_record'],
            'full_locked_original_P_handoff_record': u,
            'original_P_packet': {'path': PDIR + '/qian-feng-effective-uses.jsonl', 'line_1_based': n},
            'count_limit': '14 complete rules: 13 local-use rules plus one explanatory surname-component boundary; not 14 unique novel occurrences'})
    for n, oi in enumerate(text_interfaces, 1):
        over = oi['full_original_P_overlay']
        src = over['source']
        # Resolve original semantic payload selector to an exact JSON pointer.
        sd = js(src['path'], src['sha256'])
        ch = over['exact_inherited_change']
        if 'changes' in sd:
            indexes = [i for i, c in enumerate(sd['changes']) if c == ch]
            assert len(indexes) == 1
            source_pointer = '/changes/' + str(indexes[0])
        else:
            assert sd == ch
            source_pointer = ''
        exact_source = {'path': src['path'], 'sha256': src['sha256'], 'json_pointer': source_pointer}
        wrappers.append({'status': LABEL, 'wrapper_kind': 'complete original-P inherited textual overlay',
            'item_id': over['item_id'], 'original_source': exact_source, 'source_key_sha256': None, 'record_number': None,
            'scope_item_ids': [over['item_id']], 'packages': ['persons'],
            'source_key_state': 'new directly sourced overlay wrapper required; sole outlet assigns only the existing structural key, no source ID allocated here',
            'existing_exact_destinations': oi['candidate_current_matches'],
            'proposed_new_location': {'all_scope_asset': 'materialization/additional-current-use-projections.jsonl',
              'PERSONS_asset': FORMAL + '/additional-current-use-projections.jsonl',
              'unique_record_selector': {'original_source': exact_source}, 'json_pointer': '/current_projection'},
            'raw_original_record': ch, 'source_line_exact': oi['original_target']['source_line_exact'],
            'current_projection': {'exact_inherited_change': ch, 'current_line_overlay': oi['current_line_overlay']},
            'full_locked_original_P_handoff_record': over,
            'original_P_packet': {'path': PDIR + '/inherited-textual-overrides.jsonl', 'line_1_based': n},
            'count_limit': 'textual consumption overlay, not a new novel naming occurrence'})

    archive_manifest = []
    for path, reasons in sorted(needed.items()):
        sha = inputs[path]['sha256']
        hits = [(ap, e) for ap, e in archives if e['sha256'].upper() == sha]
        checked = []
        for ap, entry in hits:
            cp = entry['candidate_local_path']
            read(cp, sha)
            if cp not in {a['candidate_local_path'] for a in checked}:
                checked.append({'catalogue_path': ap, 'original_path_in_catalogue': entry['original_path'],
                                'candidate_local_path': cp, 'formal_target_path': entry['formal_target_path'], 'sha256': sha})
        row = {'status': LABEL, 'original_path': path, 'sha256': sha, 'bytes': inputs[path]['bytes'],
               'necessity': sorted(set(reasons)), 'existing_same_SHA_archive_files': checked}
        if checked:
            row['action'] = 'reuse exact existing archive bytes; retain the requested original-path alias in the next catalogue'
            row['reuse_path'] = checked[0]['candidate_local_path']
        else:
            rel = 'necessary-archive/' + path
            output[rel] = read(path)
            row['action'] = 'missing from inspected existing catalogues; exact-byte bounded copy in this job only'
            row['job_copy_path'] = str((JOB / rel).relative_to(ROOT)).replace('\\', '/')
        archive_manifest.append(row)

    # Derived typed copies are direct decoding of P strings, not new prose.
    derived = []
    for item in ITEMS:
        formop = next(x for x in pops if x['item_id'] == item and x['field'] == 'conditional_constructions')
        decoded = json.loads(formop['after'])
        for path, hd in [(hpath, hh), (phpath, ph)]:
            ln, rec = hd[item]
            assert rec['conditions']['conditional_forms'] == []
            derived.append({'status': LABEL, 'item_id': item, 'original_P_field': formop,
                'destination': dest(path, '/conditions/conditional_forms', [], decoded, ln, reason='typed decoding of this exact original P conditional_constructions; every condition retained')})

    # Explicit new conditional carrier payloads: no record currently exists for
    # either item in these two assets. Both the strings and typed rules come from
    # the original P's exact fields, without rewriting form/english keys.
    conditional_wrappers = []
    for item in ITEMS:
        formop = next(x for x in pops if x['item_id'] == item and x['field'] == 'conditional_constructions')
        limitop = next(x for x in pops if x['item_id'] == item and x['field'] == 'conditional_limit')
        selection = irs[item][1]['exact_current_projection']['selection']
        main = next((x['after'] for x in pops if x['item_id'] == item and x['field'] == 'english_main'), selection['english_main'])
        expression = next((x['after'] for x in pops if x['item_id'] == item and x['field'] == 'raw_selected_expression'), selection['raw_selected_expression'])
        refs = []
        for n, op in enumerate(pops, 1):
            if op['item_id'] == item and op['field'] in ['conditional_constructions', 'conditional_limit', 'derivatives']:
                fn = 'qian-feng-exact-fields.jsonl' if n <= 27 else 'second-double-exact-condition-fields.jsonl'
                path = PDIR + '/' + fn
                refs.append({'path': path, 'sha256': inputs[path]['sha256'], 'line_1_based': n if n <= 27 else n - 27})
        payload = {'item_id': item, 'source_records': refs, 'english_main_lexeme': main,
                   'raw_P_expression': expression, 'conditional_constructions': json.loads(formop['after']),
                   'conditional_forms': json.loads(formop['after']), 'local_limit': limitop['after']}
        locations = []
        for path in [CAND + '/materialization/conditional-forms-and-local-limits.jsonl', ASSET + 'conditional-forms-and-local-limits.jsonl']:
            assert not [x for x in jl(path) if x.get('item_id') == item]
            locations.append({'path': path, 'file_sha256': inputs[path]['sha256'], 'current_item_record': None,
                              'new_record_selector': {'item_id': item}, 'action': 'append this exact candidate conditional carrier in the next outlet-owned version'})
        conditional_wrappers.append({'status': LABEL, 'item_id': item, 'complete_conditional_carrier_payload': payload,
                                     'exact_absent_current_locations': locations,
                                     'original_P_conditional_fields': [formop, limitop],
                                     'type_limit': 'Typed decoding only; preserve original use_key/english or form keys and all complete conditions. This is not another name selection.'})

    # Keep predecessor authorship intact and install a new explicit priority reference.
    bindings = []
    for item in ITEMS:
        i, rec = irs[item]
        actual = rec['actual_uses']
        assert actual['conditional_carrier'] is None and actual['source_key_sha256s'] == [] and actual['additional_source_key_sha256s'] == []
        bindings.append({'status': LABEL, 'item_id': item,
            'original_P_exact_successor': {'path': PDIR + '/producer-successor.md', 'sha256': EXPECTED[PDIR + '/producer-successor.md']},
            'full_original_P_field_operations': [op for op in pops if op['item_id'] == item],
            'current_binding_sites': [
                {'path': PRODUCER, 'json_pointer': '/item_records/' + str(i) + '/actual_uses/conditional_carrier', 'before': None,
                 'after_exact_candidate_payload': next(x['complete_conditional_carrier_payload'] for x in conditional_wrappers if x['item_id'] == item),
                 'action': 'bind the exact original-P conditional fields and complete wrappers in the next PERSONS subject'},
                {'path': PRODUCER, 'json_pointer': '/item_records/' + str(i) + '/actual_uses/additional_source_key_sha256s', 'before': [],
                 'action': 'sole outlet binds the new wrapper keys by original source path/hash/pointer, never by English match'},
                {'path': ASSET + 'current-original-P-operations.jsonl', 'action': 'append complete successor operations with their actual source path/hash/line; preserve earlier original-P operations as history'},
                {'path': hpath, 'line_1_based': hh[item][0], 'action': 'bind full successor packet as current priority; preserve predecessor_current_carriers, before rows, frozen_P_payloads and original P testimony'},
                {'path': phpath, 'line_1_based': ph[item][0], 'action': 'same complete priority and operations as the all-scope handoff, no new literary identity'}],
            'producer_chain_before_exact': rec['effective_inherited_literary_chain'],
            'priority_rule_original_P_verbatim': read(PDIR + '/producer-successor.md').decode('utf-8-sig'),
            'required_rebuilds_by_sole_outlet': ['current table projections and corresponding subject hashes', 'source associations for complete new wrappers',
                'PERSONS input manifest and attachment hashes', 'canonical rendering and current handoff', 'new accurate unsigned PERSONS original-P confirmation candidate'],
            'signature_boundary': 'Actual same original P must confirm the new materialized bytes; new independent C/A remain subsequent. No old signature is transferred.'})

    # Bounded inventory of repeated old statements: preserve history, do not replace by value.
    preservation = []
    tracked = [(PRODUCER, None, p)]
    for path, hd in [(hpath, hh), (phpath, ph)]:
        tracked.extend((path, ln, rec) for ln, rec in hd.values())
    for path, ln, obj in tracked:
        objlist = obj['item_records'] if path == PRODUCER else [obj]
        for oi, rec in enumerate(objlist):
            if rec['item_id'] not in ITEMS:
                continue
            prefix = '/item_records/' + str(oi) if path == PRODUCER else ''
            for ptr, val in leaves(rec):
                historical = any(s in ptr for s in ['/before', '/owner_row_before', '/predecessor_current_carriers', '/frozen_P_payloads',
                    '/historical_predecessor', '/current_original_P_operations', '/full_P_operation', '/source_provenance'])
                superseded = False
                if '/name_analysis/' in ptr or '/current_NAME_English_carriers/' in ptr:
                    try:
                        rowptr = ptr.rsplit('/', 1)[0]
                        superseded = get(rec, rowptr).get('status') == 'superseded'
                    except (AttributeError, KeyError):
                        pass
                if isinstance(val, str) and (historical or superseded) and ('Qianfeng' in val or '王林\'s second double' in val or '未决' in val or '尚未安装' in val):
                    preservation.append({'status': LABEL, 'item_id': rec['item_id'], 'path': path,
                        'line_1_based': ln, 'json_pointer': prefix + ptr, 'before_preserved_exact': val,
                        'disposition': 'immutable predecessor/original-P testimony or superseded Chinese row; new exact successor priority controls current consumption, no in-place replacement'})
    # The shared EN01/BH source document is an actual unlinked historical payload.
    bh_matches = [(i + 1, x) for i, x in enumerate(aggregate)
                  if isinstance(x.get('payload'), dict) and isinstance(x['payload'].get('source'), dict)
                  and x['payload']['source'].get('path') ==
                  'build/cli-construction/m3-species-persons-counters-20261007-bh/job-02/use-review.md']
    assert len(bh_matches) == 1
    ln, bh = bh_matches[0]
    ass = association[ln - 1]
    assert ass['aggregate_line_1_based'] == ln and ass['linked_item_ids'] == []
    preservation.append({'status': LABEL, 'path': CAND + '/materialization/current-use-payloads.jsonl', 'line_1_based': ln,
        'json_pointer': '/payload/payload_text', 'source_key_sha256': ass['source_key_sha256'], 'source_tuple': ass['source_tuple'],
        'full_original_record': bh, 'disposition': 'retain full shared historical C testimony; it is not any of the 14 BV uses or 11 P overlays. Bind new exact effective chain independently; do not globally replace Qianfeng in old C.'})

    output['field-interfaces.jsonl'] = jsonl_bytes(destinations)
    output['derived-current-interfaces.jsonl'] = jsonl_bytes(derived)
    output['conditional-carrier-wrappers.jsonl'] = jsonl_bytes(conditional_wrappers)
    output['textual-interfaces.jsonl'] = jsonl_bytes(text_interfaces)
    output['complete-current-use-wrappers.jsonl'] = jsonl_bytes(wrappers)
    output['current-chain-bindings.jsonl'] = jsonl_bytes(bindings)
    output['preserved-carriers.jsonl'] = jsonl_bytes(preservation)
    output['necessary-archive-manifest.json'] = encode({'status': LABEL,
        'inspected_catalogues': [{'path': ap, 'sha256': inputs[ap]['sha256']} for ap in seen_index],
        'scope_limit': 'Only explicitly needed two-item direct P/C/A and exact original overlay targets. Catalogue search is mechanical; no assertion of recursively complete history.',
        'inherited_real_identities': identities, 'files': archive_manifest})
    # Sort catalogues for deterministic output.
    archobj = json.loads(output['necessary-archive-manifest.json'])
    archobj['inspected_catalogues'].sort(key=lambda x: x['path'])
    output['necessary-archive-manifest.json'] = encode(archobj)
    counts = {'original_P_fields': len(pops), 'Qian_Feng_fields': 27, 'second_double_fields': 3,
              'exact_current_field_destinations': sum(len(x['exact_current_destinations']) for x in destinations),
              'derived_typed_current_destinations': len(derived), 'complete_BV_uses': len(uses),
              'new_complete_conditional_carriers': len(conditional_wrappers),
              'BZ_exact_use_overrides': sum(len(u['local_override']) for u in uses), 'original_textual_overlays': len(overlays),
              'new_wrapper_payloads_prepared': len(wrappers), 'existing_direct_scope_source_associations': 0,
              'existing_exact_original_source_tuple_matches': len(exact_source_tuple_matches),
              'existing_exact_additional_source_matches': len(exact_additional_source_matches),
              'necessary_archive_original_paths': len(archive_manifest),
              'reused_archive_original_paths': sum(bool(x['existing_same_SHA_archive_files']) for x in archive_manifest),
              'missing_exact_archive_copies': sum(not x['existing_same_SHA_archive_files'] for x in archive_manifest),
              'formal_writes': 0, 'new_standard_or_source_IDs': 0, 'literary_choices_made_by_this_task': 0}
    output['limited-qa.json'] = encode({'task_id': task, 'status': LABEL, 'counts': counts,
        'checks': ['dispatch locks and every exact original-P input/output byte', 'all 30 actual table and nested projection before values',
                   'explicit duplicate current handoff/owner/NAME/canonical/membership destinations', '14 BV complete records and exactly C01/C02 BZ succession',
                   '11 unique full source-text anchors and exact original line spans', 'original source path/SHA checked against actual aggregate tuples and additional wrappers',
                   'necessary direct chain delivery locks and real inherited identities',
                   'same-SHA archive reuse verified against actual archived bytes', 'history retained; no global replacement or new candidate assembled'],
        'limitations': ['No new literary P/C/A or acceptance', 'No whole-book rereading or external visit',
                        'No M2 guard, 18-package/3355 full-table rerun', 'No claim that empty item-key index proves absence of novel use',
                        'Sole outlet still materializes, regenerates hashes and source keys; original P and new independent C/A follow'],
        'conflicts': []})
    output['input-locks.json'] = encode({'task_id': task, 'status': LABEL, 'files': [inputs[k] for k in sorted(inputs)],
        'stdout_identity_bound_by_first_record_only': identity,
        'scope': 'NOM-000463 and NOM-003087 exact mechanical successor interfaces only'})
    output['handoff.md'] = make_handoff(task, counts, bh_matches[0][0]).encode('utf-8')
    return output, counts


def make_handoff(task, counts, bhline):
    return f'''PERSONS 两项后继的有界候选整理已完成。本人真实 task_id `{task}`，取当前 job stdout 首条 thread.started；模型启动参数为 GPT-6.1 Sol/xhigh，证据及核实限度见 thread-identity-witness.json。本人只作机械整理，所有列表均为候选接口，非原文学 P、C、A 签名，非 accepted。

准确输入：原 P `{PDIR}`；output-lock `341614584B78D17A0CB3699DB11899FD4D93E7F91FB26959B09254869B8DDDDB`、producer-successor `FFB738910A762A528E75B2ECF8838D65E3B49C2B49F93DF484072D7F594D2CA4`、input-lock `2851B083D68ADC5827263B4A4B53FCAD22BCF9020189ECA75B8EDED0F2821725`。未签 PERSONS v8 producer `48A1FEDEDA417200D918C8DF4F8C2497CECFAC991E89484124842935D0B59FFF`，由指定 handoff `5D8A175EF531A2F0D5844ACC5613E85F8FBBE5BF3F225642A0754DF39DE67B5E` 定位；真全表 all-scopes-v7 锁 `79DA83C93F0F350B12BBB9337A3D1807AA0D8E1D1759F9F6FF9E08C58E116E3E`。逐文件真实哈希、路径见 input-locks.json。

本稿仅交主任务转唯一 Astra 合成出口。只写本 job，不建候选根、不分源／标准 ID、不写正式表或 registry。0080、ORGANIZATIONS 的已签稿及 TITLES 未交范围均未改；未把旧整理任务身份或完成报告沿用为本次通过。未启动 M4、试译、外访或 M2 重研。

| 候选整理列表 | 完整载荷和准确接口 |
|---|---|
| field-interfaces.jsonl | 原 P 全部30操作：乾风27、第二分身3。每操作原载荷逐字保留，另给真实表行键／行号、PERSONS item_records 的精确 JSON pointer 及同源当前重复载体 before/after。共{counts['exact_current_field_destinations']}个当前字段目的地。 |
| derived-current-interfaces.jsonl | {counts['derived_typed_current_destinations']}个 conditions.conditional_forms 目的地，after 仅解码原 P conditional_constructions，保全部用法和条件，不新写文学文字。 |
| conditional-carrier-wrappers.jsonl | 两项完整条件载荷：明确全表和PERSONS条件附件均无该项记录，给新增item selector及完整payload，producer.actual_uses.conditional_carrier的准确after另在绑定件内。 |
| complete-current-use-wrappers.jsonl | 14条完整BV用法，含BZ C01/C02准确覆盖；另11条全文消费覆盖，给每条原来源SHA／精确JSON pointer、当前载荷及确定新增包装资产与结构selector。 |
| textual-interfaces.jsonl | 11条原P完整old/new、原文件SHA、唯一原行和零起始字符span，source_line_exact保原，current_line_overlay只消费指定替换；D01当前handoff两份重复全文也明确定位。 |
| current-chain-bindings.jsonl | 两项当前优先级、条件、追加原P操作、包subject／input manifest／附件的重建接口；原P说明全文逐字附入，旧作者与旧操作保留。 |
| preserved-carriers.jsonl | 旧before、superseded NAME、原P操作／前驱证词的具体pointer；保全且由新后继控制消费，禁止值相同便一起替换。 |
| necessary-archive-manifest.json | 有限直接BV/BW/BZ/CC两轮A与BQ/BR/A，以及11覆盖的真实旧目标与本轮原P包。每原路径均有SHA、必要性和已核同SHA档案去向或本job逐字副本。 |

30个指定before在实际全表和内嵌projection均精确相符，没有需猜测的before冲突。REND-001116九字段、NAME-001299.pinyin_form、ENT-0183两字段、ENPR-000563五字段、selection十字段完整消费原P实字；second double三条件载体只消费原P实字，主头与semantic-calque保持其原有效值。canonical_rendering指向同一已绑定主名的重建接口已明确；不对被拒REND或superseded NAME同步。

两项在指定source-association索引均无既有直接键，在additional-current-use-projections也无直接linked_item_ids；这只说明该接口为空，不说明无实际用法。十四规则不冒充十四独立小说用例：十三条当地规则加一条姓构件边界。二十五个新包装均留source_key_sha256与record_number为空，并给原来源路径／SHA／pointer作为确定selector，唯一出口按已有算法物化键、记录号和真实关联；本Sol不自分源ID。十一文本覆盖也不是新增小说称名次数。共同旧BH C的EN01聚合记录在current-use-payloads第{bhline}行，完整旧证词与原source_key已准确保留，不用英语字符串把它认作BV十四条，也不改旧C。

原P只给的30字段不是整个传播清单。selection在handoff的exact_current_selection、proposed_main、条件及current_owner_row／current_NAME_English_carriers的当前重复值也逐项定位；两份handoff的D01有效选择整行消费原Pnew。旧owner_row_before、predecessor_current_carriers、原P载荷里的Qianfeng／旧姓界说明及source_line_exact继续保原；追加本次准确后继和明确优先级，不把原确认的旧字段字节改造成它签过新值。表中的raw_selected_expression是本次原P明确指定的当前字段，按其after更新，与保全原始raw历史有别。

必要档案共{counts['necessary_archive_original_paths']}个原路径，{counts['reused_archive_original_paths']}个复用已核相同SHA档案，{counts['missing_exact_archive_copies']}个必要缺件逐字复制在necessary-archive/。核了PERSONS绑定archive-index-v6，以及既有v7/v8 catalogue中的同SHA载体；只核与本两项直接需要相符的字节，不递归复制全部历史、不要求重建旧runtime。原来源责任、旧访问日期、真实P/C/A和当日“尚未安装”的历史状态保留；本稿不重复中文审裁或改当前M2。

有限QA在limited-qa.json。本人已完整读取本轮原P说明、30字段实字、14完整用法、11完整old/new，以及直接BV/BW/A、BZ/CC/A、BQ/BR/A必要主稿和来源限度；先前截断片段已补读。未重读199整包未变文学范围、全书、18包或3355全表，也未运行M2 guard。代码只核哈希、before、精确定位、继承关系及有限档案保全，不是第四文学审查。

复现：`python -B prepare_local_handoff.py --verify`。--draft仅可生成本人尚未冻结稿；--freeze核实际字节后写本job output-locks.json。冻结后不再改稿。输入或输出变更必须另成准确版本，不能沿本锁或旧签名宣称通过。

唯一出口仍须把上述准确载荷、直接必要档案和优先级物化进新的PERSONS表示，按标准管线重建其subject、输入／附件／投影／source-key绑定并交同一原P确认准确字节，再交真实独立C/A；本稿没有签认未来表示或改变接受状态。主任务维持唯一正式写入者，M3后停止。
'''


def safe_write(rel, data):
    target = (JOB / rel).resolve()
    assert target.is_relative_to(JOB.resolve())
    assert target.name not in {'prompt.txt', 'request.json', 'request.json.tmp', 'stdout.jsonl', 'stderr.log', 'result.md'}
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--draft', action='store_true')
    parser.add_argument('--verify', action='store_true')
    parser.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    assert sum([args.draft, args.verify, args.freeze]) == 1
    lockpath = JOB / 'output-locks.json'
    if args.draft:
        assert not lockpath.exists(), 'frozen output cannot be rewritten'
    outputs, counts = prepare()
    if args.draft:
        for rel, data in outputs.items():
            safe_write(rel, data)
    else:
        for rel, data in outputs.items():
            assert (JOB / rel).read_bytes() == data, ('nonreproducible or altered output', rel)
    if args.freeze:
        assert not lockpath.exists(), 'no refreezing existing lock'
        files = [{'path': str((JOB / rel).relative_to(ROOT)).replace('\\', '/'), 'sha256': digest(data), 'bytes': len(data)} for rel, data in sorted(outputs.items())]
        script = Path(__file__).read_bytes()
        files.append({'path': str(Path(__file__).relative_to(ROOT)).replace('\\', '/'), 'sha256': digest(script), 'bytes': len(script)})
        witness = json.loads(outputs['thread-identity-witness.json'])
        safe_write('output-locks.json', encode({'task_id': witness['task_id'], 'status': LABEL, 'files': files}))
    if lockpath.exists():
        lock = json.loads(lockpath.read_text(encoding='utf-8'))
        for f in lock['files']:
            assert digest((ROOT / f['path']).read_bytes()) == f['sha256'], ('frozen bytes changed', f['path'])
    print(json.dumps({'result': 'bounded candidate interfaces verified; not accepted', 'mode': vars(args), 'counts': counts,
                      'output_lock_sha256': digest(lockpath.read_bytes()) if lockpath.exists() else None}, ensure_ascii=False))


if __name__ == '__main__':
    main()
