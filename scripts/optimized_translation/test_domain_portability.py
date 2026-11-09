"""Domain/provision import contracts do not require a POSIX module or OS name."""
import pathlib,subprocess,sys,unittest
HERE=pathlib.Path(__file__).resolve().parent
class DomainPortabilityTests(unittest.TestCase):
 def test_missing_platform_modules_does_not_block_domain_imports(self):
  code=r'''
import builtins,importlib.util,pathlib,subprocess,sys,tempfile
# Initialize the standard library host adapter before testing project imports.
root=pathlib.Path(sys.argv[1]);sys.path[:0]=[str(root),str(root/'provision')]
original=builtins.__import__
def guarded(name,*args,**kwargs):
 if name.split('.')[0] in {'fcntl','resource','msvcrt','winreg'}:raise ModuleNotFoundError('deliberately unavailable platform module')
 return original(name,*args,**kwargs)
builtins.__import__=guarded
for name in ['mainline_bridge','scoped_source','git_install','entry','build_runtime','rebuild_capture','native_use','sync_installed_targets','check_capabilities']:
 __import__(name)
print('PASS')
'''
  p=subprocess.run([sys.executable,'-B','-c',code,str(HERE)],capture_output=True,text=True,timeout=20)
  self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(p.stdout.strip(),'PASS')
 def test_host_executes_authenticated_source_not_timestamp_pyc(self):
  code=r'''
import hashlib,os,pathlib,py_compile,sys,tempfile
sys.path.insert(0,str(pathlib.Path(sys.argv[1])/'provision'));import build_runtime as b
with tempfile.TemporaryDirectory() as tmp:
 path=pathlib.Path(tmp)/'host_checkpoint.py'
 old=b"marker='cached'\ndef verify_bundle(): return {}\nplatform=object()\n";new=old.replace(b'cached',b'source');assert len(old)==len(new)
 path.write_bytes(old);stamp=path.stat();py_compile.compile(str(path),doraise=True)
 path.write_bytes(new);os.utime(path,ns=(stamp.st_atime_ns,stamp.st_mtime_ns))
 host=b.host(tmp,hashlib.sha256(new).hexdigest());assert host.marker=='source'
print('PASS')
'''
  p=subprocess.run([sys.executable,'-B','-c',code,str(HERE)],capture_output=True,text=True,timeout=20)
  self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(p.stdout.strip(),'PASS')
if __name__=='__main__':unittest.main(verbosity=2)
