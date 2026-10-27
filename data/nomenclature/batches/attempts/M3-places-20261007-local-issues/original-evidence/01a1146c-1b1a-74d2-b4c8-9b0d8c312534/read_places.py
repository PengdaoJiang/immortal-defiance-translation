"""Read-only deterministic navigation. Never writes reading-completion flags."""
import csv,json,pathlib,argparse,collections
P=pathlib.Path(__file__).resolve().parent/'inputs'
def rows(n):return list(csv.DictReader((P/n).open(encoding='utf-8-sig'),delimiter='\t'))
def jl(n):return [json.loads(x) for x in (P/n).read_text(encoding='utf-8-sig').splitlines()]
items=rows('place-items.tsv');forms=rows('place-forms.tsv');claims=rows('place-chinese-origins.tsv')
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['items','uses','context','claims']);ap.add_argument('start');ap.add_argument('end',nargs='?');args=ap.parse_args()
if args.mode=='items':
 for i in items[int(args.start):int(args.end)]:
  print(i['item_id'],i['zh_form'],i['context_anchor'],i['notes'])
elif args.mode=='claims':
 groups=json.loads((P/'selected-dispositions.json').read_text(encoding='utf-8'))['dispositions'];required={c for g in groups for c in g['required_claim_ids']}
 cs=[c for c in claims if c['claim_id'] in required]
 for c in cs[int(args.start):int(args.end)]: print(json.dumps(c,ensure_ascii=False))
else:
 ss=collections.defaultdict(list)
 for i in items+forms:ss[i['zh_form']].append(i['item_id'])
 pars=jl('paragraphs.jsonl')+jl('paratext.jsonl')
 for u in jl('source-units.jsonl'):pars.append({'paragraph_id':u['source_unit_id']+'#heading','source_line':u['source_line_start'],'zh_critical':u['heading_critical']})
 for v in jl('volumes.jsonl'):pars.append({'paragraph_id':v['volume_id']+'#heading','source_line':v['source_line'],'zh_critical':v['heading_critical']})
 pars.sort(key=lambda x:x['source_line'])
 if args.mode=='context':
  ats=args.start.split(',');where=[i for i,p in enumerate(pars) if p['paragraph_id'] in ats];take=set()
  for i in where:take.update(range(max(0,i-2),min(len(pars),i+3)))
  for i in sorted(take):print(pars[i]['paragraph_id'],pars[i]['zh_critical'])
 else:
  hits=[]
  for p in pars:
   match=[s for s in ss if s in p['zh_critical']]
   if match:hits.append((p,match))
  print('TOTAL_NAVIGATION',len(hits))
  for n in range(int(args.start),min(int(args.end),len(hits))):
   p,match=hits[n];print(f"[{n}] {p['paragraph_id']} ({'|'.join(match)}) {p['zh_critical']}")
