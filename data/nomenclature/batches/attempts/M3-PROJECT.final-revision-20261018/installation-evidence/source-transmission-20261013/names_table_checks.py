"""Exact source->current fields for the now-read 0080 table. No literary decisions."""
import remainder_audit as a,json
def rows(p):return [json.loads(t) for t in a.path(p).read_text(encoding='utf-8-sig').splitlines() if t]
p=a.producer('0080')
at={a.path(x['candidate_local_path']).name:x for x in p['attachments']}
source=next(x for x in a.arc('0080') if x['sha256'].startswith('53F5ED'))
src=rows(source['candidate_local_path']);hand=rows(at['exact-P-scope-handoffs.jsonl']['candidate_local_path'])
ao=a.obj(next(x['candidate_local_path'] for x in a.arc('0080') if x['sha256'].startswith('59DA73')))
full_title=next(x['row'] for x in ao['row_appends'] if x['row']['item_id']=='NOM-001452')
hi={x['item_id']:x for x in hand};pi={x['item_id']:x for x in p['item_records']}
assert len(src)==len(hi)==len(pi)==280 and set(hi)==set(pi)=={x['item_id'] for x in src}
out=[]
for s in src:
 r=pi[s['item_id']];h=hi[s['item_id']];pr=r['exact_current_projection'];sel=pr['selection'];rr=next(x for x in pr['rendering_candidates'] if x['rendering_id']==sel['rendering_id'])
 raw=h['effective_sources']['complete_selection_source_record'];raw=json.loads(raw) if isinstance(raw,str) else raw
 checks={'complete_source_object_equal':raw==s,'selected_english_equal':sel['english_main']==s['producer_selected_english'],'current_rendering_equal':rr['english_form']==s['producer_selected_english']}
 mapping={'semantic_review':'semantic_coverage','ecological_review':'ecological_niche','phonology_review':'sound','morphology_review':'morphology','register':'register','false_association_review':'false_association'}
 if s['item_id']=='NOM-001452':
  checks['AO_exact_full_title_row_except_status']={k:v for k,v in rr.items() if k!='status'}=={k:v for k,v in full_title.items() if k!='status'}
 else:checks.update({'six_tests/'+k:rr[k]==s['six_tests'][v] for k,v in mapping.items()})
 if 'producer_reason' in s:checks['producer_reason_equal']=rr['notes']==s['producer_reason']
 if s['item_id']=='NOM-001452':checks['AO_complete_derivatives']=rr['derivatives']==full_title['derivatives']
 elif rr['derivatives'].startswith('{'):
  d=json.loads(rr['derivatives']);checks['complete_local_overrides_and_short_decisions']=d=={k:s.get(k,[]) for k in ['local_use_overrides','locked_short_form_decisions']}
 else:checks['derivatives_exact_source_reference']='53F5ED65DA6BCFA8D7851CF03729618A5D5BA942E4C52A661AD78F7B0660B13A' in rr['derivatives'] and 'disclosure_boundary' in rr['derivatives']
 out.append({'item_id':s['item_id'],'source_row':src.index(s)+1,'selected_rendering_id':sel['rendering_id'],'checks':checks,'short_decisions_count':len(s.get('locked_short_form_decisions',[])),'local_overrides_count':len(s.get('local_use_overrides',[])),'unique_conditions_source':'complete_source_object_equal covers the complete local_relationship/disclosure/pronunciation/form/whole_book_use_binding object, not only name spelling'})
n2=rows(at['N2-pinyin-source-dispositions.jsonl']['candidate_local_path']);n2out=[]
for s in n2:
 r=pi[s['item_id']];pr=r['exact_current_projection'];en=next((x for x in pr['english_precedents'] if x['precedent_id']==s['precedent_id']),None)
 n2out.append({'item_id':s['item_id'],'precedent_id':s['precedent_id'],'whole_application_equal':s in r['n2_correspondence']['source_applications'],'ENPR_English_equal':en is not None and en['english_form']==s['english_form'],'ENPR_evidence_type_equal':en is not None and en['evidence_type']==s['existing_evidence_type'],'real_source_retained':any(x['source_id']==s['source_id'] for x in pr['linked_sources'])})
result={'task_id':a.TASK,'boundary':'stable v8 only; source literary table and N2 exact strings read separately; full object equality and exact consumer fields do not replace reading or future C/A','source':source,'package_producer_sha256':a.sha(next(x['latest_producer_path'] if 'latest_producer_path' in x else x['producer_path'] for x in a.obj(a.BASE/'handoff-names-places-v8-20261013.json')['stable_packages'] if x['batch_id'].endswith('-0080'))),'table_checks':out,'N2_checks':n2out}
actual=rows(at['actual-use-current.jsonl']['candidate_local_path']);cache={};ac=[]
for i,r in enumerate(actual,1):
 cp=r['current_projection'];key=cp['source_sha256']
 if key not in cache:
  ar=next(x for x in a.arc('0080') if x['sha256']==key);assert a.sha(ar['candidate_local_path'])==key;cache[key]=(ar,rows(ar['candidate_local_path']))
 ar,v=cache[key];s=v[cp['record_number']-1]
 ac.append({'current_line':i,'source_path':cp['source_path'],'source_sha256':key,'record_number':cp['record_number'],'whole_current_payload_equal':cp['payload']==s})
result['actual_uses_whole_stream_objects']=ac
a.save('0080-table-and-N2-checks.json',result)
fail=[{'item_id':x['item_id'],'false_checks':[k for k,v in x['checks'].items() if not v]} for x in out if not all(x['checks'].values())]
nf=[x for x in n2out if not all(v for k,v in x.items() if k not in {'item_id','precedent_id'})]
print('280 source/current checks',len(out),'differing rows',len(fail));print(json.dumps(fail[:15],ensure_ascii=False));print('273 N2 whole applications and ENPR/source',len(n2out),'differences',len(nf));print(json.dumps(nf[:15],ensure_ascii=False))
af=[x for x in ac if not x['whole_current_payload_equal']];print('1552 actual stream objects exact comparison',len(ac),'differences',len(af));print(json.dumps(af[:10],ensure_ascii=False))
