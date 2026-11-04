"""Independent C3 read-only local renderer fixture; no stage/master commands."""
from __future__ import annotations
import ast
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace
from typing import Any
import jsonschema

WORK = Path(__file__).resolve().parent.parent
ROOT = WORK / 'immortal-defiance-translation'
OUT = Path(__file__).resolve().parent
DOMAIN = ROOT / 'data/editorial/m5/local-20261102/v13-2072-2079/recovery-SU2073-2074'
H = lambda data: hashlib.sha256(data).hexdigest().upper()
read = lambda path: json.loads(path.read_text(encoding='utf-8'))
p3path = DOMAIN / '2074-P3/SU-002074.candidate.json'
p4path = WORK / 'm5-redo-su2074-p4/SU-002074.candidate.json'
p3, p4 = read(p3path), read(p4path)
assert H(p3path.read_bytes()) == '025977330DB517DBC051232332566D43101C24DEE5E4A6F88B290E5E5AE828D6'
assert H(p4path.read_bytes()) == '68BF00CEC57338CD9CCFFE77226DD2049A3F205F7889132A87E5A94DA60D2C4A'

def differences(a, b, p=''):
    if type(a) is not type(b): return [p]
    if isinstance(a, dict):
        if a.keys() != b.keys(): return [p]
        return [q for k in a for q in differences(a[k], b[k], p+'/'+k)]
    if isinstance(a, list):
        if len(a) != len(b): return [p]
        return [q for i,(x,y) in enumerate(zip(a,b)) for q in differences(x,y,p+'/'+str(i))]
    return [] if a == b else [p]
changed = differences(p3,p4)
assert changed == ['/notes','/segments/0/en','/segments/0/notes']
note_raw = (WORK/'m5-redo-su2074-p4/reader-note.txt').read_bytes()
assert note_raw == (DOMAIN/'2074-P3/reader-note.txt').read_bytes()
note = note_raw.decode('utf-8').strip()
assert p4['segments'][0]['en'] == p3['segments'][0]['en'] + '\n\nSource note\n' + note
assert p3['segments'][1:] == p4['segments'][1:]
assert p4['segments'][51] == p3['segments'][51]
jsonschema.Draft202012Validator(read(ROOT/'schemas/translation-unit.schema.json')).validate(p4)

# Select exact current retained source objects; no new Chinese witness or patch.
unitpath=ROOT/'data/source/history/source-units-8E0A7047DCB2.jsonl'
paragraphpath=ROOT/'data/source/history/paragraphs-BFB1F7BD9B4C.jsonl'
unit=next(json.loads(line) for line in unitpath.open(encoding='utf-8') if json.loads(line)['source_unit_id']=='SU-002074')
paras=[json.loads(line) for line in paragraphpath.open(encoding='utf-8') if json.loads(line)['source_unit_id']=='SU-002074']
old=read(WORK/'recovered-wip/recovery-candidates/workspace/v13-2072-2079-resumed/SU-002074-source.json')
assert unit == old['unit'] and paras == old['paragraphs']
assert len(paras)==len(p4['segments'])==54
assert unit['critical_sha256']==p4['source_critical_sha256']
assert H(('\n'.join([unit['heading_critical']]+[p['zh_critical'] for p in paras])).encode())==unit['critical_sha256']
for i,(p,s) in enumerate(zip(paras,p4['segments']),1):
    assert s['target_segment_id']==f'SU-002074-T{i:04d}'
    assert s['source_paragraph_ids']==[p['paragraph_id']]
    assert H(p['zh_critical'].encode())==p['critical_sha256']
    assert not p['patch_ids'] and s['en'].strip()
assert not unit['patch_ids']

# Execute the exact original AST bodies and original metadata builder. Only
# load_json is a memory-backed input adapter; no repository module is imported.
scriptpath=ROOT/'scripts/novel_pipeline.py'
script=scriptpath.read_text(encoding='utf-8')
names={'build_expected_master_artifacts','build_metadata_source','sha256_bytes','sha256_text'}
tree=ast.parse(script)
funcs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
assert {n.name for n in funcs}==names
fixture_metadata=read(ROOT/'translation/en/metadata.json')
fixture_metadata['segments']=[s for s in fixture_metadata['segments'] if s['source_ids']==['V13-H']]
assert len(fixture_metadata['segments'])==1
heading='第十三卷 灯火阑珊'
lines=(ROOT/'data/source/history/zh-critical-B180D6461297.txt').read_text(encoding='utf-8').splitlines()
idx=lines.index(heading)
volume=SimpleNamespace(volume_id='V13', source_line=idx+1, heading_critical=heading)
corpus=SimpleNamespace(units=[SimpleNamespace(**unit)], paragraphs=[SimpleNamespace(**p) for p in paras], volumes=[volume], paratext_paragraphs=[])
active=p3
meta_path=Path('/memory-fixture/metadata.json')
unit_dir=Path('/memory-fixture/units')
def memory_load(path):
    if path==meta_path: return fixture_metadata
    assert path==unit_dir/'SU-002074.json'
    return active
namespace=dict(json=json,hashlib=hashlib,defaultdict=defaultdict,Any=Any,PipelineError=RuntimeError,
    METADATA_TRANSLATION_PATH=meta_path, TRANSLATION_DIR=unit_dir,load_json=memory_load)
module=ast.Module(body=[ast.ImportFrom(module='__future__',names=[ast.alias(name='annotations')],level=0)]+funcs,type_ignores=[])
exec(compile(ast.fix_missing_locations(module),str(scriptpath),'exec'),namespace)
results={}
for label,candidate,path in [('P3',p3,p3path),('P4',p4,p4path)]:
    active=candidate
    rendered=namespace['build_expected_master_artifacts'](corpus,critical_sha256=unit['critical_sha256'],translation_snapshot=H(path.read_bytes()))
    en=rendered['build/master/immortal-defiance.en.txt']
    bi=rendered['build/master/immortal-defiance.bilingual.jsonl']
    rows=[json.loads(line) for line in bi.decode().splitlines()]
    parows=[r for r in rows if r['kind']=='paragraph']
    assert len(parows)==54
    assert all(r['en']==s['en'] and r['source_ids']==s['source_paragraph_ids'] for r,s in zip(parows,candidate['segments']))
    expected_note_count=0 if label=='P3' else 1
    assert en.decode().count(note)==expected_note_count
    assert en.decode().count('¹')==1
    assert parows[0]['en'].count(note)==expected_note_count
    assert 'UNRESOLVED SOURCE RETAINED' not in en.decode()
    assert en.decode().count('Source note')==expected_note_count
    results[label]=dict(candidate_sha256=H(path.read_bytes()),english_sha256=H(en),bilingual_sha256=H(bi),
        english_exact_note_count=en.decode().count(note),english_marker_count=en.decode().count('¹'),
        bilingual_P1_exact_note_count=parows[0]['en'].count(note),bilingual_P1_marker_count=parows[0]['en'].count('¹'),
        paragraph_record_count=len(parows),all_exported_en_equal_candidate=True,management_notes_not_emitted=True)
    if label=='P4':
        assert en==(WORK/'m5-redo-su2074-p4/export-probe.en.txt').read_bytes()
        assert bi==(WORK/'m5-redo-su2074-p4/export-probe.bilingual.jsonl').read_bytes()
        # Only a short opening evidence exhibit, not a master/full-chapter clone.
        (OUT/'renderer-opening-C3.txt').write_text('\n\n'.join([r['en'] for r in parows[:4]])+'\n',encoding='utf-8')
reader= (WORK/'m5-redo-su2074-p4/reader-text.txt').read_text(encoding='utf-8')
assert reader==p4['chapter_title_en']+'\n\n'+'\n\n'.join(s['en'] for s in p4['segments'])+'\n'
assert reader.count(note)==reader.count('¹')==1
inputs={str(p.relative_to(WORK)): H(p.read_bytes()) for p in [p3path,p4path,
    WORK/'m5-redo-su2074-p4/producer-evidence.md',WORK/'m5-redo-su2074-p4/reader-note.txt',
    WORK/'m5-redo-su2074-p4/reader-text.txt',WORK/'m5-redo-su2074-p4/export-probe-report.json',
    DOMAIN/'2074-C/counter-review.md',DOMAIN/'2074-C/counter-review-C2.md',DOMAIN/'2074-A/adjudication.md',scriptpath]}
report=dict(counter_reviewer_task_id='/root/review_unit_2074',scope='C3 only: P4 exact delta, note placement, bounded meaning, actual renderer visibility',
    status='temporary conditional counter-review; no acceptance or source hold release',inputs=inputs,
    changed_json_pointers=changed,P3_narrative_and_note_exactly_retained=True,other_53_segments_identical=True,
    P0052_identical=True,schema_valid=True,ordered_source_coverage='54/54',source_unit_hash=unit['critical_sha256'],
    source_objects_equal_prior_review=True,source_hashes_recomputed=True,reader_text_equals_title_and_en_fields=True,
    probe=dict(method='unchanged renderer and metadata-builder AST functions, memory-only source/target fixture, no module import',
        functions=[{'name':f.name,'line_start':f.lineno,'line_end':f.end_lineno} for f in funcs],
        result_bytes_match_producer_probe=True,results=results,
        limits='One-unit visibility only, not full-book QA, formal artifact production, stage validation, or M6/M7. No command_master/run_build, output installation, or source edit.'),
    boundaries=['No official repository edits','Other 53 segments not literarily rereviewed','Formal source hold remains','Independent A must decide exact new placement'],
    literary_rereading_scope='New P4 producer evidence entire; prior A entire; C2 entire; P1-P4 bilingual and actual opening output continuously; reader note and management note; remaining literary conclusions inherited from unchanged C/C2 bytes')
(OUT/'verification-C3.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
