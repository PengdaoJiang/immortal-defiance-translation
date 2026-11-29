from common import *
import html
class SmallBookAdapter:
    """Explicit tiny JSON-project format; no SU IDs or Immortal Defiance dependencies."""
    identity = 'small-book-json-zh-en-v1'
    dependency_fields = ()
    english_ignored_fields=('zh_critical',)
    inherits_frozen_original=False
    allowed_fields = frozenset(('kind', 'target_segment_id', 'source_ids', 'zh_critical', 'en', 'unit_id', 'reader_note'))

    def __init__(self, project):
        self.project = Path(project)
        raw = (self.project / 'book.json').read_bytes()
        doc = json.loads(raw)
        self.identity = type(self).identity + ':' + sha(raw)
        self.original = doc
        self.unit_by_id = {r['id']: r['unit'] for r in doc['paragraphs']}

    def read_normalized(self):
        allowed = {'id', 'unit', 'source_id', 'source', 'target', 'note'}
        if any((set(r) - allowed for r in self.original['paragraphs'])):
            raise Pending('unsupported native paragraph fields; explicit format adapter required')
        rows = [dict(kind='paragraph', target_segment_id=r['id'], source_ids=[r['source_id']], zh_critical=[r['source']], en=r['target'], unit_id=r['unit'], **{'reader_note': r['note']} if 'note' in r else {}) for r in self.original['paragraphs']]
        return (b''.join(((enc(r) + '\n').encode() for r in rows)), {'vocabulary.tsv': (self.project / 'vocabulary.tsv').read_bytes()})

    def validate_presentation(self, text, presentation):
        raise Pending('style-span format not supported by this adapter')

    def validate_affected(self, rows, closure):
        for i in closure:
            r = rows[i]
            if set(r) - self.allowed_fields:
                raise Pending('unsupported normalized fields in adapter')
            if r['unit_id'] != self.unit_by_id.get(i):
                raise Conflict('unit reassignment unsupported')
            if not isinstance(r['en'], str) or len(r['source_ids']) != len(r['zh_critical']) or any((not isinstance(x, str) for x in r['source_ids'] + r['zh_critical'])):
                raise Conflict('invalid normalized text/anchors')
            if any((k in r for k in ('reader_note_refs', 'released_reader_notes', 'chapter_end_reader_notes', 'presentation'))):
                raise Pending('unsupported note/style mode, not silently flattened')
            if 'reader_note' in r and (not isinstance(r['reader_note'], str)):
                raise Conflict('invalid inline note')

    def dependencies(self, rows, validate_ids=None):
        self.validate_affected({r['target_segment_id']: r for r in rows}, validate_ids or {r['target_segment_id'] for r in rows})
        return {}

    def render_plain(self, rows):
        blocks = []
        unit = None
        for r in rows:
            if r['unit_id'] != unit:
                unit = r['unit_id']
                blocks.append('[' + unit + ']')
            blocks.append(r['en'])
            if r.get('reader_note'):
                blocks.append('Note: ' + r['reader_note'])
        return ('\n\n'.join(blocks) + '\n').encode()

    def native_preview(self, rows):
        if any(set(r)-SmallBookAdapter.allowed_fields for r in rows.values()):raise Pending('native preview lacks carrier for extension fields')
        doc = copy.deepcopy(self.original)
        doc['status'] = 'unaccepted-draft'
        for r in doc['paragraphs']:
            current = rows[r['id']]
            r['source'] = current['zh_critical'][0]
            r['target'] = current['en']
            if 'reader_note' in current:
                r['note'] = current['reader_note']
            else:
                r.pop('note', None)
        return (enc(doc) + '\n').encode()

    def load_project(self):
        raw,terms=self.read_normalized()
        return raw,[json.loads(x) for x in raw.splitlines()],terms,{},None
    def graph(self,rows,validate_ids=None):return self.dependencies(rows,validate_ids)
    def plain(self,rows,volumes):return self.render_plain(rows)
    def validate_affected_views(self,rows,closure):return self.validate_affected(rows,closure)
    def chapter(self,rows,unit):
        selected=[r for r in rows.values() if r['unit_id']==unit]
        if not selected:raise Conflict('unknown unit')
        return ('<!doctype html><html><body><h1>'+html.escape(unit)+'</h1>'+''.join('<p>'+html.escape(r['en'])+'</p>'+('<aside>'+html.escape(r['reader_note'])+'</aside>' if r.get('reader_note') else '') for r in selected)+'</body></html>').encode()
    def note_lookup(self,rows,origin,original=False):
        if original:raise Pending('no separate original-note carrier in this adapter')
        if origin not in rows or 'reader_note' not in rows[origin]:raise Conflict('no inline note at origin')
        return ('<html><body>'+html.escape(rows[origin]['reader_note'])+'</body></html>').encode()
