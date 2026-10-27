import audit_reader as a,json,pathlib,collections,re
base='data/nomenclature/batches/attempts/M3-persons-20261007-complete/'
known=[]
for p in a.resolve(base+'adjudication.md').parent.glob('*.md'):
    if p.name in ['adjudication.md','counter-review.md','current-producer.md','current-decisions.md','current-sources.md','inherited-producer.md','inherited-decisions.md','inherited-sources.md','item-review.md','form-review.md','use-review.md','sources-review.md','review-notes.md']:known.append(p.read_text('utf-8-sig'))
known='\n'.join(known)
def write(n,v):a.write(n,v)
rows=[]
for i,z in enumerate(a.P['item_records']):
 p=z['exact_current_projection']; s=p['selection']; names=[n for n in p['name_analysis'] if n['status']!='superseded'];cs=p['rendering_candidates']; owner=p['promotion'];
 rows.append({'index':i,'item':z['item_id'],'zh':p['item']['zh_form'],'head':s['english_main'],'selected':s['rendering_id'],'NAME':[[n['name_analysis_id'],n['structure_type'],n.get('surname_zh'),n.get('given_name_zh'),n.get('pinyin_form'),n.get('recommended_strategy')] for n in names],'candidates':[[c['rendering_id'],c['english_form'],c['strategy'],c['status']] for c in cs],'owner':owner,'N2':[[e['precedent_id'],e['english_form'],e['source_id']] for e in p['english_precedents']]})
for j in range(0,199,40):
 lines=[]
 for r in rows[j:j+40]:
  o=r.pop('owner');r['owner']=[o['owner_id'],[(x.get('pinyin'),x.get('en_preferred')) for x in o['owner_rows']]]
  for k in ['matching_alias_rows','matching_variant_rows','entity_relation_rows']:
   if o[k]:r[k]=o[k]
  lines.append(json.dumps(r,ensure_ascii=False,separators=(',',':')))
 (a.JOB/f'current-table-{j:03}.jsonl').write_text('\n'.join(lines),encoding='utf-8')
# This is a navigation aid, not a literary decision. Every omitted long value has an exact text-inheritance record.
seen={};out=[];links=[]
ignore={'sha256','source_sha256','source_path','path','candidate_local_path','formal_target_path','formal_target','original_path','pointer','source_tuple','selection_locator','effective_A_path','effective_A_sha256','source_key_sha256','source_payload_sha256','raw_record_sha256','target_json_pointer','current_json_pointer','current_effective_priority'}
def walk(v,ptr,key):
 if isinstance(v,str) and v.startswith(('{','[')):
  try:
   q=json.loads(v)
   if isinstance(q,(dict,list)):walk(q,ptr+'@decoded',key);return
  except ValueError:pass
 if isinstance(v,dict):
  for k,x in v.items():walk(x,ptr+'/'+k,k)
 elif isinstance(v,list):
  for i,x in enumerate(v):walk(x,ptr+'/'+str(i),key)
 elif isinstance(v,str) and len(v)>65 and key not in ignore and not v.startswith(('build/','data/','raw/','current/','materialization/','nomenclature/','termbase/')):
  if v in seen:links.append([ptr,'duplicate',seen[v]]);return
  seen[v]=ptr
  if v in known:links.append([ptr,'exact substring of fully read effective base prose',v]);return
  out.append([ptr,v])
for x in a.P['attachments']:
 name=pathlib.Path(x['formal_target_path']).name
 if name.endswith('.jsonl'):
  for i,l in enumerate(a.read(x['formal_target_path']).splitlines()):walk(json.loads(l),name+'/'+str(i),'root')
write('asset-unique-long-text.json',out);write('asset-exact-inheritance.json',links)
print('unique texts',len(out),'chars',sum(len(x[1]) for x in out))
print(collections.Counter(x[0].split('/')[0] for x in out))
