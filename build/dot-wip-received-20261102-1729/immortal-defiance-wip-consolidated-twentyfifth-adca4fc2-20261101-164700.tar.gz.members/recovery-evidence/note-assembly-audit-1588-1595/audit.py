"""Narrow scratch-only audit of exact M5 note assembly, not literary acceptance."""
from pathlib import Path
from unittest.mock import patch
import contextlib, copy, hashlib, importlib.util, io, json, re, runpy, sys

sys.dont_write_bytecode = True
A = Path(__file__).resolve().parent
S = Path(sys.argv[1]) if len(sys.argv)>1 else A.parent/'v10-1588-1595-resumed'
R = Path(sys.argv[2]) if len(sys.argv)>2 else A.parent/'immortal-defiance-translation'
P = R/'data/editorial/m5/local-20261031/v10-1588-1595/local-issues/producer'
def H(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode('utf-8')).hexdigest().upper()
def read_json(f):
    return json.loads(f.read_bytes())
def load_module(name, file):
    spec = importlib.util.spec_from_file_location(name, file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
inputs=read_json(A/'input-manifest.json')
def input_state():
    out=[]
    for m in inputs:
        path=({'owner':S,'repo':R}[m['root']])/m['path']
        data=path.read_bytes()
        out.append({'root':m['root'],'path':m['path'],'same_sha256':H(data)==m['sha256'],
                    'same_mtime_ns':path.stat().st_mtime_ns==m['mtime_ns']})
    return out
assert all(x['same_sha256'] and x['same_mtime_ns'] for x in input_state()), 'settled inputs changed before run'
normalizer = load_module('note_input_validation', S / 'note_input_validation.py')
sys.modules['note_input_validation'] = normalizer
legacy=A/'legacy-checker-268D801F.py'
assert H(legacy.read_bytes())=='268D801F26DEE5947F8C50E8A9DC612BADBB66FF70C80A98411489691901BA87'
checker = load_module('legacy_check_locked_carriers', legacy)
current = load_module('check_locked_carriers',S/'check_locked_carriers.py')
sys.modules['check_locked_carriers']=current
events = []
def record(label, fn, error=False):
    try:
        value = fn()
    except (ValueError, AssertionError) as e:
        if not error:
            raise
        events.append({'case': label, 'result': 'rejected as expected', 'reason': str(e)})
    else:
        assert not error, label + ' unexpectedly accepted'
        assert value is not False, label + ' returned false'
        events.append({'case': label, 'result': 'passed', 'value': value})

# These are the actual 17 scoped carrier anchors, not a new acceptance schema.
specs = [(1588, i, '1588-water-city-culture-P.md') for i in [33, 36, 45, 59]]
specs += [(1589, i, '1589-poem-money-rental-P.md') for i in [9, 12, 16, 22]]
specs += [(1589, 10, '1589-1591-guixu-P.md'), (1591, 27, '1589-1591-guixu-P.md')]
specs += [(1590, i, '1590-service-mutual-aid-P.md') for i in [16, 60]]
specs += [(1592, i, '1592-learning-rain-qin-P.md') for i in [24, 36, 45]]
specs += [(1592, 51, '1592-licentiate-address-P.md'), (1594, 28, '1594-mother-support-P.md')]

def p_section(text, pid):
    # All actual carrier boundaries have either a heading containing the PID,
    # or a PID-only source-lock line. Never search for a payload across a full P.
    start = re.search(r'^#{2,3} [^\n]*' + re.escape(pid) + r'[^\n]*$', text, re.M)
    if start is None:
        start = re.search(r'^`' + re.escape(pid) + r'`[^\n]*$', text, re.M)
    assert start is not None, pid
    rest = text[start.end():]
    end = re.search(r'^## ', rest, re.M)
    # Inline Guixu records use ###, so stop at any next carrier heading as well.
    next_carrier = re.search(r'^#{2,3} [^\n]*SU-\d{6}-P\d{4}[^\n]*$', rest, re.M)
    ends = [m.start() for m in [end, next_carrier] if m]
    return text[start.start():start.end() + (min(ends) if ends else len(rest))]

def extract_expected(n, ordinal, filename):
    pid = f'SU-{n:06d}-P{ordinal:04d}'
    section = p_section((P / filename).read_bytes().decode('utf-8'), pid)
    inline = re.search(r'^EN：([^\n]*)$', section, re.M)
    if inline:
        english = inline[1]
    else:
        english = re.search(r'^完整英文[^\n]*\n> ([^\n]*)$', section, re.M)[1]
    # No strip(), Unicode normalization, quote folding, or payload rewriting.
    assert H(english) in section, (pid, 'English lock not in own section')
    en_lock = re.search(r'(?:EN|完整英文)[^\n]*?(\d+) B', section)
    assert en_lock and int(en_lock[1]) == len(english.encode()), (pid, 'English length')
    note_line = re.search(r'^(?:NOTES|整必注)：([^\n]*)$', section, re.M)
    if note_line and note_line[1] != 'null（明确无注）':
        note = note_line[1]
    else:
        quoted = re.search(r'^(?:完整必注|整必注)[^\n]*\n> ([^\n]*)$', section, re.M)
        note = quoted[1] if quoted else None
    if note is not None:
        assert H(note) in section, (pid, 'note lock not in own section')
        note_lock = re.search(r'(?:整必注|完整必注|note)[^\n]*?(\d+) B', section)
        assert note_lock and int(note_lock[1]) == len(note.encode()), (pid, 'note length')
    else:
        assert ('NOTES：null（明确无注）' in section or '译注：`null`（明确无注）。' in section), pid
    return {'paragraph_id': pid, 'unit': f'SU-{n:06d}', 'ordinal': ordinal,
            'P': filename, 'en': english, 'note_state': 'mandatory' if note is not None else 'explicit-null',
            'note': note, 'en_bytes': len(english.encode()), 'en_sha256': H(english),
            'note_bytes': len(note.encode()) if note is not None else None,
            'note_sha256': H(note) if note is not None else None}

expected = [extract_expected(*s) for s in specs]
assert len(expected) == 17 and sum(e['note'] is not None for e in expected) == 8
for filename in {e['P'] for e in expected}:
    assert (P/filename).read_bytes()==(S/filename).read_bytes(), 'local copy differs from frozen domain P'
source_records={}
for n in range(1588,1596):
    for source in read_json(S/f'SU-{n:06d}-source.json'):
        source_records[source['paragraph_id']]=source
units = {}
for n in range(1588, 1596):
    uid = f'SU-{n:06d}'
    file = S / ('r2/' if n in (1589,1591) else '') / (uid + '.json')
    units[uid] = read_json(file)

def exact_check(segment, e):
    assert segment['source_paragraph_ids'] == [e['paragraph_id']], 'source anchor mismatch'
    assert segment['target_segment_id'] == e['paragraph_id'].replace('-P', '-T'), 'target anchor mismatch'
    assert segment['en'] == e['en'], 'English is not exact own-P payload'
    if e['note'] is None:
        assert 'notes' not in segment, 'explicit-null P maps to absent native notes, not empty/null'
    else:
        assert 'notes' in segment and segment['notes'] == e['note'], 'mandatory note is not exact own-P payload'
    return True

def current_check(segment,e):
    return current.check_one(segment,(P/e['P']).read_bytes().decode('utf-8'),
                             e['note'] is not None,source_records[e['paragraph_id']])

for e in expected:
    z = units[e['unit']]['segments'][e['ordinal']-1]
    record('actual exact own-P ' + e['paragraph_id'], lambda z=z, e=e: exact_check(z,e))
    bound=current_check(z,e)
    assert bound['en']==e['en'] and bound['notes']==e['note']
assert len(current.run())==17
events.append({'case':'current A945D580 checker independently extracts exact same 17 own-P fields/8 notes', 'result':'passed'})

counts = {u['source_unit_id']: u['paragraph_count'] for u in read_json(S/'source-units.json')}
raw = read_json(S / 'segment-notes.json')
required = {e['paragraph_id']: e['note'] for e in expected if e['note'] is not None}
norm = normalizer.normalize_segment_notes(raw, counts)
assert norm == required
candidate_notes = {z['source_paragraph_ids'][0]: z['notes'] for d in units.values() for z in d['segments'] if 'notes' in z}
assert candidate_notes == required
events.append({'case':'all raw and all eight current candidate notes exactly equal eight P-required notes; no extras', 'result':'passed'})

diffs = []
for n in (1589,1591):
    uid = f'SU-{n:06d}'
    old = read_json(S/(uid+'.json'))
    new = units[uid]
    old_en = [z['en'] for z in old['segments']]
    assert old_en == [z['en'] for z in new['segments']]
    reduced = copy.deepcopy(new)
    for i, (a, b) in enumerate(zip(old['segments'],new['segments'])):
        if a != b:
            assert 'notes' not in a and b['notes'] == required[a['source_paragraph_ids'][0]]
            assert {k:v for k,v in b.items() if k != 'notes'} == a
            reduced['segments'][i].pop('notes')
            diffs.append({'unit':uid,'paragraph_id':a['source_paragraph_ids'][0],'operation':'added exact original mandatory notes field'})
    assert reduced == old
assert len(diffs) == 4
events.append({'case':'r2 preserves all English and all other JSON fields in 118 paragraphs; only four note additions', 'result':'passed','changes':diffs})

# Execute only the copied assembler, with all candidate writes redirected into
# memory and existence/read-back patched for those exact snapshot paths.
captured = {}
virtual=A/'memory-only-assembly'
targets = {virtual/f'SU-{n:06d}.json' for n in range(1588,1596)}
assembly_inputs={virtual/name:(S/name).read_bytes().decode('utf-8') for name in
                 ['source-units.json','segment-notes.json']+[f'SU-{n:06d}-en.txt' for n in range(1588,1596)]}
old_exists, old_write, old_read, old_text = Path.exists, Path.write_text, Path.read_bytes,Path.read_text
def fake_exists(path):
    return False if path in targets else old_exists(path)
def fake_write(path, data, *args, **kwargs):
    assert path in targets, 'unexpected assembler write: '+str(path)
    captured[path] = data.encode('utf-8')
    return len(data)
def fake_read(path):
    return captured[path] if path in captured else old_read(path)
def fake_text(path,*args,**kwargs):
    assert path in assembly_inputs, 'unexpected assembler read: '+str(path)
    return assembly_inputs[path]
original_argv = sys.argv
sys.argv = [str(virtual/'assemble.py')] + [str(n) for n in range(1588,1596)]
try:
    code=compile((S/'assemble.py').read_bytes(),str(virtual/'assemble.py'),'exec')
    with patch.object(Path,'exists',fake_exists), patch.object(Path,'write_text',fake_write), patch.object(Path,'read_bytes',fake_read),patch.object(Path,'read_text',fake_text), contextlib.redirect_stdout(io.StringIO()):
        exec(code,{'__name__':'__main__','__file__':str(virtual/'assemble.py')})
finally:
    sys.argv = original_argv
for n in range(1588,1596):
    path = virtual/f'SU-{n:06d}.json'
    candidate = S/('r2/' if n in (1589,1591) else '')/path.name
    assert captured[path] == candidate.read_bytes(), path.name
events.append({'case':'settled copied assembler with filesystem writes disabled reproduces all eight current JSON byte-for-byte', 'result':'passed'})

# Candidate-only input fixtures: valid absence and exact bytes remain distinct.
record('absent input notes remain absent', lambda: normalizer.normalize_segment_notes({},counts) == {})
record('empty nested container remains no note', lambda: normalizer.normalize_segment_notes({'1589':{}},counts) == {})
for shape in ['flat','nested']:
    for label, value in [('empty',''),('whitespace',' \t\n'),('null',None),('integer',1)]:
        inp = {'SU-001589-P0009':value} if shape=='flat' else {'1589':{'9':value}}
        record(shape+' '+label, lambda inp=inp: normalizer.normalize_segment_notes(inp,counts), error=True)
exact = required['SU-001589-P0009']
for inp in [{'1589':{'9':exact},'SU-001589-P0009':exact}, {'SU-001589-P0009':exact,'1589':{'9':exact}}]:
    assert normalizer.normalize_segment_notes(inp,counts) == {'SU-001589-P0009':exact}
events.append({'case':'identical flat/nested duplicate preserves exact value in both orders', 'result':'passed'})
for inp in [{'1589':{'9':exact},'SU-001589-P0009':exact+' '}, {'SU-001589-P0009':exact,'1589':{'9':exact+' '}}]:
    record('conflicting flat/nested exact-byte values', lambda inp=inp:normalizer.normalize_segment_notes(inp,counts), error=True)
for inp in [{'1589':{'9':exact,'09':exact+' '}}, {'1589':{'9999':exact}}, {'SU-001596-P0001':exact}, {'typo':exact}]:
    record('bad anchor or conflicting nested alias', lambda inp=inp:normalizer.normalize_segment_notes(inp,counts), error=True)
spaced = ' '+exact+'\n'
assert normalizer.normalize_segment_notes({'1589':{'9':spaced}},counts)['SU-001589-P0009'] == spaced
events.append({'case':'nonempty leading/trailing whitespace retained, not trimmed or normalized', 'result':'passed'})

# Every mandatory anchor receives the missing/malformed/mismatched negatives.
for e in expected:
    if e['note'] is None:
        for value in [None,'',' ',exact]:
            z=copy.deepcopy(units[e['unit']]['segments'][e['ordinal']-1]);z['notes']=value
            record(e['paragraph_id']+' explicit-null gained '+repr(value), lambda z=z,e=e:exact_check(z,e),error=True)
            record('current checker '+e['paragraph_id']+' explicit-null malformed field', lambda z=z,e=e:current_check(z,e),error=True)
    else:
        for label,value in [('omitted',None),('empty',''),('whitespace',' \n'),('null',None),('mismatched',exact+' changed'),('trailing-byte',e['note']+' ')]:
            z=copy.deepcopy(units[e['unit']]['segments'][e['ordinal']-1])
            if label=='omitted':z.pop('notes')
            else:z['notes']=value
            record(e['paragraph_id']+' mandatory '+label, lambda z=z,e=e:exact_check(z,e),error=True)
            record('current checker '+e['paragraph_id']+' mandatory '+label, lambda z=z,e=e:current_check(z,e),error=True)

swap_e=next(e for e in expected if e['paragraph_id']=='SU-001589-P0009')
z=units['SU-001589']['segments'][8]
other=units['SU-001589']['segments'][15]
whole_p=(P/'1589-poem-money-rental-P.md').read_bytes().decode()
weakness=[]
for field in ['notes','en']:
    q=copy.deepcopy(z);q[field]=other[field]
    accepted=checker.check_one(q,whole_p,True)
    assert accepted
    record('own-anchor comparison rejects P16 '+field+' attached to P9',lambda q=q:exact_check(q,swap_e),error=True)
    record('current checker rejects P16 '+field+' attached to P9',lambda q=q:current_check(q,swap_e),error=True)
    weakness.append({'mutation':'P0009 '+field+' replaced with P0016 '+field, 'old_268D801F_check_accepts':True,'current_A945D580_check_rejects':True,'independent_exact_anchor_rejects':True})

source9=source_records[swap_e['paragraph_id']]
for field,value in [('paragraph_id','SU-001589-P0016'),('source_line',0),('critical_sha256','0'*64),('zh_critical','Wrong source full text')]:
    q=copy.deepcopy(source9);q[field]=value
    record('current checker rejects source-record mismatch '+field,lambda q=q:current.check_one(z,whole_p,True,q),error=True)
for field,value in [('source_paragraph_ids',['SU-001589-P0016']),('target_segment_id','SU-001589-T0016')]:
    q=copy.deepcopy(units['SU-001589']['segments'][8]);q[field]=value
    record('current checker rejects candidate-anchor mismatch '+field,lambda q=q:current_check(q,swap_e),error=True)

# Re-run the producer's settled 31 tests without permitting its report write.
producer_reports={}
def capture_report(path,data,*args,**kwargs):
    assert path==S/'note-input-regression-tests-r2-anchored.json','unexpected producer-test write'
    producer_reports[path]=data.encode('utf-8');return len(data)
with patch.object(Path,'write_text',capture_report),contextlib.redirect_stdout(io.StringIO()):
    runpy.run_path(str(S/'test_note_inputs.py'),run_name='__main__')
assert producer_reports[S/'note-input-regression-tests-r2-anchored.json']==(S/'note-input-regression-tests-r2-anchored.json').read_bytes()
assert read_json(S/'note-input-regression-tests-r2-anchored.json')['passed']==31
events.append({'case':'settled producer 31-test script independently rerun; report byte-identical; report writes intercepted', 'result':'passed'})

fresh=input_state()
assert all(x['same_sha256'] and x['same_mtime_ns'] for x in fresh), 'source version changed: do not claim settled pass'
result={'scope':'technical reading/extraction/exact mapping only; no literary acceptance or gate on SU1595',
        'exact_P_carriers':17,'mandatory_notes':8,'explicit_null_maps_to_absent':9,
        'test_summary':{'events':len(events),'positive_events':sum(e['result']=='passed' for e in events),
                        'expected_rejections':sum(e['result']=='rejected as expected' for e in events),
                        'all_met_expectation':True,'full_event_log_sha256':H(json.dumps(events,ensure_ascii=False,sort_keys=True))},
        'legacy_swap_findings_and_current_retest':weakness,
        'carrier_locks':[{k:v for k,v in e.items() if k not in ['en','note']} for e in expected],
        'remaining_narrow_checker_flaw_found':None,
        'version_transition':'Initial 268D801F checker admitted two same-P cross-object swaps. Code changed during initial audit; initial stale completion was withheld. Current A945D580 exact version independently retested.',
        'settled_inputs':{'count':len(fresh),'all_hashes_and_mtimes_unchanged_before_and_after':True,
                          'input_manifest_sha256':H((A/'input-manifest.json').read_bytes())},
        'native_note_distinction':'Native segment notes is optional string: absent and empty-string are type-valid, JSON null is not. Current nine frozen-P explicit-null decisions require absence, not an empty-string/null field. The eight mandatory payloads require exact nonempty strings; no payload normalization performed.'}
(A/'audit-results-expanded-local-only.json').write_text(json.dumps({'tests':events},ensure_ascii=False,indent=2)+'\n')
(A/'audit-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'test_count':len(events),'exact_carriers':17,'exact_notes':8,'r2_only_changes':diffs,'legacy_swap_findings_and_current_retest':weakness},indent=2))
