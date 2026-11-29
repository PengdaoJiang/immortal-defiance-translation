"""Side-by-side legacy CLI compatibility; never repoints accepted master paths."""
import argparse
import sys
import zipfile
from pathlib import Path
from common import Conflict, Pending
from read_edition import InstalledReader
from reference_reader import read_master_chapter as renderer


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('bilingual_jsonl', type=Path, nargs='?')
    p.add_argument('--edition', type=Path)
    p.add_argument('--inspect-draft', action='store_true')
    p.add_argument('--expected-edition')
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--unit')
    mode.add_argument('--metadata', action='store_true')
    mode.add_argument('--lookup-note')
    mode.add_argument('--lookup-original')
    p.add_argument('--note-sha256')
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    try:
        if (a.bilingual_jsonl is None) == (a.edition is None):
            raise Conflict('choose a legacy JSONL path OR --edition, never both')
        if a.note_sha256 and not (a.lookup_note or a.lookup_original):
            raise Conflict('note digest requires note lookup')
        if a.edition:
            if not a.expected_edition:
                raise Conflict('candidate compatibility requires --expected-edition')
            with InstalledReader(a.edition, inspect_draft=a.inspect_draft,
                                 expected_edition=a.expected_edition) as reader:
                data = reader.render(chapter=a.unit, metadata=a.metadata,
                                     lookup_note=a.lookup_note, lookup_original=a.lookup_original,
                                     note_sha256=a.note_sha256)
                print('UNACCEPTED edition=' + reader.descriptor['edition_id'], file=sys.stderr)
        else:
            if a.inspect_draft or a.expected_edition:
                raise Conflict('draft/edition options cannot apply to legacy JSONL')
            with a.bilingual_jsonl.open(encoding='utf-8') as lines:
                if a.lookup_original:
                    data = renderer.lookup_master_original(lines, a.lookup_original, a.note_sha256)
                elif a.lookup_note:
                    data = renderer.lookup_master_note(lines, a.lookup_note, a.note_sha256)
                elif a.metadata:
                    data = renderer.render_master_metadata(lines)
                else:
                    data = renderer.render_master_chapter(lines, a.unit)
        if a.output:
            with a.output.open('xb') as out:
                out.write(data)
        else:
            sys.stdout.buffer.write(data)
    except (Conflict, Pending, OSError, ValueError, zipfile.BadZipFile) as exc:
        p.exit(2, str(exc) + '\n')


if __name__ == '__main__':
    main()
