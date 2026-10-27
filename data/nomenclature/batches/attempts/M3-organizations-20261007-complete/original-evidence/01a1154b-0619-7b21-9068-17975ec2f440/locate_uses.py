"""Literal candidate navigation only. Reading and referent decisions are manual."""
import argparse,csv,json,pathlib,re
P=pathlib.Path(__file__).resolve().parent
def table(n): return list(csv.DictReader((P/'build/inputs'/n).open(encoding='utf-8-sig'),delimiter='\t'))
surfaces={}
for r in table('items.tsv')+table('forms.tsv'):
    surfaces.setdefault(r['zh_form'],set()).add(r['item_id'])
extra=P/'additional-surfaces.tsv'
if extra.exists():
    for r in csv.DictReader(extra.open(encoding='utf-8'),delimiter='\t'):
        surfaces.setdefault(r['zh_form'],set()).update(r['candidate_item_ids'].split('|'))
rx=re.compile('|'.join(re.escape(x) for x in sorted(surfaces,key=lambda x:(-len(x),x))))
rows=[]
for l in (P/'build/inputs/paragraphs.jsonl').open(encoding='utf-8-sig'):
    r=json.loads(l);t=r['zh_critical']
    if rx.search(t): rows.append((r['source_line'],r['paragraph_id'],t))
for l in (P/'build/inputs/source-units.jsonl').open(encoding='utf-8-sig'):
    r=json.loads(l);t=r['heading_critical']
    if rx.search(t): rows.append((r['source_line_start'],r['source_unit_id']+'#heading',t))
rows.sort()
a=argparse.ArgumentParser();a.add_argument('--start',type=int,default=1);a.add_argument('--chars',type=int,default=6500);a.add_argument('--index',action='store_true');a.add_argument('--anchors',nargs='*');args=a.parse_args()
if args.index:
    with (P/'use-candidates.tsv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['candidate_paragraph_number','anchor','surface','start','end','candidate_item_ids','status'])
        for n,(_,anchor,t) in enumerate(rows,1):
            for s,ids in sorted(surfaces.items()):
                for m in re.finditer(re.escape(s),t):w.writerow([n,anchor,s,m.start(),m.end(),'|'.join(sorted(ids)),'unreviewed-candidate'])
    print('Candidate paragraphs',len(rows),'characters',sum(len(t) for _,_,t in rows))
else:
    budget=0;last=None
    for n,(_,anchor,t) in enumerate(rows,1):
        if args.anchors and anchor not in args.anchors:continue
        if not args.anchors and n<args.start:continue
        if not args.anchors and budget and budget+len(t)>args.chars:break
        print(f'[{n}] {anchor}\n{t}');budget+=len(t);last=n
    print('LAST',last,'TOTAL',len(rows),'CHARS',budget)
