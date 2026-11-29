"""Read-only legacy parity + isolated candidate CLI/link rehearsal.

This helper grants no literary acceptance and writes only a new isolated snapshot.
Run through run_consumer_replay.py --legacy-entry-replay with a real repository.
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote
from html.parser import HTMLParser
from candidate_links import export_links
from read_edition import InstalledReader


class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.hrefs = []
    def handle_starttag(self, tag, attrs):
        if tag == 'a': self.hrefs.extend(v for k,v in attrs if k == 'href')


def verify_entrypoints(archive, destination, *, edition_id, unit, origin, note_sha256,
                       legacy_jsonl, legacy_script):
    here = Path(__file__).resolve().parent
    destination = Path(destination)
    if destination.exists(): raise FileExistsError(destination)
    env = os.environ.copy(); env.pop('PYTHONPATH', None)
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    def run(script, args, *, cwd=None):
        result = subprocess.run([sys.executable, '-B', str(script), *map(str,args)],
                                cwd=cwd, env=env, capture_output=True)
        if result.returncode:
            raise ValueError('consumer CLI failed: ' + result.stderr.decode('utf-8',errors='replace'))
        return result.stdout
    modes = [('--unit',unit), ('--metadata',),
             ('--lookup-note',origin,'--note-sha256',note_sha256),
             ('--lookup-original',origin,'--note-sha256',note_sha256)]
    checks=[]
    for mode in modes:
        canonical=run(legacy_script,[legacy_jsonl,*mode])
        bridge=run(here/'legacy_consumer.py',[legacy_jsonl,*mode])
        if canonical != bridge: raise ValueError('legacy canonical CLI parity failed: '+mode[0])
        checks.append({'view':mode[0], 'bytes':len(canonical), 'sha256':hashlib.sha256(canonical).hexdigest()})
    expected=[]
    with InstalledReader(archive,inspect_draft=True,expected_edition=edition_id) as reader:
        for mode in modes:
            kwargs={'chapter':unit} if mode[0]=='--unit' else {'metadata':True} if mode[0]=='--metadata' else {'lookup_note' if mode[0]=='--lookup-note' else 'lookup_original':origin, 'note_sha256':note_sha256}
            data=reader.render(**kwargs);expected.append(data)
            candidate=run(here/'legacy_consumer.py',['--edition',archive,'--inspect-draft','--expected-edition',edition_id,*mode])
            if candidate != data: raise ValueError('candidate CLI mismatch: '+mode[0])
    manifest=export_links(archive,destination,inspect_draft=True,expected_edition=edition_id)
    links=Links();links.feed((destination/'index.html').read_text(encoding='utf-8'))
    if set(map(unquote,links.hrefs)) != set(manifest['archive_descriptor']['members']):
        raise ValueError('static links do not cover exact edition members')
    for href in links.hrefs:
        name=unquote(href);data=(destination/name).read_bytes();meta=manifest['files'][name]
        if len(data)!=meta['bytes'] or hashlib.sha256(data).hexdigest()!=meta['sha256']:
            raise ValueError('linked member mismatch')
    # Exercise actual portable commands without inherited package import paths.
    # Exact originals match; HTML intentionally has different candidate notices.
    for mode,data in zip(modes,expected):
        snapshot=run(destination/'snapshot_reader.py',mode,cwd=destination)
        if mode[0]=='--lookup-original':
            if snapshot != data: raise ValueError('snapshot original bytes differ')
        else:
            def without_notices(page, count):
                head, sep, body = page.partition(b'<body>')
                if not sep: raise ValueError('reader HTML has no body')
                for _ in range(count):
                    if not body.startswith(b'<aside'): raise ValueError('candidate notice missing')
                    _, end, body = body.partition(b'</aside>')
                    if not end: raise ValueError('candidate notice malformed')
                return head + sep + body
            # Compare the complete canonical HTML, excluding only known notices.
            if without_notices(snapshot,1) != without_notices(data,2): raise ValueError('snapshot rendered body differs: '+mode[0])
    return {'legacy_cli_views':checks, 'candidate_cli_views_match':True,
            'linked_member_count':len(links.hrefs), 'snapshot_bytes':sum(v['bytes'] for v in manifest['files'].values()),
            'snapshot_cli_views_match':True, 'edition_id':edition_id,
            'formal_switch_performed':False,'new_literary_acceptance':False}
