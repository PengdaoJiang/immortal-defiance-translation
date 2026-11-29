"""Read a frozen UNACCEPTED link snapshot using legacy reader arguments."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from reference_reader import read_master_chapter as renderer


def main():
    p = argparse.ArgumentParser(description=__doc__)
    m = p.add_mutually_exclusive_group(required=True)
    m.add_argument('--unit')
    m.add_argument('--metadata', action='store_true')
    m.add_argument('--lookup-note')
    m.add_argument('--lookup-original')
    p.add_argument('--note-sha256')
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    try:
        root = Path(__file__).resolve().parent
        manifest = json.loads((root / 'SNAPSHOT.json').read_text(encoding='utf-8'))
        ready = json.loads((root / 'READY.json').read_text(encoding='utf-8'))
        if (root / 'INCOMPLETE.txt').exists() or ready != {'edition_id': manifest['edition_id'], 'literarily_accepted': False}:
            raise ValueError('incomplete or mismatched candidate snapshot')
        if a.note_sha256 and not (a.lookup_note or a.lookup_original):
            raise ValueError('note digest requires note lookup')
        descriptor = manifest['archive_descriptor']
        if (manifest.get('literarily_accepted') is not False or
                descriptor.get('literarily_accepted') is not False or
                descriptor.get('source_view', {}).get('new_literary_acceptance') is not False or
                descriptor.get('edition_id') != manifest['edition_id']):
            raise ValueError('candidate snapshot provenance mismatch')
        name = 'UNACCEPTED/master.bilingual.jsonl'
        meta = descriptor['members'][name]
        if manifest['files'][name] != meta:
            raise ValueError('candidate snapshot bilingual identity mismatch')
        def lines():
            digest = hashlib.sha256(); size = 0
            with (root / name).open('rb') as source:
                for i, line in enumerate(source):
                    digest.update(line); size += len(line)
                    if i == 0:
                        if not line.startswith((b'UNACCEPTED DRAFT - revision ', b'INHERITED FROZEN ORIGINAL - revision ')):
                            raise ValueError('missing candidate marker')
                    else:
                        yield line.decode('utf-8')
            if size != meta['bytes'] or digest.hexdigest() != meta['sha256']:
                raise ValueError('snapshot bilingual bytes changed')
        source = lines()
        try:
            if a.lookup_original:
                data = renderer.lookup_master_original(source, a.lookup_original, a.note_sha256)
            elif a.lookup_note:
                data = renderer.lookup_master_note(source, a.lookup_note, a.note_sha256)
            elif a.metadata:
                data = renderer.render_master_metadata(source)
            else:
                data = renderer.render_master_chapter(source, a.unit)
            for _ in source: pass
        finally:
            source.close()
        if not a.lookup_original:
            data = data.replace(b'<body>', b'<body><aside>UNACCEPTED candidate snapshot</aside>', 1)
        print('UNACCEPTED edition=' + manifest['edition_id'], file=sys.stderr)
        if a.output:
            with a.output.open('xb') as out: out.write(data)
        else:
            sys.stdout.buffer.write(data)
    except (OSError, ValueError, KeyError) as exc:
        p.exit(2, str(exc) + '\n')


if __name__ == '__main__': main()
