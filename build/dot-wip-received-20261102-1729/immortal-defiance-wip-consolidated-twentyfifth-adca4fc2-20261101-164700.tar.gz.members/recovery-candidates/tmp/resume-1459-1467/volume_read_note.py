from pathlib import Path
import json,sys,hashlib
R=Path('.');M=json.loads((R/'data/editorial/m5/local-20261030/v09-1459-1467/volume-input-manifest-r2.json').read_text());i=int(sys.argv[1]);entry=M['production_responsibility']['production_notes_inputs'][i];p=R/entry['path'];b=p.read_bytes();assert len(b)==entry['bytes'] and hashlib.sha256(b).hexdigest().upper()==entry['sha256']
parts=[];chunk=[];size=0
for line in p.read_text().splitlines(keepends=True):
 z=len(line.encode())
 if chunk and size+z>22000:parts.append(''.join(chunk));chunk=[];size=0
 chunk.append(line);size+=z
if chunk:parts.append(''.join(chunk))
if len(sys.argv)>2 and sys.argv[2]=='notes':
 print('ACTUAL CURRENT SEGMENT NOTES associated with',i,entry['path'])
 for f in M['files']:
  if entry['path'] in f['production_notes_pointer_as_saved']:
   j=json.loads((R/f['path']).read_text());print('\n',j['source_unit_id'],j.get('chapter_title_en'))
   for k,s in enumerate(j['segments'],1):
    if s.get('notes'):print('P'+str(k),'EN:',s.get('en',s.get('text_en','')), '\nNOTE:',s['notes'])
else:
 k=int(sys.argv[2])if len(sys.argv)>2 else 0
 print('NOTE',i,'PART',k+1,'OF',len(parts),entry['path'],entry['bytes'],entry['sha256']);print(parts[k]);print('END PART',k+1,'OF',len(parts))
