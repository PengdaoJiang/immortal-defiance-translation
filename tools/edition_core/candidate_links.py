"""Explicit immutable link snapshot. Not an accepted master installer.

Costs one extra uncompressed copy. Member/manifest/READY failures retain an
incomplete directory. An index-write failure may leave completed data without
a finished index. Nothing at any legacy path is changed or removed.
"""
import argparse
import hashlib
import html
import json
import zipfile
from pathlib import Path
from urllib.parse import quote
from common import Conflict, Pending
from read_edition import InstalledReader


def export_links(archive, destination, *, inspect_draft=False, expected_edition=None):
    if not expected_edition:
        raise Conflict('link snapshot requires expected edition')
    destination = Path(destination)
    with InstalledReader(archive, inspect_draft=inspect_draft,
                         expected_edition=expected_edition) as reader:
        descriptor = reader.descriptor
        # mkdir without exist_ok protects existing files, directories and symlinks.
        destination.mkdir()
        (destination / 'INCOMPLETE.txt').write_text('UNACCEPTED incomplete export. Do not consume.\n', encoding='utf-8')
        links = []
        exported = {}
        for name in descriptor['members']:
            data = reader.member(name)
            if name == 'UNACCEPTED/master.en.txt':
                old = b'Original notes (optional): From the project folder, run python scripts/read_master_chapter.py build/master/immortal-defiance.bilingual.jsonl --lookup-original TARGET_ID. Replace TARGET_ID with the reference after Original:, including --note-sha256 if shown.'
                new = b'Original notes (optional): From this UNACCEPTED snapshot folder, run python snapshot_reader.py --lookup-original TARGET_ID. Replace TARGET_ID with the reference after Original:, including --note-sha256 if shown. Use the local Python interpreter. This reads only this frozen candidate snapshot.'
                data = data.replace(old, new)
            path = destination / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as out:
                out.write(data)
            exported[name] = {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
            links.append('<li><a href="' + quote(name, safe='/') + '">' + html.escape(name) + '</a></li>')
        # Bundle the exact canonical renderer and a status-aware standalone wrapper.
        code_root = Path(__file__).resolve().parent
        for name in ('snapshot_reader.py', 'reference_reader/read_master_chapter.py',
                     'reference_reader/master_note_text.py', 'reference_reader/translation_presentation.py'):
            data = (code_root / name).read_bytes()
            target = destination / name
            target.parent.mkdir(exist_ok=True)
            with target.open('xb') as out: out.write(data)
            exported[name] = {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
        manifest = {'edition_id': descriptor['edition_id'], 'literarily_accepted': False,
                    'archive_descriptor': descriptor, 'files': exported}
        with (destination / 'SNAPSHOT.json').open('x', encoding='utf-8') as out:
            json.dump(manifest, out, ensure_ascii=False, indent=2)
        # Links appear only after all members have been verified and written.
        page = '<!doctype html><meta charset="utf-8"><title>UNACCEPTED candidate</title><h1>UNACCEPTED candidate</h1><p>' + html.escape(descriptor['edition_id']) + '</p><p>Not the accepted master. Original paths remain unchanged. Immutable snapshot; do not mix with another edition.</p><ul>' + ''.join(links) + '</ul>'
        with (destination / 'READY.json').open('x', encoding='utf-8') as out:
            json.dump({'edition_id': descriptor['edition_id'], 'literarily_accepted': False}, out)
        (destination / 'INCOMPLETE.txt').unlink()
        # Publish the human-facing index last. An interrupted earlier step has
        # no index; this is not a filesystem durability guarantee.
        with (destination / 'index.html').open('x', encoding='utf-8') as out:
            out.write(page)
    return manifest


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path)
    p.add_argument('destination', type=Path)
    p.add_argument('--inspect-draft', action='store_true')
    p.add_argument('--expected-edition', required=True)
    a = p.parse_args()
    try:
        export_links(a.archive, a.destination, inspect_draft=a.inspect_draft,
                     expected_edition=a.expected_edition)
    except (Conflict, Pending, OSError, ValueError, zipfile.BadZipFile) as exc:
        p.exit(2, str(exc) + '\n')


if __name__ == '__main__':
    main()
