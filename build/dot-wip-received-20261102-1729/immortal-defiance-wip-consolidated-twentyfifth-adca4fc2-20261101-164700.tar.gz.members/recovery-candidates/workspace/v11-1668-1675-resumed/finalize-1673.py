from pathlib import Path
import json,hashlib,re,datetime
r=Path('.');s=Path(__file__).parent;f=r/'data/editorial/m5/local-20261101/v11-1668-1675'
def h(b):return hashlib.sha256(b).hexdigest().upper()
locks={'producer/1673-two-surfaces-P.md':(20818,'168C951B80B355B0BA4FE76DB8A3FCB7064DCC837A160091E3471AA436D9FEF2'),'counter-review/1673-two-surfaces-C.md':(14029,'C6F97ED7A846DA05CCBACBD68D1B832FEB13A64448BB5C1F78CBB010EDFB45D8'),'adjudication/1673-two-surfaces-A.md':(15567,'FB88BC7AC649799C51C8437E3E1781604C1EFC72EF62E3E4C56C1A1316274343')}
for p,(n,sha) in locks.items():
 b=(f/'local-issues'/p).read_bytes();assert len(b)==n and h(b)==sha;print(p,n,sha)
d=json.loads((s/'SU-001673.working.json').read_text())
expected={14:{'en':'9D05FEE22F43A513D9C5E9530ADDF4F1E644EF8DE94AA4D49C6EB3B33E00DCFB','notes':'A6845BBF7F1DFBEB4DA829B3B987A9CDF535CC3B09CEFD6FCE3060F676641A25'},29:{'en':'91346868BD5244441A605A9A19AB995613E8AEF62F72A529BB9AFA5ECE01BDD8','notes':'710058FB308198AB1219FFD397700B380A941AEF1B7E9CB79CF4CEAD45214C7A'}}
p=(f/'local-issues/producer/1673-two-surfaces-P.md').read_text();fence=chr(96)*3;blocks=re.findall(fence+r'text\n(.*?)\n'+fence,p,re.S)
for n,x in expected.items():
 for key,sha in x.items():
  v=d['segments'][n-1][key];assert h(v.encode())==sha and v in blocks;print(n,key,len(v.encode()),sha)
assert all(('notes' in x)==(i in [14,29]) for i,x in enumerate(d['segments'],1))
(s/'SU-001673.json').write_bytes((s/'SU-001673.working.json').read_bytes())
print('FINAL',len((s/'SU-001673.json').read_bytes()),h((s/'SU-001673.json').read_bytes()),datetime.datetime.now(datetime.timezone.utc).isoformat())
