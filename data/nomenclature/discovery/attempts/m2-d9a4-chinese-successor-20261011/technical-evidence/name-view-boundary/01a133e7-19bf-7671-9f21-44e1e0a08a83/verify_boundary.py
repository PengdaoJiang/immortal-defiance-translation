"""Actual guard and local input-routing fixtures; no validator mocks/proofs.

Copied code is imported normally, then its workspace path constants/defaults
are routed to the existing read-only repository. For the installation fixture
only the formal NAME table location is routed to a job-local table copy. Guard,
receipt, gate, corpus and hash validation functions are never substituted.
"""
import ast
import copy
import difflib
import importlib.util
import json
import shutil
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
CANDIDATE = ROOT / 'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v4/candidate-root'
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as original


def load_candidate(routing_name='fixture-path-routing.json'):
    path = JOB / 'candidate/scripts/novel_pipeline.py'
    spec = importlib.util.spec_from_file_location('boundary_candidate', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    local_root = module.ROOT
    def route(value):
        if isinstance(value, Path):
            try:
                return ROOT / value.relative_to(local_root)
            except ValueError:
                pass
        return value
    routing = {}
    for key, value in list(vars(module).items()):
        if key != '__file__' and isinstance(value, Path):
            routed = route(value)
            routing[key] = str(routed)
            setattr(module, key, routed)
        elif callable(value) and getattr(value, '__module__', '') == spec.name:
            if getattr(value, '__defaults__', None):
                value.__defaults__ = tuple(route(v) for v in value.__defaults__)
            if getattr(value, '__kwdefaults__', None):
                value.__kwdefaults__ = {k: route(v) for k, v in value.__kwdefaults__.items()}
    save(routing_name, {'description': __doc__, 'paths': routing})
    return module


def save(name, value):
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def load_tables(p, directory):
    errors = []
    tables = {name: p._load_nomenclature_table(name, errors, nomenclature_dir=directory)
              for name in p.NOMENCLATURE_TABLE_SCHEMAS}
    assert not errors, errors[:5]
    return tables


def summary(report):
    return {k: report.get(k) for k in ('valid', 'chinese_research_complete', 'chinese_projection_sha256',
                                     'accepted_m3_batches', 'english_naming_complete')} | {
        'error_count': len(report['errors']),
        'error_categories': dict(Counter(e.split(': ', 1)[-1] for e in report['errors'])),
        'inherited_group_count': len(report['external_screening']['inherited_group_ids']),
        'inherited_item_count': len(report['external_screening']['inherited_item_ids']),
    }


def run_guard(p, label):
    before = time.monotonic()
    reads = p.M3M2GuardReadSet()
    with reads:
        report = p.require_m2_external_acceptance_for_m3(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
    binding = reads.freeze()
    dependencies = []
    for path, signature in binding.dependencies:
        entry = {'path': path, 'stat': signature}
        target = Path(path)
        if target.is_file():
            entry['sha256'] = p.sha256_bytes(target.read_bytes())
            entry['bytes'] = target.stat().st_size
        dependencies.append(entry)
    save(label + '-read-set.json', {'dependencies': dependencies, 'glob_memberships': binding.glob_memberships})
    result = summary(report) | {'elapsed_seconds': round(time.monotonic() - before, 3), 'read_dependencies': len(dependencies)}
    save(label + '-summary.json', result)
    print(label, result['valid'], 'errors', result['error_count'], flush=True)
    return report


def main():
    p = load_candidate()
    results = []
    def check(label, action):
        action()
        results.append({'test': label, 'result': 'pass'})
        print('PASS', label, flush=True)
    def rejects(action, contains):
        try:
            action()
        except p.PipelineError as exc:
            assert contains in str(exc), str(exc)
            return
        raise AssertionError('did not reject: ' + contains)

    old_ast = ast.parse(Path(original.__file__).read_text(encoding='utf-8'))
    new_ast = ast.parse(Path(p.__file__).read_text(encoding='utf-8'))
    funcs = ('_m2_external_inherited_member_projection', '_validate_m2_external_inherited_chain',
             'require_m2_external_acceptance_for_m3', 'm3_n2n4_batch_input_manifest_sha256')
    for name in funcs:
        a = next(n for n in old_ast.body if isinstance(n, ast.FunctionDef) and n.name == name)
        b = next(n for n in new_ast.body if isinstance(n, ast.FunctionDef) and n.name == name)
        check('unchanged contract: ' + name, lambda a=a, b=b: assert_equal(ast.dump(a), ast.dump(b)))
    check('unchanged reuse module', lambda: assert_equal(
        (JOB / 'candidate/scripts/m3_m2_validation_reuse.py').read_bytes(),
        (ROOT / 'scripts/m3_m2_validation_reuse.py').read_bytes()))

    formal_guard = run_guard(original, 'original-formal-guard')
    check('original real formal guard passed', lambda: assert_equal(formal_guard['valid'], True))
    patched_guard = run_guard(p, 'patched-formal-guard')
    check('candidate real guard on current formal M2', lambda: assert_equal(
        patched_guard['chinese_projection_sha256'], formal_guard['chinese_projection_sha256']))

    old_tables = load_tables(p, p.NOMENCLATURE_DIR)
    tables = load_tables(p, CANDIDATE / 'nomenclature')
    receipts = p.validate_task_receipts()
    assert receipts['valid']
    snapshot = p.load_json(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
    name_view = p._m2_external_accepted_name_view(tables['name-analysis'], snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=receipts)
    for actual, expected in zip(name_view, old_tables['name-analysis']):
        assert actual == expected
    check('all 1299 NAME rows recover exact current M2 cells', lambda: assert_equal(len(name_view), 1299))
    representative_index = next(i for i, r in enumerate(tables['name-analysis']) if r['name_analysis_id'] == 'NAME-000886')
    for field in ('item_id', 'structure_type', 'surname_zh', 'given_name_zh', 'literal_elements',
                  'allusion_or_resonance', 'relationship_scope', 'disclosure_constraint', 'notes'):
        mutated = copy.deepcopy(tables['name-analysis'])
        mutated[representative_index][field] += 'fixture-drift'
        check('reject NAME Chinese drift: ' + field, lambda mutated=mutated, field=field: rejects(
            lambda: p._m2_external_accepted_name_view(mutated, snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=receipts), field + ' has drifted'))
    for status in ('proposed', 'superseded', 'invalid'):
        mutated = copy.deepcopy(tables['name-analysis'])
        mutated[representative_index]['status'] = status
        check('reject demotion/retirement: ' + status, lambda mutated=mutated: rejects(
            lambda: p._m2_external_accepted_name_view(mutated, snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=receipts), 'status/membership'))
    superseded_index = next(i for i,r in enumerate(tables['name-analysis']) if r['status'] == 'superseded')
    mutated = copy.deepcopy(tables['name-analysis'])
    mutated[superseded_index]['status'] = 'approved'
    check('reject retired NAME revival', lambda: rejects(
        lambda: p._m2_external_accepted_name_view(mutated, snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=receipts), 'status/membership'))
    for label, changed in (('missing', tables['name-analysis'][1:]),
                           ('duplicate', tables['name-analysis'] + tables['name-analysis'][:1])):
        check('reject NAME membership ' + label, lambda changed=changed: rejects(
            lambda: p._m2_external_accepted_name_view(changed, snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=receipts), 'membership has drifted'))
    stale_receipts = copy.deepcopy(receipts)
    stale_receipts['by_id'][snapshot['adjudication_receipt_id']]['status'] = 'stale'
    check('captured without accepted M2 A cannot recover view', lambda: rejects(
        lambda: p._m2_external_accepted_name_view(tables['name-analysis'], snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=stale_receipts), 'accepted PROJECT P/C/A'))

    manifest = p.load_json(p.NOMENCLATURE_MANIFEST_PATH)
    screening = p.load_json(p._m2_locked_reference(manifest['screening_evidence']))
    group = next(g for g in screening['dispositions'] if 'NOM-001632' in g['item_ids'])
    member = next(m for m in group['inherited_chain']['members'] if m['item_id'] == 'NOM-001632')
    sources = {r['source_id']: r for r in p._read_exact_tsv_rows(p.RESEARCH_SOURCES_PATH, p.RESEARCH_SOURCE_HEADER, label='source fixture')}
    owners = {r['item_id']:r for r in tables['items']}
    restored_tables = {**tables, 'name-analysis':name_view}
    old_projection = p._m2_external_inherited_member_projection(group, member, tables=old_tables, source_metadata=sources)
    restored_projection = p._m2_external_inherited_member_projection(group, member, tables=restored_tables, source_metadata=sources)
    check('NOM1632 exact old projection payload', lambda: assert_equal(old_projection, restored_projection))
    check('NOM1632 exact old 448CDC projection hash', lambda: assert_equal(p.canonical_payload_sha256(restored_projection), member['projection_sha256']))
    save('nom1632-restored-projection.json', restored_projection)
    def chain_errors(g=group, t=restored_tables, s=sources, own=owners, anchors=None):
        memberships, errors = p._validate_m2_external_inherited_chain(
            g, item_owners=own, tables=t, source_metadata=s,
            evidence_refs={(r['path'],r['sha256']) for r in g['evidence']},
            group_anchors=anchors or {r['anchor']:r['sha256'] for r in g['local_anchors']},
            receipts=receipts)
        return memberships, errors
    check('NOM1632 full real inherited P/C/A checks', lambda: assert_equal(chain_errors()[1], []))
    for kind in ('claim', 'source', 'limit', 'interpretation', 'anchor', 'coverage', 'name-member'):
        g = copy.deepcopy(group)
        t = copy.deepcopy(restored_tables)
        s = copy.deepcopy(sources)
        if kind == 'claim':
            next(r for r in t['chinese-origins'] if r['claim_id']==member['claim_ids'][0])['claim_text'] += 'fixture-drift'
        elif kind == 'source':
            s[member['source_ids'][0]]['title'] += 'fixture-drift'
        elif kind == 'limit':
            g['limits'] += 'fixture-drift'
        elif kind == 'interpretation':
            g['in_book_interpretation'] += 'fixture-drift'
        elif kind == 'anchor':
            g['inherited_chain']['members'][0]['local_anchors'][0]['sha256'] = '0'*64
        elif kind == 'coverage':
            g['item_ids'] = []
        else:
            g['inherited_chain']['members'][0]['name_analysis_ids'] = []
        check('old chain rejects real ' + kind + ' drift', lambda g=g,t=t,s=s: assert_nonempty(chain_errors(g,t,s)[1]))

    # An explicitly job-local clone tests witness tampering. We reuse the real
    # validated receipt dictionary solely as fixture input, create no receipts,
    # and never claim this component call is a real acceptance guard.
    producer_row = receipts['by_id'][snapshot['producer_receipt_id']]
    producer = p.load_json(ROOT/producer_row['output_path'])
    witness_root = JOB/'fixtures/witness'
    paths = [p.M2_NOMENCLATURE_SNAPSHOT_PATH, ROOT/producer_row['output_path'],
             ROOT/producer['candidate_output_locks']['path'],
             ROOT/producer['candidate_root']['path']/'nomenclature/name-analysis.tsv']
    for source in paths:
        target = witness_root/source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    p.ROOT = witness_root
    p.M2_NOMENCLATURE_SNAPSHOT_PATH = witness_root/'data/editorial/m2-chinese-nomenclature-snapshot.json'
    try:
        witness_name = witness_root/paths[-1].relative_to(ROOT)
        correct_name = witness_name.read_bytes()
        witness_name.write_bytes(correct_name + b'\n')
        check('wrong historical NAME byte hash rejected', lambda: rejects(
            lambda: p._m2_external_accepted_name_view(tables['name-analysis'], snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=receipts), 'evidence missing or drifted'))
        witness_name.write_bytes(correct_name)
        witness_p = witness_root/producer_row['output_path']
        correct_p = witness_p.read_bytes()
        altered = copy.deepcopy(producer)
        altered['candidate_root']['path'] = 'build/fixture/unbound-copy'
        witness_p.write_text(json.dumps(altered,ensure_ascii=False),encoding='utf-8')
        check('historical source unbound from accepted P rejected', lambda: rejects(
            lambda: p._m2_external_accepted_name_view(tables['name-analysis'], snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH, receipts=receipts), 'evidence missing or drifted'))
        witness_p.write_bytes(correct_p)
    finally:
        p.ROOT = ROOT
        p.M2_NOMENCLATURE_SNAPSHOT_PATH = original.M2_NOMENCLATURE_SNAPSHOT_PATH

    # Full candidate preflight: current formal registry, no fabricated M3 rows.
    *_, corpus, critical = p._current_corpus_for_assembly()
    report = p.validate_nomenclature(corpus, critical, nomenclature_dir=CANDIDATE/'nomenclature',
        manifest_path=CANDIDATE/'nomenclature/manifest.json', termbase_dir=CANDIDATE/'termbase',
        research_sources_path=CANDIDATE/'research/sources.tsv')
    save('patched-candidate-full-summary.json', summary(report))
    before = p.load_json(ROOT/'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v4-pipeline-preflight/nomenclature-full-report.json')
    removed = list((Counter(before['errors']) - Counter(report['errors'])).elements())
    added = list((Counter(report['errors']) - Counter(before['errors'])).elements())
    save('candidate-error-delta.json', {'before_count': len(before['errors']), 'after_count':len(report['errors']),
         'removed_count':len(removed), 'added_count':len(added), 'removed_categories':dict(Counter(e.split(': ',1)[-1] for e in removed)),
         'added':added, 'removed':removed})
    check('full candidate inherited screening restored', lambda: assert_equal(report['external_screening']['errors'], []))
    check('full candidate preserves accepted Chinese projection', lambda: assert_equal(report['chinese_projection_sha256'], snapshot['chinese_projection_sha256']))
    check('full candidate still rejects unfinished M3', lambda: assert_equal(report['valid'], False))
    check('English NAME missing strategy still reported', lambda: assert_equal(sum('approved name analysis requires a valid recommended_strategy' in e for e in report['errors']), 394))
    check('English source qualification still reported', lambda: assert_equal(sum('verified English precedent requires a qualified English-language professional source' in e for e in report['errors']), 273))

    # Simulate installation at formal input selection, without touching formal
    # files: route only the formal table directory to these copies.
    installed = JOB/'fixtures/installed/nomenclature'
    installed.mkdir(parents=True, exist_ok=True)
    for name in p.NOMENCLATURE_TABLE_SCHEMAS:
        shutil.copyfile(original.NOMENCLATURE_DIR/(name+'.tsv'), installed/(name+'.tsv'))
    shutil.copyfile(original.NOMENCLATURE_MANIFEST_PATH, installed/'manifest.json')
    shutil.copyfile(CANDIDATE/'nomenclature/name-analysis.tsv', installed/'name-analysis.tsv')
    p.NOMENCLATURE_DIR = installed
    p.NOMENCLATURE_MANIFEST_PATH = installed/'manifest.json'
    installed_guard = run_guard(p, 'installed-NAME-real-guard')
    check('real guard after NAME installation fixture', lambda: assert_equal(installed_guard['chinese_projection_sha256'], snapshot['chinese_projection_sha256']))
    assert any(str(installed/'name-analysis.tsv').lower() == e['path'].lower() for e in p.load_json(JOB/'installed-NAME-real-guard-read-set.json')['dependencies'])

    # Re-run the same true guard with a NAME note drift in the installed fixture.
    installed_rows = p._read_exact_tsv_rows(installed/'name-analysis.tsv', p.NOMENCLATURE_TABLE_SCHEMAS['name-analysis'], label='installed fixture')
    exact_bytes = (installed/'name-analysis.tsv').read_bytes()
    installed_rows[representative_index]['notes'] += 'fixture-drift'
    (installed/'name-analysis.tsv').write_text(p._tsv_rows_text(p.NOMENCLATURE_TABLE_SCHEMAS['name-analysis'],installed_rows),encoding='utf-8')
    check('real installed guard rejects Chinese notes drift', lambda: rejects(
        lambda: p.require_m2_external_acceptance_for_m3(p.M2_NOMENCLATURE_SNAPSHOT_PATH), 'independently accepted current M1 and M2'))
    (installed/'name-analysis.tsv').write_bytes(exact_bytes)
    p.NOMENCLATURE_DIR = original.NOMENCLATURE_DIR
    p.NOMENCLATURE_MANIFEST_PATH = original.NOMENCLATURE_MANIFEST_PATH

    save('tests-results.json', {'task_id':json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8').splitlines()[0])['thread_id'],
         'tests':results, 'passed':len(results), 'failed':0, 'acceptance_claim':False})
    patch = ''.join(difflib.unified_diff(Path(original.__file__).read_text(encoding='utf-8').splitlines(True),
         Path(p.__file__).read_text(encoding='utf-8').splitlines(True),
         fromfile='a/scripts/novel_pipeline.py', tofile='b/scripts/novel_pipeline.py'))
    (JOB/'m2-name-view.patch').write_text(patch,encoding='utf-8')
    print('Complete:', len(results), 'checks; removed',len(removed),'added',len(added), flush=True)


def assert_equal(actual, expected):
    assert actual == expected, (actual, expected)


def assert_nonempty(value):
    assert value, 'expected a rejected drift'


if __name__ == '__main__':
    main()
