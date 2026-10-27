"""Expose all exact nonlocator text in a Markdown dossier, deduplicating identical cells only."""
import remainder_audit as a,sys,re
def build(n,h):
 x=next(x for x in a.arc(n) if x['sha256'].startswith(h));p=x['candidate_local_path'];groups={};om=[]
 for ln,line in enumerate(a.path(p).read_text(encoding='utf-8-sig').splitlines(),1):
  cells=line.strip().strip('|').split('|') if line.startswith('|') else [line]
  for ci,c in enumerate(cells):
   t=c.strip()
   if not t or re.fullmatch(r'[-: ]+',t):continue
   if re.fullmatch(r'(?:NOM|FORM|REND|DOS|ZHOR|ENT)-\d+',t) or re.fullmatch(r'\[.*?\]\((?:C:/|build/|data/).*?\)(?:[； ]*\[.*?\]\((?:C:/|build/|data/).*?\))*',t):om.append([ln,ci]);continue
   groups.setdefault(t,[]).append([ln,ci])
 a.save('views/'+n+'-'+h+'.json',{'source_path':p,'source_sha256':a.sha(p),'groups':[{'exact_text':k,'pointers':v} for k,v in groups.items()],'omitted_metadata_cells':om,'boundary':'Every remaining exact nonempty text cell/line; identical text deduplicated. Locator IDs/links are mechanical metadata, not literary prose.'})
 print(n,h,'lines',ln,'exact text groups',len(groups),'chars',sum(map(len,groups)))
if __name__=='__main__':build(*sys.argv[1:])
