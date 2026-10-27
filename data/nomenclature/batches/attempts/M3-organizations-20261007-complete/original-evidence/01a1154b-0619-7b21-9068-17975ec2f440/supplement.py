"""Read-only textual navigation; writes only local candidate evidence, never decisions."""
import argparse,csv,json,pathlib,re
P=pathlib.Path(__file__).resolve().parent
def table(n):return list(csv.DictReader((P/'build/inputs'/n).open(encoding='utf-8-sig'),delimiter='\t'))
items=table('items.tsv');forms=table('forms.tsv')
seen={r['anchor'] for r in csv.DictReader((P/'build/inherited/use-candidates.tsv').open(encoding='utf-8'),delimiter='\t')}
# Human-specified navigation distinctions: suffix forms are not independent bare names.
skip={
 '天运':r'子|星|老儿|七子', '申公':r'虎',
 '朱雀':r'星|子|墓|大陆|国|圣皇|老圣皇|印|之音|之火|真火|火焰|觉醒|第[一二三四五六七八九十]|[一二三四五六七八九十]次|序列|之序|图腾',
 '青龙':r'圣皇|战将|玉简|国|印记', '玄武':r'圣皇|战将|印记', '白虎':r'圣皇|战将|老者|印记',
 '道古':r'皇尊|皇城|皇宫|殿|国师|真身|虚影|之力|气息|传承|头颅|烨寞|身躯|血脉|之身|之术',
 '东临':r'池|大天尊|宣武国|杀星', '道一':r'大天尊',
 '天雷':r'劫|珠|之雷', '魔蝎':r'洲|庙',
}
# These transparent words have broad ordinary/technical uses. Seek an organizational
# syntactic environment, not every lexical occurrence of sky, light, magic or alchemy.
common={'天道','黄泉','寂灭','炼器','浩然','剑气','白云','落月','破天','宝玉','无极','仙音','巨灵','天雷','真言','灵动','七道','道非','道一','乾坤','仙道','日月','邪魔','炼丹','双修','五行','玉剑','散灵','天鬼','浮云','七彩','天人','灵巧','飘渺'}
orgcue=r'宗|派|门人|门下|弟子|长老|家族|族人|一族|一脉|部落|宫主|殿主|掌门|宗主|教主|老祖|分支|分宗|一门|宗门|加入|入我|拜入|出自|属我|灭门|全族'
patterns={}
def add(pat,id):patterns.setdefault(pat,set()).add(id)
skipitems={'修真联盟','修士联盟','联盟长老团','古族','仙族','炼魂','古之三族','太古之族','尘道','道门','地门','天门','云门','箭阁','怨殿','水道门徒','古国三大姓','东西南北四大修军','马帮','雪域修士','道古皇族'}
for r in items:
 z=r['zh_form'];id=r['item_id']
 if z.endswith(('家','家族')) or '氏一族' in z:
  base=re.sub(r'(家族|家|氏一族)$','',z)
  base=re.split(r'星|南域|西域',base)[-1]
  if base.startswith('东临许'):base='许'
  add(re.escape(base)+r'(?:家族|一族|氏(?:家族|一族)?|家|族)',id)
 root=re.sub(r'(一脉|一族|家族|部落|圣宗|联盟|家|宗|派|门|道|殿|宫|谷|族|会)$','',z)
 if z in skipitems or len(root)<2 or root==z:continue
 pat=re.escape(root)
 if root in skip:pat+=r'(?!(?:'+skip[root]+r'))'
 if root in common:pat=r'(?:'+pat+r')(?=[^。！？“”\n]{0,16}(?:'+orgcue+r'))|(?:(?:'+orgcue+r')[^。！？“”\n]{0,16})'+pat
 add(pat,id)
for s,ids in {
 '四圣':'665','雷殿':'662','古之一族':'680','道古一族':'1284','古族三脉':'3008','古之三脉':'3008',
 '姚族':'724','战族':'710','狼族':'1177','奉天族':'1177','蝎子族':'1123','蝎族':'1123','符文之族':'810',
 '修真联':'98','联盟':'98|613|823','长尊':'831','掌尊会':'831','神宗':'933','七彩部落':'3017',
 '三大姓':'3008','四大修军':'2401','东军':'2401','西军':'2401','南军':'2401','北军':'2401',
 '朱雀一脉':'2412','毒王魔宫':'2870','毒魔魔宫':'313|2870','炉金总':'1480','孟土':'1392','猛土宗':'1392',
 '五亿水道':'2596','水道门':'2596','紫云宗':'364','大罗':'423',
 }.items():add(re.escape(s),'|'.join('NOM-'+x.zfill(6) for x in ids.split('|')))
compiled=[(re.compile(p),ids,p) for p,ids in patterns.items()]
rows=[]; hits=[]
for name in ['paragraphs.jsonl','source-units.jsonl']:
 for l in (P/'build/inputs'/name).open(encoding='utf-8-sig'):
  r=json.loads(l);a=r.get('paragraph_id',r['source_unit_id']+'#heading');t=r.get('zh_critical',r.get('heading_critical'));h=[]
  for rx,ids,pat in compiled:
   for m in rx.finditer(t):h.append((m.start(),m.end(),m.group(),'|'.join(sorted(ids)),pat))
  if h:
   nline=r.get('source_line',r.get('source_line_start'));rows.append((nline,a,t,h))
rows.sort();new=[r for r in rows if r[1] not in seen]
ap=argparse.ArgumentParser();ap.add_argument('--start',type=int,default=1);ap.add_argument('--chars',type=int,default=9700);ap.add_argument('--index',action='store_true');args=ap.parse_args()
if args.index:
 with (P/'build/supplement-paragraphs.jsonl').open('w',encoding='utf-8') as f:
  for i,(line,a,t,h) in enumerate(new,1):f.write(json.dumps({'number':i,'anchor':a,'text':t,'source_line':line},ensure_ascii=False)+'\n')
 with (P/'supplement-candidates.tsv').open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['supplement_paragraph','anchor','start','end','matched_text','candidate_items','navigation_pattern','prior_initial_reading'])
  ni={r[1]:i for i,r in enumerate(new,1)}
  for _,a,t,hh in rows:
   for st,en,m,ids,pat in hh:w.writerow([ni.get(a,''),a,st,en,m,ids,pat,a in seen])
 print('SUPPLEMENT NEW',len(new),'CHARS',sum(len(r[2]) for r in new),'INHERITED INITIAL',len(rows)-len(new))
else:
 total=0;last=None
 for i,(_,a,t,h) in enumerate(new,1):
  if i<args.start:continue
  if total and total+len(t)>args.chars:break
  print(f'[S{i}] {a}\n{t}');total+=len(t);last=i
 print('LAST',last,'TOTAL',len(new),'CHARS',total)
