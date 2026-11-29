"""Local OS-owned advisory locks; file persists, process death releases ownership."""
import os
from contextlib import contextmanager
class Busy(Exception):pass
class Handle:
 def __init__(self,path):
  self.f=open(path,'a+b');self.f.seek(0)
  if os.fstat(self.f.fileno()).st_size==0:self.f.write(b'0');self.f.flush()
  self.f.seek(0)
  try:
   if os.name=='nt':
    import msvcrt
    msvcrt.locking(self.f.fileno(),msvcrt.LK_NBLCK,1)
   else:
    import fcntl
    fcntl.flock(self.f,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except OSError:
   self.f.close();raise Busy(str(path))
 def close(self):
  if self.f.closed:return
  self.f.seek(0)
  if os.name=='nt':
   import msvcrt
   msvcrt.locking(self.f.fileno(),msvcrt.LK_UNLCK,1)
  else:
   import fcntl
   fcntl.flock(self.f,fcntl.LOCK_UN)
  self.f.close()
@contextmanager
def locked(path):
 h=Handle(path)
 try:yield
 finally:h.close()
