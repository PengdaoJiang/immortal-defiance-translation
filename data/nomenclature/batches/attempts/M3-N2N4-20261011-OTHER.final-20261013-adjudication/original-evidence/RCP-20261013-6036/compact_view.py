from read_evidence import *
import difflib
p=resolve(sys.argv[1]);vpath=J/('view-'+hashlib.sha256(str(p).encode()).hexdigest()[:12]+'.json');d=json.loads(read(vpath));lines=[];bases={}
for i,x in enumerate(d['unique']):
 v=x['value'];ptr=x['pointer'];field=ptr.split('/')[-1]; short=ptr.replace('/item_records/','I').replace('/exact_current_projection/','/').replace('rendering_candidates','RC').replace('promotion/owner_rows','TERM').replace('english_precedents','EP').replace('effective_inherited_literary_chain','chain').replace('item_reviews','C')
 if isinstance(v,str) and (re.fullmatch('[A-Fa-f0-9]{64}',v) or v.startswith(('build/','data/'))):continue
 out=str(v)
 if isinstance(v,str) and len(v)>70:
  candidates=bases.get(field,[]);best=None
  for j,w in candidates:
   sm=difflib.SequenceMatcher(None,w,v,autojunk=False);ratio=sm.ratio()
   if ratio>.65 and (best is None or ratio>best[0]):best=(ratio,j,w,sm)
  if best:
   ratio,j,w,sm=best;changes=[]
   for op,a,b,c,e in sm.get_opcodes():
    if op!='equal':changes.append({'old':w[a:b],'new':v[c:e]})
   alternative='= #'+str(j)+' with '+json.dumps(changes,ensure_ascii=False,separators=(',',':'))
   if len(alternative)<len(out):out=alternative
  bases.setdefault(field,[]).append((i,v))
 lines.append(f'#{i} {short}: {out}')
path=J/('compact-'+vpath.stem+'.txt');path.write_text('\n'.join(lines),encoding='utf-8')
print(path.name,'lines',len(lines),'chars',sum(len(s) for s in lines))
