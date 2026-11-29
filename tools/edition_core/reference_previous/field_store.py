"""Bounded latest field delta against immutable baseline; no history replay."""
import json,zlib,time
from budget_store import BudgetStore
from system_store import enc,Conflict,sha,same_json_value
class FieldStore(BudgetStore):
 def compact_payload(self,state,head,rows):
  # This experiment retains one baseline and one latest delta, no compaction.
  return None
 def state_bytes(self,state,base):
  by={r['target_segment_id']:r for r in base};changes={}
  for i,r in state['edits'].items():
   old=by[i];sets={k:v for k,v in r.items() if k not in old or not same_json_value(old[k],v)};remove=[k for k in old if k not in r]
   if sets or remove:changes[i]={'set':sets,'remove':remove}
  s=dict(state);s.pop('edits',None);s['field_edits']=changes
  return enc(s).encode()
 def _put(self,kind,data):
  if kind=='state' and (self.root/'CURRENT').exists():
   started=time.process_time();compressed=zlib.compress(data,level=1);self.field_compression_cpu_seconds=getattr(self,'field_compression_cpu_seconds',0)+time.process_time()-started
   if len(compressed)<len(data):
    kind='statez';data=compressed
  return super()._put(kind,data)
