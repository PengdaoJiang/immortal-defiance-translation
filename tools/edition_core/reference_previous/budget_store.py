"""Opt-in isolated compression + cooperative file-payload budget, not disk quota."""
import json,zlib,shutil,time
from system_store import SystemStore,Conflict,sha
from process_lock import locked,Handle,Busy
class SpaceBudgetExceeded(Conflict):pass
class BudgetStore(SystemStore):
 _honors_budget=True
 def set_budget(self,max_file_payload_bytes,minimum_free_bytes=0):
  handles=[]
  try:
   with locked(self.root/'MAINTENANCE.lock'):
    for p in self.root.glob('lease-*'):handles.append(Handle(p))
    settings=dict(max_file_payload_bytes=int(max_file_payload_bytes),minimum_free_bytes=int(minimum_free_bytes),reserve=65536)
    if settings['max_file_payload_bytes']<self.payload()+65536:raise SpaceBudgetExceeded('budget smaller than current state plus control reserve')
    (self.root/'BUDGET.json').write_text(json.dumps(settings),encoding='utf-8')
  except Busy as ex:raise Conflict('cannot change budget with active preparation') from ex
  finally:
   for h in handles:h.close()
 def payload(self):return sum(p.stat().st_size for p in self.root.iterdir() if p.is_file())
 def _write(self,name,data):
  try:return self._budget_write(name,data)
  except Busy as ex:raise Conflict('budget writer active; retry after replanning') from ex
 def _budget_write(self,name,data):
  settings=self.root/'BUDGET.json'
  if not settings.exists():return super()._write(name,data)
  with locked(self.root/'BUDGET.lock'):
   limits=json.loads(settings.read_text(encoding='utf-8'));total=self.payload()
   if total+len(data)+limits['reserve']>limits['max_file_payload_bytes']:
    raise SpaceBudgetExceeded('insufficient logical staging budget; CURRENT unchanged unless publication already completed; discard and collect before retry')
   if shutil.disk_usage(self.root).free<len(data)+limits['minimum_free_bytes']:
    raise SpaceBudgetExceeded('insufficient available filesystem space')
   super()._write(name,data)
   self.observed_write_checkpoint_max=max(getattr(self,'observed_write_checkpoint_max',0),self.payload())
 def _put(self,kind,data):
  # Initial baseline remains existing artifact bytes. Only new output is encoded.
  # Lossless object representation; readers decode before official rendering.
  if kind in ('base','english') and (self.root/'CURRENT').exists():
   started=time.process_time();compressed=zlib.compress(data,level=1);self.compression_cpu_seconds=getattr(self,'compression_cpu_seconds',0)+time.process_time()-started
   if len(compressed)<len(data):kind+='z';data=compressed
  name=kind+'-'+sha(data)
  if (self.root/name).exists() and (self.root/name).read_bytes()!=data:
   raise Conflict('existing content object differs; refuse reuse')
  return super()._put(kind,data)
