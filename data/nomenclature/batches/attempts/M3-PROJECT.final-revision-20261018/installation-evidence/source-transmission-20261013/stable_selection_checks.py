"""Scope-limited complete source selection transport, no semantic verdict or editing."""
import remainder_audit as a,json,sys
def rows(p):return [json.loads(t) for t in a.path(p).read_text(encoding='utf-8-sig').splitlines() if t]
def check(n):
 p=a.producer(n);at=next(x for x in p['attachments'] if x['candidate_local_path'].endswith('/exact-P-scope-handoffs.jsonl'));hs={x['item_id']:x for x in rows(at['candidate_local_path'])};out=[];cache={}
 for r in p['item_records']:
  h=hs[r['item_id']];ef=h.get('effective_sources');ref=ef['selection'] if ef else h['full_inherited_P_line']['source'];q=a.path(ref['path']);assert a.sha(q)==ref['sha256']
  got=ef['complete_selection_source_record'] if ef else h['full_inherited_P_line'].get('full_text',h['full_inherited_P_line'].get('full_reference_text'))
  if ef and q.suffix in {'.json','.jsonl','.tsv'} and (isinstance(got,dict) or isinstance(got,str) and got.lstrip().startswith('{')):raw=a.resolve(ref)
  elif 'line_1_based' in ref:raw=q.read_text(encoding='utf-8-sig').splitlines()[ref['line_1_based']-1]
  else:raw=q.read_bytes().decode('utf-8-sig')
  if isinstance(raw,dict) and isinstance(got,str):got=json.loads(got)
  pr=r['exact_current_projection'];sel=pr['selection'];ren=next(x for x in pr['rendering_candidates'] if x['rendering_id']==sel['rendering_id'])
  same=sel==h['exact_current_selection'] if 'exact_current_selection' in h else sel==h['proposed_main'] if isinstance(h['proposed_main'],dict) else sel['english_main']==h['proposed_main'] and sel['rendering_id']==h['rendering_id']
  x={'item_id':r['item_id'],'source':ref,'complete_original_source_equal':raw==got,'current_selection_equals_handoff':same,'selection_comparison_extent':'entire exact_current_selection/proposed_main' if 'exact_current_selection' in h or isinstance(h['proposed_main'],dict) else 'proposed_main and rendering_id','REND_head_equals_selected':ren['english_form']==sel['english_main']}
  if 'conditions' in h:
   x.update({'condition_constructions_equal':sel.get('conditional_constructions','')==h['conditions'].get('conditional_constructions',''),'conditional_limit_equal':sel.get('conditional_limit','')==h['conditions'].get('conditional_limit','')})
  else:x['condition_comparison_extent']='not in this handoff schema; whole use/condition carriers separately required'
  out.append(x)
 a.save('stable-selections/'+n+'.json',{'task_id':a.TASK,'package':n,'boundary':'Only precise source object/line and selection/REND/condition transport; no implied reading or approval. Consumer item records in designated v8/archive-v9 only; pending original-P repairs excluded from completion.','checks':out})
 bad=[x for x in out if not all(v for k,v in x.items() if k not in {'item_id','source','selection_comparison_extent','condition_comparison_extent'})];print(n,len(out),'differences',len(bad));print(json.dumps(bad[:6],ensure_ascii=False))
if __name__=='__main__':
 for n in sys.argv[1:]:check(n)
