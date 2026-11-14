"""Mechanical reader checks. These do not certify M7 or edit an approved target."""
import json
import hashlib
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from scripts.translation_presentation import PresentationError
from scripts.read_master_chapter import lookup_master_note, lookup_master_original, render_master_chapter, render_master_metadata


ROOT = Path(__file__).resolve().parents[1]


def heading(unit, title):
    return {'kind': 'chapter-heading', 'target_segment_id': unit + '-H',
            'source_ids': [unit], 'en': title}


def paragraph(unit, n, en, **extras):
    return {'kind': 'paragraph', 'target_segment_id': f'{unit}-T{n:04}',
            'source_ids': [f'{unit}-P{n:04}'], 'en': en, **extras}


def lines(rows):
    return (json.dumps(row, ensure_ascii=False) + '\n' for row in rows)


class ReaderText(HTMLParser):
    """Recover visible text and italic ranges from the actual chapter HTML."""
    def __init__(self):
        super().__init__()
        self.fields = []
        self.italics = []
        self.field = None
        self.pos = 0
        self.italic_start = None

    def handle_starttag(self, tag, attrs):
        if tag in {'p', 'aside', 'h1'}:
            self.field = tag
            self.pos = 0
            self.fields.append([tag, ''])
        if tag == 'i':
            self.italic_start = self.pos

    def handle_data(self, data):
        if self.field:
            self.fields[-1][1] += data
            self.pos += len(data)

    def handle_endtag(self, tag):
        if tag == 'i':
            self.italics.append((len(self.fields) - 1, self.italic_start, self.pos))
            self.italic_start = None
        if tag == self.field:
            self.field = None


class ChapterPresentationTests(unittest.TestCase):
    def original_rows(self, same_chapter=False):
        early, late, origin, at, rows, digest = self.delayed_rows(same_chapter)
        release = at['released_reader_notes'][0]
        release['originals'] = {}
        bound = {}
        for row, marker, text in ((origin, False, ' 精确原文 A<&>。\r\n末行  '),
                                  (rows[0], True, '原注 B—not A.')):
            sha = hashlib.sha256(text.encode()).hexdigest()
            tid = row['target_segment_id']
            bound[tid] = text
            row['reader_note_refs'][0]['original_sha256'] = sha
            if not marker:
                row['reader_note_refs'][0]['origin_marker'] = False
            next(o for o in release['origins'] if o['target_id'] == tid)['original_sha256'] = sha
            release['originals'][sha] = text
        return early, late, origin, at, rows, digest, bound

    def test_original_only_on_request_and_exact_across_shared_default_text(self):
        early, late, origin, _, rows, digest, bound = self.original_rows()
        early_page = render_master_chapter(lines(rows), early).decode()
        late_page = render_master_chapter(lines(rows), late).decode()
        self.assertNotIn('--lookup-original', early_page)
        self.assertNotIn('--lookup-note ' + origin['target_segment_id'], early_page)
        self.assertEqual(late_page.count('<aside'),1)
        for tid, original in bound.items():
            self.assertIn(f'--lookup-original {tid} --note-sha256 {digest}', late_page)
            self.assertEqual(lookup_master_original(lines(rows),tid),original.encode())
            self.assertEqual(lookup_master_original(lines(rows),tid,digest),original.encode())
            for page in (early_page,late_page, lookup_master_note(lines(rows),tid,digest).decode()):
                self.assertNotIn(original.strip()[:5],page)
        for tid, sha in ((origin['target_segment_id'], 'f'*64), (late+'-T0022',digest)):
            with self.assertRaises(PresentationError):
                lookup_master_original(lines(rows),tid,sha)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'bilingual.jsonl'
            path.write_text(''.join(lines(rows)), encoding='utf-8')
            tid = origin['target_segment_id']
            cmd = [sys.executable, '-B', str(ROOT/'scripts/read_master_chapter.py'), str(path),
                   '--lookup-original', tid, '--note-sha256', digest]
            exact = bound[tid].encode()
            self.assertEqual(subprocess.run(cmd, capture_output=True, check=True).stdout, exact)
            output = path.with_suffix('.txt')
            subprocess.run(cmd + ['--output',str(output)], capture_output=True, check=True)
            self.assertEqual(output.read_bytes(), exact)
            self.assertNotEqual(subprocess.run(cmd + ['--output',str(output)], capture_output=True).returncode,0)

    def test_original_verifies_full_binding_and_rejects_unbound_or_ambiguous(self):
        _, _, origin, _, rows, digest = self.delayed_rows()
        with self.assertRaises(PresentationError):
            lookup_master_original(lines(rows),origin['target_segment_id'],digest)
        early, _, origin, at, rows, digest, _ = self.original_rows(True)
        tid = origin['target_segment_id']
        ref = origin['reader_note_refs'][0]
        release = at['released_reader_notes'][0]
        original = ref['original_sha256']
        foreign = rows[0]['reader_note_refs'][0]['original_sha256']
        # Both originals are valid bytes for this common default. Exact original binding
        # must match at both ends, not merely occur somewhere in the same release.
        ref['original_sha256'] = foreign
        for read in (lambda:lookup_master_original(lines(rows),tid,digest),
                     lambda:lookup_master_note(lines(rows),tid,digest),
                     lambda:render_master_chapter(lines(rows),early)):
            with self.assertRaises(PresentationError):
                read()
        ref['original_sha256'] = original
        exact = release['originals']
        for bad in (None, {}, {original:exact[original]}, {**exact,'0'*64:'Extra'},
                    {**exact,original:exact[original].strip()}, {**exact, original: ['one','two']}):
            release['originals'] = bad
            with self.assertRaises(PresentationError):
                lookup_master_original(lines(rows),tid,digest)
        release['originals'] = exact
        second = 'Second default text.'
        second_sha = hashlib.sha256(second.encode()).hexdigest()
        extra = dict(ref,reader_sha256=second_sha)
        origin['reader_note_refs'].append(extra)
        at['released_reader_notes'].append({'reader_sha256':second_sha, 'text':second,
            'origins':[{'target_id':tid,'source_ids':origin['source_ids'],'original_sha256':original}],
            'originals':{original:exact[original]}})
        with self.assertRaisesRegex(PresentationError,'specify --note-sha256'):
            lookup_master_original(lines(rows),tid)
        self.assertEqual(lookup_master_original(lines(rows),tid,second_sha),exact[original].encode())
        del extra['original_sha256']
        second_release = at['released_reader_notes'][1]
        del second_release['originals'], second_release['origins'][0]['original_sha256']
        self.assertEqual(lookup_master_original(lines(rows),tid),exact[original].encode())
        with self.assertRaises(PresentationError):
            lookup_master_original(lines(rows),tid,second_sha)

    def test_silent_indexed_note_preserves_ordered_parts_without_origin_markup(self):
        early, late, origin, at, rows, _ = self.delayed_rows()
        parts = ['Exact <b>evidence</b> & no added stop', '精确的书面说明']
        value = {'paragraphs':parts}
        digest = hashlib.sha256(json.dumps(parts,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
        for earlier in rows[:2]:
            earlier['reader_note_refs'][0].update(reader_sha256=digest, origin_marker=False)
        at['released_reader_notes'][0].update(reader_sha256=digest, text=value)
        early_html = render_master_chapter(lines(rows), early).decode()
        expected = render_master_chapter(lines([{k:v for k,v in r.items() if k != 'reader_note_refs'}
                                                for r in rows[:2]]), early).decode()
        self.assertEqual(early_html, expected)  # not even a neutral mark or hidden spoiler
        for page in (render_master_chapter(lines(rows), late).decode(),
                     lookup_master_note(lines(rows), origin['target_segment_id']).decode()):
            self.assertEqual(page.count('<aside'), 1)
            self.assertIn('<p>Exact &lt;b&gt;evidence&lt;/b&gt; &amp; no added stop</p><p>精确的书面说明</p>', page)
            self.assertIn(origin['target_segment_id'],page)
        for wrong in (0, None, 'false', True):
            rows[0]['reader_note_refs'][0]['origin_marker'] = wrong
            with self.subTest(wrong=wrong), self.assertRaisesRegex(PresentationError, 'reference fields'):
                render_master_chapter(lines(rows), early)
        rows[0]['reader_note_refs'][0]['origin_marker'] = False
        for invalid in ({'paragraphs':list(reversed(parts))}, {'paragraphs':parts[:1]},
                        {'paragraphs':[None, 'note']}, {'paragraphs':parts, 'separator':'invented'}):
            at['released_reader_notes'][0]['text'] = invalid
            with self.subTest(invalid=invalid), self.assertRaises(PresentationError):
                lookup_master_note(lines(rows),origin['target_segment_id'])

    def test_local_composite_notes_are_one_aside_with_separate_paragraphs(self):
        unit = 'SU-000574'
        note = {'paragraphs':['One', 'Two', 'Three & four']}
        body = '<p>One</p><p>Two</p><p>Three &amp; four</p>'
        for fields in ({'reader_note':note}, {'reader_notes':[note]},
                       {'chapter_end_reader_notes':[note]}):
            rows = [heading(unit,'A title'),paragraph(unit,52,'Current prose.', **fields)]
            page = render_master_chapter(lines(rows),unit).decode()
            self.assertEqual(page.count('<aside'),1)
            self.assertEqual(page.count(body),1)

    def test_405p23_exact_approved_note_strong_markup_without_changing_prose(self):
        base = ROOT / 'data/editorial/m7/reader-notes/v01-v05'
        a = json.loads((base / 'adjudication/job-01/disposition.json').read_bytes())
        source = json.loads((ROOT / a['selection']['path']).read_bytes())['visible'][39]
        start, end = a['reader_sources']['domain_english_utf8_ranges_by_visible_index']['39']
        note = (ROOT / source['source']['path']).read_bytes()[start:end].decode('utf-8')
        self.assertEqual(len(note.encode()), 809)
        self.assertEqual(hashlib.sha256(note.encode()).hexdigest(), source['reader_sha256'])
        doc = json.loads((ROOT / source['unit']).read_bytes())
        unit = 'SU-000405'
        p23 = doc['segments'][22]
        p30 = doc['segments'][29]
        ref = {'after_target_id':p30['target_segment_id'], 'after_source_ids':p30['source_paragraph_ids'],
               'reader_sha256':source['reader_sha256']}
        release = {'origins':[{'target_id':p23['target_segment_id'], 'source_ids':p23['source_paragraph_ids']}],
                   'reader_sha256':source['reader_sha256'], 'text':note}
        rows = [heading(unit, 'Title'), paragraph(unit,23,p23['en'],reader_note_refs=[ref]),
                paragraph(unit,30,p30['en'],released_reader_notes=[release])]
        for page in (render_master_chapter(lines(rows),unit).decode(),
                     lookup_master_note(lines(rows),p23['target_segment_id']).decode()):
            self.assertEqual(page.count('<strong>'),5)
            for marked in ('上亿魂幡','魂幡','魂魄','那些魂魄','十二个主魂'):
                self.assertIn('<strong>' + marked + '</strong>',page)
            self.assertNotIn('**',page)
        view = ReaderText()
        view.feed(render_master_chapter(lines(rows),unit).decode())
        self.assertEqual(view.fields[1:3],[['p',p23['en']], ['p',p30['en']]])
        self.assertEqual(view.fields[-1][1], 'Note to ' + p23['target_segment_id'] + ': ' + note.replace('**',''))
        for row in (paragraph(unit,24,'Other origin.',reader_note=note),
                    paragraph(unit,23,'Body **not markup**.',reader_note=note + ' Different version.')):
            page = render_master_chapter(lines([rows[0], row]),unit).decode()
            self.assertNotIn('<strong>',page)
            self.assertIn('**魂幡**',page)

    def delayed_rows(self, same_chapter=False):
        early = 'SU-001948'
        late = early if same_chapter else 'SU-001949'
        # In the same chapter release after the actual later paragraph, not after its heading.
        first = paragraph(early, 54, 'Origin prose.')
        second = heading(early, 'Origin chapter')
        at = paragraph(late, 56 if same_chapter else 23, 'Actual disclosure.')
        text = 'The later nickname: <Lone Lamp>.'
        digest = hashlib.sha256(text.encode()).hexdigest()
        ref = {'after_target_id':at['target_segment_id'], 'after_source_ids':at['source_ids'], 'reader_sha256':digest}
        for row in (first, second):
            row['reader_note_refs'] = [dict(ref)]
        release = {'origins':[{'target_id':r['target_segment_id'], 'source_ids':r['source_ids']}
                              for r in (first, second)], 'text':text, 'reader_sha256':digest}
        at['released_reader_notes'] = [release]
        rows = [second, first]
        if not same_chapter:
            rows.append(heading(late, 'Later chapter'))
        rows.extend([paragraph(late, 55 if same_chapter else 22, 'Before disclosure.'),
                     at, paragraph(late, 57 if same_chapter else 24, 'After disclosure.')])
        return early, late, first, at, rows, digest

    def test_real_release_location_and_no_html_source_leak(self):
        early, late, origin, at, rows, digest = self.delayed_rows()
        early_page = render_master_chapter(lines(rows), early).decode()
        self.assertNotIn('Lone Lamp', early_page)
        self.assertIn(f'--lookup-note {origin["target_segment_id"]} --note-sha256 {digest}', early_page)
        # A chapter file consisting only of its own rows is sufficient to read the note at release.
        page = render_master_chapter(lines(rows[2:]), late).decode()
        self.assertEqual(page.count('The later nickname: &lt;Lone Lamp&gt;.'), 1)
        self.assertLess(page.index('Actual disclosure.'), page.index('The later nickname'))
        self.assertLess(page.index('The later nickname'), page.index('After disclosure.'))
        self.assertIn(origin['target_segment_id'], page)
        self.assertIn(early + '-H', page)
        early, _, _, _, rows, _ = self.delayed_rows(same_chapter=True)
        page = render_master_chapter(lines(rows), early).decode()
        self.assertGreater(page.index('The later nickname'), page.index('Actual disclosure.'))
        with self.assertRaisesRegex(PresentationError, 'in-chapter release'):
            render_master_chapter(lines(rows[:3]), early)
        rows[0]['reader_note_refs'][0]['after_source_ids'] = [early + '-P0055']
        with self.assertRaisesRegex(PresentationError, 'in-chapter note reference'):
            render_master_chapter(lines(rows), early)

    def test_explicit_lookup_validates_both_anchors_and_text(self):
        _, _, origin, at, rows, digest = self.delayed_rows()
        for sha in (digest, None):
            looked_up = lookup_master_note(lines(rows), origin['target_segment_id'], sha).decode()
            self.assertIn('Deliberate reader-note lookup (spoilers)', looked_up)
            self.assertEqual(looked_up.count('The later nickname: &lt;Lone Lamp&gt;.'), 1)
        with self.assertRaises(PresentationError):
            lookup_master_note(lines(rows), origin['target_segment_id'], 'f'*64)
        for row, key, wrong in ((origin['reader_note_refs'][0], 'after_source_ids', ['wrong']),
                                (at['released_reader_notes'][0]['origins'][0], 'source_ids', ['wrong']),
                                (at['released_reader_notes'][0], 'text', 'Changed.')):
            previous = row[key]
            row[key] = wrong
            with self.subTest(key=key), self.assertRaises(PresentationError):
                lookup_master_note(lines(rows), origin['target_segment_id'])
            row[key] = previous

    def test_cli_requires_deliberate_lookup(self):
        _, _, origin, _, rows, digest = self.delayed_rows()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'master.jsonl'
            path.write_text(''.join(lines(rows)), encoding='utf-8')
            cmd = [sys.executable, '-B', str(ROOT / 'scripts/read_master_chapter.py'), str(path)]
            lookup = ['--lookup-note', origin['target_segment_id'], '--note-sha256', digest]
            page = subprocess.run(cmd + lookup, capture_output=True, check=True).stdout.decode('utf-8')
            self.assertIn('Deliberate reader-note lookup (spoilers)',page)
            self.assertEqual(page.count('The later nickname: &lt;Lone Lamp&gt;.'),1)
            self.assertNotEqual(subprocess.run(cmd + lookup + ['--metadata'], capture_output=True).returncode, 0)
            self.assertNotEqual(subprocess.run(cmd + ['--unit','SU-001948','--note-sha256',digest],
                                               capture_output=True).returncode, 0)

    def test_deferred_fields_refuse_leaky_or_ambiguous_rows(self):
        early, late, origin, at, rows, digest = self.delayed_rows()
        origin['reader_note_refs'][0]['text'] = 'Not at this origin'
        with self.assertRaisesRegex(PresentationError, 'reference fields'):
            render_master_chapter(lines(rows), early)
        del origin['reader_note_refs'][0]['text']
        release = at['released_reader_notes'][0]
        for key, wrong in (('text', 'Changed.'), ('reader_sha256', 'x'*64),
                           ('origins', []), ('origins', [release['origins'][0]] * 2)):
            previous = release[key]
            release[key] = wrong
            with self.subTest(key=key), self.assertRaises(PresentationError):
                render_master_chapter(lines(rows), late)
            release[key] = previous
        meta = {'kind':'metadata','target_segment_id':'META-EN-T0001','source_ids':['V01-H'],
                'en':'Metadata','reader_note_refs':origin['reader_note_refs']}
        self.assertNotIn('Lone Lamp',render_master_metadata(lines([meta])).decode())
        for row, fn in ((meta, lambda: render_master_metadata(lines([meta]))),
                        (rows[0], lambda: render_master_chapter(lines(rows), early))):
            row['released_reader_notes'] = [release]
            with self.assertRaisesRegex(PresentationError, 'misplaced'):
                fn()
            del row['released_reader_notes']
        at['released_reader_notes'].append(release)
        with self.assertRaisesRegex(PresentationError, 'duplicate'):
            render_master_chapter(lines(rows), late)

    def test_order_escaping_notes_and_selection(self):
        unit = 'SU-000101'
        embedded = 'A literal <tag>.\n\n[Source note: uncertain & retained.]'
        rows = [
            {'kind': 'metadata', 'en': 'not selected'},
            heading('SU-000100', 'Previous'), paragraph('SU-000100', 1, 'Skip this.'),
            heading(unit, 'Chapter 101: <A & B>'),
            paragraph(unit, 1, embedded, notes='DO NOT EXPORT'),
            paragraph(unit, 2, 'Afterward.', reader_note='<private?> No & no.'),
            heading('SU-000102', 'Next')
        ]

        def source():
            yield from lines(rows)
            raise AssertionError('must stop at the next chapter heading')

        out = render_master_chapter(source(), unit).decode('utf-8')
        parser = ReaderText()
        parser.feed(out)
        self.assertEqual(parser.fields, [['h1', 'Chapter 101: <A & B>'], ['p', embedded],
                                        ['p', 'Afterward.'], ['aside', '<private?> No & no.']])
        self.assertNotIn('DO NOT EXPORT', out)
        self.assertNotIn('<private?>', out)
        self.assertEqual(out.count('[Source note:'), 1)

    def test_four_locked_title_spans_and_original_punctuation(self):
        unit = 'SU-000216'
        doc = json.loads((ROOT / 'translation/en/units' / (unit + '.json')).read_bytes())
        selected = [s for s in doc['segments'] if 'presentation' in s]
        self.assertEqual(len(selected), 2)
        rows = [heading(unit, 'Chapter 216')]
        for s in selected:
            rows.append({'kind': 'paragraph', 'target_segment_id': s['target_segment_id'],
                         'source_ids': s['source_paragraph_ids'], 'en': s['en'],
                         'presentation': s['presentation']})
        parser = ReaderText()
        parser.feed(render_master_chapter(lines(rows), unit).decode('utf-8'))
        self.assertEqual([f[1] for f in parser.fields[1:]], [s['en'] for s in selected])
        expected = [(i, span['start'], span['end'])
                    for i, s in enumerate(selected, 1) for span in s['presentation']['spans']]
        self.assertEqual(len(expected), 4)
        self.assertEqual(parser.italics, expected)
        rows[1]['en'] += '!'
        with self.assertRaisesRegex(PresentationError, 'hash mismatch'):
            render_master_chapter(lines(rows), unit)

    def test_missing_unit_or_cross_unit_paragraph(self):
        with self.assertRaisesRegex(PresentationError, 'expected unit'):
            render_master_chapter([], '../SU-000001')
        with self.assertRaisesRegex(PresentationError, 'not found'):
            render_master_chapter(lines([heading('SU-000002', 'B')]), 'SU-000001')
        with self.assertRaisesRegex(PresentationError, 'unexpected'):
            render_master_chapter(lines([heading('SU-000001', 'A'),
                                        paragraph('SU-000002', 1, 'wrong')]), 'SU-000001')

    def test_heading_and_multiple_notes_stay_on_their_own_rows(self):
        unit = 'SU-000101'
        rows = [
            {'kind': 'metadata', 'target_segment_id': 'META-13', 'source_ids': ['V13-H'],
             'en': 'Volume title', 'reader_note': 'Volume only'},
            {**heading(unit, 'Chapter title'), 'reader_note': 'Title only <&>'},
            paragraph(unit, 1, 'First sentence.', reader_notes=['One.', 'Two.']),
            paragraph(unit, 2, 'Next sentence.', reader_note='Two.'),
        ]
        parser = ReaderText()
        parser.feed(render_master_chapter(lines(rows), unit).decode())
        self.assertEqual(parser.fields, [['h1','Chapter title'], ['aside','Title only <&>'],
                         ['p','First sentence.'], ['aside','One.'], ['aside','Two.'],
                         ['p','Next sentence.'], ['aside','Two.']])
        # A shared note may be selected on two distinct anchors; never duplicate it at one.
        for wrong in ({'reader_notes':['Two.', 'Two.']}, {'reader_notes':[]},
                      {'reader_notes':[' ']}, {'reader_notes':'Not a list'},
                      {'reader_note':None}, {'reader_note':'', 'reader_notes':['Two.']},
                      {'reader_note':'Chapter title'}):
            with self.subTest(wrong=wrong), self.assertRaisesRegex(PresentationError, 'reader note'):
                render_master_chapter(lines([{**heading(unit,'Chapter title'), **wrong},
                                             paragraph(unit, 1, 'Text.')]), unit)

    def test_endnotes_follow_whole_chapter_in_original_anchor_order(self):
        unit = 'SU-002005'
        p4 = paragraph(unit, 4, 'An early sentence.', reader_note='An immediate gloss.',
                       chapter_end_reader_notes=['Later <reveal>.', 'Alternative reading.'])
        rows = [{**heading(unit, 'Chapter heading'), 'chapter_end_reader_notes': ['Title explained.']},
                p4, paragraph(unit, 9, 'The final sentence.'), heading('SU-002006', 'Next')]
        page = render_master_chapter(lines(rows), unit).decode()
        view = ReaderText()
        view.feed(page)
        self.assertEqual(view.fields, [['h1','Chapter heading'], ['p','An early sentence.'],
                         ['aside','An immediate gloss.'], ['p','The final sentence.'],
                         ['aside',unit + '-H: Title explained.'], ['aside',unit + '-T0004: Later <reveal>.'],
                         ['aside',unit + '-T0004: Alternative reading.']])
        self.assertIn('href="#SU-002005-T0004"',page)
        self.assertIn('id="SU-002005-H"',page)
        self.assertNotIn('Later <reveal>',page)
        for invalid in (['An immediate gloss.'], ['early sentence.'], ['a','a'], [], [' '], 'string'):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(PresentationError, 'reader note'):
                render_master_chapter(lines([rows[0], {**p4, 'chapter_end_reader_notes':invalid}]), unit)
        meta = {'kind':'metadata','target_segment_id':'META-23','source_ids':['V13-H'],
                'en':'Volume XIII','chapter_end_reader_notes':['No chapter here.']}
        with self.assertRaisesRegex(PresentationError, 'misplaced'):
            render_master_metadata(lines([meta]))

    def test_metadata_keeps_source_order_and_does_not_read_the_book(self):
        rows = [
            {'kind':'metadata','target_segment_id':'META-01','source_ids':['PT-1'],
             'en':'Preface & setting','notes':'INTERNAL'},
            {'kind':'metadata','target_segment_id':'META-23','source_ids':['V13-H'],
             'en':'Volume XIII', 'reader_notes':['Title only <&>.','Second.']},
            heading('SU-000001', 'Chapter title'),
        ]
        def source():
            yield from lines(rows)
            raise AssertionError('metadata mode must stop before the novel')
        parser = ReaderText()
        page = render_master_metadata(source()).decode()
        parser.feed(page)
        self.assertEqual(parser.fields,[['h1','Book metadata'], ['p','Preface & setting'],
                         ['p','Volume XIII'], ['aside','Title only <&>.'], ['aside','Second.']])
        self.assertNotIn('INTERNAL',page)
        self.assertNotIn('Title only <&>',page)
        with self.assertRaisesRegex(PresentationError,'duplicate'):
            render_master_metadata(lines([rows[0],rows[0]]))

    def test_cli_metadata_selects_only_framing(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'bilingual.jsonl'
            rows = [{'kind':'metadata','target_segment_id':'META-23','source_ids':['V13-H'],
                     'en':'卷题', 'reader_note':'A gloss.'}, heading('SU-000001','Not metadata')]
            path.write_text(''.join(lines(rows)), encoding='utf-8')
            cmd = [sys.executable, '-B', str(ROOT / 'scripts/read_master_chapter.py'),
                   str(path), '--metadata']
            page = subprocess.run(cmd, capture_output=True, check=True).stdout.decode()
            self.assertIn('卷题',page)
            self.assertIn('A gloss.',page)
            self.assertNotIn('Not metadata',page)
            self.assertNotEqual(subprocess.run(cmd + ['--unit','SU-000001'], capture_output=True).returncode, 0)

    def test_cli_stdout_utf8_and_never_overwrites_input(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'bilingual.jsonl'
            unit = 'SU-000101'
            path.write_text(''.join(lines([heading(unit, 'Chapter 101'),
                                           paragraph(unit, 1, '“The Way” — 道。')])), encoding='utf-8')
            original = path.read_bytes()
            cmd = [sys.executable, '-B', str(ROOT / 'scripts/read_master_chapter.py'),
                   str(path), '--unit', unit]
            result = subprocess.run(cmd, capture_output=True, check=True)
            self.assertIn('“The Way” — 道。', result.stdout.decode('utf-8'))
            result = subprocess.run(cmd + ['--output', str(path)], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(original, path.read_bytes())
