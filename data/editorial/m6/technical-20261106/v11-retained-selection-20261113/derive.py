import json,pathlib,hashlib,collections,subprocess
R=pathlib.Path.cwd(); OUT=R/'data/editorial/m6/technical-20261106/v11-retained-selection-20261113'
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(p):
 b=(R/p).read_bytes();return dict(path=p,bytes=len(b),sha256=sha(b))
def doc(p):return json.loads((R/p).read_text())
def pointer(d,p):
 for k in p.strip('/').split('/'):d=d[int(k)] if isinstance(d,list) else d[k]
 return d
newpath='data/editorial/m6/v11/volume-producer-final-338-20261113/changes.json'; new=doc(newpath)['changes'];newmap={(x['path'],x['pointer']):(i,x) for i,x in enumerate(new)};assert len(newmap)==338
rows=[]; scopes=[];groups={}
for p in sorted((R/'data/editorial/m6/technical-20261106').glob('v11-*-reception-20261110/plan.json')):
 rel=str(p.relative_to(R)); d=doc(rel); scopes.append(dict(plan=ident(rel),adjudication=d['adjudication'],components=d['components']))
 for x in d['changes']:
  dp=x['delta_path']; idx=int(x['delta_pointer'].split('/')[-1]); dd=doc(dp); o=pointer(dd,x['delta_pointer']);assert (o['path'],o['pointer'])==(x['path'],x['pointer']);assert sha(o['after'].encode())==x['after_sha256']
  rows.append(dict(delta_path=dp,change_index=idx,plan_path=rel,field_kind=x['field_kind'],old=o,plan_after_sha256=x['after_sha256']))
for range_,count in [('1604-1607',2),('1608-1611',8)]:
 dp=f'data/editorial/m6/v11/read-{range_}-20261106/job-01/changes.json'; dd=doc(dp);assert len(dd['changes'])==count
 ip=f'data/editorial/m6/v11/installation-{range_}-20261106.md';text=(R/ip).read_text();assert ident(dp)['sha256'].upper() in text.upper()
 scopes.append(dict(installation=ident(ip),delta=ident(dp)))
 for idx,o in enumerate(dd['changes']):rows.append(dict(delta_path=dp,change_index=idx,installation=ip,field_kind='en',old=o))
seen={};overlap=[];retained=[];notes=[];cache={}
for row in rows:
 o=row['old'];addr=(o['path'],o['pointer']);assert addr not in seen,('duplicate',addr);seen[addr]=row
 if o['path'] not in cache:cache[o['path']]=doc(o['path'])
 current=pointer(cache[o['path']],o['pointer']);assert current==o['after'],('current baseline differs',addr)
 info={k:v for k,v in row.items() if k!='old'};info.update(path=o['path'],pointer=o['pointer'],after=o['after'],after_bytes=len(o['after'].encode()),after_sha256=sha(o['after'].encode()))
 if addr in newmap:
  ni,n=newmap[addr];assert n['before']==o['after'];info.update(new_index=ni,new_after=n['after'],new_after_sha256=sha(n['after'].encode()),new_reason=n.get('reason'));overlap.append(info)
 else:retained.append(info)
 if row['field_kind']=='en':groups.setdefault(row['delta_path'],[]).append(row['change_index'])
 else:notes.append(info)
manifest=[dict(**ident(p),array_locator='/changes',selected_array_indices=sorted(ix)) for p,ix in sorted(groups.items())]
result=dict(kind='derived-technical-selection-not-literary-approval',new_delta=ident(newpath),counts=dict(total_old_fields=len(rows),old_en=sum(x['field_kind']=='en' for x in rows),old_notes=len(notes),overlaps=len(overlap),overlap_en=sum(x['field_kind']=='en' for x in overlap),retained_en=sum(x['field_kind']=='en' for x in retained)),selected_installed_en=manifest,notes=notes,overlap=overlap,unchanged=retained,actual_receiving_evidence=scopes,method='Read only exact 8 receiving plans, their selected delta JSON and first 2 installed delta JSON, new338, and selected current target fields to compare exact old after bytes. No source access, pipeline import, QA, whole corpus read or literary decision.')
(OUT/'SELECTION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(result['counts']);print('overlaps',[(x['path'],x['pointer'],x['delta_path'],x['change_index'],x['new_index']) for x in overlap]);print('notes',[(x['path'],x['pointer']) for x in notes])
