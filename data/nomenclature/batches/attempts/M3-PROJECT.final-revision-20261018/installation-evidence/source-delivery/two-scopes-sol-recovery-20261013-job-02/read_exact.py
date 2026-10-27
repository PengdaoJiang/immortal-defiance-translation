import json,hashlib,sys
from pathlib import Path
ROOT=Path('.'); JOB=Path(__file__).resolve().parent
p=Path(sys.argv[1]); p=p if p.is_absolute() else ROOT/p
b=p.read_bytes(); t=b.decode('utf-8-sig'); s=int(sys.argv[2]) if len(sys.argv)>2 else 0; n=int(sys.argv[3]) if len(sys.argv)>3 else 15000; e=min(len(t),s+n)
d={'path':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(b).hexdigest().upper(),'start_char':s,'end_char_exclusive':e,'total_chars':len(t),'kind':'exact-text-displayed; model reading only if output untruncated'}
with (JOB/'reading-log.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(d,ensure_ascii=False)+'\n')
print(json.dumps(d,ensure_ascii=False));print(t[s:e])
