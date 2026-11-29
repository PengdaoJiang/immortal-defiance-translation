"""Portable invocation tests on the host OS; not simulated OS certification."""
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import test_system_store as fixtures
from edition_outlet import EditionOutlet
from session import Session
from read_edition import InstalledReader, navigation_command


class PlatformContractTests(unittest.TestCase):
    def test_real_replay_and_benchmark_require_explicit_repository(self):
        root=Path(__file__).resolve().parent
        names=['run_source_replay.py','run_literary_install.py','benchmark_consolidation.py','benchmark_contract.py','benchmark_evidence_bridge.py','benchmark_local_questions.py']
        with tempfile.TemporaryDirectory(prefix='repo argument ') as td:
            for name in names:
                with self.subTest(script=name):
                    r=subprocess.run([sys.executable,'-B',str(root/name)],cwd=td,capture_output=True)
                    self.assertEqual(r.returncode,2,r.stderr)
                    self.assertIn(b'--repo',r.stderr)
                    self.assertNotIn(b'Traceback',r.stderr)
            r=subprocess.run([sys.executable,'-B',str(root/'reproduce.py'),'--benchmark'],cwd=td,capture_output=True)
            self.assertEqual(r.returncode,2,r.stderr);self.assertIn(b'--repo',r.stderr)

    def test_consumer_outside_project_with_unicode_space_paths(self):
        f=fixtures.SystemTests();f.setUp()
        try:
            root=Path(f.t.name);out=EditionOutlet.create(root/"候选 edition ' $name")
            d=Session(f.e,True).install_isolated(out,expected_edition=None)
            archive=out.root/'CURRENT.edition.zip'
            with tempfile.TemporaryDirectory(prefix='different cwd ') as cwd:
                r=subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('read_edition.py').resolve()),str(archive),'--inspect-draft','--expected-edition',d['edition_id'],'--chapter','SU-000001'],cwd=cwd,capture_output=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertIn(b'The Seal fell.',r.stdout)
            self.assertIn(d['edition_id'].encode(),r.stderr)
            old=('Original notes (optional): From the project folder, run python scripts/read_master_chapter.py build/master/immortal-defiance.bilingual.jsonl --lookup-original TARGET_ID. Replace TARGET_ID with the reference after Original:, including --note-sha256 if shown.')
            with InstalledReader(archive,inspect_draft=True) as reader:
                with patch.object(reader,'member',return_value=old.encode()):text=reader.english().decode()
            command=text.split(', use ',1)[1].split('. Include --note-sha256',1)[0]
            argv=[sys.executable,str(Path(__file__).with_name('read_edition.py').resolve()),str(archive.resolve()),'--inspect-draft','--expected-edition',d['edition_id'],'--lookup-original','TARGET_ID']
            if os.name=='nt':self.assertEqual(command,navigation_command(argv,windows=True))
            else:self.assertEqual(shlex.split(command),argv)
        finally:f.tearDown()

    def test_powershell_display_quotes_metacharacters_without_expansion(self):
        argv=[r"C:\Python & tools\python.exe",r"C:\a'b $name; & x\read.py",'--inspect-draft']
        self.assertEqual(navigation_command(argv,windows=True),
                         "& 'C:\\Python & tools\\python.exe' 'C:\\a''b $name; & x\\read.py' '--inspect-draft'")

    def test_optional_reverse_remains_available(self):
        script=Path(__file__).with_name('benchmark_consolidation.py')
        r=subprocess.run([sys.executable,'-B',str(script),'--help'],capture_output=True)
        self.assertEqual(r.returncode,0,r.stderr);self.assertIn(b'--reverse',r.stdout)

    def test_existing_report_refused_before_source_access(self):
        root=Path(__file__).resolve().parent
        scripts=['run_source_replay.py','run_literary_install.py','run_consumer_replay.py','benchmark_consolidation.py','benchmark_contract.py','benchmark_evidence_bridge.py','benchmark_local_questions.py']
        with tempfile.TemporaryDirectory() as td:
            report=Path(td)/'prior.json';report.write_bytes(b'PRIOR EVIDENCE')
            for name in scripts:
                with self.subTest(script=name):
                    r=subprocess.run([sys.executable,'-B',str(root/name),'--repo',str(Path(td)/'missing repo'),'--report',str(report)],capture_output=True)
                    self.assertEqual(r.returncode,2,r.stderr)
                    self.assertIn(b'report already exists',r.stderr)
                    self.assertNotIn(b'Traceback',r.stderr)
                    self.assertEqual(report.read_bytes(),b'PRIOR EVIDENCE')

    def test_benchmark_relative_paths_keep_callers_working_directory(self):
        import json
        root=Path(__file__).resolve().parent
        code="""import runpy,sys,os,json
sys.argv=['reproduce.py','--benchmark','--repo','relative repo','--report','relative report.json']
runpy.run_path=lambda path,**kwargs:print(json.dumps({'cwd':os.getcwd(),'args':sys.argv}))
runpy.run_module('reproduce',run_name='__main__')
"""
        with tempfile.TemporaryDirectory(prefix='caller cwd ') as td:
            env=dict(os.environ);env['PYTHONPATH']=str(root)+os.pathsep+env.get('PYTHONPATH','')
            r=subprocess.run([sys.executable,'-B','-c',code],cwd=td,env=env,capture_output=True)
            self.assertEqual(r.returncode,0,r.stderr)
            result=json.loads(r.stdout)
            self.assertEqual(Path(result['cwd']).resolve(),Path(td).resolve())
            self.assertEqual(result['args'],['reproduce.py','--repo','relative repo','--report','relative report.json'])
