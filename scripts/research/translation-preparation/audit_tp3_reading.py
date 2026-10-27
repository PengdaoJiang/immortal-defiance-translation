"""Corroborate TP3 reading exposure from public tool outputs, not literary quality.

Gap: source_read checks source identity but cannot check whether a bounded reader's
tool output actually displayed each paragraph. This experimental helper reads only
turn metadata and public tool calls/results in the specified local session. It does
not inspect reasoning messages, write the registry, or modify frozen reports.
Direct source_read.py --window commands and simple constant-number id loops are
recognized. Other forms require an explicit audit; missing evidence is never filled.
"""
import argparse
import ast
from contextlib import closing
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

import source_read

ROOT = Path(__file__).resolve().parents[3]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()


def command_literal(fragment):
    """Decode a literal cmd value without running JavaScript or shell code.

    Actual B006/B010 calls also used single-quoted JavaScript strings, which
    the original JSON-only reader missed. Dynamic expressions stay unsupported.
    """
    fragment = fragment.lstrip()
    if fragment.startswith('"'):
        return json.JSONDecoder().raw_decode(fragment)[0]
    if fragment.startswith("'"):
        token = re.match(r"'(?:\\.|[^'\\])*'", fragment)
        if token:
            return ast.literal_eval(token.group(0))
    raise ValueError('Not a supported literal command')


def visible_strings(value):
    if isinstance(value, list):
        for item in value:
            yield from visible_strings(item)
    elif isinstance(value, dict):
        for key in ('text', 'output', 'content'):
            if key in value:
                yield from visible_strings(value[key])
    elif isinstance(value, str):
        try:
            decoded = json.loads(value)
        except (json.JSONDecodeError, ValueError):
            yield value
        else:
            if decoded != value:
                yield from visible_strings(decoded)


def main():
    parser = argparse.ArgumentParser()
    source_read.add_source_arguments(parser)
    parser.add_argument('--batch', required=True)
    parser.add_argument('--session', type=Path, required=True)
    parser.add_argument('--before', required=True, help='UTC exclusive cutoff after freeze')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    destination = args.out.resolve()
    destination.relative_to((ROOT / 'build/translation-preparation').resolve())
    if destination.exists():
        raise SystemExit('Refusing to replace an existing audit')
    cutoff = datetime.fromisoformat(args.before.replace('Z', '+00:00'))
    scope_path = ROOT / 'data/research/translation-preparation/tp3-source-scope-v3.json'
    scope = json.loads(scope_path.read_text(encoding='utf-8'))
    try:
        registry, _snapshot = source_read.validate_source_inputs(args.registry, args.snapshot, scope)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    batch = next(b for b in scope['batches'] if b['batch_id'] == args.batch)
    prefix = args.batch.lower()
    report = ROOT / f'docs/research/translation-preparation/tp3-{prefix}-production.md'
    record = ROOT / f'build/translation-preparation/tp3-v3/{prefix}-production.json'
    record_data = json.loads(record.read_text(encoding='utf-8'))
    calls, results, runtimes, unparsed_reader_calls = [], {}, [], []
    for line in args.session.open(encoding='utf-8'):
        event = json.loads(line)
        if datetime.fromisoformat(event['timestamp'].replace('Z', '+00:00')) >= cutoff:
            continue
        payload = event.get('payload', {})
        if event['type'] == 'turn_context':
            runtime = {'model': payload.get('model'), 'effort': payload.get('effort')}
            if runtime not in runtimes:
                runtimes.append(runtime)
        elif event['type'] == 'response_item':
            kind = payload.get('type')
            if kind == 'custom_tool_call' and payload.get('name') == 'exec':
                raw_call = payload.get('input', '')
                if 'tools.exec_command' in raw_call and 'source_read.py' in raw_call and '--window' in raw_call:
                    unparsed_reader_calls.append({'call_id': payload['call_id'], 'utc': event['timestamp']})
                if 'source_read.py --window ${id} ${id}`' in raw_call:
                    numeric_loop = re.search(r'(?:const ids\s*=\s*|for\s*\(const id of\s*)(\[[\d,\s]+\])', raw_call)
                    if numeric_loop:
                        for ordinal in json.loads(numeric_loop.group(1)):
                            if batch['start'] <= ordinal <= batch['end']:
                                calls.append({'call_id': payload['call_id'], 'utc': event['timestamp'],
                                              'range': [ordinal, ordinal], 'form': 'constant-number id loop'})
                for match in re.finditer(r'(?:\bcmd|"cmd")\s*:\s*', payload.get('input', '')):
                    try:
                        command = command_literal(payload['input'][match.end():])
                    except (ValueError, SyntaxError, json.JSONDecodeError):
                        continue
                    if not isinstance(command, str):
                        continue
                    window = re.fullmatch(r'(?:&\s*)?[^\n]+source_read\.py\s+--window\s+(\d+)\s+(\d+)\s*', command)
                    if window:
                        start, end = map(int, window.groups())
                        if batch['start'] <= start <= end <= batch['end']:
                            calls.append({'call_id': payload['call_id'], 'utc': event['timestamp'], 'range': [start, end]})
            elif kind == 'custom_tool_call_output':
                results[payload['call_id']] = payload.get('output')
    covered = set()
    evidence = []
    with closing(source_read.connect(registry)) as connection:
        expected = source_read.packet(connection, batch['start'], batch['end'])
        for call in calls:
            displayed = '\n'.join(visible_strings(results.get(call['call_id'])))
            packet = source_read.packet(connection, *call['range'])
            matched = [p['paragraph_id'] for p in packet['paragraphs']
                       if p['paragraph_id'] + ' ' + p['text'] in displayed]
            covered.update(matched)
            evidence.append({**call, 'expected_paragraphs': packet['paragraph_count'],
                             'exact_full_paragraph_texts_displayed': len(matched),
                             'missing_or_partial_ids': [p['paragraph_id'] for p in packet['paragraphs'] if p['paragraph_id'] not in matched],
                             'truncation_marker': bool(re.search(r'truncated output|tokens truncated|tokens omitted', displayed, re.I))})
        recognized_call_ids = {call['call_id'] for call in calls}
        for call in unparsed_reader_calls:
            if call['call_id'] in recognized_call_ids:
                continue
            displayed = '\n'.join(visible_strings(results.get(call['call_id'])))
            matched = [p['paragraph_id'] for p in expected['paragraphs']
                       if p['paragraph_id'] + ' ' + p['text'] in displayed]
            if matched:
                covered.update(matched)
                evidence.append({**call,
                                 'form': 'Reader command outside the legacy literal-window syntax; scope inferred only from exact returned paragraph IDs and whole text, never by executing its code',
                                 'exact_full_paragraph_texts_displayed': len(matched),
                                 'matched_paragraph_ids': matched,
                                 'truncation_marker': bool(re.search(r'truncated output|tokens truncated|tokens omitted', displayed, re.I))})
    missing = [p['paragraph_id'] for p in expected['paragraphs'] if p['paragraph_id'] not in covered]
    matched_hashes, failed_hashes = [], []

    def visit_hashes(value):
        if isinstance(value, dict):
            if isinstance(value.get('path'), str) and isinstance(value.get('sha256'), str):
                key, item = value['path'], value['sha256']
                if re.fullmatch(r'[0-9a-fA-F]{64}', item):
                    path = Path(key) if Path(key).is_absolute() else ROOT / key
                    result = {'path': key, 'expected': item.upper(), 'actual': digest(path) if path.is_file() else None}
                    (matched_hashes if result['actual'] == result['expected'] else failed_hashes).append(result)
            for key, item in value.items():
                if isinstance(item, str) and re.fullmatch(r'[0-9a-fA-F]{64}', item) and ('/' in key or key == 'AGENTS.md'):
                    path = Path(key) if Path(key).is_absolute() else ROOT / key
                    result = {'path': key, 'expected': item.upper(), 'actual': digest(path) if path.is_file() else None}
                    (matched_hashes if result['actual'] == result['expected'] else failed_hashes).append(result)
                else:
                    visit_hashes(item)
        elif isinstance(value, list):
            for item in value:
                visit_hashes(item)

    visit_hashes(record_data)
    output = {'checked_utc': datetime.now(timezone.utc).isoformat(), 'batch': batch,
              'source_sha256': scope['source_sha256'], 'session_file': str(args.session),
              'cutoff_utc': args.before, 'runtime_metadata': runtimes,
              'scope_sha256': digest(scope_path), 'audit_helper_sha256': digest(Path(__file__)),
              'producer_report_sha256': digest(report), 'producer_record_sha256': digest(record),
              'recognized_complete_source_display': not missing,
              'displayed_paragraphs': len(covered), 'missing_or_partial_ids': missing,
              'window_evidence': evidence, 'matched_record_hashes': matched_hashes,
              'failed_record_hashes': failed_hashes,
              'limitation': 'Exact paragraph display corroborates the producer declaration; it is not independent literary reading or candidate acceptance. Literal windows and constant-number id loops have parsed scopes; dynamic source-reader commands contribute only exact whole paragraphs actually returned in public output. Command code is never executed.'}
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'audit': str(destination), 'sha256': digest(destination), 'batch': args.batch,
                      'paragraphs': len(covered), 'expected': len(expected['paragraphs']),
                      'missing_count': len(missing), 'record_hash_failures': len(failed_hashes),
                      'runtime': runtimes}, ensure_ascii=False))
    if missing or failed_hashes:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
