"""Display exact bounded source text, recording actual display intervals locally."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path('.');JOB=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('file');p.add_argument('--start',type=int,default=0);p.add_argument('--chars',type=int,default=11000);a=p.parse_args()
f=Path(a.file);f=f if f.is_absolute() else ROOT/f
b=f.read_bytes();t=b.decode('utf-8-sig');end=min(len(t),a.start+a.chars)
entry={'path':f.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(b).hexdigest().upper(),'start_char':a.start,'end_char_exclusive':end,'total_chars':len(t),'kind':'exact-source-text-displayed'}
with (JOB/'reading-log.jsonl').open('a',encoding='utf-8') as o:o.write(json.dumps(entry,ensure_ascii=False)+'\n')
print(json.dumps(entry,ensure_ascii=False));print(t[a.start:end]);print('NEXT_CHAR',end)
