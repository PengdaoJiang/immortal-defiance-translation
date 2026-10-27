"""Remaining exact source relations, not another technical or literary guard."""
import resume as r, current_checks as c
import json, collections
from pathlib import Path
a=r.a
CACHE={}
HASHES={}
def digest(p):
 if str(p) not in HASHES:HASHES[str(p)]=a.sha(p)
 return HASHES[str(p)]
def data(p):
 p=str(p)
 if p not in CACHE:CACHE[p]=c.load(p)
 return CACHE[p]
def run():
 result={'task_id':a.TASK,'boundary':'exact named current P bytes and source relations only; differences retain source/current text for explicit reasoning, no automatic literary acceptance'}
 for n in r.SCOPES:
  if not r.current(n).exists():continue
  p=a.obj(r.current(n));record={'producer_path':r.current(n).relative_to(a.ROOT).as_posix(),'sha256':a.sha(r.current(n))}
  rows=data(c.att(n,'actual-use-current.jsonl'));checks=[]
  for i,z in enumerate(rows,1):
   cp=z['current_projection'];sp=cp.get('source_path');rn=cp.get('record_number')
   if not sp or not rn:
    route,sp,sh,rn=z['association']['source_tuple'];raw=data(sp)[rn-1]
    if route=='same-original-P-PERSONS-local-use':expected=raw['after_effective_record']
    elif route=='same-original-P-PERSONS-textual-overlay':
     interface=data(c.att('PERSONS','persons-local-textual-interfaces.jsonl'))[rn-1]
     target=interface['original_target'];oldline=target['source_line_exact'];start,end=target['character_span_zero_based_in_line'];change=raw['exact_inherited_change']
     assert digest(target['path'])==target['sha256']
     assert a.path(target['path']).read_text(encoding='utf-8-sig').splitlines()[target['line_1_based']-1]==oldline
     assert oldline[start:end]==change['old']
     current_line=oldline[:start]+change['new']+oldline[end:]
     assert current_line==interface['current_line_overlay']
     expected={'exact_inherited_change':change,'current_line_overlay':current_line}
    else:raise ValueError(('unhandled exact wrapper',n,i,route))
    checks.append({'line':i,'mode':'explicit-current-source-wrapper','source_path':sp,'source_sha256':sh,'source_hash_equal':digest(sp)==sh,'record_number':rn,'complete_effective_projection_equal':cp['payload']==expected,'differences':r.diffs(expected,cp['payload'])});continue
   raw=data(sp)
   if isinstance(raw,dict):
    assert rn==1,(n,i,sp,rn)
    source=raw
   else:source=raw[rn-1]
   checks.append({'line':i,'source_path':sp,'source_sha256':cp.get('source_sha256'),'source_hash_equal':digest(sp)==cp.get('source_sha256'),'record_number':rn,'differences':r.diffs(source,cp['payload'])})
  record['actual']=checks
  additional=data(c.att(n,'additional-current-use-projections.jsonl'));adds=[]
  for i,z in enumerate(additional,1):
   if not z.get('original_source'):
    adds.append({'line':i,'mode':'explicit-new-source-wrapper','record':z});continue
   ref=z['original_source'];src=a.resolve(ref);hand=z.get('full_locked_handoff_record',z);cp=z['current_projection']
   vals=[v for _,v in a.walk(z)]
   handvals=[v for _,v in a.walk(hand)]
   counter=a.resolve(z['original_counter_source']) if z.get('original_counter_source') else None
   adds.append({'line':i,'source':ref,'whole_source_present':src in handvals or src in vals,'counter_whole_present':counter in vals if counter is not None else None,'source_projection_differences':[{ 'field':k,'source':v,'current':cp.get(k)} for k,v in src.items() if k in cp and cp[k]!=v]})
  record['additional']=adds
  cond=[]
  for z in data(c.att(n,'complete-package-condition-carriers.jsonl')):
   ref=z.get('source');text_field='content_utf8_exact' if 'content_utf8_exact' in z else 'historical_content_utf8_exact';txt=z.get(text_field);entry={'source':ref,'current_fields':sorted(z.keys()),'source_text_field':text_field}
   if ref and txt is not None:
    entry['source_hash_equal']=a.sha(ref['path'])==ref['sha256']
    entry['complete_source_text_equal']=a.path(ref['path']).read_bytes().decode('utf-8-sig')==txt
    entry['text_equal_after_newline_normalization']=a.path(ref['path']).read_text(encoding='utf-8-sig')==txt.replace('\r\n','\n')
   if 'current_content_utf8' in z:
    before=txt;after=z['current_content_utf8'];entry['current_content_different']=before!=after
    entry['explicit_overlays']=z.get('current_effective_overlays')
   cond.append(entry)
  record['complete_conditions']=cond
  result[n]=record
  print(n,'actual',len(checks),'raw/source differences',sum(bool(z.get('differences')) for z in checks),'source hashes false',sum(z.get('source_hash_equal') is False for z in checks),'additional',len(adds),'missing wholeP/C',sum(z.get('whole_source_present') is False or z.get('counter_whole_present') is False for z in adds),'condition source false',sum(z.get('source_hash_equal') is False or (z.get('complete_source_text_equal') is False and z.get('text_equal_after_newline_normalization') is False) for z in cond))
 a.save('remaining-exact-source-transfer.json',result)
def measures_maps():
 p=a.obj(r.current('MEASURES'));arc=a.obj(p['complete_literary_evidence_archive']['candidate_local_path'])['files'];base=data(r.source('MEASURES',38));cond=data(c.att('MEASURES','complete-package-condition-carriers.jsonl'));known=[v for _,v in a.walk(cond)]
 # The complete AA map is preserved in its source-text carrier; parse exactly.
 maps=[]; decoded=[]
 for t in known:
  if isinstance(t,str) and t.startswith('{'):
   try:x=json.loads(t)
   except ValueError:continue
   decoded.extend(v for _,v in a.walk(x))
 for z in base['inherited_maps']:
  found=[v for v in arc if v['sha256']==z['sha256'] and v['original_path']==z['path']]
  rows=data(z['path']);maps.append({'AA_declaration':z,'source_hash_equal':a.sha(z['path'])==z['sha256'],'physical_rows_equal':len(rows)==z['line_count'],'whole_archive_copies':len(found),'archive_bytes_equal':all(a.sha(v['candidate_local_path'])==z['sha256'] for v in found) if found else None,'full_declaration_in_current_condition':z in known or z in decoded})
 a.save('measures-six-map-transport.json',{'task_id':a.TASK,'producer_sha256':a.sha(r.current('MEASURES')),'checks':maps,'boundary':'all six complete map references and all-target selectors transmitted under AA priority; original build files reachable and hash-equal, but no whole copies found in this exact current archive. This is a final delivery dependency to retain or archive, not a loss of existing local source. Original literary full-map reading belongs to original AA/AJ/A chain; this task does not claim a fresh full six-map adjudication.'})
 print('MEASURES six maps',[(z['AA_declaration']['label'],z['whole_archive_copies'],z['full_declaration_in_current_condition']) for z in maps])
if __name__=='__main__':
 import sys
 if len(sys.argv)>1 and sys.argv[1]=='maps':measures_maps()
 else:run()
