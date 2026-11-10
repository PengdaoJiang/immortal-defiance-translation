"""Independent narrow audit. AST extraction only; no project imports or real data."""
import ast
import copy
import hashlib
import io
import json
import math
import pathlib
import re
import stat
import time
import types
import traceback

START = time.perf_counter()
OUT = pathlib.Path(__file__).resolve().parent
HOME = OUT.parent
REPO = HOME / 'latest-main'
CAND = HOME / 'unit-note-replacement-20261110'
READS = []
RESULTS = []


def read(path):
    raw = path.read_bytes()
    READS.append({'path': str(path.relative_to(HOME)), 'bytes': len(raw),
                  'sha256': hashlib.sha256(raw).hexdigest()})
    return raw


def need(ok, message):
    if not ok:
        raise ValueError(message)


def dump(node):
    return ast.dump(node, include_attributes=False)


def defs(tree):
    return {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}


def assignments(tree):
    return {n.targets[0].id: n for n in tree.body
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)}


def extract(tree, names, env):
    selected = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names:
            selected.append(copy.deepcopy(node))
        elif isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id in names:
            selected.append(copy.deepcopy(node))
    exec(compile(ast.Module(body=selected, type_ignores=[]), '<AST-selected-pure-code>', 'exec'), env)
    return env


def check(name, fn):
    start = time.perf_counter()
    try:
        detail = fn()
        RESULTS.append({'name': name, 'status': 'PASS', 'seconds': time.perf_counter() - start,
                        'detail': detail})
    except Exception as error:
        RESULTS.append({'name': name, 'status': 'FAIL', 'seconds': time.perf_counter() - start,
                        'detail': type(error).__name__ + ': ' + str(error), 'traceback': traceback.format_exc()})


def rejects(fn):
    try:
        fn()
    except (ValueError, KeyError, TypeError, IndexError):
        return
    raise AssertionError('invalid case unexpectedly accepted')


manifest = json.loads(read(CAND / 'RESULTS.json'))
raws = {}
trees = {}
bases = {}
for name, row in manifest['candidates'].items():
    raw = read(CAND / name)
    assert len(raw) == row['bytes'] and hashlib.sha256(raw).hexdigest() == row['sha256']
    raws[name] = raw
    trees[name] = ast.parse(raw)
    base_path = HOME / manifest['baselines'][name]['path']
    original = read(base_path)
    base_row = manifest['baselines'][name]
    assert len(original) == base_row['bytes'] and hashlib.sha256(original).hexdigest() == base_row['sha256']
    bases[name] = ast.parse(original)
bridge_raw = read(REPO / 'scripts/optimized_translation/mainline_bridge.py')
bridge_tree = ast.parse(bridge_raw)
applied_raw = read(HOME / 'configured-reception-applied-20261110/receive_rolling_slices.py')
assert hashlib.sha256(applied_raw).hexdigest() == '83acb1d552bbfcd1c0a3f46a82bb48a6c09be4286f3a84f08a133f0d37ec6e43'
applied_tree = ast.parse(applied_raw)
entry_raw = read(REPO / 'scripts/optimized_translation/entry.py')
entry_tree = ast.parse(entry_raw)

b_env = {'copy': copy, 're': re, 'json': json, 'hashlib': hashlib}
extract(bridge_tree, {'Rejected', 'need', 'canonical', 'sha', 'safe_path', 'apply_content_changes', 'OID', 'FIELD'}, b_env)
b = types.SimpleNamespace(**b_env)
combined = extract(trees['combined_adjudication.py'], {'_same', '_unit_note_change', '_unit_note_operation', 'TARGET'}, {'b': b, 're': re})
receiver = extract(trees['receive_rolling_slices.py'], {'SLICES', 'slice_config', 'scope_for', 'strict_count', 'check_operation_scope', 'census', 'validate_qa'},
                   {'b': b, 're': re, 'copy': copy, 'pathlib': pathlib})
source = extract(trees['scoped_source.py'], {'candidate_source_anchors'}, {'need': need, 'sha': b.sha})


def static_guards():
    changed = {}
    for filename in trees:
        c, o = defs(trees[filename]), defs(bases[filename])
        changed[filename] = [n for n in o if dump(o[n]) != dump(c[n])]
    assert changed == {
        'combined_adjudication.py': ['prepare_combined_adjudication'],
        'scoped_source.py': ['candidate_source_anchors', 'qa'],
        'check_role_draft.py': ['check'],
        'receive_rolling_slices.py': ['slice_config', 'check_operation_scope', 'check_scope_input', 'census', 'validate_qa', 'install'],
    }, changed
    for name in ('PROTECTED', 'COUNT_KEYS', 'OUTLET', 'INDEX_SHA'):
        assert dump(assignments(trees['receive_rolling_slices.py'])[name]) == dump(assignments(bases['receive_rolling_slices.py'])[name])
    for name in ('KNOWN_BASIS', 'SOURCE_FILES', 'SOURCE_GUARDS'):
        assert dump(assignments(trees['scoped_source.py'])[name]) == dump(assignments(bases['scoped_source.py'])[name])
    assert b.FIELD.pattern == r'/segments/(0|[1-9][0-9]*)/(en|notes)\Z'
    # Remove only new unit-note branches and restore one old pointer allowlist call.
    for filename, function in [('combined_adjudication.py', 'prepare_combined_adjudication'), ('check_role_draft.py', 'check')]:
        candidate = copy.deepcopy(defs(trees[filename])[function])
        original = defs(bases[filename])[function]
        old_call = next(n for n in ast.walk(original) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
                        and any(isinstance(v, ast.Constant) and v.value in ('scoped existing segment content only', 'P target path and canonical field pointer') for v in n.value.args))
        class Trim(ast.NodeTransformer):
            def visit_If(self, node):
                text = ast.unparse(node.test)
                if text in ("field_pointer == '/notes'", "pointer == '/notes'"):
                    return None
                return self.generic_visit(node)
            def visit_Expr(self, node):
                if isinstance(node.value, ast.Call) and any(isinstance(x, ast.Constant) and x.value in
                    ('scoped segment content or exact unit-note replacement only', 'P target path and canonical field pointer') for x in node.value.args):
                    return copy.deepcopy(old_call)
                return self.generic_visit(node)
        assert dump(Trim().visit(candidate)) == dump(original), filename
    # Installation changes are only three explanatory output branches.
    install = copy.deepcopy(defs(trees['receive_rolling_slices.py'])['install'])
    install.body = [n for n in install.body if not (isinstance(n, ast.If) and ast.unparse(n.test) == "state['proof'].get('unit_note_replacements', 0)")]
    assert dump(install) == dump(defs(bases['receive_rolling_slices.py'])['install'])
    old_qa = defs(bases['scoped_source.py'])['qa']
    new_qa = defs(trees['scoped_source.py'])['qa']
    calls = lambda node: [dump(n) for n in ast.walk(node) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'validate_translation_units']
    assert calls(old_qa) == calls(new_qa) and len(calls(new_qa)) == 1
    verify = ast.unparse(defs(entry_tree)['verify_pipeline'])
    assert 'raw = file.read_bytes()' in verify and 'hashlib.sha1' in verify
    assert 'pipeline source differs from expected snapshot' in verify and 'actual == known' in verify
    # Current applied runtime differs from reviewed v2 only in its two scope rows.
    def without_slices(tree):
        return ast.Module(body=[n for n in tree.body if not (isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == 'SLICES')], type_ignores=[])
    assert dump(without_slices(applied_tree)) == dump(without_slices(bases['receive_rolling_slices.py']))
    c_slices = ast.literal_eval(assignments(trees['receive_rolling_slices.py'])['SLICES'].value)
    a_slices = ast.literal_eval(assignments(applied_tree)['SLICES'].value)
    o_slices = ast.literal_eval(assignments(bases['receive_rolling_slices.py'])['SLICES'].value)
    assert {k: v for k, v in c_slices.items() if k not in o_slices} == {'v04-353-368': c_slices['v04-353-368']}
    assert set(a_slices) - set(o_slices) == {'v07-740-755', 'v09-1179-1194'}
    assert all(c_slices[k] == v for k, v in o_slices.items())
    return {'changed_existing_functions': changed, 'guard_functions_and_constants_unchanged': True,
            'old_typed_combined_and_checker_AST_exact_after_narrow_branch_removal': True,
            'QA_call_AST_unchanged': True, 'applied_two_scope_merge_required': True}


UNIT = 'SU-000353'
PATH = 'translation/en/units/' + UNIT + '.json'
PAR = UNIT + '-P0001'
OLD = 'Complete synthetic note. Retained reference: synthetic/retained-note.md\n'
NEW = OLD + 'Only this synthetic explanation is appended.\n'
DOC = {'source_unit_id': UNIT, 'source_critical_sha256': 'a'*64, 'notes': OLD,
       'status': 'draft', 'chapter_title_en': 'Synthetic title', 'segments': [
           {'en': 'Synthetic old sentence.', 'target_segment_id': UNIT+'-T0001', 'source_paragraph_ids': [PAR]}]}
BASE_RAW = b.canonical(DOC)
BASE = {'path': PATH, 'bytes': len(BASE_RAW), 'sha256': b.sha(BASE_RAW)}
INDEX = {'files': {'units': {'path': 'synthetic/source-units.jsonl', 'bytes': 17, 'sha256': 'b'*64},
                   'paragraphs': {'path': 'synthetic/paragraphs.jsonl', 'bytes': 19, 'sha256': 'c'*64}}}
EDGES = {PATH: BASE, **{r['path']: r for r in INDEX['files'].values()}}
SOURCE_UNIT = {'source_unit_id': UNIT, 'critical_sha256': 'a'*64}
PARAGRAPH = {'source_unit_id': UNIT, 'paragraph_id': PAR, 'source_line': 123, 'critical_sha256': 'd'*64, 'patch_ids': ['synthetic-patch']}
CHANGE = {'path': PATH, 'pointer': '/notes', 'target_unit_id': UNIT, 'source_unit_id': UNIT,
          'source_unit_critical_sha256': 'a'*64, 'source_paragraph_ids': [PAR],
          'source_anchors': [{'source_paragraph_id': PAR, 'source_line': 123, 'critical_sha256': 'd'*64, 'patch_ids': ['synthetic-patch']}],
          'base_git_revision': '1'*40, 'base_file_bytes': len(BASE_RAW), 'base_file_sha256': b.sha(BASE_RAW),
          'base_git_blob': '2'*40, 'op': 'replace', 'before_present': True, 'before': OLD,
          'after_present': True, 'after': NEW, 'before_utf8_sha256': b.sha(OLD.encode()), 'after_utf8_sha256': b.sha(NEW.encode())}
SNAPSHOT = types.SimpleNamespace(ref=lambda path: '2'*40)


def operation(change=CHANGE, document=DOC, edges=EDGES):
    combined['_unit_note_change'](SNAPSHOT, change, edges, {PATH: BASE}, INDEX)
    op = combined['_unit_note_operation'](change, SOURCE_UNIT, {PAR: PARAGRAPH}, document)
    return b.apply_content_changes(document, [op])


def exact_shape_and_values():
    actual = operation()
    assert actual['notes'] == NEW and DOC['notes'] == OLD
    actual['notes'] = OLD
    assert actual == DOC and len(CHANGE) == 18
    # Exact key set, aliases, presence/type, whitespace and complete double hash.
    bads = []
    for key in CHANGE:
        x = copy.deepcopy(CHANGE); del x[key]; bads.append(x)
    for key in ('field', 'reason', 'target_segment_id'):
        x = copy.deepcopy(CHANGE); x[key] = 'not allowed'; bads.append(x)
    for key, value in [('op', 'add'), ('op', 'remove'), ('before_present', 1), ('after_present', False),
                       ('before', None), ('after', ''), ('after', '  '), ('after', 4),
                       ('before_utf8_sha256', '0'*64), ('after_utf8_sha256', '0'*64)]:
        x = copy.deepcopy(CHANGE); x[key] = value; bads.append(x)
    for x in bads: rejects(lambda x=x: operation(x))
    partial = copy.deepcopy(CHANGE); partial['before'] = 'Complete synthetic note.'
    partial['before_utf8_sha256'] = b.sha(partial['before'].encode())
    rejects(lambda: operation(partial))
    return {'exact_fields': 18, 'invalid_cases_rejected': len(bads)+1, 'complete_value_inverse': True}


def source_and_base_bindings():
    cases = [('target_unit_id', 'SU-000354'), ('source_unit_id', 'SU-000354'),
             ('source_unit_critical_sha256', '0'*64), ('base_file_bytes', len(BASE_RAW)-1),
             ('base_file_bytes', True), ('base_file_sha256', '0'*64), ('base_git_blob', '3'*40),
             ('source_paragraph_ids', [PAR, PAR])]
    for key, value in cases:
        x = copy.deepcopy(CHANGE); x[key] = value; rejects(lambda x=x: operation(x))
    for key, value in [('source_paragraph_id', UNIT+'-P0002'), ('source_line', True),
                       ('source_line', 124), ('critical_sha256', '0'*64), ('patch_ids', [])]:
        x = copy.deepcopy(CHANGE); x['source_anchors'][0][key] = value
        rejects(lambda x=x: operation(x))
    for edge in EDGES:
        x = dict(EDGES); del x[edge]; rejects(lambda x=x: operation(edges=x))
    bad_doc = copy.deepcopy(DOC); bad_doc['source_critical_sha256'] = '0'*64
    rejects(lambda: operation(document=bad_doc))
    return {'binding_mutations_rejected': len(cases)+5+len(EDGES)+1,
            'revision_delta_correspondence_guard': 'unchanged exact original prepare AST'}


def normalized(change=CHANGE):
    return {'path': change['path'], 'pointer': '/notes', 'field_kind': 'unit_notes', 'operation': 'replace',
            'before_present': True, 'after_present': True, 'target': UNIT, 'source_ids': [PAR],
            'source_critical_sha256': 'a'*64, 'source_unit_critical_sha256': 'a'*64,
            'source_anchors': copy.deepcopy(change['source_anchors']),
            'before_sha256': b.sha(OLD.encode()), 'after_sha256': b.sha(NEW.encode()), 'native_mutation_supported': False}


def anchor_split():
    row = normalized()
    selected = {'units': [SOURCE_UNIT], 'paragraphs': [PARAGRAPH]}
    plan = {'changes': [row, {'field_kind': 'en', 'source_ids': [PAR], 'source_critical_sha256': 'd'*64}]}
    counts = source['candidate_source_anchors']([plan], selected)
    assert counts == {'candidate_source_anchors_checked': 2, 'candidate_paragraph_anchors_checked': 1,
                      'candidate_title_anchors_checked': 0, 'candidate_unit_note_anchors_checked': 1}
    for key, value in [('target', 'SU-000354'), ('pointer', '/segments/0/notes'),
                       ('source_unit_critical_sha256', '0'*64), ('source_ids', [])]:
        bad = copy.deepcopy(row); bad[key] = value
        rejects(lambda bad=bad: source['candidate_source_anchors']([{'changes': [bad]}], selected))
    bad = copy.deepcopy(row); bad['source_anchors'][0]['patch_ids'] = []
    rejects(lambda: source['candidate_source_anchors']([{'changes': [bad]}], selected))
    return counts


def fixture(selected, full=False):
    config = receiver['slice_config'](selected)
    scope = receiver['scope_for'](selected)
    sizes = {p: (68 if i < 5 else 67) if full else 1 for i, p in enumerate(scope)}
    for key in ('note_additions', 'note_replacements'):
        for row in config.get(key, []): sizes[row['path']] = max(sizes[row['path']], int(row['pointer'].split('/')[2])+1)
    before = {}
    for i, p in enumerate(scope):
        u = pathlib.PurePosixPath(p).stem
        segments = []
        for j in range(sizes[p]):
            seg = {'en': 'old %d %d' % (i,j), 'target_segment_id': u+'-T%04d' % (j+1), 'source_paragraph_ids': [u+'-P%04d' % (j+1)]}
            if j % 3 == 1: seg['notes'] = None
            elif j % 3 == 2: seg['notes'] = ''
            segments.append(seg)
        before[p] = {'source_unit_id': u, 'source_critical_sha256': 'a'*64, 'chapter_title_en': 'old title',
                     'notes': OLD, 'segments': segments, 'status': 'draft', 'other': {'missing_null_empty': [None, '']}}
    for row in config.get('note_additions', []): before[row['path']]['segments'][int(row['pointer'].split('/')[2])].pop('notes', None)
    for row in config.get('note_replacements', []): before[row['path']]['segments'][int(row['pointer'].split('/')[2])]['notes'] = 'complete old segment note'
    after = copy.deepcopy(before); changes = []
    def add(p, pointer, kind, old, new, op='replace'):
        changes.append({'path': p, 'pointer': pointer, 'field_kind': kind, 'operation': op,
                        'before_present': op != 'add', 'after_present': True,
                        'before_sha256': b.sha(old.encode()) if old is not None else None, 'after_sha256': b.sha(new.encode())})
    en_count = config.get('en_changes', 1)
    for p in scope[:en_count]:
        old = after[p]['segments'][0]['en']; after[p]['segments'][0]['en'] = 'new '+old
        add(p, '/segments/0/en', 'en', old, 'new '+old)
    for key, kind in [('title_replacements', 'chapter_title_en'), ('unit_note_replacements', 'unit_notes'), ('note_additions', 'notes'), ('note_replacements', 'notes')]:
        for row in config.get(key, []):
            p, pointer = row['path'], row['pointer']
            container, field = (after[p]['segments'][int(pointer.split('/')[2])], 'notes') if pointer.startswith('/segments/') else (after[p], pointer[1:])
            old = container.get(field); new = 'complete new value '+str(old)
            container[field] = new
            add(p, pointer, kind, old, new, 'add' if key == 'note_additions' else 'replace')
    contract = {'slice': selected, 'scope_units': scope, 'scope_paragraphs': sum(sizes.values()), 'en_changes': en_count,
                'changed_unit_files': len({r['path'] for r in changes}), 'notes_additions': len(config.get('note_additions', []))}
    for key, ckey in [('note_additions','accepted_note_additions'), ('note_replacements','accepted_note_replacements'), ('unit_note_replacements','accepted_unit_note_replacements')]:
        if key in config: contract[ckey] = config[key]
    for key, ckey in [('title_replacements','title_changes'), ('note_replacements','note_replacements'), ('unit_note_replacements','unit_note_replacements')]:
        if key in config: contract[ckey] = len(config[key])
    replaced = {(r['path'], r['pointer']) for r in changes if r['field_kind'] == 'notes'}
    contract['preserved_missing_segment_notes'] = sum('notes' not in seg for p,d in before.items() for j,seg in enumerate(d['segments']) if (p, '/segments/%d/notes'%j) not in replaced)
    contract['preserved_present_segment_notes'] = sum('notes' in seg for p,d in before.items() for j,seg in enumerate(d['segments']) if (p, '/segments/%d/notes'%j) not in replaced)
    return before, after, changes, contract


def census_and_recovery():
    before, after, changes, contract = fixture('v04-353-368', True)
    proof = receiver['census'](before, after, changes, contract)
    assert proof['scope_units'] == 16 and proof['scope_paragraphs'] == 1077
    assert proof['en_changes'] == 3 and proof['unit_note_replacements'] == 1 and proof['notes_additions'] == 0
    assert 'note_replacements' not in proof
    assert proof['accepted_unit_note_replacements'] == [{'path': PATH, 'pointer': '/notes'}]
    mutations = []
    for field,value in [('source_critical_sha256','0'*64), ('chapter_title_en','unexpected'), ('status','accepted'), ('other',None)]:
        bad = copy.deepcopy(after); bad[PATH][field] = value; mutations.append(bad)
    for field,value in [('target_segment_id','wrong'), ('source_paragraph_ids',[]), ('presentation',{}), ('notes',None)]:
        bad = copy.deepcopy(after); bad[PATH]['segments'][0][field] = value; mutations.append(bad)
    bad = copy.deepcopy(after); del bad[PATH]['segments'][1]['notes']; mutations.append(bad)
    for bad in mutations: rejects(lambda bad=bad: receiver['census'](before,bad,changes,contract))
    for old_value in (None,'',' ',4):
        old = copy.deepcopy(before); old[PATH]['notes'] = old_value
        rejects(lambda old=old: receiver['census'](old,after,changes,contract))
    for key in ('en_changes','notes_additions','unit_note_replacements'):
        bad = copy.deepcopy(contract); bad[key] += 1
        rejects(lambda bad=bad: receiver['census'](before,after,changes,bad))
    return {'whole_scope': [16,1077], 'separate_counts': [3,0,1], 'whole_unit_drift_cases_rejected': len(mutations), 'new_invalid_old_values_rejected': 4, 'miscounts_rejected': 3}


def qa_scope_counts():
    before, after, changes, contract = fixture('v04-353-368', True)
    qa = {'valid': True, 'new_approval': False, 'validation_only': True, 'production_authorized': False,
          'entry_authorized': False, 'errors': [], 'warnings': [], 'calls': 1, 'translation_files': 16,
          'candidate_source_anchors_checked': 4, 'candidate_paragraph_anchors_checked': 3,
          'candidate_title_anchors_checked': 0, 'candidate_unit_note_anchors_checked': 1,
          'source_selected_bytes': 1, 'source_index_bytes': 1, 'status_counts': {'draft':16},
          'scope_units': [pathlib.PurePosixPath(p).stem for p in before], 'files': []}
    for p,d in before.items():
        n = len(d['segments']); qa['files'].append({'source_unit_id': pathlib.PurePosixPath(p).stem, 'segments':n,
          'source_paragraphs_covered':n,'source_paragraphs_total':n,'nonempty_english_segments':n,'empty_english_segments':0,
          'status':'draft','complete_source_coverage':True,'title_translated':True})
    receiver['validate_qa'](qa,contract,before)
    for key, value in [('calls',2), ('translation_files',15), ('candidate_source_anchors_checked',3),
                       ('candidate_paragraph_anchors_checked',4), ('candidate_unit_note_anchors_checked',True), ('new_approval',True)]:
        bad=copy.deepcopy(qa); bad[key]=value; rejects(lambda bad=bad: receiver['validate_qa'](bad,contract,before))
    bad=copy.deepcopy(qa); bad['files'][0]['segments']-=1
    rejects(lambda: receiver['validate_qa'](bad,contract,before))
    return {'single_full_scope_QA_contract': [1,16,1077], 'anchor_operation_counts': [4,3,0,1], 'invalid_cases_rejected':7}


def old_typed_compatibility():
    records=[]
    for selected in ('v08-907-922','v06-586-601'):
        args=fixture(selected)
        proof=receiver['census'](*args)
        records.append({'scope':selected,'en':proof['en_changes'],'title':proof.get('title_changes',0),
                        'segment_add':proof['notes_additions'],'segment_replace':proof.get('note_replacements',0)})
    # Original bridge still distinguishes missing, null and empty; existing operations remain allowed.
    for value in (None,''):
        doc=copy.deepcopy(DOC); doc['notes']=value
        got=b.apply_content_changes(doc,[{'op':'replace','pointer':'/notes','before_present':True,'before':value,'after_present':True,'after':'x'}])
        assert got['notes']=='x'
    return records


def checker_four_own_files():
    files={}; opened=[]
    root='data/editorial/synthetic-review-only/output-locks.json'
    prefix=root.rsplit('/',1)[0]+'/'
    task='/root/synthetic_note_unit'
    identity={'schema_version':1,'role':'producer','task_id':task,'producer_task_id':task}
    delta={**identity,'base_git_revision':'1'*40,'changes':[CHANGE],'change_count':1}
    manifest_doc={**identity,'target_bases':[BASE]}
    def put(name, document):
        raw=json.dumps(document,ensure_ascii=False).encode() if isinstance(document,dict) else document
        files['/memory/'+prefix+name]=raw
        return {'path':prefix+name,'bytes':len(raw),'sha256':b.sha(raw)}
    children=[put('changes.json',delta),put('input-locks.json',manifest_doc),put('judgment.md',b'SYNTHETIC SHAPE FIXTURE ONLY. No literary judgment.')]
    rootdoc={**identity,'status':'synthetic unfrozen local fixture','outputs':children,'author_confirmation':{'actual_author':task}}
    files['/memory/'+root]=json.dumps(rootdoc).encode()
    class MemoryPath:
        def __init__(self,value): self.value=str(value)
        def resolve(self): return self
        def __truediv__(self,part): return MemoryPath(self.value+'/'+str(part))
        def is_symlink(self): return False
        def stat(self): return types.SimpleNamespace(st_mode=stat.S_IFREG)
        def open(self,mode):
            assert mode=='rb'
            opened.append(self.value)
            return io.BytesIO(files[self.value])
    env={'hashlib':hashlib,'json':json,'re':re,'stat':stat,'time':time,
         'pathlib':types.SimpleNamespace(Path=MemoryPath,PurePosixPath=pathlib.PurePosixPath)}
    names=set(defs(trees['check_role_draft.py']))-{'main'} | set(assignments(trees['check_role_draft.py']))
    extract(trees['check_role_draft.py'],names,env)
    result=env['check']('/memory',root,'producer',task,[])
    assert result['issues']==[] and result['read_files']==4 and len(opened)==4, result
    assert result['dependency_files_read']==0 and result['acceptance_checked'] is False and result['author_statements_verified'] is False
    assert all(path.startswith('/memory/'+prefix) for path in opened)
    # A declared fifth child stops before child reads, never expands its read domain.
    rootdoc['outputs'].append({'path':prefix+'fifth.md','bytes':1,'sha256':'0'*64})
    files['/memory/'+root]=json.dumps(rootdoc).encode(); opened.clear()
    fifth=env['check']('/memory',root,'producer',task,[])
    assert fifth['applicable'] is False and fifth['read_files']==1 and len(opened)==1
    return {'read_files':4,'own_synthetic_bytes':result['read_bytes'],'dependency_files_read':0,
            'acceptance_checked':False,'fifth_child_applicable':False,'fifth_child_read_files':1}


for name, fn in [('static-preservation-and-minimality',static_guards), ('exact-18-fields-full-values',exact_shape_and_values),
                 ('complete-source-target-base-bindings',source_and_base_bindings), ('separate-unit-paragraph-anchor',anchor_split),
                 ('whole-unit-inverse-and-independent-counts',census_and_recovery), ('single-all-scope-QA-contract',qa_scope_counts),
                 ('legacy-typed-operations-remain-valid',old_typed_compatibility), ('checker-four-own-files-no-dependencies',checker_four_own_files)]:
    check(name,fn)
report={'status':'PASS' if all(r['status']=='PASS' for r in RESULTS) else 'FAIL',
        'tests':RESULTS,'seconds':time.perf_counter()-START,'instrumented_code_reads':READS,
        'instrumented_file_reads':len(READS),'instrumented_read_bytes':sum(r['bytes'] for r in READS),
        'project_imports':0,'real_literary_source_P_C_A_reads':0,'Git_subprocess_calls':0,
        'real_reader_prepare_QA_install_native_cold_calls':0,
        'candidate_code_bytes':sum(len(x) for x in raws.values()),
        'candidate_net_added_bytes':sum(manifest['candidates'][n]['bytes']-manifest['baselines'][n]['bytes'] for n in raws)}
(OUT/'RESULTS.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
raise SystemExit(report['status']!='PASS')
