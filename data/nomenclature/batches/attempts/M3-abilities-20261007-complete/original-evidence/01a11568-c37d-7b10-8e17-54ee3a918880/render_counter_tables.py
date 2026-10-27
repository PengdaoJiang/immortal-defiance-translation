"""Render manually written C comments next to exact locked P fields. No judgment inference."""
from pathlib import Path
import json,re
J=Path(__file__).resolve().parent
R=Path(r'.')
B=R/'build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-01'
data=json.loads((B/'inputs.json').read_text(encoding='utf-8-sig'))
lines=(B/'producer.md').read_text(encoding='utf-8-sig').splitlines()
def comments(name):
    out={}
    for line in (J/name).read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():continue
        k,v=line.split('|',1); k=int(k)
        assert k not in out
        out[k]=v
    return out
ic=comments('item-comments.txt');fc=comments('form-comments.txt')
items={int(x['item_id'].split('-')[1]):x for x in data['items']}
forms={int(x['form_id'].split('-')[1]):x for x in data['forms']}
assert set(ic)==set(items) and len(ic)==171
assert set(fc)==set(forms) and len(fc)==46
out=['# 171主选逐项C意见','',
'C：01a11568-c37d-7b10-8e17-54ee3a918880。表中英语及六测字段为锁定旧P定稿原文定位，须连同ay覆盖稿读取；C意见为本人独立判断。“可保”是送A的建议，不是accepted。全部入口锚及邻文已新读；全用法采用范围见use-review.md，未把原P全文候选数署为C新读。','',
'| item／中文 | 首锚 | 实际受审主选／构式 | 旧P行 | 独立意见 |','|---|---|---|---|---|']
seen=set()
for n,line in enumerate(lines,1):
    m=re.match(r'^\| (\d{1,4}) ([^|]+)\| ([^|]+)\| ([^|]+)\|$',line)
    if not m:continue
    k=int(m[1]);seen.add(k)
    out.append(f"| NOM-{k:06d} {m[2].strip()} | {items[k]['context_anchor']} | {m[3].strip()} | {n} | {ic[k]} |")
assert seen==set(items)
(J/'item-review.md').write_text('\n'.join(out)+'\n',encoding='utf-8')
out=['# 46 forms逐形C意见','',
'与item-review.md相同的身份、固定源和建议层级。英语栏保P实际全字节文字；不是把同英语误当同中国对象。','',
'| form／中文／owner | 首锚 | P实际表示与限制 | 旧P行 | 独立意见 |','|---|---|---|---|---|'];seen=set()
for n,line in enumerate(lines,1):
    m=re.match(r'^\| (\d{6}) \| ([^|]+)\| ([^|]+)\|$',line)
    if not m:continue
    k=int(m[1]);seen.add(k)
    out.append(f"| FORM-{k:06d} {m[2].strip()}／{forms[k]['item_id']} | {forms[k]['context_anchor']} | {m[3].strip()} | {n} | {fc[k]} |")
assert seen==set(forms)
(J/'form-review.md').write_text('\n'.join(out)+'\n',encoding='utf-8')
print(json.dumps({'items':len(ic),'forms':len(fc),'note':'Only renders explicit manual C opinions; no acceptance or source mutation.'}))
