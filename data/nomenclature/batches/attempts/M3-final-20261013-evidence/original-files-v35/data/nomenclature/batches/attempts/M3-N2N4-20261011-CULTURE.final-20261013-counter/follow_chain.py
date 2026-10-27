from audit_view import *
FOLDERS = [
'build/cli-construction/m3-realm-counter-spirit-interfaces-20261011-du/job-02',
'build/cli-construction/m3-five-ready-adjudications-spirit-counter-20261011-dz/job-06',
'build/cli-construction/m3-two-consciousness-spirit-carriers-20261011-ef/job-01',
'build/cli-construction/m3-last-local-counter-adjudication-20261011-ei/job-01']
if sys.argv[1]=='list':
 for f in FOLDERS:
  for p in (ROOT/f).iterdir():
   if p.suffix in ['.md','.json'] and p.name not in ['result.md','request.json']:
    print(p.relative_to(ROOT).as_posix(),len(p.read_text(encoding='utf-8-sig').splitlines()))
elif sys.argv[1]=='compose':
 out=[];sources=[]
 for f in FOLDERS:
  for name in ['producer.md','use-decisions.md','review.md','use-review.md','reading-scope.md']:
   p=ROOT/f/name
   if p.exists():
    text=p.read_text(encoding='utf-8-sig');out += ['FILE '+p.relative_to(ROOT).as_posix(),text]
    sources.append({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'lines':len(text.splitlines())})
 (JOB/'remaining-chain.txt').write_text('\n'.join(out),encoding='utf-8')
 (JOB/'remaining-chain-sources.json').write_text(json.dumps(sources,indent=2),encoding='utf-8')
 print('lines',len('\n'.join(out).splitlines()))
elif sys.argv[1]=='extra':
 paths=[]
 for f in FOLDERS:
  for name in ['precise-deltas.json','operation-dispositions.json','operation-reviews.json','effective-previews.json','effective-previews.md']:
   if (ROOT/f/name).exists():paths.append(ROOT/f/name)
 for name in ['P-overlay.json','C-decisions.json']:
  p=ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-local-final'/name
  if p.exists():paths.append(p)
 for f in ['M3-spirit-interfaces-20261011-final','M3-consciousness-spirit-two-spans-20261011-final']:
  paths.append(ROOT/'data/nomenclature/batches/attempts'/f/'use-adjudication.md')
 known=(JOB/'remaining-chain.txt').read_text(encoding='utf-8')+'\n'+(JOB/'projection-unique-texts.txt').read_text(encoding='utf-8')+'\n'+(JOB/'uses-content.txt').read_text(encoding='utf-8')
 known += '\n'.join((ROOT/'data/nomenclature/batches/attempts'/f/'adjudication.md').read_text(encoding='utf-8-sig') for f in ['M3-spirit-interfaces-20261011-final','M3-consciousness-spirit-two-spans-20261011-final','M3-cultural-20261011-local-final'])
 out=[];reuse=[]
 for p in paths:
  out.append('FILE '+p.relative_to(ROOT).as_posix())
  if p.suffix=='.md':
   vals=[(str(n),x) for n,x in enumerate(p.read_text(encoding='utf-8-sig').splitlines(),1)]
  else: vals=leaves(json.loads(p.read_text(encoding='utf-8-sig')))
  for k,x in vals:
   if not isinstance(x,str) or not x.strip():continue
   if x in known:reuse.append([p.relative_to(ROOT).as_posix(),k,'exact-substring-of-displayed-material']);continue
   if x.startswith(('build/','data/','C:/')) or re.fullmatch('[A-Fa-f0-9]{64}',x):continue
   out.append(k+' = '+x);known+='\n'+x
  record(p,'unique-view-prepared-not-yet-displayed',None,None)
 (JOB/'chain-extra.txt').write_text('\n'.join(out)+'\n',encoding='utf-8')
 (JOB/'chain-extra-reuse.json').write_text(json.dumps(reuse,ensure_ascii=False,indent=2),encoding='utf-8')
 print(len(out),sum(map(len,out)))
elif sys.argv[1]=='issues':
 out=[]
 for i in d['item_records']:
  if i['item_id'] not in ['NOM-'+str(n).zfill(6) for n in [15,20,93,221,333,369,410,420,428,485,511,590,595,1073]]:continue
  out.append('ITEM '+i['item_id'])
  x=i['exact_current_projection']
  for k in ['selection','promotion','english_precedents','english_sources']:
   if k in x:out.append(k+' = '+json.dumps(x[k],ensure_ascii=False,indent=2))
 (JOB/'issue-carriers.txt').write_text('\n'.join(out),encoding='utf-8')
 print(len('\n'.join(out).splitlines()))
elif sys.argv[1]=='windows':
 p=ROOT/'build/manifests/paragraphs.jsonl';out=[]
 for line in p.read_text(encoding='utf-8').splitlines():
  v=json.loads(line);su=v['source_unit_id'];n=v['ordinal']
  if (su=='SU-000253' and 29<=n<=38) or (su=='SU-000198' and 102<=n<=108):out.append(v)
 (JOB/'local-source-windows.jsonl').write_text('\n'.join(json.dumps(x,ensure_ascii=False) for x in out)+'\n',encoding='utf-8')
 for x in out:print(x['paragraph_id'],x['zh_critical'])
 record(p,'specific-new-source-windows-listed-in-local-source-windows.jsonl',None,None)
elif sys.argv[1]=='residual':
 import csv
 texts=json.loads((JOB/'projection-text-dictionary.json').read_text(encoding='utf-8'))
 assert isinstance(texts,list)
 known=set(texts)
 for line in (JOB/'item-values.jsonl').read_text(encoding='utf-8').splitlines():
  known.update(x for _,x in leaves(json.loads(line)) if isinstance(x,str))
 out=[];counts=collections.Counter();refs=[]
 meta=re.compile(r'(sha256|_id$|_ids$|/candidate_ids/|/source_key_sha256s/|/additional_source_key_sha256s/|first_source_unit|context_anchor|^status$|^research_status$|^source_status$|^source_line$|^section_start$|^section_end$|^package$|^selection_state$|^selection_route$|^kind$|^depth$|^cultural_density$|^recurrence_scope$|^mistranslation_risk$|^category$|^tier$|^language$|^source_kind$|^authority_level$|^domain$|^accessed_at$)')
 for n,i in enumerate(d['item_records']):
  for ptr,x in leaves(i,f'/item_records/{n}'):
   if not isinstance(x,str) or not x:continue
   key=ptr.rsplit('/',1)[-1]
   if x in known:counts['already_displayed']+=1;continue
   if meta.search(key) or re.fullmatch('[A-Fa-f0-9]{64}',x) or x.startswith(('data/','build/','C:/','http')) or re.fullmatch('(?:NOM|REND|ENPR|NAME|SRC|TERM|FORM|DOS|ENT|RCP)-.+',x):counts['metadata']+=1;continue
   known.add(x);out.append(i['item_id']+' '+ptr+' = '+json.dumps(x,ensure_ascii=False));counts['residual']+=1
 p=ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/C-DD-item-decisions.tsv'
 corpus='\n'.join((ROOT/'data/nomenclature/batches/attempts/M3-cultural-20261011-complete'/f).read_text(encoding='utf-8-sig') for f in ['C-DD-item-review.md','C-DD-use-review.md','C-DD-external-review.md','P-CU-producer.md','P-BZ-producer.md','P-BL-producer.md'])
 for n,row in enumerate(csv.DictReader(p.open(encoding='utf-8-sig'),delimiter='\t'),2):
  for k in ['C_disposition','current_C_reason','old_C_reason','current_override','current_usage','combination_rule']:
   x=row.get(k,'')
   if not x or x in corpus or x in known:continue
   known.add(x);out.append(f'C-DD TSV:{n} '+row['item_id']+' '+k+' = '+x)
 (JOB/'residual-values.txt').write_text('\n'.join(out)+'\n',encoding='utf-8')
 print(len(out),sum(map(len,out)),dict(counts))
