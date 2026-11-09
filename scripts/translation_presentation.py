"""Plain-en-preserving segment presentation v1 and scoped M6 HTML review.

This is a technical carrier/renderer, not literary approval or a master exporter.
Offsets are Unicode codepoints, zero-based and half-open; no normalization.
"""
import hashlib
import html
import re

CONTRACT = 'segment-presentation/v1'
REVIEW_FORMAT = 'm6-scoped-presentation-review/v1'
HEX64 = re.compile(r'[0-9a-f]{64}\Z')


class PresentationError(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise PresentationError(message)


def en_hash(english):
    need(type(english) is str, 'presentation en must be a string')
    try:
        return hashlib.sha256(english.encode('utf-8')).hexdigest()
    except UnicodeEncodeError as error:
        raise PresentationError('presentation en must contain Unicode scalar values') from error


def validate_presentation(english, value):
    """Reject unknown/ambiguous carriers, including bool-as-int and stale en."""
    digest = en_hash(english)
    need(type(value) is dict and set(value) == {'contract', 'en_sha256', 'spans'}, 'exact presentation properties required')
    need(value['contract'] == CONTRACT, 'unsupported presentation contract')
    need(type(value['en_sha256']) is str and HEX64.fullmatch(value['en_sha256']) and value['en_sha256'] == digest, 'presentation en hash mismatch')
    spans = value['spans']
    need(type(spans) is list and spans, 'presentation spans must be a nonempty array')
    previous_end = 0
    for span in spans:
        need(type(span) is dict and set(span) == {'start', 'end', 'text', 'style'}, 'exact presentation span properties required')
        start, end = span['start'], span['end']
        need(type(start) is int and type(end) is int, 'presentation offsets must be integers, not booleans')
        need(0 <= start < end <= len(english), 'presentation span out of range')
        need(start >= previous_end, 'presentation spans must be ordered and nonoverlapping')
        need(type(span['text']) is str and span['text'] == english[start:end], 'presentation substring mismatch')
        need(type(span['style']) is str and span['style'] == 'italic', 'unsupported presentation style')
        previous_end = end
    return spans


def render_segment(segment):
    english = segment['en']
    en_hash(english)
    if 'presentation' not in segment:
        return html.escape(english, quote=True)
    spans = validate_presentation(english, segment['presentation'])
    pieces = []
    position = 0
    for span in spans:
        pieces.append(html.escape(english[position:span['start']], quote=True))
        pieces.append('<i data-start="%d" data-end="%d">%s</i>' % (span['start'], span['end'], html.escape(span['text'], quote=True)))
        position = span['end']
    pieces.append(html.escape(english[position:], quote=True))
    return ''.join(pieces)


def render_review(document, target_ids, unit_sha256):
    """Deterministic local review of explicitly selected paragraphs only."""
    need(type(unit_sha256) is str and HEX64.fullmatch(unit_sha256), 'exact selected unit SHA256 required')
    need(type(target_ids) in (tuple, list) and target_ids and len(set(target_ids)) == len(target_ids), 'explicit unique review targets required')
    segments = document.get('segments')
    need(type(segments) is list, 'review unit segments required')
    by_id = {}
    for segment in segments:
        need(type(segment) is dict and type(segment.get('target_segment_id')) is str and segment['target_segment_id'] not in by_id, 'unique review segment identity')
        by_id[segment['target_segment_id']] = segment
        if 'presentation' in segment:
            validate_presentation(segment.get('en'), segment['presentation'])
    need(all(target in by_id for target in target_ids), 'review target not present')
    blocks = []
    for target in target_ids:
        segment = by_id[target]
        blocks.append('<section><h2>%s</h2><p class="target-text" data-target="%s">%s</p></section>' % (html.escape(target), html.escape(target, quote=True), render_segment(segment)))
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>M6 V04 scoped title presentation review</title>'
            '<style>body{max-width:56rem;margin:2rem auto;padding:0 1.25rem;background:#fff;color:#161616;font:20px/1.65 Georgia,serif}'
            'h1,h2,header{font:16px/1.5 system-ui,sans-serif}h1{font-size:24px}h2{margin-top:2rem}header{overflow-wrap:anywhere}'
            '.target-text{white-space:pre-wrap}i{font-style:italic}</style></head><body>'
            '<h1>M6 V04: four title uses</h1><header>Local scoped review only. Not a master, publication or literary acceptance.<br>'
            'Carrier: %s<br>Selected unit SHA256: %s</header>%s</body></html>\n' % (CONTRACT, unit_sha256, ''.join(blocks))).encode('utf-8')
