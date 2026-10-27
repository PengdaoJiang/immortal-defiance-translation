"""Transparent read-only navigation for punctuation variants and local short forms.
No naming decisions, formal QA or acceptance are made by this script.
"""
import json, re, sys, hashlib
import scope_reader as s

# These are producer-selected search strings, not automatically accepted forms.
extra = {
 10:r'相忘(?:于|於)?江湖|相忘[，、。].{0,3}江湖',
 9:r'顺.{0,3}为凡.{0,5}逆.{0,3}(?:则|为|成)仙',
 439:r'朝生.{0,3}夕死',
 440:r'闻道者.{0,5}朝生.{0,3}夕死',
 581:r'灯火.{0,3}阑珊',
 592:r'尘归尘.{0,4}土归土',
 991:r'奉至.{0,3}修真(?:行)?',
 1012:r'我辈修士.{0,5}何(?:惜|惧).{0,3}战',
 1065:r'虽千万人.{0,3}吾往',
 1116:r'太古.{0,2}星辰令',
 1348:r'魂一.{0,3}令',
 1462:r'第十阳',
 1470:r'百零八灵',
 1759:r'阵法基础|基础阵法',
 1804:r'凝气.{0,3}三篇|三篇.{0,3}凝气',
 1925:r'魂幡.{0,4}制作|制作.{0,4}魂幡',
 2108:r'传送阵.{0,4}(?:图|玉简)|古传送.{0,3}玉简',
 2228:r'战字.{0,4}帖|战.{0,2}帖',
 2404:r'人头之海',
 2562:r'避天棺.{0,15}口诀|口诀.{0,15}避天棺',
 3016:r'封尊.{0,2}榜',
 3020:r'界外.{0,3}必杀榜|太古.{0,3}必杀榜',
 3051:r'栋梁之才',
 3113:r'逆.{0,3}这个仙|逆.{0,3}仙.{0,3}成古',
 3167:r'太古.{0,2}星辰榜',
 3285:r'看山.{0,5}山|山.{0,3}不是山|山.{0,3}还是山',
}

def build():
 out={}
 gap=r'[\s，、。！？；：“”‘’…\-!?,;:\x27\x22（）()]{0,3}'
 for item in s.items:
  iid=item['item_id']; n=int(iid[4:]); forms=s.surfaces[iid]
  chars=[''.join(re.findall(r'[\u3400-\u9fff]',f)) for f in forms]
  pats=[gap.join(map(re.escape,c)) for c in chars if len(c)>3]
  if n in extra:pats.append(extra[n])
  if not pats:continue
  pat=re.compile('|'.join(pats)); literal={a for a,t in s.hits(iid)}
  for a,t in s.docs.items():
   if a in literal:continue
   ms=list(pat.finditer(t))
   if ms:
    r=out.setdefault(a,{'anchor':a,'text':t,'text_sha256':hashlib.sha256(t.encode()).hexdigest().upper(),'candidates':[]})
    r['candidates'].append({'item_id':iid,'matched':[m.group() for m in ms]})
 return out

if __name__=='__main__':
 command=sys.argv[1]
 if command=='build':
  out=build()
  (s.JOB/'supplement-candidates.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for a,r in sorted(out.items())),encoding='utf-8')
  print('candidate paragraphs',len(out))
  for item in s.items:
   h=[a for a,r in out.items() if any(c['item_id']==item['item_id'] for c in r['candidates'])]
   if h:print(item['item_id'],item['zh_form'],len(h))
 else:
  rr=[json.loads(l) for l in (s.JOB/'supplement-candidates.jsonl').read_text(encoding='utf-8').splitlines()]
  wanted=None if len(sys.argv)<3 else {f'NOM-{int(n):06}' for n in sys.argv[2].split(',')}
  for r in rr:
   if wanted is None or any(c['item_id'] in wanted for c in r['candidates']):
    print(r['anchor'],json.dumps(r['candidates'],ensure_ascii=False),r['text'])
