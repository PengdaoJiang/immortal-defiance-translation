from pathlib import Path
import json,hashlib,subprocess,datetime
s=Path(__file__).resolve().parent;r=s.parent/'immortal-defiance-translation';oldwork=s.parent/'v11-1668-1675-resumed'
H=lambda b:hashlib.sha256(b).hexdigest().upper()
notespath='data/editorial/m5/local-20261101/v11-1668-1675/production-abode-world-successor.md'
mapping={1672:{47:('this cavern-abode realm','this Abode World')},1674:{33:('this cavern.','this Abode World.'),49:('the cavern world','the Abode World')},1675:{5:('this cavern world','this Abode World')}}
proof={'task_id':'/root/resume_1307_1314_drafts','stage':'M5','scope':'SU1672 P47; SU1674 P33/P49; SU1675 P5; only controlled NOM1248 name spans plus appended unit.notes successor pointer','formal_target':'data/editorial/m5/local-20261101/v11-1668-1675/technical/abode-world-successor-proof.json','created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'old_git_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=r,text=True).strip(),'files':[]}
for n,changes in mapping.items():
 uid=f'SU-{n:06}';path=f'translation/en/units/{uid}.json';old=(r/path).read_bytes();a=json.loads(old);b=json.loads(old);ops=[]
 (s/f'{uid}.before-abode-r2.json').write_bytes(old);(s/f'{uid}.source.json').write_bytes((oldwork/f'{uid}.source.json').read_bytes())
 for k,(before,after) in changes.items():
  z=a['segments'][k-1]['en'];assert z.count(before)==1;v=z.replace(before,after);b['segments'][k-1]['en']=v
  ops.append({'json_pointer':f'/segments/{k-1}/en','before':z,'after':v,'before_sha256':H(z.encode()),'after_sha256':H(v.encode()),'span_before':before,'span_after':after,'segment_notes_state':'absent' if 'notes'not in a['segments'][k-1] else a['segments'][k-1]['notes']})
 oldnote=a['notes'];newnote=oldnote+'\nNarrow current-root successor: '+notespath;b['notes']=newnote;ops.append({'json_pointer':'/notes','before':oldnote,'after':newnote})
 raw=old
 for op in ops:
  x=json.dumps(op['before'],ensure_ascii=False).encode();y=json.dumps(op['after'],ensure_ascii=False).encode();assert raw.count(x)==1;(op.update({'raw_before_utf8_bytes':len(x),'raw_after_utf8_bytes':len(y)}));raw=raw.replace(x,y,1)
 assert json.loads(raw)==b
 inv=raw
 for op in reversed(ops):inv=inv.replace(json.dumps(op['after'],ensure_ascii=False).encode(),json.dumps(op['before'],ensure_ascii=False).encode(),1)
 assert inv==old
 candidate=f'{uid}.abode-r2.json';(s/candidate).write_bytes(raw)
 changed=[]
 def diff(x,y,p=''):
  if isinstance(x,dict):
   assert x.keys()==y.keys()
   for k in x:diff(x[k],y[k],p+'/'+k)
  elif isinstance(x,list):
   assert len(x)==len(y)
   for i,(u,v) in enumerate(zip(x,y)):diff(u,v,p+'/'+str(i))
  elif x!=y:changed.append(p)
 diff(a,b);assert changed==[q['json_pointer'] for q in ops]
 unchangedjoints={1672:[45],1674:[60],1675:[6,14,12,18,25]}[n]
 assert all(a['segments'][k-1]==b['segments'][k-1]for k in unchangedjoints)
 proof['files'].append({'formal_unit':path,'candidate_filename':candidate,'old_bytes':len(old),'old_sha256':H(old),'new_bytes':len(raw),'new_sha256':H(raw),'exact_changed_json_pointers':changed,'operations':ops,'inverse_raw_restores_old_exactly':True,'unchanged_locked_local_joint_paragraphs':unchangedjoints,'unit_notes_original_first_line_preserved':newnote.splitlines()[0]==oldnote.splitlines()[0],'all_segment_notes_unchanged':all(x.get('notes')==y.get('notes')and('notes'in x)==('notes'in y)for x,y in zip(a['segments'],b['segments']))})
 print(uid,len(raw),H(raw))
p=s/'abode-world-successor-proof.json';p.write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n');print(p.name,len(p.read_bytes()),H(p.read_bytes()))
