"""Independent delta probes; fixtures are not final A or literary evidence.

No real prepare/QA/helper check/install/Git/native/remote operation runs.
Every generated pyc is confined to a disposable fixture below this file.
"""
import ast
import copy
import hashlib
import importlib.util
import importlib._bootstrap_external as bytecode
import itertools
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest

REVIEW = Path(__file__).resolve().parent
H = REVIEW.parent
HOME = H.parent
REPO = HOME/'latest-main'
HELPER = H/'receive_three_slices_20261110.py'
spec = importlib.util.spec_from_file_location('independent_three_reception', HELPER)
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)


def synthetic_candidate(selected):
    scope = h.scope_for(selected)
    before = {}
    after = {}
    changes = []
    for i, path in enumerate(scope):
        before[path] = {'status':'draft', 'notes':['SYNTHETIC intact full note'],
                        'chapter_title_en':'SYNTHETIC title', 'unknown_field':{'preserve':[None,False]},
                        'segments':[{'en':'SYNTHETIC old %d %d'%(i,j), 'source_paragraph_ids':['SYNTHETIC-%d-%d'%(i,j)],
                                     'target_segment_id':'SYNTHETIC-T%d-%d'%(i,j), 'presentation':{'preserve':'exact'}} for j in range(1+i%4)]}
        for j, seg in enumerate(before[path]['segments']):
            if j%3 == 1: seg['notes'] = None
            elif j%3 == 2: seg['notes'] = ''
        after[path] = copy.deepcopy(before[path]); after[path]['segments'][-1]['en'] += ' changed'
        changes.append({'path':path,'pointer':'/segments/%d/en'%(len(before[path]['segments'])-1),
                        'field_kind':'en','operation':'replace','before_present':True,'after_present':True})
    segments=[seg for unit in before.values() for seg in unit['segments']]
    c={'scope_units':scope, 'scope_paragraphs':len(segments), 'en_changes':len(scope), 'changed_unit_files':len(scope),
       'preserved_missing_segment_notes':sum('notes' not in seg for seg in segments),
       'preserved_present_segment_notes':sum('notes' in seg for seg in segments), 'notes_additions':0}
    return before,after,changes,c


def pinned_summary(raw, values):
    row={'path':h.CONTINUATION, **h.identity(raw)}
    snap=types.SimpleNamespace(commit='1'*40, read=lambda path:raw,
                              verify=lambda got:h.b.need(got==row,'SYNTHETIC exact summary evidence'))
    totals={'format':'m6-next-slice-reception-totals/v1','base_commit':snap.commit,
            **values,'continuation_evidence':row}
    return snap,totals


def initial_summary():
    values={'units':331,'paragraphs':19118,'en_changes':442,'notes_additions':1}
    raw=('本轮本地累计331单元、19118源段SYNTHETIC，按全书120697源段计落稿覆盖15.84%；实际442处en改动、1处完整notes新增。\n'
         '当前滚动工作：V02已装至116，SYNTHETIC P/C未准；V03已装至180，SYNTHETIC P/C未准。V04已装至216：'
         'SYNTHETIC四次U088书题斜体限精确载体和观察范围，native不冒呈现认证；未知后缀不可删除。\n'
         'SYNTHETIC keep all source uncertainty, full notes, TR-V01 approved only.\n').encode()
    return raw,values


class IndependentDeltaTests(unittest.TestCase):
    def test_exact_unchanged_algorithms_and_reviewed_delta(self):
        old_path=REPO/'data/editorial/m6/technical-20261106/next-slice-reception-20261110/author/receive_next_slice_20261110.py'
        old_tree=ast.parse(old_path.read_bytes());new_tree=ast.parse(HELPER.read_bytes())
        old={x.name:ast.dump(x,include_attributes=False) for x in old_tree.body if isinstance(x,ast.FunctionDef)}
        new={x.name:ast.dump(x,include_attributes=False) for x in new_tree.body if isinstance(x,ast.FunctionDef)}
        changed={k for k in old if old[k]!=new[k]}
        self.assertEqual(changed,{'scope_for','check_scope_input','census','validate_qa','checked_totals','preflight','install','main'})
        self.assertEqual(new.keys()-old.keys(),{'require_fresh_external_pycache'})
        for k in ('git','pinned','identity','addresses','strict_count','semantic_plan','plain_target','parser'):
            self.assertEqual(old[k],new[k])
        preflight=next(x for x in new_tree.body if isinstance(x,ast.FunctionDef) and x.name=='preflight')
        initial=next(x for x in old_tree.body if isinstance(x,ast.FunctionDef) and x.name=='preflight')
        self.assertEqual(ast.dump(ast.Module(body=preflight.body[1:],type_ignores=[]),include_attributes=False),
                         ast.dump(ast.Module(body=initial.body,type_ignores=[]),include_attributes=False))

    def test_every_unit_can_change_including_ninth_and_variable_paragraph_counts(self):
        for selected in h.SLICES:
            before,after,changes,c=synthetic_candidate(selected)
            proof=h.census(before,after,changes,c)
            self.assertEqual(proof['changed_unit_files'],len(h.scope_for(selected)))
            self.assertEqual(proof['scope_paragraphs'],sum(len(unit['segments']) for unit in before.values()))
            for path in before:
                broken=copy.deepcopy(after);broken[path]['unknown_field']['preserve'].append('SYNTHETIC not approved')
                with self.subTest(selected=selected,path=path),self.assertRaises(h.b.Rejected):h.census(before,broken,changes,c)

    def test_missing_last_unit_and_outside_operations_failclosed(self):
        for selected in h.SLICES:
            before,after,changes,c=synthetic_candidate(selected)
            truncated=dict(after);truncated.pop(next(reversed(truncated)))
            with self.assertRaises(h.b.Rejected):h.census(before,truncated,changes,c)
            outside=copy.deepcopy(changes);outside[-1]['path']='translation/en/units/SU-999999.json'
            with self.assertRaises(h.b.Rejected):h.census(before,after,outside,c)
            duplicate=changes+[copy.deepcopy(changes[-1])]
            with self.assertRaises(h.b.Rejected):h.census(before,after,duplicate,c)

    def test_all_orders_on_retained_updated_bytes_and_inverse_restoration(self):
        original,initial=initial_summary()
        for order in itertools.permutations(h.SLICES):
            raw=original;values=initial.copy()
            for selected in order:
                snap,totals=pinned_summary(raw,values);proof=h.census(*synthetic_candidate(selected))
                values,text=h.checked_totals(snap,totals,raw,selected,proof);raw=text.encode()
                snap,totals=pinned_summary(raw,values)
                with self.assertRaises(h.b.Rejected):h.checked_totals(snap,totals,raw,selected,proof)
            restored=raw.decode();m=h.SUMMARY.search(restored);om=h.SUMMARY.search(original.decode())
            restored=restored[:m.start()]+om[0]+restored[m.end():]
            for selected,item in h.SLICES.items():
                restored=restored.replace('V%s已装至%d'%(item['volume'][1:],item['last']),
                                          'V%s已装至%d'%(item['volume'][1:],item['previous']))
            self.assertEqual(restored.encode(),original)
            self.assertEqual(values['units'],353)
            self.assertIn('native不冒呈现认证；未知后缀不可删除',text)

    def test_limit_totals_and_integer_prefix_boundary_failclosed(self):
        raw,values=initial_summary()
        for selected,item in h.SLICES.items():
            proof=h.census(*synthetic_candidate(selected))
            for suffix in ('0','9'):
                marker='V%s已装至%d'%(item['volume'][1:],item['previous'])
                altered=raw.decode().replace(marker,marker+suffix).encode();s,t=pinned_summary(altered,values)
                with self.assertRaises(h.b.Rejected):h.checked_totals(s,t,altered,selected,proof)
            s,t=pinned_summary(raw,values);excess=copy.deepcopy(proof);excess['scope_units']=2080
            with self.assertRaises(h.b.Rejected):h.checked_totals(s,t,raw,selected,excess)

    def cache_fixture(self,initial_sourceless=False,package_sourceless=False):
        tmp=tempfile.TemporaryDirectory(dir=REVIEW,prefix='synthetic-legacy-pyc-')
        root=Path(tmp.name);(root/'H').mkdir();opt=root/'latest-main/scripts/optimized_translation';opt.mkdir(parents=True)
        dst=root/'H'/HELPER.name;dst.write_bytes(HELPER.read_bytes())
        if initial_sourceless:
            target=opt/'mainline_bridge.pyc'
            target.write_bytes(bytecode._code_to_timestamp_pyc(compile('ORIGIN="SYNTHETIC source-absent pyc executed"\n',str(target),'exec'),0,0))
        else:(opt/'mainline_bridge.py').write_text('ORIGIN="SYNTHETIC expected source"\n')
        (opt/'combined_adjudication.py').write_text('# SYNTHETIC stub\n')
        (opt/'entry.py').write_text('def verify_pipeline(s): return {}\n')
        (root/'latest-main/scripts/novel_pipeline.py').write_text('ORIGIN="SYNTHETIC expected late source"\n')
        if package_sourceless:
            target=root/'latest-main/scripts/__init__.pyc'
            target.write_bytes(bytecode._code_to_timestamp_pyc(compile('ORIGIN="SYNTHETIC legacy package pyc executed"\n',str(target),'exec'),0,0))
        self.addCleanup(tmp.cleanup)
        return root,dst

    def execute_fixture(self,root,dst):
        prefix=root/'never-created-external-prefix'
        program=('import importlib.util,json,sys; s=importlib.util.spec_from_file_location("fixture",sys.argv[1]); '
                 'h=importlib.util.module_from_spec(s); s.loader.exec_module(h); h.require_fresh_external_pycache(); '
                 'sys.path.insert(0,str(h.REPO)); from scripts import novel_pipeline; import scripts; '
                 'print(json.dumps({"initial":h.b.ORIGIN,"late":novel_pipeline.ORIGIN,"package_marker":getattr(scripts,"ORIGIN",None),'
                 '"prefix_exists":__import__("pathlib").Path(sys.pycache_prefix).exists()}))')
        env={k:v for k,v in os.environ.items() if not k.startswith(('PYTHON','GIT_'))}
        p=subprocess.run([sys.executable,'-B','-X','pycache_prefix='+str(prefix),'-c',program,str(dst)],
                         env=env,capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr);self.assertFalse(prefix.exists())
        return json.loads(p.stdout)

    def test_diagnostic_sourceless_package_executes_despite_fresh_guard(self):
        # A passing diagnostic CONFIRMS F1; it is not a passing source-only guarantee.
        root,dst=self.cache_fixture(package_sourceless=True)
        result=self.execute_fixture(root,dst)
        self.assertEqual(result['initial'],'SYNTHETIC expected source')
        self.assertEqual(result['late'],'SYNTHETIC expected late source')
        self.assertEqual(result['package_marker'],'SYNTHETIC legacy package pyc executed')

    def test_diagnostic_initial_sourceless_executes_before_later_source_verification(self):
        root,dst=self.cache_fixture(initial_sourceless=True)
        result=self.execute_fixture(root,dst)
        self.assertEqual(result['initial'],'SYNTHETIC source-absent pyc executed')

    def test_actual_verify_pipeline_ignores_untracked_legacy_package_pyc_in_fixture(self):
        # Execute only the exact verify_pipeline function on synthetic source/tree metadata.
        # This is neither a real helper preflight nor a Git call.
        root,dst=self.cache_fixture(package_sourceless=True)
        repo=root/'latest-main';rows=[]
        for path in sorted((repo/'scripts').rglob('*.py')):
            raw=path.read_bytes();rel=path.relative_to(repo).as_posix();oid=h.identity(raw)['git_blob']
            rows.append(('100644 blob '+oid+'\t'+rel).encode())
        code=ast.parse((REPO/'scripts/optimized_translation/entry.py').read_bytes())
        fn=next(x for x in code.body if isinstance(x,ast.FunctionDef) and x.name=='verify_pipeline')
        ns={'hashlib':hashlib,'need':h.b.need}
        exec(compile(ast.Module(body=[fn],type_ignores=[]),'actual-verify-function','exec'),ns)
        def fake_git(*args):
            if args[0]=='ls-tree':return b'\0'.join(rows)+b'\0'
            if args[0]=='rev-parse':return b'9'*40+b'\n'
            self.fail('unexpected synthetic Git request')
        s=types.SimpleNamespace(repo=repo,commit='1'*40,git=fake_git)
        proof=ns['verify_pipeline'](s)
        self.assertEqual(proof['source_files'],len(rows))
        self.assertTrue((repo/'scripts/__init__.pyc').is_file())
        self.assertEqual(self.execute_fixture(root,dst)['package_marker'],'SYNTHETIC legacy package pyc executed')


if __name__=='__main__':
    unittest.main(verbosity=2)
