"""Request-local read checks must complete before an M1 result/write escapes."""
import tempfile, threading, unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import contextmanager
from scripts import editorial_delta as e
from scripts import novel_pipeline as p

class ReadOnlyScopeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.file=self.root/'locked.txt';self.file.write_bytes(b'original')
        self.view=e.PinnedEditorialView(self.root,[{'path':'locked.txt','storage_path':'locked.txt','sha256':p.sha256_bytes(b'original')}])

    def test_standalone_verify_never_reuses_old_bytes(self):
        self.view.read_bytes('locked.txt');self.file.write_bytes(b'drift')
        with self.assertRaises(e.EditorialDeltaError):self.view.verify()

    def test_many_checks_have_initial_and_uncached_final_read(self):
        with patch.object(self.view,'_read_bound',wraps=self.view._read_bound) as reader:
            with e._editorial_read_scope(self.root):
                self.assertEqual(self.view.read_bytes('locked.txt'),b'original')
                for _ in range(200):self.view.verify();self.view.read_bytes('locked.txt')
                self.assertEqual(reader.call_count,1)
            self.assertEqual(reader.call_count,2)

    def test_drift_after_first_read_fails_at_boundary(self):
        with self.assertRaises(e.EditorialDeltaError):
            with e._editorial_read_scope(self.root):
                self.view.read_bytes('locked.txt');self.file.write_bytes(b'drift');self.view.verify()
        self.assertIsNone(e._ACTIVE_READ_SCOPE.get())

    def test_exception_restores_context_and_next_request_checks_fresh(self):
        with self.assertRaisesRegex(RuntimeError,'abort'):
            with e._editorial_read_scope(self.root):
                self.view.read_bytes('locked.txt');raise RuntimeError('abort')
        self.assertIsNone(e._ACTIVE_READ_SCOPE.get())
        self.file.write_bytes(b'drift')
        with self.assertRaises(e.EditorialDeltaError):
            with e._editorial_read_scope(self.root):self.view.read_bytes('locked.txt')

    def test_cross_thread_context_is_not_shared(self):
        result=[]
        with e._editorial_read_scope(self.root):
            self.view.read_bytes('locked.txt')
            def thread():result.append(e._ACTIVE_READ_SCOPE.get())
            worker=threading.Thread(target=thread);worker.start();worker.join()
        self.assertEqual(result,[None])

    def test_overlapping_threads_keep_separate_read_domains(self):
        barrier=threading.Barrier(2);results=[];errors=[]
        def work(tag):
            try:
                with tempfile.TemporaryDirectory() as name:
                    root=Path(name);(root/'x').write_bytes(tag)
                    view=e.PinnedEditorialView(root,[{'path':'x','storage_path':'x','sha256':p.sha256_bytes(tag)}])
                    with e._editorial_read_scope(root):
                        self.assertEqual(view.read_bytes('x'),tag)
                        barrier.wait(timeout=10)
                        self.assertEqual(view.read_bytes('x'),tag)
                        view.verify()
                    results.append((tag,e._ACTIVE_READ_SCOPE.get()))
            except BaseException as exc:errors.append(exc)
        threads=[threading.Thread(target=work,args=(tag,)) for tag in (b'A',b'B')]
        for thread in threads:thread.start()
        for thread in threads:thread.join(timeout=15)
        self.assertFalse(any(thread.is_alive() for thread in threads))
        self.assertEqual(errors,[]);self.assertCountEqual(results,[(b'A',None),(b'B',None)])

    def test_readonly_validator_reuses_existing_owned_scope(self):
        with patch.object(p,'ROOT',self.root),patch.object(p,'_validate_chinese_alignment_readonly',return_value={'valid':True}):
            with e._editorial_read_scope(self.root):
                self.assertEqual(p.validate_chinese_alignment(None),{'valid':True})

    def test_assembler_refuses_publication_inside_outer_read_scope(self):
        with patch.object(p,'ROOT',self.root),patch.object(p,'_prepare_m1_alignment_text') as prepare,patch.object(p,'atomic_write_text') as write:
            with e._editorial_read_scope(self.root):
                with self.assertRaisesRegex(p.PipelineError,'outer read-only scope'):
                    p.assemble_m1_alignment_ledger(None)
            prepare.assert_not_called();write.assert_not_called()

    def test_validator_cannot_return_before_scope_final_check(self):
        @contextmanager
        def failing(_):
            yield
            raise e.EditorialDeltaError('final read changed')
        with patch.object(e,'_editorial_read_scope',failing),patch.object(p,'_validate_chinese_alignment_readonly',return_value={'valid':True}):
            with self.assertRaisesRegex(e.EditorialDeltaError,'final read changed'):
                p.validate_chinese_alignment(None)

    def test_assembler_cannot_create_temp_or_write_if_scope_exit_fails(self):
        @contextmanager
        def failing(_):
            yield
            raise e.EditorialDeltaError('final read changed')
        with patch.object(e,'_editorial_read_scope',failing),patch.object(p,'_prepare_m1_alignment_text',return_value='candidate'),patch.object(p.tempfile,'NamedTemporaryFile') as temp,patch.object(p,'atomic_write_text') as write:
            with self.assertRaisesRegex(e.EditorialDeltaError,'final read changed'):
                p.assemble_m1_alignment_ledger(None)
            temp.assert_not_called();write.assert_not_called()

if __name__=='__main__':unittest.main()
