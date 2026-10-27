"""Read-only views of locked 0079 inputs. Never rewrites a source or table."""
import json, sys
from pathlib import Path
ROOT = Path('.')
BASE = ROOT/'build/cli-construction'
N = BASE/'m3-reviewed-representation-20261007-n/job-02'
AP = BASE/'m3-0079-existing-fields-projection-20261007-ap/job-01'
choices = [json.loads(s) for s in (N/'item-choices.jsonl').read_text(encoding='utf-8-sig').splitlines()]
if sys.argv[1] == 'items':
    for i,d in enumerate(choices[int(sys.argv[2]):int(sys.argv[3])],int(sys.argv[2])+1):
        print(i, json.dumps({k:v for k,v in d.items() if k not in ['status','exact_use_binding','producer_rework_task_id','p_rework_disposition','counter_review_recommendation','counter_review_issue_refs']},ensure_ascii=False))
elif sys.argv[1] == 'keys':
    d=json.loads((AP/'packages/0079/producer-candidate.json').read_text(encoding='utf-8-sig'))
    print(json.dumps(d['item_records'][0],ensure_ascii=False,indent=2))
elif sys.argv[1] == 'routes':
    lines=(N/'derived-use-routing.jsonl').read_text(encoding='utf-8-sig').splitlines()
    for i,s in enumerate(lines[int(sys.argv[2]):int(sys.argv[3])],int(sys.argv[2])+1): print(i,s)
