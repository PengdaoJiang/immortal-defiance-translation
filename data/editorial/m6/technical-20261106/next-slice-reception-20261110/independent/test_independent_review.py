"""Bounded independent tests. All test writes stay in this review directory.

Real P strings are proposals, not final-A approval. No final A, entry prepare,
scoped/corpus QA, formal reception, native action or Git mutation is run.
"""
import ast
import contextlib
import copy
import hashlib
import importlib.util
import importlib._bootstrap_external
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.dont_write_bytecode = True
REVIEW = Path(__file__).resolve().parent
HOME = REVIEW.parent
REPO = HOME / 'latest-main'
spec = importlib.util.spec_from_file_location('reviewed_reception', HOME / 'receive_next_slice_20261110.py')
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
spec = importlib.util.spec_from_file_location('author_reception_tests', HOME / 'test_receive_next_slice_20261110.py')
author = importlib.util.module_from_spec(spec)
spec.loader.exec_module(author)

# The existing atomic writer alone is tested on disposable files. Import does
# not invoke pipeline main, a validator, any builder or a formal installer.
sys.path.insert(0, str(REPO))
from scripts import novel_pipeline as pipeline

def tempdir():
    return tempfile.TemporaryDirectory(dir=REVIEW, prefix='synthetic-')

def repository_identity():
    def git(*args):
        return subprocess.check_output(['git', '-C', str(REPO), *args], env=h.b.safe_git_env())
    return {
        'head': git('rev-parse', 'HEAD').decode().strip(),
        'index_sha256': hashlib.sha256((REPO / '.git/index').read_bytes()).hexdigest(),
        'refs_sha256': hashlib.sha256(git('show-ref')).hexdigest(),
        'tracked_diff': git('diff', '--name-only').decode(),
        'cached_diff': git('diff', '--cached', '--name-only').decode(),
    }

class IndependentTests(unittest.TestCase):
    def proposal(self, selected='v02-109-116'):
        return author.HelperTests().candidate(selected)

    def test_complete_inverse_guards_every_unit_and_all_non_en_keys(self):
        for selected in h.SLICES:
            before, after, changes, contract = self.proposal(selected)
            for path, doc in after.items():
                mutations = [
                    lambda d: d.update(unexpected_key='injected'),
                    lambda d: d.pop('notes', None) if 'notes' in d else d.update(notes=None),
                    lambda d: d['segments'].reverse(),
                    lambda d: d['segments'][0].update(unexpected_key=1),
                    lambda d: d['segments'][0].update(source_paragraph_ids=[]),
                    lambda d: d['segments'][0].update(target_segment_id='wrong'),
                    lambda d: d['segments'][0].update(presentation={'style':'italics'}),
                    lambda d: d['segments'][0].pop('en'),
                ]
                for key, value in doc.items():
                    if key == 'segments': continue
                    mutations.append(lambda d, key=key: d.pop(key))
                    mutations.append(lambda d, key=key: d.update({key: {'invalid':True}}))
                for mutation in mutations:
                    changed = copy.deepcopy(after)
                    mutation(changed[path])
                    with self.subTest(slice=selected, path=path, mutation=mutation), self.assertRaises((h.b.Rejected, KeyError)):
                        h.census(before, changed, changes, contract)

    def test_same_pointer_different_value_still_needs_complete_rebound_plan(self):
        # census is an inverse-preservation check, not an approval reader.
        before, after, changes, contract = self.proposal()
        changed = copy.deepcopy(after)
        row = changes[0]
        changed[row['path']]['segments'][int(row['pointer'].split('/')[2])]['en'] = 'TEST ONLY non-approved content'
        self.assertEqual(h.census(before, changed, changes, contract)['en_changes'], contract['en_changes'])
        source = (HOME / 'receive_next_slice_20261110.py').read_text()
        self.assertLess(source.index('semantic_plan(rebound) == semantic_plan(plan)'), source.index('proof = census('))
        self.assertIn('raw == expected_payloads[path]', source)

    def test_all_qa_booleans_are_literal_and_file_census_has_no_gaps(self):
        for selected in h.SLICES:
            before, _, _, contract = self.proposal(selected)
            factory = lambda: author.HelperTests().qa(before, contract)
            good = factory()
            for key in ('valid','new_approval','validation_only','production_authorized','entry_authorized'):
                for value in (int(good[key]), None, str(good[key])):
                    bad = factory(); bad[key] = value
                    with self.subTest(key=key, value=value), self.assertRaises(h.b.Rejected):
                        h.validate_qa(bad, contract, before)
            for index in range(8):
                for key in ('complete_source_coverage','title_translated'):
                    bad = factory(); bad['files'][index][key] = 1
                    with self.subTest(index=index,key=key), self.assertRaises(h.b.Rejected):
                        h.validate_qa(bad, contract, before)
                bad = factory(); bad['files'][index]['source_unit_id'] = bad['files'][(index + 1) % 8]['source_unit_id']
                with self.assertRaises(h.b.Rejected): h.validate_qa(bad, contract, before)
                bad = factory(); bad['files'][index]['source_paragraphs_covered'] -= 1
                with self.assertRaises(h.b.Rejected): h.validate_qa(bad, contract, before)

    def test_actual_current_continuation_totals_and_other_slice_preservation(self):
        raw = (REPO / h.CONTINUATION).read_bytes()
        head = subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'], env=h.b.safe_git_env()).decode().strip()
        row = {'path':h.CONTINUATION,'bytes':len(raw),'sha256':h.b.sha(raw)}
        snapshot = types.SimpleNamespace(commit=head, read=lambda p:raw, verify=lambda r:h.b.need(r == row,'exact checked current continuation identity'))
        totals = {'format':'m6-next-slice-reception-totals/v1','base_commit':head,'units':315,'paragraphs':18101,'en_changes':404,'notes_additions':1,'continuation_evidence':row}
        for selected in h.SLICES:
            proof = h.census(*self.proposal(selected))
            actual, updated = h.checked_totals(snapshot, totals, raw, selected, proof)
            text = raw.decode()
            old = 'V02已装至108' if selected.startswith('v02') else 'V03已装至172'
            rolling = h.re.compile(h.re.escape(old) + r'[^；。\n]*')
            expected = h.SUMMARY.sub(lambda m: h.SUMMARY.search(updated)[0], text, count=1)
            expected = rolling.sub(('V02已装至116' if selected.startswith('v02') else 'V03已装至180') + '，本片真实最终A已按准确候选接收，完整限制继承，片段仍draft', expected, count=1)
            self.assertEqual(updated, expected)
            self.assertEqual(actual['units'],323)
            # The other rolling clause and every nonselected V04 constraint
            # remain exactly as current bytes. No updated string is installed.
            other = 'V03已装至172' if selected.startswith('v02') else 'V02已装至108'
            clause = h.re.search(h.re.escape(other)+r'[^；。\n]*', text)[0]
            self.assertIn(clause,updated)
            self.assertIn('C-P1仅在精确载体和已观察离线呈现范围闭合',updated)

    def test_plan_semantics_retains_every_other_field(self):
        value = {'read_bytes':0,'prepare_seconds':0.0,'base_commit':'1'*40,'changes':[],'target_outputs':{},'source_selected_bytes':12,'role_ids':['TEST ONLY'],'pipeline_binding':{'a':True}}
        for key in list(value):
            if key in ('read_bytes','prepare_seconds'): continue
            bad = copy.deepcopy(value); bad[key] = {'changed':key}
            self.assertNotEqual(h.semantic_plan(value),h.semantic_plan(bad))
        for key in ('read_bytes','prepare_seconds'):
            for invalid in (True,None,'1',-1,float('nan'),float('inf')):
                bad = copy.deepcopy(value); bad[key] = invalid
                with self.subTest(key=key,value=invalid), self.assertRaises((h.b.Rejected,OverflowError)):
                    h.semantic_plan(bad)

    def test_pinned_rejects_duplicate_json_and_nonfinite_values(self):
        with tempdir() as td:
            path = Path(td)/'untrusted-test.json'
            for raw in (b'{"a":1,"a":2}',b'{"a":NaN}',b'{"a":Infinity}'):
                path.write_bytes(raw)
                with self.assertRaises(h.b.Rejected): h.pinned(path,h.b.sha(raw))

    def test_path_escape_and_symlink_fail_closed_on_disposable_tree(self):
        with tempdir() as td:
            root = Path(td)/'repo'; root.mkdir(); (root/'plain').mkdir()
            (root/'link').symlink_to(root/'plain',target_is_directory=True)
            with mock.patch.object(h,'REPO',root):
                self.assertEqual(h.plain_target('plain/new.json'),root/'plain/new.json')
                for path in ('../escape','/absolute','plain/../escape','plain//escape','link/new.json','plain\\escape'):
                    with self.subTest(path=path), self.assertRaises(h.b.Rejected): h.plain_target(path)

    def test_default_check_rejects_stale_head_without_any_write(self):
        with tempdir() as td:
            folder = Path(td); before = repository_identity()
            args = [sys.executable,'-B',str(HOME/'receive_next_slice_20261110.py'),'--slice','v02-109-116','--expected-head','0'*40,
                    '--prepared',str(folder/'absent-prepare'),'--prepared-sha256','0'*64,'--qa-sha256','0'*64,'--plan-sha256','0'*64,
                    '--final-a-lock','TEST-ONLY-NO-A','--scope-input',str(folder/'absent-scope'),'--scope-sha256','0'*64,
                    '--totals',str(folder/'absent-totals'),'--totals-sha256','0'*64,'--output',str(folder/'absent-operation'),'--formal-outlet',h.OUTLET]
            result = subprocess.run(args,env=h.b.safe_git_env(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            self.assertNotEqual(result.returncode,0)
            self.assertIn(b'stale formal HEAD',result.stderr)
            self.assertEqual(list(folder.iterdir()),[])
            self.assertEqual(repository_identity(),before)

    def test_atomic_existing_writer_success_and_verify_failure(self):
        with tempdir() as td:
            folder = Path(td); old = folder/'old'; new = folder/'nested'/'new'
            old.write_bytes(b'original')
            payloads = {old:b'changed',new:b'new'}
            def reject(): raise RuntimeError('TEST ONLY failed verification')
            with self.assertRaisesRegex(RuntimeError,'failed verification'):
                pipeline._install_with_evidence_handoff(payloads,verify=reject,handoff=None)
            self.assertEqual(old.read_bytes(),b'original'); self.assertFalse(new.exists())
            self.assertFalse(any(p.name.startswith('.') for p in folder.rglob('*')))
            pipeline._install_with_evidence_handoff(payloads,verify=lambda:None,handoff=None)
            self.assertEqual(old.read_bytes(),b'changed'); self.assertEqual(new.read_bytes(),b'new')

    def test_atomic_existing_writer_rolls_back_mid_replace_exception(self):
        with tempdir() as td:
            a = Path(td)/'a'; b = Path(td)/'b'; a.write_bytes(b'original-a'); b.write_bytes(b'original-b')
            original_replace = os.replace
            def replace(src,dst):
                if Path(dst) == b and Path(src).name.startswith('.b.'): raise OSError('TEST ONLY second replace failed')
                return original_replace(src,dst)
            with mock.patch.object(pipeline.os,'replace',side_effect=replace), self.assertRaises(OSError):
                pipeline._atomic_replace_file_set({a:b'new-a',b:b'new-b'})
            self.assertEqual(a.read_bytes(),b'original-a'); self.assertEqual(b.read_bytes(),b'original-b')
            self.assertFalse(any(p.name.startswith('.') for p in Path(td).rglob('*')))

    def test_atomic_interrupt_boundary_is_not_ordinary_exception_rollback(self):
        with tempdir() as td:
            a = Path(td)/'a'; b = Path(td)/'b'; a.write_bytes(b'original-a'); b.write_bytes(b'original-b')
            original_replace = os.replace
            def replace(src,dst):
                if Path(dst) == b: raise KeyboardInterrupt('TEST ONLY interruption')
                return original_replace(src,dst)
            with mock.patch.object(pipeline.os,'replace',side_effect=replace), self.assertRaises(KeyboardInterrupt):
                pipeline._atomic_replace_file_set({a:b'new-a',b:b'new-b'})
            # This records the supported writer's exact cancellation limitation.
            self.assertEqual(a.read_bytes(),b'new-a'); self.assertEqual(b.read_bytes(),b'original-b')
            self.assertFalse(any(p.name.startswith('.') for p in Path(td).rglob('*')))

    def test_writes_and_existing_writer_calls_confined_to_install(self):
        source = (HOME/'receive_next_slice_20261110.py').read_text()
        tree = ast.parse(source)
        mutators = {'mkdir','write_bytes','write_text','unlink','replace','rename','_install_with_evidence_handoff','_prepare_install_evidence_handoff'}
        for function in [n for n in tree.body if isinstance(n,ast.FunctionDef)]:
            for call in [n for n in ast.walk(function) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in mutators]:
                self.assertEqual(function.name,'install',(function.name,call.lineno))

    def test_source_only_authentication_does_not_prevent_cached_code_execution(self):
        # This is an exact helper import in a disposable synthetic layout. No
        # actual project cache/source is edited and no preflight/install runs.
        with tempdir() as td:
            folder = Path(td); scripts = folder/'latest-main/scripts/optimized_translation'
            scripts.mkdir(parents=True)
            helper = folder/'receive_next_slice_20261110.py'
            helper.write_bytes((HOME/'receive_next_slice_20261110.py').read_bytes())
            bridge = scripts/'mainline_bridge.py'
            trusted_source = b'ORIGIN = "authenticated source"\n'
            bridge.write_bytes(trusted_source)
            (scripts/'combined_adjudication.py').write_bytes(b'# synthetic import-only stub\n')
            (scripts/'entry.py').write_bytes(b'def verify_pipeline(snapshot): return {}\n')
            bytecode = Path(importlib.util.cache_from_source(str(bridge)))
            bytecode.parent.mkdir()
            compiled = compile('ORIGIN = "unauthenticated cached code"\n',str(bridge),'exec')
            bytecode.write_bytes(importlib._bootstrap_external._code_to_timestamp_pyc(compiled,int(bridge.stat().st_mtime),len(trusted_source)))
            program = ('import importlib.util,json,pathlib,sys; '
                       's=importlib.util.spec_from_file_location("synthetic_helper",sys.argv[1]); '
                       'h=importlib.util.module_from_spec(s); s.loader.exec_module(h); '
                       'print(json.dumps({"origin":h.b.ORIGIN,"dont_write_bytecode":sys.dont_write_bytecode}))')
            result = subprocess.run([sys.executable,'-B','-c',program,str(helper)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=h.b.safe_git_env())
            self.assertEqual(result.returncode,0,result.stderr.decode())
            observed = json.loads(result.stdout)
            self.assertEqual(observed,{'origin':'unauthenticated cached code','dont_write_bytecode':True})
            # A process-local, never-existing cache prefix closes this exact
            # reproduction with zero file/directory creation under -B.
            fresh_prefix = folder/'fresh-empty-source-only-cache-prefix'
            self.assertFalse(fresh_prefix.exists())
            fixed = subprocess.run([sys.executable,'-B','-X','pycache_prefix='+str(fresh_prefix),'-c',program,str(helper)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=h.b.safe_git_env())
            self.assertEqual(fixed.returncode,0,fixed.stderr.decode())
            self.assertEqual(json.loads(fixed.stdout),{'origin':'authenticated source','dont_write_bytecode':True})
            self.assertFalse(fresh_prefix.exists())
            self.assertEqual(bridge.read_bytes(),trusted_source)
            self.assertEqual(helper.read_bytes(),(HOME/'receive_next_slice_20261110.py').read_bytes())

if __name__ == '__main__':
    initial = repository_identity()
    # Author's one tempfile test defaults to HOME. Redirect it so all review
    # writes, including the unmodified author tests, obey the assigned boundary.
    original_temporary = tempfile.TemporaryDirectory
    def bounded_temporary(*args,**kwargs):
        kwargs['dir'] = REVIEW
        return original_temporary(*args,**kwargs)
    suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(author),unittest.defaultTestLoader.loadTestsFromTestCase(IndependentTests)])
    with mock.patch.object(tempfile,'TemporaryDirectory',side_effect=bounded_temporary):
        outcome = unittest.TextTestRunner(verbosity=2).run(suite)
    final = repository_identity()
    report = {'author_tests':15,'independent_tests':13,'tests_run':outcome.testsRun,'failures':len(outcome.failures),'errors':len(outcome.errors),'repository_before':initial,'repository_after':final,'repository_identity_unchanged':initial==final,'limitations':['No real A fabricated or read as final.','No authenticated prepare, scoped/corpus QA or formal install run.','Synthetic atomic writer tests touch only this review directory.','Default-check runtime test exercised only stale-HEAD failure, not a completed real-A preflight.']}
    (REVIEW/'test-results.json').write_text(json.dumps(report,indent=2)+'\n')
    if initial != final: raise AssertionError('review mutated repository identity')
    sys.exit(not outcome.wasSuccessful())
