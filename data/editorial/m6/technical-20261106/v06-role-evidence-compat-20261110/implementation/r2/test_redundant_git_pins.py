"""Only the two r2 pin guards. Direct helper calls; no prepare, QA or payload IO."""
import argparse
import copy
import importlib.util
import pathlib
import sys
import unittest
from unittest import mock

parser=argparse.ArgumentParser(add_help=False)
parser.add_argument('--repository',required=True)
parser.add_argument('--candidate-modules',required=True)
args,rest=parser.parse_known_args()
repo=pathlib.Path(args.repository).resolve()
modules=pathlib.Path(args.candidate_modules).resolve()
prefix=sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
# Reuse construction of the already retained in-memory fixture, not its tests.
sys.argv=[sys.argv[0],'--repository',str(repo),'--candidate-modules',str(modules)]
spec=importlib.util.spec_from_file_location('retained_synthetic_fixture',pathlib.Path(__file__).resolve().parent.parent/'test_role_group_evidence.py')
fixture=importlib.util.module_from_spec(spec); spec.loader.exec_module(fixture)
sys.argv=[sys.argv[0],*rest]
b,c=fixture.b,fixture.c
assert pathlib.Path(c.__file__).resolve()==modules/'combined_adjudication.py'


def memory():
    f=fixture.Fixture(); f.git_calls=[]
    f.historical_metadata=('100644 blob '+'3'*40+'\t'+fixture.HISTORY+'\0').encode()
    def git(*arguments):
        assert arguments==('ls-tree','-z','2'*40,'--',fixture.HISTORY),arguments
        f.git_calls.append(arguments)
        if isinstance(f.historical_metadata,Exception): raise f.historical_metadata
        return f.historical_metadata
    f.git=git
    return f


def run_helper(f):
    before=copy.deepcopy(f.data)
    poutputs={row['path']:row for row in f.ai['direct_P_C_inputs'][0]['children']}
    coutputs={row['path']:row for row in f.ai['direct_P_C_inputs'][1]['children']}
    with mock.patch.object(c,'prepare_combined_adjudication',side_effect=AssertionError('prepare forbidden')), mock.patch.object(c.source,'read',side_effect=AssertionError('source read forbidden')), mock.patch.object(c.source,'qa',side_effect=AssertionError('QA forbidden')):
        result=c._role_group_edges(f,f.ai,f.component,f.ai['direct_P_C_inputs'],poutputs,f.pi,coutputs,f.ci,f.aid)
    assert before==f.data
    assert fixture.HISTORY not in f.reads
    return result


class RedundantGitPinTests(unittest.TestCase):
    def test_01_exact_historical_blob_reads_one_exact_metadata_path_only(self):
        f=memory(); pedges,cedges=run_helper(f)
        self.assertEqual(len(f.git_calls),1)
        self.assertIn(fixture.VIEW,pedges)
        self.assertNotIn(fixture.HISTORY,pedges)
        self.assertIn(fixture.P+'input-locks.json',cedges)

    def test_02_valid_but_conflicting_historical_blob_rejected(self):
        f=memory(); f.history['git_blob']='f'*40; f.seal_roles()
        with self.assertRaisesRegex(b.Rejected,'Git mode type path and blob'): run_helper(f)
        self.assertEqual(len(f.git_calls),1)

    def test_03_historical_mode_type_path_single_record_are_all_exact(self):
        good=('100644 blob '+'3'*40+'\t'+fixture.HISTORY+'\0').encode()
        cases=[good.replace(b'100644',b'100755'),good.replace(b'100644',b'120000'),good.replace(b'blob ',b'tree '),good.replace(fixture.HISTORY.encode(),b'synthetic/other.json'),good[:-1],good+good,b'',good.replace(b'3'*40,b'f'*40)]
        for index,metadata in enumerate(cases):
            with self.subTest(case=index):
                f=memory(); f.historical_metadata=metadata
                with self.assertRaisesRegex(b.Rejected,'Git mode type path and blob'): run_helper(f)
                self.assertEqual(len(f.git_calls),1)

    def test_04_missing_historical_git_object_stops_without_payload_fallback(self):
        f=memory(); f.historical_metadata=b.Rejected('Git read failed: synthetic old commit unavailable')
        with self.assertRaisesRegex(b.Rejected,'old commit unavailable'): run_helper(f)
        self.assertEqual(len(f.git_calls),1)
        self.assertNotIn(fixture.HISTORY,f.reads)

    def test_05_both_manifest_references_accept_absent_or_exact_optional_blob(self):
        for field in ('existing_exact_dependency_index','authenticated_ranges_reference'):
            for present in (False,True):
                with self.subTest(field=field,present=present):
                    f=memory(); row=dict(f.ai[field]['locked_manifest'])
                    if present: row['git_blob']=f.ref(fixture.P+'input-locks.json')
                    else: row.pop('git_blob',None)
                    f.ai[field]['locked_manifest']=row; run_helper(f)
                    self.assertEqual(len(f.git_calls),1)

    def test_06_both_manifest_references_reject_conflicting_or_malformed_optional_blob(self):
        for field in ('existing_exact_dependency_index','authenticated_ranges_reference'):
            for value in ('f'*40,'broken','A'*40,None,False,[],{}):
                with self.subTest(field=field,value=value):
                    f=memory(); f.ai[field]['locked_manifest']=dict(f.ai[field]['locked_manifest'],git_blob=value)
                    with self.assertRaises(b.Rejected): run_helper(f)
                    self.assertEqual(f.git_calls,[])


if __name__=='__main__': unittest.main(verbosity=2)
