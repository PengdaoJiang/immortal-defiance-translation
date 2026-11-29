"""Read a complete installed candidate without the fact store or legacy master.

One context pins one archive generation. This is explicitly draft inspection,
not an acceptance authority or a replacement for the accepted legacy reader.
"""
import argparse
import copy
import hashlib
import html
import json
import os
import shlex
import sys
import zipfile
from pathlib import Path
from common import Conflict, Pending
from edition_outlet import EditionOutlet
from session import Artifact
from reference_reader import read_master_chapter as renderer


def navigation_command(argv, *, windows):
    """Executable argv as POSIX-shell or explicitly PowerShell syntax."""
    if windows:
        return "& " + " ".join("'" + value.replace("'", "''") + "'" for value in argv)
    return shlex.join(argv)


class InstalledReader:
    def __init__(self, archive, *, inspect_draft=False, expected_edition=None):
        if not inspect_draft:
            raise Pending('installed candidate requires explicit draft inspection')
        self._unit_cache = {}
        self.archive = Path(archive)
        self._zip = zipfile.ZipFile(archive)
        try:
            self._descriptor = EditionOutlet._manifest(self._zip)
            if expected_edition is not None and self._descriptor['edition_id'] != expected_edition:
                raise Conflict('edition changed; reopen the intended edition')
        except BaseException:
            self._zip.close()
            raise

    @property
    def descriptor(self):
        return copy.deepcopy(self._descriptor)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self._zip.close()

    def member(self, name):
        meta = self._descriptor['members'].get(name)
        if meta is None:
            raise Conflict('unknown edition member')
        data = self._zip.read(name)
        if len(data) != meta['bytes'] or hashlib.sha256(data).hexdigest() != meta['sha256']:
            raise Conflict('requested member does not match descriptor')
        return data

    def english(self):
        data = self.member('UNACCEPTED/master.en.txt')
        # Update only the known non-literary navigation footer, never prose or
        # archived evidence. Pin later note lookups to this exact edition ID.
        old = ('Original notes (optional): From the project folder, run python scripts/read_master_chapter.py build/master/immortal-defiance.bilingual.jsonl --lookup-original TARGET_ID. Replace TARGET_ID with the reference after Original:, including --note-sha256 if shown.')
        argv=[sys.executable,str(Path(__file__).resolve()),str(self.archive.resolve()),
              '--inspect-draft','--expected-edition',self._descriptor['edition_id'],
              '--lookup-original','TARGET_ID']
        command=navigation_command(argv,windows=os.name=='nt')
        shell='PowerShell' if os.name=='nt' else 'a POSIX shell'
        new = ('Original notes (optional): In ' + shell + ', use ' + command +
               '. Include --note-sha256 if shown. A changed edition is refused rather than silently using another version.')
        return data.replace(old.encode(), new.encode())

    def _lines(self):
        # Existing renderer iterates complete input, but retains only requested
        # chapter/note records. Hash in this same pass; never a second scan.
        name = 'UNACCEPTED/master.bilingual.jsonl'
        meta = self._descriptor['members'][name]
        digest = hashlib.sha256()
        size = 0
        count = 0
        with self._zip.open(name) as source:
            marker = source.readline()
            digest.update(marker)
            size += len(marker)
            expected = Artifact(b'', self._descriptor['source_view']).preview_bytes()
            if marker != expected:
                raise Conflict('bilingual draft marker does not match edition')
            for line in source:
                digest.update(line)
                size += len(line)
                count += 1
                yield line.decode('utf-8')
        if size != meta['bytes'] or digest.hexdigest() != meta['sha256'] or count != self._descriptor['record_count']:
            raise Conflict('bilingual member does not match edition')

    @staticmethod
    def _unit(target):
        return target[:9] if target.startswith('SU-') else 'metadata'

    def _selected_lines(self, chapter=None, metadata=False, origin=None, note_sha256=None):
        chunks=self._descriptor.get('bilingual_chunks')
        if chunks is None:
            # Backward-readable old checkpoints, not the new normal read path.
            if 'legacy' not in self._unit_cache:
                self._unit_cache['legacy']=tuple(self._lines())
            return iter(self._unit_cache['legacy'])
        name='UNACCEPTED/master.bilingual.jsonl'
        def read_unit(unit):
            if unit not in self._unit_cache:
                selected=[c for c in chunks if c['unit']==unit]
                if not selected:raise Conflict('requested unit absent from installed edition')
                result=[]
                with self._zip.open(name) as f:
                    marker=f.read(self._descriptor['bilingual_marker_bytes'])
                    if marker!=Artifact(b'',self._descriptor['source_view']).preview_bytes():
                        raise Conflict('bilingual marker differs')
                    for c in selected:
                        f.seek(c['offset']);data=f.read(c['bytes'])
                        if len(data)!=c['bytes'] or hashlib.sha256(data).hexdigest()!=c['sha256']:
                            raise Conflict('requested bilingual chunk differs')
                        lines=data.decode('utf-8').splitlines(keepends=True)
                        if len(lines)!=c['records']:raise Conflict('chunk record count differs')
                        for line in lines:
                            row=json.loads(line)
                            if self._unit(row['target_segment_id'])!=unit:raise Conflict('chunk unit differs')
                        result.extend(lines)
                self._unit_cache[unit]=tuple(result)
            return self._unit_cache[unit]
        units={chapter if chapter is not None else 'metadata' if metadata else self._unit(origin)}
        for unit in tuple(units):read_unit(unit)
        if origin is not None:
            rows=[json.loads(line) for line in read_unit(self._unit(origin))]
            matches=[r for r in rows if r['target_segment_id']==origin]
            if len(matches)!=1:raise Conflict('missing or duplicate lookup origin')
            for ref in matches[0].get('reader_note_refs',[]):
                if note_sha256 is None or ref['reader_sha256']==note_sha256:
                    units.add(self._unit(ref['after_target_id']))
            for unit in units:read_unit(unit)
        # Preserve actual archive order, not lexicographic guesses.
        ordered=[];seen=set()
        for c in chunks:
            unit=c['unit']
            if unit in units and unit not in seen:
                ordered.extend(read_unit(unit));seen.add(unit)
        return iter(ordered)

    def render(self, *, chapter=None, metadata=False, lookup_note=None,
               lookup_original=None, note_sha256=None):
        if sum((chapter is not None, metadata, lookup_note is not None, lookup_original is not None)) != 1:
            raise Conflict('choose exactly one reader view')
        if note_sha256 and lookup_note is None and lookup_original is None:
            raise Conflict('note digest requires note lookup')
        lines = self._selected_lines(chapter, metadata, lookup_note or lookup_original, note_sha256)
        try:
            if chapter is not None:
                payload = renderer.render_master_chapter(lines, chapter)
            elif metadata:
                payload = renderer.render_master_metadata(lines)
            elif lookup_note is not None:
                payload = renderer.lookup_master_note(lines, lookup_note, note_sha256)
            else:
                payload = renderer.lookup_master_original(lines, lookup_original, note_sha256)
            # Even a future short-circuit renderer cannot skip digest validation.
            for _ in lines:
                pass
        finally:
            if hasattr(lines,'close'):lines.close()
        if lookup_original is not None:
            return payload
        data = Artifact(payload, self._descriptor['source_view'], 'html').preview_bytes()
        notice = 'UNACCEPTED INSTALLED EDITION ' + self._descriptor['edition_id']
        pos = data.find(b'>', data.find(b'<body')) + 1
        return data[:pos] + ('<aside role="alert">' + html.escape(notice) + '</aside>').encode() + data[pos:]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive', type=Path)
    p.add_argument('--inspect-draft', action='store_true')
    p.add_argument('--expected-edition')
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--chapter')
    mode.add_argument('--metadata', action='store_true')
    mode.add_argument('--lookup-note')
    mode.add_argument('--lookup-original')
    mode.add_argument('--english', action='store_true')
    mode.add_argument('--glossary')
    mode.add_argument('--source-corrections', action='store_true')
    p.add_argument('--note-sha256')
    p.add_argument('--output', type=Path, help='new file only; existing outputs are never overwritten')
    a = p.parse_args()
    try:
        if a.note_sha256 and not (a.lookup_note or a.lookup_original):
            raise Conflict('note digest requires note lookup')
        with InstalledReader(a.archive, inspect_draft=a.inspect_draft, expected_edition=a.expected_edition) as reader:
            if a.english:
                data = reader.english()
            elif a.glossary:
                data = reader.member('UNACCEPTED/dictionary/' + a.glossary)
            elif a.source_corrections:
                data = reader.member('UNACCEPTED/source-corrections.json')
            else:
                data = reader.render(chapter=a.chapter, metadata=a.metadata,
                                     lookup_note=a.lookup_note, lookup_original=a.lookup_original,
                                     note_sha256=a.note_sha256)
            print('UNACCEPTED edition=' + reader.descriptor['edition_id'], file=sys.stderr)
        if a.output:
            with a.output.open('xb') as out:
                out.write(data)
        else:
            sys.stdout.buffer.write(data)
    except (Conflict, Pending, OSError, ValueError, zipfile.BadZipFile) as exc:
        p.exit(2, str(exc) + '\n')


if __name__ == '__main__':
    main()
