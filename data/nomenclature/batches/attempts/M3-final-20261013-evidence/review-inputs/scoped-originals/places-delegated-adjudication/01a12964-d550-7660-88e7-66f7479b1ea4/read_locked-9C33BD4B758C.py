"""Read-only display of exact locked literary inputs; writes only local read log."""
from pathlib import Path
import sys, json, hashlib, datetime, re
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
DIRS = {
 'W': 'm3-three-natural-packages-producer-20261007-w/job-02',
 'AY': 'm3-resume-natural-producers-20261007-ay/job-02',
 'BS': 'm3-places-resume-titles-counter-20261007-bs/job-01',
 'CC': 'm3-six-ready-counters-20261007-cc/job-06',
 'CR': 'm3-techniques-places-titles-local-20261007-cr/job-02',
 'CV': 'm3-four-ready-downstream-counters-20261007-cv/job-03',
}
def path(alias, name):
 return ROOT/'build/cli-construction'/DIRS[alias]/name
def digest(p):
 return hashlib.sha256(p.read_bytes()).hexdigest().upper()
if __name__ == '__main__':
 alias, name = sys.argv[1:3]
 p=path(alias,name)
 lines=p.read_text(encoding='utf-8-sig').splitlines()
 start=int(sys.argv[3]) if len(sys.argv)>3 else 1
 end=int(sys.argv[4]) if len(sys.argv)>4 else len(lines)
 print(f'{alias}/{name} L{start}-{min(end,len(lines))} sha256={digest(p)}')
 for i in range(start-1,min(end,len(lines))):
  line=lines[i]
  # Only shorten recurring path and identifier notation, preserving all prose.
  for k,v in DIRS.items():
   line=line.replace('./build/cli-construction/'+v,k)
   line=line.replace('build/cli-construction/'+v,k)
  line=re.sub(r'NOM-0+(\d+)',r'N\1',line)
  line=re.sub(r'SU-0+(\d+)-P0+(\d+)',r'\1P\2',line)
  print(f'{i+1}: {line}')
 with (JOB/'display-log.jsonl').open('a',encoding='utf-8') as f:
  f.write(json.dumps({'path':p.relative_to(ROOT).as_posix(),'sha256':digest(p),'start_line':start,'end_line':min(end,len(lines)),'note':'Displayed to executing A; truncation must be checked, display alone is not a literary verdict.'},ensure_ascii=False)+'\n')
