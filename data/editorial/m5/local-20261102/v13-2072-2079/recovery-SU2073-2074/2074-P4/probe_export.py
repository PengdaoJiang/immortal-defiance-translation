"""Read-only one-unit fixture for the existing render function, not M7 production."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
from unittest.mock import patch
import json, hashlib, tempfile
WORK = Path(__file__).resolve().parent.parent
ROOT = WORK / 'immortal-defiance-translation'
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'scripts'))
import novel_pipeline as pipeline
H = lambda raw: hashlib.sha256(raw).hexdigest().upper()
source = json.loads((WORK / 'recovered-wip/recovery-candidates/workspace/v13-2072-2079-resumed/SU-002074-source.json').read_text())
unit = pipeline.SourceUnit(**source['unit'])
paragraphs = [pipeline.Paragraph(**row) for row in source['paragraphs']]
critical_lines = (ROOT / 'data/source/history/zh-critical-B180D6461297.txt').read_text().splitlines()
volume_index, volume_heading = next((i, s) for i, s in enumerate(critical_lines) if s == '第十三卷 灯火阑珊')
volume = pipeline.Volume(volume_id='V13', ordinal=13, declared_number=13, title_zh=unit.volume_title_zh,
    heading_critical=volume_heading, heading_diplomatic=volume_heading,
    source_line=volume_index + 1, record_index=volume_index, unit_count=1)
# One actual source unit and one volume-heading metadata item, expressly a fixture.
corpus = pipeline.Corpus(volumes=[volume], units=[unit], paragraphs=paragraphs, paratext_paragraphs=[], coverage={})
metadata = json.loads((ROOT / 'translation/en/metadata.json').read_text())
metadata['segments'] = [row for row in metadata['segments'] if row['source_ids'] == ['V13-H']]
assert len(metadata['segments']) == 1
note = (OUT / 'reader-note.txt').read_text().strip()
results = {}
with tempfile.TemporaryDirectory(prefix='render-probe-', dir=OUT) as tmp:
    temp = Path(tmp)
    units = temp / 'units'
    units.mkdir()
    metadata_path = temp / 'metadata.json'
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n')
    for label, candidate in [('P3', WORK / 'm5-redo-su2074-p3/SU-002074.candidate.json'), ('P4', OUT / 'SU-002074.candidate.json')]:
        raw = candidate.read_bytes()
        document = json.loads(raw)
        (units / 'SU-002074.json').write_bytes(raw)
        # Only file locations are redirected. Rendering code and metadata source builder are unchanged.
        with patch.object(pipeline, 'TRANSLATION_DIR', units), patch.object(pipeline, 'METADATA_TRANSLATION_PATH', metadata_path):
            rendered = pipeline.build_expected_master_artifacts(corpus,
                critical_sha256=unit.critical_sha256, translation_snapshot=H(raw))
        english = rendered['build/master/immortal-defiance.en.txt']
        bilingual = rendered['build/master/immortal-defiance.bilingual.jsonl']
        rows = [json.loads(line) for line in bilingual.decode().splitlines()]
        p1 = next(row for row in rows if row.get('source_ids') == ['SU-002074-P0001'])
        text = english.decode()
        results[label] = {
            'candidate_sha256': H(raw),
            'english_sha256': H(english),
            'bilingual_sha256': H(bilingual),
            'exact_reader_note_occurrences_in_english': text.count(note),
            'marker_occurrences_in_english': text.count('¹'),
            'exact_note_in_bilingual_P0001_en': note in p1['en'],
            'bilingual_P0001_en_equals_candidate': p1['en'] == document['segments'][0]['en'],
            'paragraph_records': sum(row['kind'] == 'paragraph' for row in rows),
        }
        if label == 'P4':
            assert text.count(note) == 1 and text.count('¹') == 1
            assert '\n\nSource note\n' + note in text
            assert note in p1['en'] and p1['en'] == document['segments'][0]['en']
            assert len([row for row in rows if row['kind'] == 'paragraph']) == 54
            for seg in document['segments'][1:]:
                row = next(row for row in rows if row.get('target_segment_id') == seg['target_segment_id'])
                assert row['en'] == seg['en']
            (OUT / 'export-probe.en.txt').write_bytes(english)
            (OUT / 'export-probe.bilingual.jsonl').write_bytes(bilingual)
assert results['P3']['exact_reader_note_occurrences_in_english'] == 0
assert not results['P3']['exact_note_in_bilingual_P0001_en']
report = {
    'probe': 'actual build_expected_master_artifacts function; one-unit source/metadata fixture',
    'pipeline_script_sha256': H((ROOT / 'scripts/novel_pipeline.py').read_bytes()),
    'source_unit_id': unit.source_unit_id,
    'source_unit_hash': unit.critical_sha256,
    'input_locations_only_redirected_in_process': True,
    'render_function_or_schema_modified': False,
    'command_master_or_run_build_called': False,
    'official_build_master_written': False,
    'stage_or_acceptance_changed': False,
    'scope_limit': 'Tests exact note visibility in both existing outputs for SU2074, not full-book QA or M6/M7 execution.',
    'results': results,
}
(OUT / 'export-probe-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps(report, ensure_ascii=False, indent=2))
