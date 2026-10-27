"""Read-only historical TP packets from explicitly supplied frozen inputs.

Gap: context_reader truncates query results and has no immutable multi-window export.
This helper only exports existing anchored text and verifies input identity.
The old experiment is not a construction prerequisite. Missing historical inputs
cannot be substituted with a current source or discovered in another project.
"""
import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3

ROOT = Path(__file__).resolve().parents[3]

def add_source_arguments(parser):
    parser.add_argument('--registry', type=Path, required=True,
                        help='explicit original TP registry; no discovery or rebuild')
    parser.add_argument('--snapshot', type=Path, required=True,
                        help='explicit original Chinese snapshot, not the current source')


def validate_source_inputs(registry, snapshot, scope):
    """Bind the supplied originals to the existing historical experiment lock."""
    paths = []
    for value, label in ((registry, 'registry'), (snapshot, 'snapshot')):
        path = Path(value).resolve()
        if not path.is_file():
            raise ValueError(f'Historical TP {label} input is unavailable; cannot replay this experiment. '
                             'No automatic rebuild or current-source fallback is permitted.')
        paths.append(path)
    registry, snapshot = paths
    for path, field in ((snapshot, 'source_sha256'), (registry, 'registry_sha256')):
        expected = scope.get(field)
        if not isinstance(expected, str) or not re.fullmatch(r'[A-F0-9]{64}', expected):
            raise ValueError(f'Historical TP scope lacks an exact {field}')
        if sha(path) != expected:
            raise ValueError(f'Explicit historical TP input differs from its locked {field}')
    return registry, snapshot


def connect(registry):
    # mode=ro must fail on an absent input instead of creating an empty database.
    c = sqlite3.connect(Path(registry).resolve().as_uri() + '?mode=ro', uri=True)
    c.execute('PRAGMA query_only=ON')
    c.row_factory = sqlite3.Row
    return c

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def packet(c, start, end):
    units = [dict(r) for r in c.execute('SELECT * FROM units WHERE ordinal BETWEEN ? AND ? ORDER BY ordinal', (start,end))]
    rows = [dict(r) for r in c.execute('SELECT p.* FROM paragraphs p JOIN units u USING(unit_id) WHERE u.ordinal BETWEEN ? AND ? ORDER BY char_start', (start,end))]
    return {'units': units, 'paragraph_count': len(rows), 'characters': sum(len(r['text']) for r in rows), 'paragraphs': rows}

def render(p):
    return '\n'.join([json.dumps({k:v for k,v in p.items() if k != 'paragraphs'},ensure_ascii=False)] + [r['paragraph_id']+' '+r['text'] for r in p['paragraphs']])+'\n'

def main():
    ap=argparse.ArgumentParser()
    add_source_arguments(ap)
    ap.add_argument('--prepare',action='store_true')
    ap.add_argument('--prepare-retest',action='store_true')
    ap.add_argument('--window',nargs=2,type=int)
    ap.add_argument('--query')
    ap.add_argument('--paragraph')
    ap.add_argument('--audit-anchors', action='store_true')
    a=ap.parse_args()
    scope = json.loads((ROOT/'data/research/translation-preparation/tp3-source-scope-v3.json').read_text(encoding='utf-8'))
    try:
        registry, snapshot = validate_source_inputs(a.registry, a.snapshot, scope)
    except (OSError, ValueError) as exc:
        ap.error(str(exc))
    with closing(connect(registry)) as c:
        if a.audit_anchors:
            results=[]
            for f in sorted((ROOT/'docs/research/translation-preparation').glob('*.md')):
                ids=sorted(set(re.findall(r'SU-\d{6}-P\d{4}',f.read_text(encoding='utf-8'))))
                missing=[p for p in ids if not c.execute('SELECT 1 FROM paragraphs WHERE paragraph_id=?',(p,)).fetchone()]
                results.append({'file':f.name,'sha256':sha(f),'distinct_explicit_paragraph_ids':len(ids),'missing':missing})
            print(json.dumps({'source_sha256':sha(snapshot),'checks':results,'scope':'ID existence only; no literary verification or implied range coverage'},ensure_ascii=False,indent=2))
            if any(r['missing'] for r in results): raise SystemExit(1)
        elif a.prepare or a.prepare_retest:
            design=json.loads((ROOT/'data/research/translation-preparation/sample-design-v1.json').read_text(encoding='utf-8'))
            if sha(snapshot) != design['source_sha256']:
                ap.error('Explicit historical snapshot differs from the original sample design')
            out=ROOT/('build/translation-preparation/retest-v1' if a.prepare_retest else 'build/translation-preparation/samples-v1');out.mkdir(parents=True,exist_ok=True)
            manifest={'owner_task_id':design['owner_task_id'],'access_date':design['date'],'source_sha256':sha(snapshot),'registry_sha256':sha(registry),'body_units':c.execute('SELECT count(*) FROM units').fetchone()[0],'body_paragraphs':c.execute('SELECT count(*) FROM paragraphs').fetchone()[0],'body_characters':c.execute('SELECT sum(length(text)) FROM paragraphs').fetchone()[0],'windows':{}}
            if a.prepare_retest:
                manifest['fixed_revision_sha256']=sha(ROOT/'docs/research/translation-preparation/criteria-v2.md')
            source_lines=snapshot.read_text(encoding='utf-8').splitlines()
            for group in (['reserved_retest'] if a.prepare_retest else ['development','validation']):
                for label,(start,end) in design[group].items():
                    p=packet(c,start,end)
                    for r in p['paragraphs']:
                        assert source_lines[r['snapshot_line']-1]==r['text'],r['paragraph_id']
                        assert hashlib.sha256(r['text'].encode()).hexdigest().upper()==r['text_sha256']
                    f=out/(label+'.txt');f.write_text(render(p),encoding='utf-8')
                    manifest['windows'][label]={'group':group,'units':[u['unit_id'] for u in p['units']],'paragraphs':p['paragraph_count'],'characters':p['characters'],'first':p['paragraphs'][0]['paragraph_id'],'last':p['paragraphs'][-1]['paragraph_id'],'packet_sha256':sha(f)}
            (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            print(json.dumps(manifest,ensure_ascii=False,indent=2))
        elif a.window:
            print(render(packet(c,*a.window)),end='')
        elif a.query:
            rows=[dict(r) for r in c.execute('SELECT paragraph_id,unit_id,text FROM paragraphs WHERE instr(text,?)>0 ORDER BY char_start',(a.query,))]
            print(json.dumps({'query':a.query,'hits':len(rows),'complete':True,'paragraphs':rows},ensure_ascii=False,indent=2))
        elif a.paragraph:
            r=c.execute('SELECT * FROM paragraphs WHERE paragraph_id=?',(a.paragraph,)).fetchone()
            print(json.dumps(dict(r) if r else None,ensure_ascii=False,indent=2))
        else: ap.error('select --prepare, --window, --query, --paragraph or --audit-anchors')

if __name__=='__main__': main()
