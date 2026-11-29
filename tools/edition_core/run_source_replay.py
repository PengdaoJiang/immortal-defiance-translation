"""One cold source-to-candidate replay; no new translation or literary acceptance."""
import argparse,hashlib,json,time,tempfile,zipfile,subprocess
from pathlib import Path
from unittest.mock import patch
from core import Core
from source_adapter import SourceBookAdapter
from session import Session
from edition_outlet import EditionOutlet
ap=argparse.ArgumentParser();ap.add_argument('--repo',required=True,help='Read-only source checkout on this machine');ap.add_argument('--report',type=Path,required=True);args=ap.parse_args();repo=Path(args.repo).resolve()
if args.report.exists():ap.error('report already exists; choose a new path')
report={'scope':'corrected source to candidate master, with existing domain translations reused','new_translation':False,'formal_acceptance':False,'timing':'cold source admission, approved patch replay, target reuse, import and isolated publication; excludes one-off post-export oracle and preflight hashes','limitations':['No fresh whole-book literary translation','No source segmentation change in incremental Core','No semantic coverage proof','Not a production installation','No power-loss/RAM peak claim']}
watched=[repo/'translation/en/master/immortal-defiance.bilingual.jsonl',repo/'translation/en/master/immortal-defiance.en.txt',repo/'project.json',repo/'data/editorial/patches.json']
config=json.loads((repo/'project.json').read_bytes());watched.append(repo/config['source_path'])
before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in watched}
report['git_head']=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD'],text=True).strip()
opened=[];original=Path.open
# Master is an optional output oracle only; source compilation must not read it.
def no_master(self,*args,**kwargs):
    if 'translation/en/master/' in self.as_posix():raise AssertionError('master read forbidden during source-first generation')
    opened.append(self.as_posix());return original(self,*args,**kwargs)
with tempfile.TemporaryDirectory(prefix='source-first-') as td:
    root=Path(td);start=time.perf_counter()
    with patch.object(Path,'open',no_master):
        a=SourceBookAdapter(repo);t=time.perf_counter();c=a.load_source();report['source_admission_seconds']=time.perf_counter()-t
        report['source_units']=len(c.units);report['source_paragraphs']=len(c.paragraphs);report['source_basis']=a.source_basis
        report['historical_corrected_source_items']=len(a.initial_corrections)
        e=Core(root/'store',adapter=a);t=time.perf_counter();report['import']=e.import_project();report['reuse_import_seconds']=time.perf_counter()-t
        session=Session(e,True);o=EditionOutlet.create(root/'outlet');t=time.perf_counter();d=session.install_isolated(o,expected_edition=None);report['archive_seconds']=time.perf_counter()-t
        report['source_to_complete_output_seconds']=time.perf_counter()-start
    report['store_file_bytes']=e.payload();report['archive_bytes']=(o.root/'CURRENT.edition.zip').stat().st_size
    report['master_reads_in_generation']=0
    report['domain_target_files_read']=len(set(p for p in opened if '/translation/en/units/' in p))
    t=time.perf_counter()
    # One oracle after generation, never part of future per-edit publication.
    accepted=[json.loads(x) for x in (repo/'translation/en/master/immortal-defiance.bilingual.jsonl').read_bytes().splitlines()]
    assert list(session._rows.values())==accepted
    assert session._plain==(repo/'translation/en/master/immortal-defiance.en.txt').read_bytes()
    with zipfile.ZipFile(o.root/'CURRENT.edition.zip') as z:
        overlay=json.loads(z.read('UNACCEPTED/source-corrections.json'))
        assert overlay['source_basis']==a.source_basis and overlay['corrections']==a.initial_corrections
        example=next((sid,x) for sid,x in a.initial_corrections.items() if sid.startswith('SU-') and '-P' in sid and x['patch_ids'])
        sid,correction=example
        hits=[r for r in accepted if sid in r['source_ids']]
        assert hits and all(r['zh_critical'][r['source_ids'].index(sid)]==correction['after'] for r in hits)
        report['real_historical_correction_example']={'source_id':sid,**correction,'target_ids':[r['target_segment_id'] for r in hits],'mode':'replay of already-approved ledger correction, not new adjudication'}
        count=0
        with z.open('UNACCEPTED/master.bilingual.jsonl') as f:
            assert f.readline().startswith(b'UNACCEPTED DRAFT')
            for line in f:
                r=json.loads(line);assert r==session._rows[r['target_segment_id']];count+=1
        assert count==len(accepted);report['oracle_records']=count
    report['one_off_oracle_seconds']=time.perf_counter()-t
    report['normalized_master_equivalent']=True
assert before=={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in watched}
report['original_inputs_unchanged']=True
with args.report.open('x',encoding='utf-8') as out:out.write(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='real_historical_correction_example'},ensure_ascii=True,indent=2))
