"""Read one chapter or the metadata of a local bilingual master as HTML."""
import html
import json
import re

if __package__:
    from .master_note_text import note_digest, note_parts
    from .translation_presentation import PresentationError, need, render_segment
else:
    from master_note_text import note_digest, note_parts
    from translation_presentation import PresentationError, need, render_segment


_TARGET = r'(?:SU-[0-9]{6}-(?:T[0-9]{4}|H)|META-EN-T[0-9]{4})'
_PARAGRAPH = r'SU-[0-9]{6}-T[0-9]{4}'
_SHA = r'[0-9a-f]{64}'
# V01–V05 disposition, reader_sources row 39: strong markers are semantic
# in this exact note. Other notes and the unchanged novel are not Markdown.
_STRONG_NOTE = ('SU-000405-T0023', '9bfb9e25454bd6d8d67c410ee43595814f045abf9c15f327ce5945fbcb1195b6')


def _parts(value):
    try:
        return note_parts(value)
    except ValueError as exc:
        raise PresentationError('invalid reader note: ' + str(exc)) from exc


def _note_html(value, origins):
    parts = _parts(value)
    if len(parts) == 1:
        text = html.escape(parts[0])
        if _STRONG_NOTE[0] in origins and note_digest(value) == _STRONG_NOTE[1]:
            return ''.join('<strong>' + piece + '</strong>' if i % 2 else piece
                           for i, piece in enumerate(text.split('**')))
        return text
    # Paragraph boundaries belong to layout; no character is added to a part.
    return ''.join('<p>' + html.escape(p) + '</p>' for p in parts)


def _matches(value, pattern):
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


def _anchor(target, sources, *, paragraph=False):
    need(_matches(target, _PARAGRAPH if paragraph else _TARGET)
         and isinstance(sources, list) and sources
         and all(isinstance(s, str) and s.strip() for s in sources)
         and len(set(sources)) == len(sources), 'invalid deferred reader-note anchor')
    return target, tuple(sources)


def _deferred_origin_before(origin, release):
    # Exact same-unit order is validated by the canonical exporter from actual
    # row sequence, not inferred from a target's printed label.
    return origin.startswith('META-') or (origin != release and origin[:9] <= release[:9])


def _deferred(row):
    """Exact origin-only refs contain no prose. Only the later paragraph carries it."""
    refs = row.get('reader_note_refs', [])
    releases = row.get('released_reader_notes', [])
    if 'reader_note_refs' in row:
        need(isinstance(refs, list) and refs, 'invalid deferred reader-note references')
    if 'released_reader_notes' in row:
        need(row.get('kind') == 'paragraph' and isinstance(releases, list) and releases,
             'invalid or misplaced released reader notes')
    if not refs and not releases:
        return refs, releases
    current, _ = _anchor(row.get('target_segment_id'), row.get('source_ids'), paragraph=bool(releases))
    seen = set()
    for ref in refs:
        fields = {'after_target_id','after_source_ids','reader_sha256'}
        need(isinstance(ref, dict) and fields <= ref.keys() <= fields | {'origin_marker','original_sha256'}
             and ('origin_marker' not in ref or ref['origin_marker'] is False)
             and ('original_sha256' not in ref or _matches(ref['original_sha256'], _SHA)),
             'invalid deferred reader-note reference fields')
        after, _ = _anchor(ref['after_target_id'], ref['after_source_ids'], paragraph=True)
        digest = ref['reader_sha256']
        need(_deferred_origin_before(current, after) and _matches(digest, _SHA) and digest not in seen,
             'invalid or duplicate deferred reader-note reference')
        seen.add(digest)
    for release in releases:
        fields = {'origins','text','reader_sha256'}
        need(isinstance(release, dict) and fields <= release.keys() <= fields | {'originals'},
             'invalid released reader-note fields')
        digest, text, origins = release['reader_sha256'], release['text'], release['origins']
        _parts(text)
        need(_matches(digest, _SHA) and note_digest(text) == digest,
             'invalid released reader-note text or hash')
        need(digest not in seen and isinstance(origins, list) and origins, 'duplicate or unanchored released reader note')
        seen.add(digest)
        targets = set()
        bound = set()
        for origin in origins:
            fields = {'target_id','source_ids'}
            need(isinstance(origin, dict) and fields <= origin.keys() <= fields | {'original_sha256'},
                 'invalid released note origin fields')
            if 'original_sha256' in origin:
                need(_matches(origin['original_sha256'], _SHA), 'invalid released original hash')
                bound.add(origin['original_sha256'])
            target, _ = _anchor(origin['target_id'], origin['source_ids'])
            need(_deferred_origin_before(target, current) and target not in targets, 'invalid or duplicate released note origin')
            targets.add(target)
        originals = release.get('originals', {})
        need(isinstance(originals, dict) and set(originals) == bound and
             bool(bound) == ('originals' in release), 'missing or unbound released originals')
        for sha, value in originals.items():
            need(isinstance(value, str) and value.strip() and '\0' not in value and note_digest(value) == sha,
                 'invalid released original bytes or hash')
    return refs, releases


def _notes(row, chapter_end=None, local_refs=None):
    need(not ('reader_note' in row and 'reader_notes' in row), 'ambiguous reader notes')
    if 'reader_notes' in row:
        values = row['reader_notes']
        need(isinstance(values, list) and values, 'invalid reader notes')
    elif 'reader_note' in row:
        values = [row['reader_note']]
    else:
        values = []
    delayed = row.get('chapter_end_reader_notes', [])
    if 'chapter_end_reader_notes' in row:
        need(chapter_end is not None and isinstance(delayed, list) and delayed,
             'invalid or misplaced chapter-end reader notes')
    seen = set()
    def note_text(value, origins):
        key = tuple(x.strip() for x in _parts(value))
        need(key not in seen and '\n\n'.join(key) not in row['en'], 'duplicate or embedded reader note')
        seen.add(key)
        return _note_html(value, origins)
    refs, releases = _deferred(row)
    if local_refs is not None and (refs or releases):
        current = _anchor(row['target_segment_id'], row['source_ids'])
        unit = current[0][:9]
        for ref in refs:
            if ref['after_target_id'][:9] == unit:
                local_refs[(current, ref['reader_sha256'])] = (
                    (ref['after_target_id'], tuple(ref['after_source_ids'])), ref.get('original_sha256'))
        for release in releases:
            for o in release['origins']:
                if o['target_id'][:9] == unit:
                    pair = (_anchor(o['target_id'], o['source_ids']), release['reader_sha256'])
                    need(local_refs.pop(pair, None) == (current, o.get('original_sha256')),
                         'missing or mismatched earlier in-chapter note reference')
    def original_links(release):
        return ''.join('<small>Read the original note: <code>--lookup-original %s --note-sha256 %s</code></small>'
                       % (html.escape(o['target_id']), release['reader_sha256'])
                       for o in release['origins'] if 'original_sha256' in o)
    released = ''.join('<aside aria-label="Released reader note">Note to ' +
                       ', '.join(html.escape(o['target_id']) for o in r['origins']) + ': ' +
                       note_text(r['text'], [o['target_id'] for o in r['origins']]) + original_links(r) +
                       '</aside>' for r in releases)
    origin = (row['target_segment_id'],)
    inline = ''.join('<aside aria-label="Reader note">' + note_text(v, origin) + '</aside>' for v in values)
    neutral = []
    for v in delayed:
        target = html.escape(row['target_segment_id'], quote=True)
        rendered = note_text(v, origin)
        digest = note_digest(v)
        note_id = 'chapter-note-' + target + '-' + digest
        chapter_end.append('<aside id="%s" aria-label="Chapter-end reader note"><a href="#%s">%s</a>: %s</aside>'
                           % (note_id, target, target, rendered))
        # No note content in the origin, tooltip or hidden disclosure layer.
        neutral.append('<small><a href="#%s">Reader note at chapter end.</a> '
                       'Optional early lookup (spoilers): <code>--lookup-note %s --note-sha256 %s</code></small>'
                       % (note_id, target, digest))
    for ref in refs:
        need(all(note_digest(v) != ref['reader_sha256'] for v in values + delayed),
             'deferred reader note is already present at origin')
        if ref.get('origin_marker') is False:
            continue
        neutral.append('<small>Reader note follows %s. Optional early lookup (spoilers): '
                       '<code>--lookup-note %s --note-sha256 %s</code></small>' %
                       (html.escape(ref['after_target_id']), html.escape(row['target_segment_id']), ref['reader_sha256']))
    return released + inline + ''.join(neutral)


def _document(title, body):
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>%s</title><style>body{max-width:44rem;margin:2rem auto;padding:0 1rem;'
            'font:1.2rem/1.6 Georgia,serif}p,aside{white-space:pre-wrap}i{font-style:italic}'
            'aside{border-left:2px solid;padding-left:1em;font-size:.9em}</style></head>'
            '<body><main>%s</main></body></html>\n' % (html.escape(title), body)).encode('utf-8')


def render_master_chapter(lines, unit):
    """Read one ordered chapter from canonical bilingual JSONL; not an acceptance check."""
    need(isinstance(unit, str) and re.fullmatch(r'SU-[0-9]{6}', unit), 'expected unit such as SU-000216')
    title = None
    heading = ''
    paragraphs = []
    chapter_end = []
    local_refs = {}
    seen = set()
    for line in lines:
        row = json.loads(line)
        need(isinstance(row, dict), 'expected a bilingual JSONL object')
        if row.get('kind') == 'chapter-heading':
            if title is not None:
                need(row.get('target_segment_id') != unit + '-H', 'duplicate chapter heading')
                break
            if row.get('target_segment_id') == unit + '-H':
                need(row.get('source_ids') == [unit] and isinstance(row.get('en'), str)
                     and row['en'].strip(), 'invalid selected chapter heading')
                title = row['en']
                heading = ('<h1 id="%s-H">%s</h1>' % (unit, render_segment(row))) + _notes(row, chapter_end, local_refs)
        elif title is not None:
            target = row.get('target_segment_id')
            need(row.get('kind') == 'paragraph' and isinstance(target, str)
                 and re.fullmatch(unit + r'-T[0-9]{4}', target), 'unexpected selected chapter row')
            need(target not in seen, 'duplicate selected paragraph')
            seen.add(target)
            need(isinstance(row.get('en'), str) and row['en'].strip(), 'missing paragraph English')
            paragraphs.append('<section><p id="%s">%s</p>%s</section>' %
                              (html.escape(target, quote=True), render_segment(row), _notes(row, chapter_end, local_refs)))
    need(title is not None, 'chapter not found: ' + unit)
    need(paragraphs, 'selected chapter contains no paragraphs')
    need(not local_refs, 'missing selected in-chapter release')
    endnotes = ('<section><h2>Chapter notes</h2>' + ''.join(chapter_end) + '</section>') if chapter_end else ''
    return _document(title, heading + '\n'.join(paragraphs) + endnotes)


def render_master_metadata(lines):
    """Canonical JSONL starts with all metadata in source order, before chapter 1."""
    items = []
    seen = set()
    for line in lines:
        row = json.loads(line)
        need(isinstance(row, dict), 'expected a bilingual JSONL object')
        if row.get('kind') == 'chapter-heading':
            break
        target = row.get('target_segment_id')
        need(row.get('kind') == 'metadata' and isinstance(target, str) and target
             and isinstance(row.get('source_ids'), list) and row['source_ids']
             and all(isinstance(s, str) and s for s in row['source_ids'])
             and isinstance(row.get('en'), str) and row['en'].strip(), 'invalid metadata row')
        need(target not in seen, 'duplicate metadata target')
        seen.add(target)
        items.append('<section><p id="%s">%s</p>%s</section>' %
                     (html.escape(target, quote=True), render_segment(row), _notes(row)))
    need(items, 'no metadata rows')
    return _document('Book metadata', '<h1>Book metadata</h1>' + '\n'.join(items))


def _lookup(lines, origin, sha, *, original):
    """Resolve only an exact reciprocal origin → release → original binding."""
    need(_matches(origin, _TARGET), 'invalid lookup origin')
    need(sha is None or _matches(sha, _SHA), 'invalid lookup note hash')
    pending = {}
    results = []
    origin_anchor = None
    for line in lines:
        row = json.loads(line)
        need(isinstance(row, dict), 'expected a bilingual JSONL object')
        target = row.get('target_segment_id')
        if target == origin:
            need(origin_anchor is None, 'duplicate lookup origin')
            origin_anchor = _anchor(target, row.get('source_ids'))
            refs, _ = _deferred(row)
            need(not original or sha is not None or sum('original_sha256' in r for r in refs) <= 1,
                 'several notes on this origin: specify --note-sha256')
            pending = {r['reader_sha256']: (_anchor(r['after_target_id'], r['after_source_ids'], paragraph=True),
                                            r.get('original_sha256'))
                       for r in refs if (sha is None or r['reader_sha256'] == sha)
                       and (not original or 'original_sha256' in r)}
            chapter_notes = row.get('chapter_end_reader_notes', [])
            if not original and chapter_notes:
                need(row.get('kind') in ('paragraph', 'chapter-heading') and origin.startswith('SU-'),
                     'invalid chapter-end lookup origin')
                # Reuse the reader's complete shape, duplicate and embedded checks.
                _notes(row, [], {})
                for value in chapter_notes:
                    if sha is None or note_digest(value) == sha:
                        results.append('<aside>Note to %s (normally at chapter end): %s</aside>' %
                                       (html.escape(origin), _note_html(value, (origin,))))
            need(pending or results, 'no matching deferred note on this origin')
        elif pending:
            due = [d for d, ((after, _), _) in pending.items() if after == target]
            if not due:
                continue
            anchor = _anchor(target, row.get('source_ids'), paragraph=True)
            _, releases = _deferred(row)
            by_hash = {r['reader_sha256']:r for r in releases}
            for digest in due:
                expected, bound = pending[digest]
                need(anchor == expected, 'lookup release source mismatch')
                release = by_hash.get(digest)
                matched = next((o for o in release['origins'] if _anchor(o['target_id'], o['source_ids']) == origin_anchor),
                               None) if release is not None else None
                need(matched is not None and matched.get('original_sha256') == bound,
                     'missing or mismatched lookup release')
                results.append(release['originals'][bound].encode('utf-8') if original else
                               '<aside>Note to %s (normally after %s): %s</aside>' %
                               (html.escape(origin), html.escape(target), _note_html(release['text'], (origin,))))
                del pending[digest]
            if not pending:
                break
    need(origin_anchor is not None and not pending, 'lookup origin or later release not found')
    return results


def lookup_master_original(lines, origin, sha=None):
    """Return exactly the selected original UTF-8 bytes, not a rendered page."""
    result, = _lookup(lines, origin, sha, original=True)
    return result


def lookup_master_note(lines, origin, sha=None):
    """Explicit spoiler lookup; only the default reader text is rendered."""
    results = _lookup(lines, origin, sha, original=False)
    title = 'Deliberate reader-note lookup (spoilers)'
    return _document(title, '<h1>' + title + '</h1>' + ''.join(results))


if __name__ == '__main__':
    import argparse
    import sys
    from pathlib import Path

    parser = argparse.ArgumentParser(description='Read one chapter or the metadata of a local bilingual master as HTML; does not publish or approve it.')
    parser.add_argument('bilingual_jsonl', type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--unit', help='source unit, e.g. SU-000216')
    mode.add_argument('--metadata', action='store_true', help='book/volume metadata in canonical order')
    mode.add_argument('--lookup-note', metavar='ORIGIN_TARGET_ID', help='deliberately reveal deferred notes at their original anchor (spoilers)')
    mode.add_argument('--lookup-original', metavar='ORIGIN_TARGET_ID', help='read the exact original UTF-8 bytes linked to one deferred note')
    parser.add_argument('--note-sha256', help='limit explicit lookup to one default reader-note digest')
    parser.add_argument('--output', type=Path, help='new local file (default: UTF-8 stdout; HTML except when reading an original)')
    args = parser.parse_args()
    try:
        need(args.note_sha256 is None or args.lookup_note is not None or args.lookup_original is not None,
             '--note-sha256 requires --lookup-note or --lookup-original')
        with args.bilingual_jsonl.open(encoding='utf-8') as source:
            if args.lookup_note is not None:
                chapter = lookup_master_note(source, args.lookup_note, args.note_sha256)
            elif args.lookup_original is not None:
                chapter = lookup_master_original(source, args.lookup_original, args.note_sha256)
            else:
                chapter = render_master_metadata(source) if args.metadata else render_master_chapter(source, args.unit)
        if args.output is None:
            sys.stdout.buffer.write(chapter)
        else:
            with args.output.open('xb') as destination:
                destination.write(chapter)
    except (OSError, UnicodeError, ValueError) as exc:
        parser.exit(1, f'{parser.prog}: {exc}\n')
