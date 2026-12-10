from common import *

NOTE_FOOTER = ('Original notes (optional): From the project folder, run python scripts/read_master_chapter.py '
               'translation/en/master/immortal-defiance.bilingual.jsonl --lookup-original TARGET_ID. '
               'Replace TARGET_ID with the reference after Original:, including --note-sha256 if shown.')

class BookAdapter:
    identity = 'immortal-defiance-current-export-v1'
    dependency_fields = ('reader_note_refs', 'released_reader_notes')
    english_ignored_fields = ('zh_critical', 'source_correction_metadata')
    inherits_frozen_original = False

    def __init__(self, repo):
        self.repo = Path(repo)
        sys.path.insert(0, str(self.repo / 'scripts'))
        import read_master_chapter as reader
        from master_note_text import note_parts
        from translation_presentation import validate_presentation
        self.reader = reader
        self.parts = note_parts
        self.validate_presentation = validate_presentation

    def graph(self, rows, validate_ids=None):
        edges = {}
        by = {r['target_segment_id']: r for r in rows}
        for r in rows:
            i = r['target_segment_id']
            if validate_ids is None or i in validate_ids:
                if 'presentation' in r:
                    self.validate_presentation(r['en'], r['presentation'])
                self.reader._deferred(r)
            for ref in r.get('reader_note_refs', []):
                j = ref['after_target_id']
                if j not in by or by[j]['source_ids'] != ref['after_source_ids']:
                    raise Conflict('note release missing or source drift')
                candidates = [v for v in by[j].get('released_reader_notes', []) if v['reader_sha256'] == ref['reader_sha256']]
                if len(candidates) != 1 or not any((o['target_id'] == i and o['source_ids'] == r['source_ids'] for o in candidates[0]['origins'])):
                    raise Conflict('nonreciprocal note reference')
                edges.setdefault(i, []).append(j)
                edges.setdefault(j, []).append(i)
        for release_row in rows:
            j = release_row['target_segment_id']
            for release in release_row.get('released_reader_notes', []):
                for origin in release['origins']:
                    i = origin['target_id']
                    if i not in by or by[i]['source_ids'] != origin['source_ids']:
                        raise Conflict('released note origin absent or source drift')
                    refs = [r for r in by[i].get('reader_note_refs', []) if r['reader_sha256'] == release['reader_sha256'] and r['after_target_id'] == j and (r['after_source_ids'] == release_row['source_ids'])]
                    if len(refs) != 1 or refs[0].get('original_sha256') != origin.get('original_sha256'):
                        raise Conflict('released note missing reciprocal origin reference')
                    edges.setdefault(i, []).append(j)
                    edges.setdefault(j, []).append(i)
        return {k: sorted(set(v)) for k, v in edges.items()}

    def plain(self, rows, volumes):
        meta = [r for r in rows if r['kind'] == 'metadata']
        body = [r for r in rows if r['kind'] != 'metadata']
        byid = {r['target_segment_id']: r for r in rows}
        blocks = []
        end = []
        lastvol = None
        used_original = False

        def adjacent(r):
            nonlocal used_original
            for release in r.get('released_reader_notes', []):
                block = 'Reader note (' + ', '.join((o['target_id'] for o in release['origins'])) + '): ' + '\n\n'.join(self.parts(release['text']))
                for o in release['origins']:
                    if 'original_sha256' in o:
                        used_original = True
                        i = o['target_id']
                        many = sum(('original_sha256' in x for x in byid[i].get('reader_note_refs', []))) > 1
                        block += '\n[Original: ' + i + (' --note-sha256 ' + release['reader_sha256'] if many else '') + ']'
                blocks.append(block)
            for n in r.get('reader_notes', [r['reader_note']] if 'reader_note' in r else []):
                blocks.append('Reader note: ' + '\n\n'.join(self.parts(n)))
            for ref in r.get('reader_note_refs', []):
                if ref.get('origin_marker', True):
                    blocks.append('[Reader note after ' + ref['after_target_id'] + '.]')

        def emit(r):
            blocks.append(r['en'].strip())
            adjacent(r)
        for r in meta:
            if not any((x.startswith('V') and x.endswith('-H') for x in r['source_ids'])):
                emit(r)
        for r in body:
            if r['kind'] == 'chapter-heading':
                blocks.extend(end)
                end = []
                vol = volumes[r['target_segment_id'][:9]]
                if vol != lastvol:
                    m = next((m for m in meta if vol + '-H' in m['source_ids']))
                    emit(m)
                    lastvol = vol
            emit(r)
            for n in r.get('chapter_end_reader_notes', []):
                end.append('Chapter-end note (' + r['target_segment_id'] + '): ' + '\n\n'.join(self.parts(n)))
        blocks.extend(end)
        if used_original:
            blocks.append(NOTE_FOOTER)
        return ('\n\n'.join(blocks) + '\n').encode()

    def validate_affected_views(self, rows, closure):
        units = {i[:9] for i in closure if i.startswith('SU-')}
        chapters = {u: [] for u in units}
        for r in rows.values():
            u = r['target_segment_id'][:9]
            if u in chapters:
                chapters[u].append(r)
        for unit, chapter in chapters.items():
            self.reader.render_master_chapter((enc(r) for r in chapter), unit)
        if any((i.startswith('META-') for i in closure)):
            self.reader.render_master_metadata((enc(r) for r in rows.values()))

    def load_project(self):
        raw = (self.repo / 'translation/en/master/immortal-defiance.bilingual.jsonl').read_bytes()
        rows = [json.loads(x) for x in raw.splitlines()]
        terms = {name: (self.repo / 'data/termbase' / name).read_bytes() for name in ('entities.tsv', 'terms.tsv', 'aliases.tsv')}
        volumes = {r['source_unit_id']: r['volume_id'] for r in tsv_rows((self.repo / 'data/alignment/status.tsv').read_bytes())}
        current_plain = (self.repo / 'translation/en/master/immortal-defiance.en.txt').read_bytes()
        return (raw, rows, terms, volumes, current_plain)

    def chapter(self, rows, unit):
        return self.reader.render_master_chapter((enc(r) for r in rows.values()), unit)

    def note_lookup(self, rows, origin, original=False):
        lines = (enc(r) for r in rows.values())
        return self.reader.lookup_master_original(lines, origin) if original else self.reader.lookup_master_note(lines, origin)
