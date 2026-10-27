import sys,json,re
sys.dont_write_bytecode=True
import compact_reader as c
common=[
'未接受的局部表示草稿；沿items.kind=artifact，不改中文身份或称名边界。',
'拼音字段：按当前中文逐字普通转写，已逐行核对；仅为拼音字段准备，不是新英文名或最终读音接受。',
'完整P/C/A与原用法载荷见literary-evidence.jsonl、scoped-use-payloads.jsonl及evidence；禁止将原载荷历史片段当当前全局规则。',
'傀按已定傀儡义用kui；绿用标准不标调lü，不用工具内部v代ü。'
]
def clean(v):
 if isinstance(v,dict):return {k:clean(w) for k,w in v.items() if w not in ('',None,[],{}) and not(isinstance(w,str) and w.startswith('@'))}
 if isinstance(v,list):return [clean(w) for w in v]
 if isinstance(v,str):
  for s in common:v=v.replace(s,'[已读固定说明]')
  v=re.sub(r'(\[已读固定说明\]\s*)+','[已读固定说明] ',v)
 return v
a,b=map(int,sys.argv[1:3])
for x in c.vs[a:b]:print(json.dumps(clean(x),ensure_ascii=False,separators=(',',':')))
