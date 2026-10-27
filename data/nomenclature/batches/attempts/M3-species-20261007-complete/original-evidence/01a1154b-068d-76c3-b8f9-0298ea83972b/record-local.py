"""Map an explicitly read interval to its literary paragraph; never decides meaning."""
import pathlib,json,sys
JOB=pathlib.Path(__file__).resolve().parent
OLD=JOB.parents[1]/'m3-materials-species-complete-producer-20261007-ac/job-02'
a,b=map(int,sys.argv[1:3])
hits=[json.loads(l) for l in (OLD/'inputs/lexical-hits.jsonl').read_text(encoding='utf-8').splitlines()]
old={json.loads(l)['anchor'] for l in (OLD/'use-map.jsonl').read_text(encoding='utf-8').splitlines()}
p=JOB/'use-map.jsonl'; rows={json.loads(l)['anchor']:json.loads(l) for l in p.read_text(encoding='utf-8').splitlines()} if p.exists() else {}
for n in range(a,b):
 r=hits[n]
 if r['anchor'] not in old:
  rows[r['anchor']]={'anchor':r['anchor'],'navigation_index':n,'item_ids':sorted(r['matches']),'producer_task_id':'01a1154b-068d-76c3-b8f9-0298ea83972b','judgment':f'species-production.md: {a}–{b-1}'}
p.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in sorted(rows.values(),key=lambda r:r['navigation_index'])),encoding='utf-8')
print('new mapped',len(rows))
