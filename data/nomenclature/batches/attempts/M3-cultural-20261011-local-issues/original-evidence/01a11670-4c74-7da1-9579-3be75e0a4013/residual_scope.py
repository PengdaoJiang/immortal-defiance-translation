"""Read-only occurrence navigation for four narrowly scoped one-character concepts.
Exclusions are lexical navigation proposals, not automated literary acceptance.
"""
import json,re,sys,collections
from resume_scope import corpus,old_scope,JOB,ROOT,js,write
c=corpus()
BZ=ROOT/'build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-04'
reuse=set(js(BZ/'inherited-read-anchors.json')['anchors'])|set(js(BZ/'new-read-anchors.json')['anchors'])
mode=sys.argv[1]
patterns={
'道':r'知道|说道|说到|难道|莫道|暗道|心道|笑道|喊道|叫道|喝道|问道[：:，,。！!？?\”"]|答道|回道|叹道|喃喃道|开口道|怒道|沉声道|冷声道|缓声道|厉声道|低声道|低吼道|嘶吼道|惊道|惊呼道|应道|解释道|传音道|传声道|传念道|啸道|念道|骂道|骇然道|苦涩道|恭敬道|平静道|冷淡道|阴森道|阴沉道|轻声道|沙哑道|嘲讽道|缓缓道|[一二三四五六七八九十百千万亿两几数每各那这多上第]道|道道|味道|力道|劲道|通道|过道|街道|道路|道理|道德|道歉|道谢|道贺|道听途说|背道而驰|反其道而行|阴道|食道|门道|地道|隧道|轨道|道友|道袍|道号|道侣|道人|道童|道场|道观|道士|[天人地兽鬼魔]道宗|道宗|道子|道门',
'禁':r'不禁|禁不住|禁不起|情不自禁|喜不自禁|忍俊不禁|禁止|严禁|禁令|禁忌|禁锢|禁固|禁地|禁区|禁闭|囚禁',
'虚':r'虚空|虚无|虚幻|虚影|虚假|虚弱|虚实|虚化|虚浮|虚晃|虚掩|虚惊|心虚|虚荣|空虚|谦虚|虚伪|虚妄|虚构|虚言|虚名|虚设|虚耗|虚度|虚发|虚有|虚张声势|虚与委蛇|名不虚传|座无虚席|虚火|虚境|阴虚|阳实|昆虚|太虚|洞虚|灵虚|冲虚|紫虚'
}
items=[json.loads(x) for x in (ROOT/'build/cli-construction/m3-first-production-20261006-a/job-01/m3-active-index.jsonl').read_text(encoding='utf-8-sig').splitlines()]
patterns['道'] += r'|道道|感慨道|打趣道|摇头道|点头道|失色道|淡然道|大声道|小声道|自语道|抱拳道|赞道|傲道|开怀道|得意道|讥讽道|呜咽道|怒声道|接茬道|厉色道|低沉道|急道|劝慰道|哭道|失声道|不耐烦道|生气道|羡慕道|装傻道|闷声道|忽然道|又道|吼道|叫嚣道|求饶道|阿谀道|疑惑道|急促道|惊讶道|惆怅道|展颜道|冷嘲道|反驳道|嘀咕道|高声道|傲然道|冷言道|接口道|下气道|安慰道|撕声道|悠然道|惊声道|寒声道|尖声道|颤声道|默道|咬牙道|叹息道|急声道|恭声道|柔声道|冷哼道|娇声道|平淡道|想道|朗声道|轻哼道|吩咐道|桀然道|低吟道|叹气道|齐声道|介绍道|道喜|微不足道|世道|公道|昏道|怨声载道|官道|河道|渠道|仙风道骨|霸道|让道|开道|大逆不道|同道|老道'
if mode=='keys': print(items[0]);sys.exit()
names=[x['current_zh_form'] for x in items if x['current_kind']!='cultural-concept' and len(x['current_zh_form'])>1 and '道' in x['current_zh_form']]
names=[x for x in names if x not in {'道在人为','道法','大道无情','天道无情','道不同','闻道者，朝生夕死','寻道者，忘生知死，憾尔','道应如此'}]
if mode=='names':print('\n'.join(names));sys.exit()
patterns['道'] += '|'+ '|'.join(re.escape(x) for x in sorted(names,key=len,reverse=True))
patterns['道'] += r'|道古|古道|道虚|烨道|冥道|连道|上玄道|吴道启|从容道|沉吟道|自嘲道|叮嘱道|惊喜道|嘶声道|躬身道|皱眉道|欠身道|哀求道|调侃道|轻语道|疾道|娇斥道|分析道|嫣然道|脆声道|俏声道|轻吐道|咆哮道|奉承道|继续道|提醒道|瓮声道|哭声道|嗔道|挣扎道|森然道|漠然道|温和道|作揖道|吐道|迟疑道|补充道|狂声道|清脆道|娇呼道|惨嚎道|颤道|淡写道|以鼻道|冰冷道|失语道|淫声道|唤道|嗔声道|强调道|怒斥道|娇嗔道|温声道|喝斥道|吹嘘道|轻呼道|催促道|愠道|讽刺道|自忖道|轻道|训道|喜悦道|掩口道|拍手道|哭着道|高兴道|敬道|摆手道|惋惜道|欢声道|津津乐道|绕道|密道|山道|熔道|融道|穴道|道服|道骨|声道|小道传闻|道长|道义|孝道|交道|出道|道边|道不明|道破|道来|余道|少道|多道|道[：:]'
# Deliberately do not use the active index to mask undisclosed names automatically.
def hits(ch):
 out=[];count=collections.Counter()
 for p in c:
  if ch not in p['text']:continue
  spans=[]
  for m in re.finditer('(?=('+patterns[ch]+'))',p['text']):spans.append((m.start(),m.start()+len(m[1])));count[m[1]]+=1
  rem=[i for i,v in enumerate(p['text']) if v==ch and not any(a<=i<b for a,b in spans)]
  if rem:out.append(dict(p,positions=rem))
 return out,count
if mode=='prefixes':
 ch=sys.argv[2];h,_=hits(ch);n=collections.Counter()
 for p in h:
  if p['anchor'] not in reuse:
   for i in p['positions']:n[p['text'][max(0,i-2):i+1]]+=1
 print(n.most_common(220))
elif mode=='stats':
 for ch in patterns:
  h,n=hits(ch);print(ch,'residual',len(h),'unread',sum(p['anchor'] not in reuse for p in h));print(n.most_common(90))
elif mode=='read':
 ch=sys.argv[2];start=int(sys.argv[3]);budget=int(sys.argv[4]);h,_=hits(ch);n=0;end=start;sk=[]
 for k in range(start,len(h)):
  p=h[k]
  if p['anchor'] in reuse:sk.append(k);end=k+1;continue
  s=f"[{k}] {p['anchor']} {p['text']}"
  if n and n+len(s)>budget:break
  print(s);n+=len(s);end=k+1
 print('NEXT',end,'TOTAL',len(h));print('REUSED',','.join(map(str,sk)))
elif mode=='contexts':
 ch=sys.argv[2];h,_=hits(ch)
 for k,p in enumerate(h):
  if p['anchor'] not in reuse:print(k,p['anchor'],' / '.join(p['text'][max(0,i-8):i+12] for i in p['positions']))
elif mode=='save-dao-read':
 raise SystemExit('Disabled: navigation cannot certify literary reading.')
elif mode=='audit-colon':
 prior={p['anchor'] for p in hits('道')[0]}
 patterns['道']=patterns['道'].replace(r'|道[：:]','')
 added=[p for p in hits('道')[0] if p['anchor'] not in prior and p['anchor'] not in reuse]
 print('AUDIT',len(added))
 for p in added:print(p['anchor'],p['text'])
elif mode=='audit-read':
 # The full residual Dao reading is declared in this job's use-decisions.md.
 base=reuse|{p['anchor'] for p in hits('道')[0]}
 q=sys.argv[2];start=int(sys.argv[3]);budget=int(sys.argv[4])
 rows=[p for p in c if re.search(q,p['text']) and p['anchor'] not in base]
 n=0;end=start
 for k in range(start,len(rows)):
  p=rows[k];s=f"[{k}] {p['anchor']} {p['text']}"
  if n and n+len(s)>budget:break
  print(s);n+=len(s);end=k+1
 print('NEXT',end,'TOTAL',len(rows),'PATTERN',q)
