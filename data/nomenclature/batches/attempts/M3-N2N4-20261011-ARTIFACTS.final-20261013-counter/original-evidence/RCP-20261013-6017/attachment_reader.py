import sys,json
sys.dont_write_bytecode=True
import read_support as r
n=sys.argv[1];a,b=map(int,sys.argv[2:4])
ref=next(q for q in r.D['attachments'] if q['formal_target_path'].endswith('/'+n))
rows=[json.loads(l) for l in r.read(ref['candidate_local_path']).splitlines()]
for i,row in enumerate(rows[a:b],a):print(json.dumps({'index':i,'row':row},ensure_ascii=False,indent=1))
