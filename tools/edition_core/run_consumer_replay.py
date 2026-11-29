"""Real source -> revised candidate -> installed reader -> rollback, isolated only."""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
import time
import sys
sys.dont_write_bytecode = True  # imported project parsers must not create user files
from pathlib import Path
from common import rowsha, same_json_value
from core import Core
from edition_outlet import EditionOutlet
from session import Session
from read_edition import InstalledReader

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--repo',type=Path,required=True)
p.add_argument('--report',type=Path,required=True,help='new report file only')
p.add_argument('--legacy-entry-replay',action='store_true',help='also run actual old/candidate CLI parity and explicit static link snapshot')
a=p.parse_args()
if a.report.exists():p.error('report already exists; choose a new path')
repo=a.repo.resolve()
if a.report.resolve().is_relative_to(repo):p.error('report must be outside the read-only project')
if Path(tempfile.gettempdir()).resolve().is_relative_to(repo):p.error('system temporary directory must be outside the read-only project')
here=Path(__file__).resolve().parent
case=json.loads((here/'literary_case/case.json').read_text(encoding='utf-8'))
report={'scope':'source-first import and previously reviewed two-sentence candidate through new installed consumer and rollback; no formal acceptance or legacy repointing', 'literary_case':'existing local preference reused, not newly judged','input_git_head':subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()}
watched=[repo/'translation/en/master/immortal-defiance.bilingual.jsonl',repo/'translation/en/master/immortal-defiance.en.txt',repo/'translation/en/master/manifest.json']+[repo/'data/termbase'/n for n in ('terms.tsv','entities.tsv','aliases.tsv')]
watched += [repo/'README.md'] + [repo/'scripts'/n for n in ('read_master_chapter.py','master_note_text.py','translation_presentation.py','restore_master.py') if (repo/'scripts'/n).is_file()]
watched += [repo/'data/editorial'/n for n in ('local-master-checksums.json','delivery-gate.json','final-qa.json','book-master-approval.json','m7/master/reception/installed-master.json','m7/master/producer/input-manifest.json')]
before={str(x):hashlib.sha256(x.read_bytes()).hexdigest() for x in watched}
status_before=subprocess.check_output(['git','-C',str(repo),'status','--porcelain','-uall'])
with tempfile.TemporaryDirectory(prefix='source-consumer-replay-') as td:
    root=Path(td);start=time.perf_counter()
    e=Core(root/'facts',repo);e.import_project()
    report['source_import_seconds']=time.perf_counter()-start
    old=Session(e,True);out=EditionOutlet.create(root/'edition')
    old_descriptor=old.install_isolated(out,expected_edition=None)
    checkpoint=root/'before.zip';shutil.copyfile(out.root/'CURRENT.edition.zip',checkpoint)
    h,state,base,rows,terms,volumes=e.snapshot();patches=[];reviewed={}
    for item in case:
        i=item['before']['target_segment_id']
        assert same_json_value(rows[i],item['before']), 'case source basis drift'
        patches.append(dict(id=i,before_sha256=rowsha(rows[i]),after=item['after']))
        reviewed[i]=rowsha(item['after'])
    plan=dict(expected_revision=h['revision'],experiment=True,unknowns=['Reused prior local preference; not formal literary acceptance','Separate maximum-power issue unchanged; global coverage unproved'],decision='literary_case/DECISION.md',patches=patches,reviewed=reviewed)
    start=time.perf_counter();e.publish(e.prepare(plan));new=Session(e,True)
    descriptor=new.install_isolated(out,expected_edition=old_descriptor['edition_id'])
    report['known_decision_to_installed_candidate_seconds']=time.perf_counter()-start
    start=time.perf_counter()
    with InstalledReader(out.root/'CURRENT.edition.zip',inspect_draft=True,expected_edition=descriptor['edition_id']) as reader:
        chapter=reader.render(chapter='SU-000054')
        assert new.chapter('SU-000054').preview_bytes().split(b'<body>',1)[-1] in chapter
        assert b'such a cultivator' in chapter
        assert reader.member('UNACCEPTED/master.en.txt')==new.english().preview_bytes()
        for name in terms:assert reader.member('UNACCEPTED/dictionary/'+name)==new.glossary(name).preview_bytes()
        assert json.loads(reader.member('UNACCEPTED/source-corrections.json'))==new.source_overlay()
        # Real deferred original and translated note are read from this edition.
        origins=[r for r in new._rows.values() if any('original_sha256' in ref for ref in r.get('reader_note_refs',[]))]
        assert origins,'expected real original-note fixture'
        origin=origins[0]['target_segment_id'];ref=next(x for x in origins[0]['reader_note_refs'] if 'original_sha256' in x)
        from reference_reader.read_master_chapter import lookup_master_original
        expected=lookup_master_original((json.dumps(r,ensure_ascii=False) for r in new._rows.values()),origin,ref['reader_sha256'])
        original=reader.render(lookup_original=origin,note_sha256=ref['reader_sha256'])
        assert original==expected
        reader.render(lookup_note=origin,note_sha256=ref['reader_sha256'])
        report['original_note_origin']=origin
    report['consumer_bundle_with_chapter_and_note_lookups_seconds']=time.perf_counter()-start
    if a.legacy_entry_replay:
        from migration_replay import verify_entrypoints
        start=time.perf_counter()
        report['entrypoint_replay']=verify_entrypoints(out.root/'CURRENT.edition.zip',root/'link-snapshot',
            edition_id=descriptor['edition_id'],unit='SU-000054',origin=origin,note_sha256=ref['reader_sha256'],
            legacy_jsonl=repo/'translation/en/master/immortal-defiance.bilingual.jsonl',
            legacy_script=repo/'scripts/read_master_chapter.py')
        report['entrypoint_replay_seconds']=time.perf_counter()-start
    # Retain no fact store dependency for reads/rollback. The installed consumer
    # uses only one archive plus bundled renderer code, never old master paths.
    shutil.rmtree(e.root)
    start=time.perf_counter()
    out.restore_archive(checkpoint,expected_edition=descriptor['edition_id'])
    report['explicit_rollback_seconds']=time.perf_counter()-start
    with InstalledReader(out.root/'CURRENT.edition.zip',inspect_draft=True,expected_edition=old_descriptor['edition_id']) as reader:
        assert old.chapter('SU-000054').preview_bytes().split(b'<body>',1)[-1] in reader.render(chapter='SU-000054')
        assert reader.member('UNACCEPTED/master.en.txt')==old.english().preview_bytes()
    report['rollback_restored_same_original_edition']=True
    report['archive_bytes']=checkpoint.stat().st_size
    report['record_count']=descriptor['record_count']
    report['source_correction_count']=len(new.source_overlay()['corrections'])
report['formal_files_unchanged']=before=={str(x):hashlib.sha256(x.read_bytes()).hexdigest() for x in watched}
report['git_status_unchanged']=status_before==subprocess.check_output(['git','-C',str(repo),'status','--porcelain','-uall'])
assert report['formal_files_unchanged'] and report['git_status_unchanged']
with a.report.open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps(report,ensure_ascii=True,indent=2))
