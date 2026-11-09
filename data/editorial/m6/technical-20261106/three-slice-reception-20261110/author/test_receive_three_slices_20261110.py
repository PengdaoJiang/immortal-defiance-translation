"""New-scope regression tests. Every prose/count/role fixture is synthetic.

No actual A or real preflight, prepare, validator, writer, Git mutation or
native action runs. Only newly changed scope, boundary, loading and cache
behavior is exercised; unchanged legacy behavior retains its old review.
"""
import ast, copy, importlib.util, importlib._bootstrap_external, itertools
import json, os, pathlib, subprocess, sys, tempfile, types, unittest
from unittest import mock
HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('three_reception', HERE/'receive_three_slices_20261110.py')
h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
import scoped_source
EXPECTED = {'v02-117-125': (117,125,116), 'v03-181-185': (181,185,180), 'v04-217-224': (217,224,216)}


def fixture(selected, changed=True):
    scope=h.scope_for(selected); before={}
    for number,path in enumerate(scope):
        segments=[{'en':'SYNTHETIC old %d/%d'%(number,i), 'target_segment_id':'SYNTHETIC-T%d-%d'%(number,i),
                   'source_paragraph_ids':['SYNTHETIC-P%d-%d'%(number,i)], 'presentation':{'test':'preserve'}} for i in range(3)]
        segments[1]['notes']=None; segments[2]['notes']=''
        before[path]={'status':'draft','chapter_title_en':'SYNTHETIC title','notes':['SYNTHETIC complete notes'],'segments':segments}
    after=copy.deepcopy(before); changes=[]
    if changed:
        for path in scope[::2]:
            after[path]['segments'][0]['en']+=' revised'
            changes.append({'path':path,'pointer':'/segments/0/en','operation':'replace','field_kind':'en','before_present':True,'after_present':True})
    contract={'scope_units':scope,'scope_paragraphs':3*len(scope),'en_changes':len(changes),'changed_unit_files':len(changes),
              'preserved_missing_segment_notes':len(scope),'preserved_present_segment_notes':2*len(scope),'notes_additions':0}
    return before,after,changes,contract


def qa_for(before,contract):
    files=[{'source_unit_id':pathlib.PurePosixPath(path).stem,'status':'draft','complete_source_coverage':True,'title_translated':True,
            'segments':3,'source_paragraphs_covered':3,'source_paragraphs_total':3,'nonempty_english_segments':3,'empty_english_segments':0} for path in before]
    return {'valid':True,'new_approval':False,'validation_only':True,'production_authorized':False,'entry_authorized':False,
            'errors':[],'warnings':[],'calls':1,'translation_files':len(before),'candidate_source_anchors_checked':contract['en_changes'],
            'source_selected_bytes':100,'source_index_bytes':100,'status_counts':{'draft':len(before)},'scope_units':[r['source_unit_id'] for r in files],'files':files}


def totals_fixture(markers=None,totals=None):
    markers=markers or {'v02':116,'v03':180,'v04':216}
    values=totals or {'units':331,'paragraphs':19118,'en_changes':442,'notes_additions':1}
    raw=(('本轮本地累计{units}单元、{paragraphs}源段SYNTHETIC非真实新覆盖，按全书120697源段计落稿覆盖%.2f%%；实际{en_changes}处en改动、{notes_additions}处完整notes新增。\n'%(100*values['paragraphs']/120697)).format(**values)
         +'当前滚动工作：V02已装至%d，SYNTHETIC旧调度；V03已装至%d，SYNTHETIC旧调度。V04已装至%d：SYNTHETIC既有呈现限制；纯文/native未知能力不冒当前。V04下一片SYNTHETIC C中；V02/V03卷尾SYNTHETIC新P，均未批准。V05已装至435。\n'%(markers['v02'],markers['v03'],markers['v04'])).encode()
    row={'path':h.CONTINUATION,'bytes':len(raw),'sha256':h.b.sha(raw)}
    snap=types.SimpleNamespace(commit='1'*40,read=lambda p:raw,verify=lambda r:h.b.need(r==row,'synthetic pinned continuation'))
    return snap,{'format':'m6-next-slice-reception-totals/v1','base_commit':snap.commit,**values,'continuation_evidence':row},raw


class NewBoundaryTests(unittest.TestCase):
    def test_exact_9_5_8_ordered_sequences(self):
        for name,(first,last,previous) in EXPECTED.items():
            self.assertEqual(h.scope_for(name),['translation/en/units/SU-%06d.json'%n for n in range(first,last+1)])
            self.assertEqual(h.SLICES[name]['previous'],previous)
        self.assertEqual([len(h.scope_for(x)) for x in EXPECTED],[9,5,8])
        for name in ('v02-109-116','v03-173-180','v04','v02-116-125'):
            with self.assertRaises(h.b.Rejected):h.scope_for(name)

    def test_contract_new_cardinality_and_no_fixed_delta(self):
        for name in EXPECTED:
            c=fixture(name)[3]; lock={'commit':'1'*40,'path':'data/editorial/SYNTHETIC-NOT-AN-A.json','bytes':1,'sha256':'2'*64,'git_blob':'3'*40}
            c.update(format='m6-next-slice-reception-scope/v1',base_commit='1'*40,slice=name,scope_previously_counted=False,final_a_lock=lock,role_ids=['SYNTHETIC-P','SYNTHETIC-C','SYNTHETIC-A'])
            snap=types.SimpleNamespace(commit='1'*40,verify=lambda r:None,evidence=lambda p:lock)
            for n in (0,1,len(h.scope_for(name))):
                c.update(en_changes=n,changed_unit_files=n);h.check_scope_input(snap,name,c,lock['path'])
            for key,value in [('scope_units',list(reversed(c['scope_units']))),('changed_unit_files',len(h.scope_for(name))+1),('scope_previously_counted',0)]:
                with self.assertRaises(h.b.Rejected):h.check_scope_input(snap,name,{**c,key:value},lock['path'])

    def test_new_scope_full_and_zero_change_censuses(self):
        for name in EXPECTED:
            for changed in (False,True):
                before,after,changes,c=fixture(name,changed);proof=h.census(before,after,changes,c)
                self.assertEqual(proof['scope_units'],len(h.scope_for(name)))
                self.assertEqual(proof['unchanged_en_paragraphs']+proof['en_changes'],c['scope_paragraphs'])
                h.validate_qa(qa_for(before,c),c,before)

    def test_strict_new_scope_counts_and_QA_unit_sequences(self):
        for name in EXPECTED:
            before,after,changes,c=fixture(name)
            for key in ('scope_paragraphs','en_changes','changed_unit_files','preserved_missing_segment_notes','preserved_present_segment_notes','notes_additions'):
                for value in (False,True,float(c[key]),str(c[key]),None,c[key]+1):
                    with self.subTest(slice=name,key=key,value=value),self.assertRaises(h.b.Rejected):h.census(before,after,changes,{**c,key:value})
            for key in ('translation_files','candidate_source_anchors_checked'):
                for value in (True,8.0,'8',None,99):
                    qa=qa_for(before,c);qa[key]=value
                    with self.assertRaises(h.b.Rejected):h.validate_qa(qa,c,before)
            for key in ('scope_units','files'):
                qa=qa_for(before,c);qa[key].reverse()
                with self.assertRaises(h.b.Rejected):h.validate_qa(qa,c,before)

    def test_new_units_preserve_all_non_en_fields_and_extra_en_rejects(self):
        for name in EXPECTED:
            before,after,changes,c=fixture(name)
            for path in before:
                mutations=[lambda d:d.update(status='approved'),lambda d:d.update(chapter_title_en='bad'),lambda d:d.update(notes=[]),
                           lambda d:d['segments'][1].update(en='extra'),lambda d:d['segments'][0].update(notes=None),lambda d:d['segments'][1].pop('notes'),
                           lambda d:d['segments'][2].update(notes=None),lambda d:d['segments'][0].update(target_segment_id='bad'),
                           lambda d:d['segments'][0].update(source_paragraph_ids=[]),lambda d:d['segments'][0].update(presentation={}),lambda d:d['segments'].reverse()]
                for mutation in mutations:
                    altered=copy.deepcopy(after);mutation(altered[path])
                    with self.subTest(slice=name,path=path),self.assertRaises(h.b.Rejected):h.census(before,altered,changes,c)

    def test_boundary_only_preserves_every_other_byte_and_V04_limits(self):
        for name,(_,last,previous) in EXPECTED.items():
            proof=h.census(*fixture(name));snap,totals,raw=totals_fixture();after,updated=h.checked_totals(snap,totals,raw,name,proof)
            old='V%s已装至%d'%(name[1:3],previous);new='V%s已装至%d'%(name[1:3],last)
            a=h.SUMMARY.search(raw.decode());b=h.SUMMARY.search(updated)
            restore=updated[:b.start()]+a[0]+updated[b.end():]
            self.assertEqual(restore.replace(new,old,1).encode(),raw)
            self.assertEqual(after['units'],331+proof['scope_units'])
            self.assertIn('既有呈现限制；纯文/native未知能力不冒当前',updated)
            self.assertIn('均未批准',updated) # explicit parent-owned prose synchronization

    def test_all_six_installation_orders_and_count_again_rejection(self):
        expected={'units':353,'paragraphs':19184,'en_changes':454,'notes_additions':1} # SYNTHETIC increments
        for order in itertools.permutations(EXPECTED):
            totals=None;markers={'v02':116,'v03':180,'v04':216}
            for name in order:
                snap,c,raw=totals_fixture(markers,totals);proof=h.census(*fixture(name));totals,_=h.checked_totals(snap,c,raw,name,proof)
                markers[name[:3]]=h.SLICES[name]['last'];s2,c2,r2=totals_fixture(markers,totals)
                with self.assertRaises(h.b.Rejected):h.checked_totals(s2,c2,r2,name,proof)
            self.assertEqual(totals,expected)

    def test_boundary_is_exact_integer_and_primary_summary_is_single(self):
        for name,(_,last,previous) in EXPECTED.items():
            proof=h.census(*fixture(name))
            for n in (previous*10,last,previous-1):
                markers={'v02':116,'v03':180,'v04':216};markers[name[:3]]=n;s,c,raw=totals_fixture(markers)
                with self.assertRaises(h.b.Rejected):h.checked_totals(s,c,raw,name,proof)
            s,c,raw=totals_fixture();double=raw+raw;c['continuation_evidence'].update(bytes=len(double),sha256=h.b.sha(double));s.read=lambda p:double
            with self.assertRaises(h.b.Rejected):h.checked_totals(s,c,double,name,proof)

    def test_existing_index_metadata_contains_exact_new_contiguous_ranges(self):
        # Actual INDEX METADATA ONLY. No real prose, final-A check or coverage claim.
        raw=(h.HOME/'pinned-source-index-v2.json').read_bytes();self.assertEqual(h.b.sha(raw),h.INDEX_SHA);index=h.b.strict_json(raw)
        for name in EXPECTED:
            units=[pathlib.PurePosixPath(p).stem for p in h.scope_for(name)]
            for entry in index['files'].values():
                rows=[entry['ranges'][u] for u in units]
                self.assertTrue(all(r['bytes']>0 and r['rows']>0 for r in rows))
                self.assertTrue(all(a['offset']+a['bytes']==b['offset'] for a,b in zip(rows,rows[1:])))

    def test_synthetic_source_loading_uses_only_new_ranges_and_changed_basis_stops(self):
        for name,(_,last,previous) in EXPECTED.items():
            with tempfile.TemporaryDirectory(dir=HERE,prefix='synthetic-source-') as td:
                root=pathlib.Path(td);units=['SU-%06d'%n for n in range(previous,last+2)];index={'format':'pinned-source-ranges/v1','guards':{p:scoped_source.KNOWN_BASIS[p] for p in scoped_source.SOURCE_GUARDS},'files':{}};expected=[]
                for kind,path in scoped_source.SOURCE_FILES.items():
                    content=b'';ranges={}
                    for unit in units:
                        row={'source_unit_id':unit}
                        if kind=='paragraphs':row.update(zh_critical='SYNTHETIC',zh_diplomatic='SYNTHETIC',critical_sha256=h.b.sha(b'SYNTHETIC').upper(),diplomatic_sha256=h.b.sha(b'SYNTHETIC').upper())
                        chunk=h.b.canonical(row)+b'\n';ranges[unit]={'offset':len(content),'bytes':len(chunk),'rows':1,'sha256':h.b.sha(chunk)};content+=chunk
                    dest=root/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(content)
                    index['files'][kind]={'path':path,'git_blob':scoped_source.KNOWN_BASIS[path],'ranges':ranges}
                    expected += [(dest,ranges[u]['offset'],ranges[u]['bytes']) for u in units[1:-1]]
                ip=root/'SYNTHETIC-index.json';raw=h.b.canonical(index);ip.write_bytes(raw);snap=types.SimpleNamespace(repo=root,ref=lambda p:scoped_source.KNOWN_BASIS[p])
                real_open=pathlib.Path.open;observed=[];test=self
                class Guard:
                    def __init__(self,p):self.path=p;self.file=real_open(p,'rb')
                    def __enter__(self):return self
                    def __exit__(self,*args):self.file.close()
                    def seek(self,n):return self.file.seek(n)
                    def read(self,n=-1):test.assertGreater(n,0);observed.append((self.path,self.file.tell(),n));return self.file.read(n)
                def bounded(p,mode='r',*args,**kwargs):return Guard(p) if p in [root/x for x in scoped_source.SOURCE_FILES.values()] else real_open(p,mode,*args,**kwargs)
                with mock.patch.object(pathlib.Path,'open',bounded):result=scoped_source.read(snap,ip,h.b.sha(raw),units[1:-1])
                self.assertEqual(observed,sorted(expected,key=lambda row:row[0].as_posix()));self.assertEqual([r['source_unit_id'] for r in result['units']],units[1:-1]);self.assertEqual(result['read_bytes'],sum(n for _,_,n in expected))
                snap.ref=lambda p:'0'*40
                with self.assertRaises(h.b.Rejected):scoped_source.read(snap,ip,h.b.sha(raw),units[1:-1])

    def launch(self,flags,prefix='fresh'):
        with tempfile.TemporaryDirectory(dir=HERE,prefix='synthetic-cache-') as td:
            home=pathlib.Path(td);artifact=home/'H';artifact.mkdir();scripts=home/'latest-main/scripts/optimized_translation';scripts.mkdir(parents=True)
            helper=artifact/'receive_three_slices_20261110.py';helper.write_bytes((HERE/helper.name).read_bytes());trusted=b'ORIGIN = "authenticated source"\n'
            bridge=scripts/'mainline_bridge.py';bridge.write_bytes(trusted);(scripts/'combined_adjudication.py').write_text('# SYNTHETIC stub\n');(scripts/'entry.py').write_text('def verify_pipeline(s): return {}\n')
            late=home/'latest-main/scripts/novel_pipeline.py';late.write_bytes(trusted)
            for source in (bridge,late):
                with mock.patch.object(sys,'pycache_prefix',None):cache=pathlib.Path(importlib.util.cache_from_source(str(source)))
                self.assertTrue(cache.is_relative_to(home));cache.parent.mkdir(parents=True,exist_ok=True)
                cache.write_bytes(importlib._bootstrap_external._code_to_timestamp_pyc(compile('ORIGIN = "cached marker"\n',str(source),'exec'),int(source.stat().st_mtime),len(trusted)))
            chosen=home/'fresh-prefix'
            if prefix=='existing':chosen.mkdir()
            elif prefix=='internal':chosen=home/'latest-main/fresh-prefix'
            elif prefix=='relative':chosen=pathlib.Path('relative-prefix')
            elif prefix=='symlink':chosen.symlink_to(home/'missing-target')
            elif prefix=='ancestor-symlink':
                alias=home/'alias';alias.symlink_to(artifact,target_is_directory=True);chosen=alias/'fresh-prefix'
            args=[sys.executable,*flags]
            if prefix is not None:args+=['-X','pycache_prefix='+str(chosen)]
            program='import importlib.util,json,sys; s=importlib.util.spec_from_file_location("synthetic",sys.argv[1]); h=importlib.util.module_from_spec(s); s.loader.exec_module(h); h.require_fresh_external_pycache(); sys.path.insert(0,str(h.REPO)); from scripts import novel_pipeline; print(json.dumps({"initial":h.b.ORIGIN,"late":novel_pipeline.ORIGIN}))'
            env={k:v for k,v in os.environ.items() if not k.startswith(('PYTHON','GIT_'))}
            result=subprocess.run([*args,'-c',program,str(helper)],env=env,capture_output=True)
            if prefix=='fresh' and '-B' in flags:self.assertFalse(chosen.exists())
            return result

    def test_fresh_cache_launch_uses_source_for_initial_and_late_imports(self):
        r=self.launch(['-B']);self.assertEqual(r.returncode,0,r.stderr.decode());self.assertEqual(json.loads(r.stdout),{'initial':'authenticated source','late':'authenticated source'})

    def test_B_only_and_prefix_without_B_reject_before_imports(self):
        for flags,prefix in [(['-B'],None),([],'fresh')]:
            r=self.launch(flags,prefix);self.assertNotEqual(r.returncode,0);self.assertIn(b'launch requires',r.stderr)

    def test_existing_internal_relative_and_symlink_prefix_reject(self):
        for prefix in ('existing','internal','relative','symlink','ancestor-symlink'):
            r=self.launch(['-B'],prefix);self.assertNotEqual(r.returncode,0);self.assertIn(b'never-existing external',r.stderr)

    def test_created_or_reconfigured_cache_prefix_rejects_on_recheck(self):
        with tempfile.TemporaryDirectory(dir=HERE,prefix='synthetic-constraint-') as td:
            prefix=pathlib.Path(td)/'fresh'
            with mock.patch.object(sys,'pycache_prefix',str(prefix)),mock.patch.dict(sys._xoptions,{'pycache_prefix':str(prefix)}):
                self.assertEqual(h.require_fresh_external_pycache(),str(prefix));prefix.mkdir()
                with self.assertRaises(RuntimeError):h.require_fresh_external_pycache()
            with mock.patch.object(sys,'pycache_prefix',str(prefix)+'-other'):
                with self.assertRaises(RuntimeError):h.require_fresh_external_pycache()

    def test_no_new_writer_or_production_calls_and_default_check(self):
        source=(HERE/'receive_three_slices_20261110.py').read_text();tree=ast.parse(source)
        mutators={'mkdir','write_bytes','write_text','unlink','replace','rename','_install_with_evidence_handoff','_prepare_install_evidence_handoff'}
        for function in [n for n in tree.body if isinstance(n,ast.FunctionDef)]:
            for n in ast.walk(function):
                if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in mutators:self.assertEqual(function.name,'install')
        args=['--slice','v04-217-224']
        for name in ('expected-head','prepared','prepared-sha256','qa-sha256','plan-sha256','final-a-lock','scope-input','scope-sha256','totals','totals-sha256','output','formal-outlet'):args+=['--'+name,'SYNTHETIC-placeholder']
        self.assertEqual(h.parser().parse_args(args).mode,'check');self.assertEqual(source.count('novel_pipeline._install_with_evidence_handoff('),1)
        for forbidden in ("git('add'","git('commit'","git('update-ref'","git('hash-object'","git('update-index'",'prepare_tree(','native_use','build_runtime','admit-source'):self.assertNotIn(forbidden,source)


if __name__=='__main__':unittest.main(verbosity=2)
