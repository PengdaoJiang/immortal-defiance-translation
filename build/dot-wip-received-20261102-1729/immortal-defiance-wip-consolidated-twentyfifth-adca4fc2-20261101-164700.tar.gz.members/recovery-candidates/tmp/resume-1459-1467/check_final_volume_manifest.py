from pathlib import Path
import sys,json,hashlib
R=Path('.');S=Path('[historical staging path omitted]');D=R/'data/editorial/m5/local-20261030/v09-1459-1467';H=lambda b:hashlib.sha256(b).hexdigest().upper()
p=R/sys.argv[1] if not Path(sys.argv[1]).is_absolute() else Path(sys.argv[1]);b=p.read_bytes();new=json.loads(b);old=json.loads((D/'volume-input-manifest-r2.json').read_bytes());expected={f'translation/en/units/SU-{u:06}.json' for u in [1170,1203,1216,1217,1235,1250,1284,1287]}
oldfiles={x['path']:x for x in old['files']};newfiles={x['path']:x for x in new['files']};assert oldfiles.keys()==newfiles.keys();changed=[]
for path,x in newfiles.items():
 raw=(R/path).read_bytes();assert H(raw)==x['sha256'] and len(raw)==x['bytes'],path
 if x!=oldfiles[path]:
  changed.append(path);u=int(Path(path).stem.split('-')[1]);assert raw==(S/f'SU{u}-R3.json').read_bytes(),path
  j=json.loads(raw);assert j['notes'].split('\n\n')[0]==oldfiles[path]['production_notes_pointer_as_saved'],path
assert set(changed)==expected,changed
for k in ['scope','summary','inputs','volume_metadata_input','metadata_boundary']:
 assert new[k]==old[k],k
for k in ['direct_production_source_unit_ids','direct_units','direct_paragraphs','direct_source_paragraph_ids','inherited_source_unit_ids','inherited_units','inherited_paragraphs','inherited_source_paragraph_ids','base_source_paragraph_author_groups']:
 assert new['production_responsibility'][k]==old['production_responsibility'][k],k
checked={}
def rec(x):
 if isinstance(x,dict):
  path=x.get('path');h=x.get('sha256');n=x.get('bytes')
  if isinstance(path,str) and isinstance(h,str) and isinstance(n,int) and (R/path).is_file():
   raw=(R/path).read_bytes();assert H(raw)==h.upper() and len(raw)==n,path;checked[path]={'bytes':n,'sha256':H(raw)}
  for v in x.values():rec(v)
 elif isinstance(x,list):
  for v in x:rec(v)
rec(new)
result={'manifest':{'path':str(p.relative_to(R)),'bytes':len(b),'sha256':H(b)},'native_subject':new['m5_subject_sha256'],'changed_units':changed,'unit_count':len(newfiles),'checked_existing_path_count':len(checked),'same_core_scope_summary_inputs_metadata':True,'same_base_responsibility_partition':True,'new_keys':[k for k in new if k not in old],'top_level_changed_keys':[k for k in old if old[k]!=new.get(k)],'production_notes_count':len(new['production_responsibility']['production_notes_inputs']),'notes_inventory_unchanged':new['production_responsibility']['production_notes_inputs']==old['production_responsibility']['production_notes_inputs'],'checked_files':checked}
(S/'volume-r3-input-check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='checked_files'},ensure_ascii=False,indent=2))
