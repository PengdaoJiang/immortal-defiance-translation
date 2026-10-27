"""Invocation-local compatibility wrapper for the existing lossless reading mechanism.

No literary decisions, candidate combination, receipt allocation, or installation.
The original scripts are loaded by AST for their existing pure helpers only.
"""
import sys
sys.dont_write_bytecode = True
import ast
import collections
import csv
import io
import json
import re
from pathlib import Path

ROOT = Path('.').resolve()
JOB = Path(__file__).resolve().parent
BASE = 'build/native-construction/m3-final-combination-astra-20261013/'
PLACES = 'build/native-construction/m3-p-places-materials-20261013/'
ATTEMPTS = 'data/nomenclature/batches/attempts/'
ASSEMBLY = ROOT / 'build/cli-construction/m3-local-two-scopes-assembly-sol-20261013/job-02'
LOSSLESS = ROOT / 'build/cli-construction/m3-final-allusions-other-adjudication-astra-20261013/job-02'
HOST = {'prompt.txt', 'request.json', 'stdout.jsonl', 'stderr.log', 'result.md'}

def reuse(path, names, environment):
    nodes = [n for n in ast.parse(path.read_text('utf-8-sig')).body
             if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), environment)
    return environment

import hashlib
helpers = reuse(ASSEMBLY / 'prepare_handoff.py', ['digest', 'at', 'serialize'],
                {'hashlib': hashlib, 'json': json})
digest, at, serialize = (helpers[n] for n in ['digest', 'at', 'serialize'])
leaf_walk = reuse(LOSSLESS / 'read_evidence.py', ['walk'], {})['walk']
sys.path.insert(0, str(ROOT / 'scripts'))
import novel_pipeline as pipeline

SPECS = {
    'FORMATIONS': ('standard-packages-titles-formations-v17',
                   'C5922D0A636E11507C8FF9E369D453E2DF54196FF0CF50F2BEB66CD59687BDFA'),
    'MEASURES': ('standard-package-measures-v18',
                 '35E11CE0360A3377911D3A1BEC54C54A56659C12714DD5C649E48607E47C0DDC'),
}
CHAINS = {
    'FORMATIONS': [
        ('M3-formations-20261007-complete', '01a11487-b554-7472-adff-ac8376b8e09c',
         '01a11549-7304-7213-94ca-127f4c64ac0a'),
        ('M3-formations-20261007-local-final', '01a1155d-5458-7db1-9081-d65bcd34e85f',
         '01a11577-a35d-7682-80c2-743a7ba12f5a'),
    ],
    'MEASURES': [
        ('M3-measures-20261007-complete', '01a1147c-70bc-73a2-8f5c-a96def4f3ae1',
         '01a114a3-3345-7a92-a236-7ffe3550cf01'),
        ('M3-measures-20261007-local-rework', '01a114be-8478-7912-918c-040f29b7b2bd',
         '01a11549-7333-7cc1-b3fd-528494a2b4c2'),
        ('M3-measures-20261007-final-986', '01a11558-950f-7223-a1a4-cd47955c0d4f',
         '01a11568-c37e-7263-85a0-756a1250f99f'),
        ('M3-measures-20261007-chinese-local', '01a114be-8478-7553-9a3e-18ca1d580a55',
         '01a11549-730e-74d2-8b9d-218f67b035eb'),
    ],
}
CORE = {
    'FORMATIONS': [
        ('m3-abilities-formations-complete-producer-20261007-af/job-02',
         ['formation-handoff.md', 'formation-renderings.tsv', 'formation-forms.tsv',
          'formation-decisions.md', 'n2-sources.md', 'surface-uses.jsonl', 'use-trace.jsonl']),
        ('m3-bounded-closeout-20261007-bg/job-03',
         ['local-rule-review.tsv', 'reading-notes.md', 'supplemental-source.jsonl']),
        ('m3-formations-local-closures-20261007-bc/job-01', ['source-evidence.jsonl']),
    ],
    'MEASURES': [
        ('m3-wanglin-measures-complete-producer-20261007-aa/job-02',
         ['producer.md', 'use-map.json', 'english-sources.md']),
        ('m3-measures-local-rework-producer-20261007-aq/job-01',
         ['local-context.jsonl', 'source-location-corrections.md']),
        ('m3-measures-local-rework-producer-20261007-aq/job-02', ['scope-anchors.json']),
    ],
}
CHAIN_FILES = {
    'M3-formations-20261007-local-final': [
        'build/cli-construction/m3-formations-local-closures-20261007-bc/job-01/producer.md',
        'build/cli-construction/m3-formations-local-closures-20261007-bc/job-01/precise-delta.json',
        'build/cli-construction/m3-formations-local-closures-20261007-bc/job-01/local-use-decisions.tsv',
        'build/cli-construction/m3-bounded-closeout-20261007-bg/job-03/counter-review.md',
        'build/cli-construction/m3-bounded-closeout-20261007-bg/job-03/local-rule-review.tsv'],
    'M3-measures-20261007-local-rework': [
        'build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-01/producer.md',
        'build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-01/precise-delta.json',
        'build/cli-construction/m3-resume-review-rework-20261007-ax/job-02/counter-review.md'],
    'M3-measures-20261007-final-986': [
        'build/cli-construction/m3-two-local-closures-20261007-bb/job-01/producer.md',
        'build/cli-construction/m3-two-local-closures-20261007-bb/job-01/precise-delta.json',
        'build/cli-construction/m3-ready-independent-counters-20261007-bf/job-01/counter-review.md'],
    'M3-measures-20261007-chinese-local': [
        'build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-02/producer.md',
        'build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-02/patch-proposals.json',
        'build/cli-construction/m3-resume-review-rework-20261007-ax/job-03/counter-review.md'],
}
SUCCESSORS = {
    'FORMATIONS': {
        'strategy-supplement-20261013': ['supplement.md', 'english-choices.json',
                                       'local-chinese-evidence.jsonl'],
        'formation-owner-return-20261013': ['producer.md', 'count-erratum.md'],
        'local-bull-and-1518-rebinding-20261013': ['producer.md', 'read-current-source-paragraphs.jsonl'],
    },
    'MEASURES': {
        'local-effective-successor-repairs-20261013': ['producer.md', 'read-source-paragraphs.jsonl'],
        'final-v6-carrier-return-20261013': ['producer.md'],
        'measures-1931-current-return-20261013': ['producer.md'],
    },
}

def file_ref(path):
    p = Path(path)
    if not p.is_absolute(): p = ROOT / p
    b = p.read_bytes()
    return {'path': p.relative_to(ROOT).as_posix(), 'sha256': digest(b), 'bytes': len(b)}

def emit(name, value, kind='json'):
    p = (JOB / name).resolve()
    assert p.is_relative_to(JOB) and p.name not in HOST and not p.name.startswith('request.json.')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(serialize(value, kind), 'utf-8', newline='')

def read_object(path):
    p = ROOT / path
    with p.open('r',encoding='utf-8-sig',newline='') as f:
        s = f.read()
    if p.suffix == '.json': return json.loads(s)
    if p.suffix == '.jsonl': return [json.loads(x) for x in s.splitlines() if x]
    if p.suffix == '.tsv': return list(csv.DictReader(io.StringIO(s), delimiter='\t'))
    return {'full_text': s}

def mechanical(value):
    return isinstance(value, str) and (
        not value or re.fullmatch(r'[A-Fa-f0-9]{64}', value) or
        value.startswith(('build/', 'data/', 'scripts/', 'C:/', 'C:\\', '/root/')) or
        re.fullmatch(r'(NOM|REND|TERM|SU|RCP|DOS|NAME|FORM|ENPR|ENT|ALIAS|REL|SRC|PATCH)-[A-Z0-9;/._#-]+', value) or
        re.fullmatch(r'[0-9a-f]{8}-[0-9a-f-]{27}', value))

def context_only(value):
    # Stable nomenclature IDs are relationships readers need in context, even
    # though they do not require a separate repeated prose-value display.
    return isinstance(value, str) and re.fullmatch(
        r'(NOM|REND|TERM|SU|RCP|DOS|NAME|FORM|ENPR|ENT|ALIAS|REL|SRC|PATCH)-[A-Z0-9;/._#-]+', value)

def technical_pointer(pointer):
    keys = pointer.split('/')
    return any(k in {'bytes','line_1','line_1_based','line_number','source_line',
        'source_line_1_based','record_1_based','record_line_1_based','aggregate_line_1_based',
        'source_record_line_1_based','file_start','file_end','line_count','lines','line_numbers'} for k in keys)

def complete_walk(obj):
    yield from leaf_walk(obj)
    def empty(v, pointer=''):
        if isinstance(v,(dict,list)):
            if not v: yield pointer,v
            else:
                members = v.items() if isinstance(v,dict) else enumerate(v)
                for k,x in members: yield from empty(x,pointer+'/'+str(k))
    yield from empty(obj)

def safe_pieces(s, limit=6000):
    # Exact character slices; the original newline characters are retained.
    result = []
    while len(s) > limit:
        cut = s.rfind('\n', 0, limit + 1) + 1
        if cut < limit // 2: cut = limit
        result.append(s[:cut]); s = s[cut:]
    if s: result.append(s)
    return result

def scoped_checks(scope, p, prefix):
    if scope == 'FORMATIONS':
        rules = read_object(prefix+'/formation-local-current-rules.jsonl')
        assert len(rules) == 15
        originals = read_object(rules[0]['source']['path'])
        for r in rules: assert r['effective_rule'] == originals[r['source_line_1_based']-2]
        owners = read_object(prefix+'/formations-owner-field-deltas.jsonl')
        assert len(owners) == 23
        assert len(read_object(prefix+'/bull-exact-current-use-operations.jsonl')) == 9
        return {'complete_BC_rules_exact':15,'original_P_owner_field_operations':23,
                'bull_exact_use_operations':9,'priority_and_limits_preserved_verbatim':True}
    operations = read_object(prefix+'/1931-current-return-exact-current-delta.jsonl')
    bindings = read_object(prefix+'/1931-current-return-inherited-explicit-current-bindings.jsonl')
    actual = read_object(prefix+'/actual-use-current.jsonl')
    by_key = {x['association']['source_key_sha256']:x for x in actual}
    assert len(operations) == 4 and len(bindings) == 26
    assert len({r['anchor'] for r in operations}) == 2
    for op in operations:
        if 'source_key_sha256' in op:
            assert at(by_key[op['source_key_sha256']],op['pointer']) == op['after']
        else:
            rows = read_object(prefix+'/'+Path(op['carrier']['path']).name)
            content = at(rows[op['record_1_based']-1],op['pointer'])
            parsed,kind = helpers['embedded'](content)
            assert at(parsed,op['embedded_json_pointer']) == op['after']
    for r in bindings:
        assert at(by_key[r['current_source_key_sha256']],r['current_payload_pointer'])['current_inherited_AA_override'] == r
        assert at(read_object(r['authoritative_source']['path']),r['authoritative_pointer']) == r['full_effective_override']
    source_bindings = read_object(prefix+'/current-source-bindings-and-limits.json')['full_P_binding_records']
    assert len(source_bindings) == 5
    for r in source_bindings[:4]:
        slot, source = r['current_slot_after'],r['current_source']
        assert slot['source_critical_sha256'] == source['critical_sha256']
        assert slot['source_patch_ids'] == source['patch_ids'] and len(source['patch_ids']) == 1
        assert slot['source_surface'] in source['zh_critical']
        assert slot['clean_sentence_use'] is True
    slot,source = source_bindings[4]['current_slot_after'],source_bindings[4]['current_source']
    assert slot['english'] is None and slot['full_phrase_english'] is None
    assert slot['clean_sentence_use'] is False and slot['source_patch_ids'] == []
    assert slot['known_components']['modifier'] is None and slot['known_components']['numeral_precision_unresolved'] is True
    assert source['patch_ids'] == [] and source['zh_critical'] == source['zh_diplomatic']
    return {'1931_exact_current_fields':4,'1931_anchors':2,'AA_exact_current_bindings':26,
            'four_installed_Chinese_returns_exactly_bound':4,'1969_unresolved_complete_slot_preserved':True}

def verify():
    locks = json.loads((JOB / 'input-locks.json').read_text('utf-8'))
    for r in locks['files']: assert file_ref(r['path']) == r, r['path']
    for scope in SPECS:
        m = json.loads((JOB / scope / 'lossless-view-map.json').read_text('utf-8'))
        paths = json.loads((JOB / scope / 'direct-reading-paths.json').read_text('utf-8'))
        for r in m['chunks']+paths['field_context_segments']: assert file_ref(r['path']) == r
        units = m['values']
        cache = {}
        for source in m['sources']:
            cache[source['path']] = read_object(source['path'])
        for row in m['mapping']:
            obj = cache[row['source']]
            value = at(obj, row['pointer'])
            assert value == (row['value'] if 'value' in row else units[row['reference']]), row
            if 'display_reference' in row:
                assert units[row['display_reference']] == json.dumps(value,ensure_ascii=False)
        for expansion in m['embedded_expansions']:
            raw = at(cache[expansion['source']], expansion['pointer'])
            parsed = helpers['embedded'](raw)[0]
            for row in expansion['mapping']:
                assert at(parsed, row['pointer']) == (row['value'] if 'value' in row else units[row['reference']])
        covered = collections.defaultdict(list)
        for row in m['display_segments']:
            with (JOB / scope / row['file']).open('r',encoding='utf-8',newline='') as f:
                s = f.read()
            piece = s[row['file_start']:row['file_end']]
            assert piece == units[row['reference']][row['start']:row['end']]
            covered[row['reference']].append((row['start'], row['end']))
        for i, value in enumerate(units):
            if i in m['expanded_values']: continue
            spans = sorted(covered[i]); position = 0
            for begin, end in spans: assert begin == position; position = end
            assert position == len(value), (scope, i)
        p = read_object(m['exact_unsigned_P']['path'])
        prefix = m['exact_unsigned_P']['path'].removesuffix('.producer.json')
        scoped_checks(scope,p,prefix)
        # Compare the complete pointer set, including empty arrays/objects,
        # against each source, rather than only checking listed pointers.
        for source in m['sources']:
            actual_pointers = [r['pointer'] for r in m['mapping'] if r['source'] == source['path']]
            expected_pointers = [ptr for ptr,v in complete_walk(cache[source['path']])]
            assert actual_pointers == expected_pointers, (scope,source['path'],len(actual_pointers),len(expected_pointers))
        skeleton = json.loads((JOB / scope / 'C-format-predecessor.json').read_text('utf-8'))
        assert not pipeline._required_object_keys(skeleton, pipeline.M3_N2N4_REVIEW_REQUIRED_KEYS, label=scope)
        errors = []
        indexed = pipeline._records_by_declared_item_set(skeleton['item_reviews'],
                    [x['item_id'] for x in p['item_records']], label=scope, errors=errors)
        assert not errors
        for item in p['item_records']:
            row = indexed[item['item_id']][1]
            assert row['item_subject_sha256'] == item['item_subject_sha256']
            assert row['recommendation'] is None and row['reason'] is None
            assert not pipeline._required_object_keys(row, pipeline.M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS, label=item['item_id'])
        assert skeleton['counter_reviewer_task_id'] is None and skeleton['producer_receipt_id'] is None
        inherited = [json.loads(x) for x in (JOB / scope / 'inherited-records.jsonl').read_text('utf-8').splitlines()]
        assert [x['item_id'] for x in inherited] == [x['item_id'] for x in p['item_records']]
        for row, item in zip(inherited, p['item_records']):
            assert row['current_item_subject_sha256'] == item['item_subject_sha256']
            assert row['full_current_effective_chain'] == item['effective_inherited_literary_chain']
        assert max(x['bytes'] for x in m['chunks']) <= 40000
    if (JOB / 'output-locks.json').exists():
        for r in json.loads((JOB / 'output-locks.json').read_text('utf8'))['files']:
            assert file_ref(r['path']) == r, r['path']
    print('Read-only deterministic QA passed: exact inputs, every source leaf/embedded leaf, complete displayed text, inherited item linkage, pending C schema, and available output locks.')

def main():
    if '--verify' in sys.argv or (JOB / 'output-locks.json').exists(): verify(); return
    event = json.loads((JOB / 'stdout.jsonl').open(encoding='utf-8').readline())
    assert event['type'] == 'thread.started'
    task = event['thread_id']
    request = json.loads((JOB / 'request.json').read_text('utf-8-sig'))
    assert request['requested_model'] == 'gpt-6.1-sol' and request['requested_effort'] == 'xhigh'
    emit('identity-evidence.json', {'mechanical_task_id': task, 'source_event': event,
        'identity_source': 'this job stdout.jsonl first thread.started; host file remains mutable',
        'requested_model': request['requested_model'], 'requested_effort': request['requested_effort'],
        'model_evidence_limit': 'Host invocation configuration; no separate server-side model attestation exposed.',
        'literary_role': False})
    input_refs = {}
    def lock(path, expected=None):
        r = file_ref(path)
        if expected: assert r['sha256'] == expected.upper(), (path, r['sha256'], expected)
        input_refs[r['path']] = r
        return r
    for path in [ROOT/'AGENTS.md', ROOT/'scripts/novel_pipeline.py', ASSEMBLY/'prepare_handoff.py',
                 ASSEMBLY/'verify_handoff.py', ASSEMBLY/'freeze_handoff.py', ASSEMBLY/'output-locks.json',
                 LOSSLESS/'prepare_lossless_view.py', LOSSLESS/'read_evidence.py']:
        lock(path)
    summaries = {}
    for scope, (version, expected) in SPECS.items():
        (JOB / scope).mkdir(exist_ok=True)
        prefix = BASE + version + '/installation-root/' + ATTEMPTS + f'M3-N2N4-20261011-{scope}.final-20261013'
        pp = prefix + '.producer.json'
        pref = lock(pp, expected); p = read_object(pp)
        assert not p.get('producer_task_id') and not p['mechanical_preparation']['final_producer_confirmed']
        archive_ref = p['complete_literary_evidence_archive']
        lock(archive_ref['candidate_local_path'], archive_ref['sha256'])
        archive = read_object(archive_ref['candidate_local_path'])
        archive_by_path = collections.defaultdict(list)
        for r in archive['files']: archive_by_path[r['original_path']].append(r)
        # The current original-P successor's direct locks also bind the needed
        # Chinese chain whose original formal path is not in every archive index.
        direct_expected = {}
        for directory in SUCCESSORS[scope]:
            lp = PLACES+directory+'/input-locks.json'
            lock(lp)
            for r in read_object(lp).get('files', []):
                if isinstance(r, dict) and r.get('path') and r.get('sha256'):
                    direct_expected[r['path']] = r['sha256']
        sources = []; existing = set(); exceptions = []
        def add_source(path, role, sha=None):
            choices = archive_by_path.get(path, [])
            if not sha: sha = direct_expected.get(path)
            if not sha and choices:
                hashes = set(x['sha256'].upper() for x in choices)
                assert len(hashes) == 1, (path, hashes)
                sha = next(iter(hashes))
            resolved = path
            if not (ROOT/path).exists() and choices:
                resolved = next(x['candidate_local_path'] for x in choices if not sha or x['sha256'].upper() == sha.upper())
            ref = lock(resolved, sha)
            if resolved in existing:
                next(x for x in sources if x['path']==resolved).setdefault('additional_roles',[]).append(role)
                return
            existing.add(resolved)
            sources.append({**ref, 'original_path': path, 'role': role})
        # Put the exact current P and ALL of its literary attachments first.
        add_source(pp, 'exact unsigned current P', expected)
        technical = []
        for a in p['attachments']:
            lock(a['candidate_local_path'], a['sha256'])
            name = Path(a['candidate_local_path']).name
            if name in ['input-manifest.json', '1931-current-return-input-locks.json', '1931-current-return-output-locks.json']:
                technical.append(a); continue
            add_source(a['candidate_local_path'], 'complete exact P attachment: ' + name, a['sha256'])
        chains = []
        for package, producer, counter in CHAINS[scope]:
            files = []
            for path in sorted(archive_by_path):
                if path.startswith(ATTEMPTS+package+'/') and Path(path).suffix in {'.md', '.tsv', '.json', '.jsonl'}:
                    add_source(path, 'locked scoped P/C/A chain: '+package)
                    files.append(path)
            for path in CHAIN_FILES.get(package, []):
                add_source(path, 'locked scoped original P/C: '+package)
                files.append(path)
            ap = ATTEMPTS+package+'/adjudication.md'
            if ap not in files:
                add_source(ap, 'locked scoped A: '+package)
                files.append(ap)
            assert any(x.endswith('/adjudication.md') for x in files)
            chains.append({'package': package, 'original_producer_task_id': producer,
                'original_counter_reviewer_task_id': counter,
                'original_adjudicator_task_id': '01a0b8cd-4168-7bb2-a7fd-afa33b150d85',
                'full_reason_and_common_limit_sources': files,
                'disposition_source': ATTEMPTS+package+'/adjudication.md'})
        for directory, names in CORE[scope]:
            for name in names: add_source('build/cli-construction/'+directory+'/'+name, 'complete original P/C evidence explicitly required by effective chain')
        # The AA representation itself explicitly requires every line in these direct maps.
        if scope == 'MEASURES':
            aa = read_object('build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/use-map.json')
            for r in aa['inherited_maps']: add_source(r['path'], 'AA direct inherited map: '+r['selector'], r['sha256'])
        for directory, names in SUCCESSORS[scope].items():
            for name in names: add_source(PLACES+directory+'/'+name, 'original P successor; retain full written reasoning and limits')
        # Pure add() from the existing lossless view: use exact FULL-value equality only.
        env = {'vals': [], 'locations': [], 'exact': {}, 'index': collections.defaultdict(list), 'MIN': 10**12, 'K': 28}
        add = reuse(LOSSLESS/'prepare_lossless_view.py', ['add'], env)['add']
        mapping = []; expansions = []; expanded_values = set()
        def mapped(obj, source, embedded=False):
            rows = []
            for pointer, value in complete_walk(obj):
                if isinstance(value, str) and not mechanical(value):
                    number = add(value, source+'#'+pointer)
                    rows.append({'source': source, 'pointer': pointer, 'reference': number})
                    if not embedded and len(value) > 2000 and value.lstrip().startswith(('{', '[')):
                        try: parsed, kind = helpers['embedded'](value)
                        except (ValueError, TypeError): continue
                        if isinstance(parsed, (dict, list)):
                            exrows = mapped(parsed, source+'#'+pointer+'@embedded', True)
                            expansions.append({'source': source, 'pointer': pointer, 'kind': kind, 'mapping': exrows})
                            expanded_values.add(number)
                else: rows.append({'source': source, 'pointer': pointer, 'value': value})
            return rows
        for source in sources: mapping.extend(mapped(read_object(source['path']), source['path']))
        # Non-string values (including false/null/numbers) are never silently
        # omitted from the directly readable material.
        for row in mapping + [r for ex in expansions for r in ex['mapping']]:
            if 'value' in row and not isinstance(row['value'],str) and not technical_pointer(row['pointer']):
                row['display_reference'] = add(json.dumps(row['value'],ensure_ascii=False), row['source']+'#'+row['pointer'])
        chunks = []; segments = []; text = ''; chunk_num = 0
        source_alias = {x['path']:f'S{i:02}' for i,x in enumerate(sources)}
        # These units cover all non-mechanical fields, without keyword selection or summaries.
        for number, value in enumerate(env['vals']):
            if number in expanded_values: continue
            start = 0
            for part, piece in enumerate(safe_pieces(value)):
                origin, pointer = env['locations'][number].split('#',1)
                origin_path = origin.split('#',1)[0]
                # Embedded location strings keep the original carrier pointer.
                alias = source_alias.get(origin_path, '嵌入原载体')
                label = f'\n[全文值 {number}, 段 {part+1}; {alias} {pointer}]\n'
                block = label + piece + '\n'
                if len((text+block).encode('utf8')) > 36000 and text:
                    name = f'read-chunk-{chunk_num:03}.txt'
                    (JOB/scope/name).write_text(text, 'utf8',newline=''); chunks.append(file_ref(JOB/scope/name)); text = ''; chunk_num += 1
                offset = len(text) + len(label)
                segments.append({'reference': number, 'start': start, 'end': start+len(piece),
                    'file': f'read-chunk-{chunk_num:03}.txt', 'file_start': offset, 'file_end': offset+len(piece)})
                text += block; start += len(piece)
        if text:
            name = f'read-chunk-{chunk_num:03}.txt'; (JOB/scope/name).write_text(text, 'utf8',newline=''); chunks.append(file_ref(JOB/scope/name))
        view = {'exact_unsigned_P': pref, 'sources': sources, 'values': env['vals'],
            'first_locations': env['locations'], 'mapping': mapping,
            'embedded_expansions': expansions, 'expanded_values': sorted(expanded_values),
            'display_segments': segments, 'chunks': chunks,
            'folding': 'Only identical complete string values are folded; every original pointer is retained. Embedded JSON/JSONL is displayed by complete leaves and verified against the original whole string.',
            'reading_claim': 'Prepared full display, not a claim that this mechanical task or a future C read or adopted it.'}
        emit(scope+'/lossless-view-map.json', view)
        unit_files = collections.defaultdict(list)
        for segment in segments:
            if segment['file'] not in unit_files[segment['reference']]:
                unit_files[segment['reference']].append(segment['file'])
        contexts = []
        for source in sources:
            rows = [r for r in mapping if r['source'] == source['path']]
            for ex in expansions:
                if ex['source'] == source['path']:
                    rows += [{**r,'pointer':ex['pointer']+'@embedded'+r['pointer']} for r in ex['mapping']]
            body = ''; part = 0
            for row in rows:
                if technical_pointer(row['pointer']): continue
                if 'value' in row:
                    v = row['value']
                    if isinstance(v,str) and mechanical(v) and not context_only(v): continue
                    rendered = json.dumps(v,ensure_ascii=False)
                else:
                    n = row['reference']; value = env['vals'][n]
                    if n in expanded_values:
                        rendered = f'[完整内嵌原文逐字段展开于本来源的 @embedded 指针；原逐字全文值 {n} 留在 lossless-view-map]'
                    elif len(value) <= 120: rendered = json.dumps(value,ensure_ascii=False)
                    else: rendered = '[全文值 '+str(n)+'；'+', '.join(unit_files[n])+']'
                line = row['pointer']+' = '+rendered+'\n'
                if len((body+line).encode('utf8')) > 36000 and body:
                    name = f'field-context-{source_alias[source["path"]]}-{part:03}.txt'
                    (JOB/scope/name).write_text(body,'utf8',newline='');contexts.append(file_ref(JOB/scope/name));body='';part+=1
                body += line
            if body:
                name = f'field-context-{source_alias[source["path"]]}-{part:03}.txt'
                (JOB/scope/name).write_text(body,'utf8',newline='');contexts.append(file_ref(JOB/scope/name))
        emit(scope+'/direct-reading-paths.json', {'scope':scope,'sources':sources,'effective_chains':chains,
            'field_context_segments':contexts,
            'mechanical_attachment_paths':technical,'archive_usage':'Exact resolution index only; its unrelated entries do not become reading requirements.'})
        lines = [f'{scope} 完整读稿导航（机械准备，P 未签；本稿没有任何 C 采用记录）\n',
            '先按下表阅读来源字段索引；长段落按全文值定位到 read-chunk。重复全文只读同一值一次，各次原 pointer 仍逐个在字段索引／完整映射中。false、null、数量和稳定对象 ID 在字段索引中直接显示。所有读稿和字段索引单段不超过 36 KB，可直接 Get-Content -Raw；无需文学作者写读取脚本。\n',
            '现行 P／attachment 优先；旧 P/C/A 说明及 old/before 是其真实历史层。具体优先顺序以完整 P 和其后继的实际文字为准。本整理不另作文学判断。\n',
            '|来源|直接字段索引|完整原件用途|\n|---|---|---|\n']
        for s in sources:
            alias = source_alias[s['path']]
            names = [Path(x['path']).name for x in contexts if Path(x['path']).name.startswith('field-context-'+alias+'-')]
            lines.append('|'+alias+'|'+'、'.join('['+n+']('+n+')' for n in names)+'|'+Path(s['original_path']).name+'；'+s['role']+'|\n')
        lines += ['\n完整全文值段：\n\n']
        lines += ['- ['+Path(x['path']).name+']('+Path(x['path']).name+')\n' for x in chunks]
        (JOB/scope/'reading-index.md').write_text(''.join(lines),'utf8',newline='')
        handoff = read_object(prefix+'/exact-P-scope-handoffs.jsonl')
        by_item = {x['item_id']:x for x in handoff}
        crows = {}
        if scope == 'FORMATIONS':
            crows = {x['item_id']:x for x in read_object(ATTEMPTS+'M3-formations-20261007-complete/item-review.tsv')}
        inherited = []
        for i, item in enumerate(p['item_records']):
            h = by_item[item['item_id']]
            inherited.append({'item_id':item['item_id'], 'current_item_subject_sha256':item['item_subject_sha256'],
                'current_full_record_pointer':f'/item_records/{i}',
                'full_current_effective_chain':item['effective_inherited_literary_chain'],
                'old_P_exact_line':h.get('full_inherited_P_line'),
                'old_C_exact_item_row':crows.get(item['item_id']),
                'original_complete_chain':chains[0], 'effective_local_successor_chains':chains[1:],
                'full_current_scope_handoff_pointer':'/'+str(i),
                'current_actual_uses_exact':item['actual_uses'],
                'inheritance_limit':'Inherit only the unchanged valid scoped conclusions and all full original reasons/common limits at the exact linked sources. Preserve rework-required and unresolved dispositions and explicit successor priority. This mapping makes no new C recommendation or reading/adoption claim.'})
        emit(scope+'/inherited-records.jsonl', inherited, 'jsonl')
        skeleton = {'schema_version':1, 'dossier_type':'m3-n2-n4-naming-counter-review', 'stage':'M3',
            'batch_id':p['batch_id'], 'producer_receipt_id':None, 'producer_output_sha256':expected,
            'subject_sha256':p['subject_sha256'], 'input_manifest_sha256':p['input_manifest_sha256'],
            'counter_reviewer_task_id':None, 'role':'counter-reviewer', 'status':'awaiting-real-C-and-exact-signed-P',
            'recommendation':None, 'report':None,
            'item_reviews':[{'item_id':x['item_id'],'item_subject_sha256':x['item_subject_sha256'],
                             'recommendation':None,'reason':None} for x in p['item_records']],
            'preparation_limit':'Unsigned-P format predecessor only; nulls are deliberate and do not form a valid completed C. Main task must match the actual P confirmation, metadata and exact bytes before dispatch. No receipt or signature is generated.'}
        emit(scope+'/C-format-predecessor.json', skeleton)
        emit(scope+'/reuse-boundary.json', {'exact_unsigned_P':pref,
            'exact_item_records_canonical_sha256':pipeline.canonical_payload_sha256(p['item_records']),
            'exact_attachment_files':p['attachments'], 'exact_archive_index':p['complete_literary_evidence_archive'],
            'input_manifest_sha256':p['input_manifest_sha256'],'subject_sha256':p['subject_sha256'],
            'use':'Main task matches original P actual confirmation, exact signed file/hash and all metadata before real C dispatch. Unchanged item records/attachments may reuse this view; changed literary fields require only the actual difference plus its necessary full context. New confirmation reasoning must itself be read. No unsigned bytes become signed by this record.'})
        emit(scope+'/exceptions.json', exceptions)
        summaries[scope] = {'exact_input':pref, 'item_count':len(p['item_records']), 'source_count':len(sources),
            'full_string_values':len(env['vals']), 'original_leaf_pointers':len(mapping),
            'embedded_full_values':len(expansions), 'reading_chunks':len(chunks),
            'display_bytes':sum(x['bytes'] for x in chunks), 'exceptions':exceptions,
            'scoped_checks':scoped_checks(scope,p,prefix),
            'unsigned_P':True,'C_recommendations_generated':0,'status':'mechanical preparation only'}
        # Remove only this wrapper's earlier, unfrozen display drafts that a
        # deterministic rerun no longer uses; every resolved target stays here.
        names = {Path(x['path']).name for x in chunks+contexts}
        for old in (JOB/scope).iterdir():
            if re.fullmatch(r'(read-chunk-\d{3}|field-context-S\d{2}-\d{3})\.txt',old.name) and old.name not in names:
                assert old.resolve().is_relative_to(JOB/scope)
                old.unlink()
    emit('input-locks.json', {'mechanical_task_id':task,'files':sorted(input_refs.values(), key=lambda x:x['path']),
         'boundary':'Exact current P, every exact P attachment, selected complete effective literary chains and explicitly necessary successor evidence; no recursive archive-history read claim.'})
    emit('limited-qa.json', {'mechanical_task_id':task,'scopes':summaries,
         'qa_scope':'Lossless display reconstruction, item mapping and existing pipeline required keys; no literary adoption, global guard or M2 research.'})
    print(json.dumps(summaries,ensure_ascii=False,indent=2))

# Reuse the original embedded parser too, without executing that historical task.
reuse(ASSEMBLY/'prepare_handoff.py', ['embedded'], helpers)
if __name__ == '__main__': main()
