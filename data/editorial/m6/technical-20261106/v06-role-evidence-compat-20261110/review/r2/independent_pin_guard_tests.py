"""Only the r2 pin guards. Reuse r1 construction, never its 11 prior tests."""
import copy
import importlib.util
import json
import pathlib
import sys
import unittest
from unittest.mock import patch

HERE=pathlib.Path(__file__).resolve().parent
prefix=sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and prefix and not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
sys.path.insert(0,str(HERE.parent))
import independent_role_tests as retained
b=retained.b
spec=importlib.util.spec_from_file_location('review_r2_candidate',HERE/'candidate_combined_adjudication.py')
c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
statistics={'helper_calls':0,'synthetic_git_metadata_calls':0,'real_Git_calls':0,'actual_A_prepare_calls':0,'QA_calls':0,'source_reads':0,'historical_payload_reads':0}

def fixture():
    f=retained.Memory()
    f.metadata_calls=[]
    f.expected_args=('ls-tree','-z',f.h['commit'],'--',retained.H)
    f.metadata=('100644 blob '+f.h['git_blob']+'\t'+retained.H+'\0').encode()
    def git(*args):
        assert args==f.expected_args,args
        f.metadata_calls.append(args)
        statistics['synthetic_git_metadata_calls']+=1
        if isinstance(f.metadata,Exception):raise f.metadata
        return f.metadata
    f.git=git
    return f

def helper(f,module=c):
    before=copy.deepcopy(f.data)
    poutputs={r['path']:r for r in f.doc(retained.P+'output-locks.json')['outputs']}
    coutputs={r['path']:r for r in f.doc(retained.C+'output-locks.json')['outputs']}
    statistics['helper_calls']+=1
    with patch.object(module,'prepare_combined_adjudication',side_effect=AssertionError('prepare forbidden')),patch.object(module.source,'read',side_effect=AssertionError('source read forbidden')),patch.object(module.source,'qa',side_effect=AssertionError('QA forbidden')):
        try:
            result=module._role_group_edges(f,f.ai,f.component,f.ai['direct_P_C_inputs'],poutputs,f.pi,coutputs,f.ci,f.aid)
        finally:
            assert f.data==before
            assert retained.H not in f.reads
    assert retained.H not in result[0] and retained.H not in result[1]
    assert retained.V in result[0]
    return result

class AffectedIndependentTests(unittest.TestCase):
    def test_01_optional_manifest_pin_absent_or_correct_for_both_readers(self):
        for field in ('existing_exact_dependency_index','authenticated_ranges_reference'):
            for present in (False,True):
                with self.subTest(field=field,present=present):
                    f=fixture();row=dict(f.ai[field]['locked_manifest'])
                    if present:row['git_blob']=f.ref(retained.P+'input-locks.json')
                    else:row.pop('git_blob',None)
                    f.ai[field]['locked_manifest']=row
                    helper(f)
                    self.assertEqual(f.metadata_calls,[f.expected_args])

    def test_02_optional_manifest_pin_conflicting_and_wrong_type_fail_before_old_metadata(self):
        for field in ('existing_exact_dependency_index','authenticated_ranges_reference'):
            for value in ('f'*40,'A'*40,'bad',None,False,[],{}):
                with self.subTest(field=field,value=value):
                    f=fixture();f.ai[field]['locked_manifest']=dict(f.ai[field]['locked_manifest'],git_blob=value)
                    with self.assertRaises(b.Rejected):helper(f)
                    self.assertEqual(f.metadata_calls,[])

    def test_03_historical_other_valid_blob_fails_with_one_exact_path_query(self):
        f=fixture();f.h['git_blob']='f'*40;f.seal()
        with self.assertRaisesRegex(b.Rejected,'Git mode type path and blob'):helper(f)
        self.assertEqual(f.metadata_calls,[f.expected_args])

    def test_04_metadata_single_mode_type_path_oid_and_terminator_are_exact(self):
        f=fixture();good=f.metadata
        variants=(b'',good+good,good[:-1],good+b'\n',good.replace(b'100644',b'100755'),good.replace(b'100644',b'120000'),good.replace(b'blob ',b'tree '),good.replace(retained.H.encode(),b'review-synthetic/different.json'),good.replace(b'5'*40,b'f'*40))
        for i,value in enumerate(variants):
            with self.subTest(i=i):
                f=fixture();f.metadata=value
                with self.assertRaisesRegex(b.Rejected,'Git mode type path and blob'):helper(f)
                self.assertEqual(f.metadata_calls,[f.expected_args])

    def test_05_missing_historical_object_explicit_rejection_no_fallback(self):
        f=fixture();f.metadata=b.Rejected('Git read failed: synthetic selected commit absent')
        with self.assertRaisesRegex(b.Rejected,'selected commit absent'):helper(f)
        self.assertEqual(f.metadata_calls,[f.expected_args])

    def test_06_original_two_independent_r1_failures_are_closed_in_r2(self):
        for kind in ('historical','manifest'):
            with self.subTest(kind=kind):
                old=fixture();new=fixture()
                for f in (old,new):
                    if kind=='historical':f.h['git_blob']='f'*40;f.seal()
                    else:f.ai['existing_exact_dependency_index']['locked_manifest']=dict(f.ai['existing_exact_dependency_index']['locked_manifest'],git_blob='f'*40)
                helper(old,retained.c)
                self.assertEqual(old.metadata_calls,[])
                with self.assertRaises(b.Rejected):helper(new,c)

if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(AffectedIndependentTests)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    (HERE/'INDEPENDENT_RUN_COUNTS.json').write_text(json.dumps(statistics,indent=2)+'\n')
    print(json.dumps(statistics,indent=2))
    sys.exit(0 if result.wasSuccessful() else 1)
