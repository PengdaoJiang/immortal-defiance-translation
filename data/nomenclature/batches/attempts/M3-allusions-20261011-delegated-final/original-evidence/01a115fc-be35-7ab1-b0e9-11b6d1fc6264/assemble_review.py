"""Mechanical assembly of this C's manually written judgments; no governed writes."""
from review_support import *

def parse_notes():
 out={}
 for line in (JOB/'item-notes.txt').read_text(encoding='utf-8').splitlines():
  n,verdict,reason=line.split('|',2);out[f'NOM-{int(n):06}']={'verdict':verdict,'reason':reason}
 return out

def main():
 notes=parse_notes();handoff=readj(P/'handoff-locks.json');ids=handoff['scope']['item_ids'];assert set(notes)==set(ids)
 its={r['item_id']:r for r in csv.DictReader((ROOT/'data/nomenclature/items.tsv').open(encoding='utf-8-sig'),delimiter='\t')}
 choices={};plines=(P/'literary-production.md').read_text(encoding='utf-8').splitlines()
 for num,line in enumerate(plines,1):
  if line.startswith('| NOM-'):
   cols=line.split('|');choices[cols[1].strip()]={'line':num,'choice':cols[2].strip()}
 assert set(choices)==set(ids)
 intro='# 174项逐项文学反审\n\nC：`01a115fc-be35-7ab1-b0e9-11b6d1fc6264`。下列全部174项均审P的六测试、N2适用与N4实际用法；本表突出承重判断，不重复为每项造六个形式槽。限保只表示本C在所列界内无实质异议，仍须真实A裁定；不是accepted。接口不是接受相邻完整条。返修／接口返修／证据限用结合counter-review.md的R1—R8。优化属于非强制文学建议，P也可给理由保原案。\n\nP主选栏机械照录锁定literary-production.md第二列；即使指出错误也保原案供比较。逐项意见是本C手写，汇装脚本不产生文学判断。全部外部背景继承当前selected M2限度，外源英语资格另见external-review.md。\n\n| item／类 | P中文与主选 | C意见 | 理由及实际用法边界 |\n|---|---|---|---|\n'
 for i in ids:
  n=notes[i];intro+=f"| {i} / {its[i]['kind']} | {choices[i]['choice']} | {n['verdict']} | {n['reason']} |\n"
 (JOB/'item-review.md').write_text(intro,encoding='utf-8')
 lines=(P/'usage-decisions.md').read_text(encoding='utf-8').splitlines();units=[];section=''
 for num,line in enumerate(lines,1):
  if line.startswith('## '):section=line[3:]
  if not line.startswith('- '):continue
  prefix=re.split('：|:',line[2:],maxsplit=1)[0]
  refs=re.findall(r'\d+',prefix)
  mids=[f'NOM-{int(x):06}' for x in refs];assert mids and all(i in notes for i in mids),(num,prefix,mids)
  mids=list(dict.fromkeys(mids+[i for i in re.findall(r'NOM-\d{6}',line) if i in notes]))
  units.append({'p_line':num,'section':section,'item_ids':mids,'producer_text':line[2:],'counter_opinions':[{**notes[i],'item_id':i} for i in mids]})
 t=(JOB/'usage-introduction.md').read_text(encoding='utf-8')+'\n\n## P全部N4显式用法单元与C意见\n'
 for j,u in enumerate(units,1):
  t+=f"\n### U{j:03} · {u['section']} · P用法稿第{u['p_line']}行\n\n> {u['producer_text']}\n\n"
  for n in u['counter_opinions']:t+=f"C {n['item_id']}（{n['verdict']}）：{n['reason']}\n\n"
 (JOB/'usage-review.md').write_text(t,encoding='utf-8')
 writej('usage-unit-map.json',{'counter_task_id':'01a115fc-be35-7ab1-b0e9-11b6d1fc6264','producer_usage_sha256':digest(P/'usage-decisions.md'),'units':units,'limits':'C prose manually authored; exact P unit text retained for all explicit branches. No acceptance or generated literary verdict.'})
 sources=[]
 for line in (P/'n2-evidence.md').read_text(encoding='utf-8').splitlines():
  m=re.match(r'\| (E\d\d) \|',line)
  if m:sources.append({'key':m.group(1),'p_access_date':'2026-10-07','p_task_id':'01a115a4-fd1f-7822-9ec7-bed4fe7859a0','urls':re.findall(r'\]\((https?://[^)]+)\)',line),'p_locked_row':line})
 assert len(sources)==24
 writej('external-bindings.json',{'producer_n2_sha256':digest(P/'n2-evidence.md'),'sources':sources,'c_access_and_judgment':'external-review.md','note':'URL/claims mechanically copied from locked P; not a new visit or adoption.'})
 il=readj(P/'input-locks.json')
 writej('inherited-m2-bindings.json',{'source_manifest_sha256':digest(P/'input-locks.json'),'original_groups':il['screening_groups'],'inheritance_note':'Exact original identities/claims/evidence retained; no C re-signature or whole historical dossier rereading claim.'})
 print(json.dumps({'item_rows':len(ids),'usage_units':len(units),'source_groups':len(sources)},ensure_ascii=False))

if __name__=='__main__':main()
