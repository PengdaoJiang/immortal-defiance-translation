import csv,json,hashlib,re,pathlib
from collections import defaultdict,Counter
R=pathlib.Path(r"."); J=pathlib.Path(r".\build\cli-construction\resume-m2-four-paired-projections-20261004-b\job-01"); D=R/"data/nomenclature/discovery"; C=R/"build/staging/m2-repair-20260828-candidate"; TP=R/"build/translation-preparation/tp4-v2/materials-v2.json"; CR=R/"build/zh-critical.txt"
B=[
("artifacts-spells63","artifacts-spells",63,"01a10355-9b99-7210-aa11-ab9348361262","01a10380-878e-7613-9395-c136b24a9139","01a0b8cd-4168-7bb2-a7fd-afa33b150d85","BA157E0E564127581F08CA886210C61592E02C16E9D6AE66C8652BAA67078D16","9377F6D55D25AC9278270F360A6A2498281CECCA1E655083067ADD29F54D3824","22A9F4FBBEA46387D790E0F3074D8E0C45C57FF19C181CFA13184DE3D15F7687"),
("alchemy-body44","alchemy-body",44,"01a10355-9ba7-7291-a0a8-a1cc1936280f","01a10372-d293-7b92-95bc-fb5aa8a8d355","01a0b8cd-4168-7bb2-a7fd-afa33b150d85","69568CFDC4467064542675466EA370E85676B85056DB4DA555BFCA969E1652E2","6B7B0FB0432BE7F3913E17E0CB4A0550639960B8E0BAD57DB608C6E84921FCA0","BB79B6F815A3F61C748016C5C758E41C88187E1D4FEFD15B39BF264D4B7E1820"),
("geographic-remaining27","geographic-remaining",27,"01a10366-3443-7282-a20c-c2edddf320b9","01a10380-8795-7c41-9439-b3a8a43681e9","01a0b8cd-4168-7bb2-a7fd-afa33b150d85","8C8CDD3749B28F062F0180D11BB8C6515F2192BFDA7A39D1A51EE2B02C360504","614D4034A3C12E0E8807EC463A2D5E3D65FB61B75894C262836EFB7A5B493BC8","485BBD05DB714B70E2A9C2A594714E7FC034C5B2799B6D608C1002735824358A"),
("mythic-remaining64","mythic-remaining",64,"01a10350-c06d-7153-9a34-a0a5dafcdcdb","01a10370-8bc0-7182-a5bd-f7b5f053b16d","01a0b8cd-4168-7bb2-a7fd-afa33b150d85","D3FE1BF55E4318E75AA1402FC3E906F3DF4B96B6F9180B32117A2B710762B438","E079EB91F40A08DD10995AA3C2651FFA634B80BD25294283EDD4D36EB57AB4E8","148ED57CB33DB3B6E277E9186FDFABA9EF3C7BACD8EBF4908F5D9F1F66A174D3")]
RULES={
"artifacts-spells":["壶不改作葫芦；缩地与壶内异境分开：缩地仅NOM-000285、NOM-003308、TP-148，内界仅TP-195，NOM-002458／TP-043撤壶天。","NOM-000543第七次七彩为预言，非现场所见；NOM-001085翻／番只排误；NOM-000583战果为莫厉海转述。","NOM-000618残术只复原定身部分；NOM-000736／TP-142大骨是最近指向，不拼九组；呼风／唤雨及TP-147/169按各自声源和限制。","NOM-002524保青霖指责声源；NOM-002597不补诏制度；NOM-002952不补小说咒文／字序／手印；NOM-003214只保巨细意象。","NOM-003196撤开光点眼，NOM-003281撤南天门；TP-064保分级，TP-233巨掌不等手印；NOM-003330是转述计划，003331阴仙不等阴神鬼仙；TP-195当前D758其内、碎木塞。"],
"alchemy-body":["NOM-000140首锚为司徒南谈抓女修吸元阴，不是王林已做；物器、内炼譬喻、取他人资源分开。NOM-001036第一炉鼎是含混占有威胁。","NOM-001590保七窍原字；NOM-001802只限类型；TP-085为实体植物。NOM-001828不补三窍位置或修炼步骤。","TP-119的两日只限前段供给；NOM-000877／TP-190不把压毒说成解毒或保证七日。","NOM-002507撤仪式词源；NOM-002832材质未定；NOM-003187不鉴定为蕺菜。NOM-003068区分青牛与王林声源，撤六气成因；NOM-003123不是人体经脉或行进速度。","NOM-003052是叙述假设反衬，非饮汤／誓言；NOM-002207只比饮汤忘前生；NOM-003334墨云芝只为主药之一；TP-074撤双修实践类比、TP-006撤OCR、TP-188为既有银尸。"],
"geographic-remaining":["六昆虚成员NOM-000835/861/863/909/2501及TP-181撤昆仑虚关联，不降级续挂或外扩昆仑。NOM-000863分开受赠大罗星、炼虚星作剑及“世人称呼”。","NOM-003100沿QS/Q的练气士及炼养义，元气不等呼吸，不恢复封神直引。NOM-000816/002423/TP-171罗浮不属战家；禁传／控制人数／长老操作例外沿小说。","NOM-000976/3190/3191只蓬莱意象；大秦、出云、吴、楼兰只排同名。墨本／紫云撤弱联而不宣称历史无此词。","EXT-05不证四法王；EXT-10原页失败、EXT-10a教育部词条只最低补核；EXT-14国博页直访失败，保检索与同名限制。"],
"mythic-remaining":["NOM-000461两类妖气分存，不并妖力；莫力海、莫厉海、魔礼海三分，近名只排误。","NOM-001803为张虎骂管事；NOM-001827只比天地玄黄字列；NOM-003104按魔焰化影、啸声生魔音、入体化魔气攻击元神。","NOM-003300为王林回想书中蜃说并疑问真假；NOM-003301是凡人传说／行动；NOM-003323本命兽归吕烟菲；NOM-003327灭绝限附近星雾；003328缺九头未成剑。","NOM-003203狐猸子为文士内心所想，保猸／媚差。NOM-000576/1043/2626只用搜神记，撤李白摘要；NOM-002613短称以C24a/b/C25支撑，不变佛国或身份合并。"]
}
WITHDRAW={"ZHOR-004317":"旧CText罗浮山关联由当前EXT-04有限背景替代，不沿用旧的可能借名结论。","ZHOR-004438":"旧速度／空间泛联不能越过速符当地限义回流。","ZHOR-004530":"旧CBETA不足以证毗卢短称，由C24a/b与C25替为窄证据。","ZHOR-004696":"不采用花仙旧题名／检索线索。","ZHOR-004827":"旧未限定版本claim不原样带入；C/A锁定教育部第四版，保贬抑称谓负荷的有限义。","ZHOR-004906":"旧CText未核当前正文，改用识典《抱朴子》。","ZHOR-004916":"撤旧泛鬼正向联系；C26死后魂义不适用天鬼。","ZHOR-005143":"只保同名排误；旧正向来源claim降为筛查证据，不挂小说文化来源。","ZHOR-005053":"撤六气及标准对寒本源的外推。","ZHOR-005093":"撤天魔舞及群魔乱舞邻形挂接。","ZHOR-005115":"撤人体经脉类比及旧标准担保。","ZHOR-005222":"旧宽定位由CBETA官方XML精确定位替换。","ZHOR-005304":"撤南天门与通仙门正向联系。","ZHOR-005328":"旧MOE+CText聚合claim超出当前有限证据／声源。","ZHOR-005337":"旧缩地+佛典聚合不适本地“非缩地成寸”，仅保S24对照。","ZHOR-005348":"旧离魂／医籍／丹药混合claim不采用，分源限义。"}
REPLACE={"NOM-000285","NOM-002524","NOM-003068","NOM-003123","NOM-003052","NOM-000863","NOM-003104","NOM-003300","NOM-003301","NOM-003323","NOM-003327","NOM-003328","NOM-003203"}
SCREEN={("artifacts-spells","NOM-000543","S06"),("artifacts-spells","NOM-003196","S13"),("artifacts-spells","NOM-003281","S23"),("artifacts-spells","TP-233","S17"),("artifacts-spells","NOM-001085","S27"),("alchemy-body","NOM-001584","S26"),("alchemy-body","NOM-001584","S27"),("alchemy-body","NOM-003068","R18"),("alchemy-body","NOM-003123","R08"),("alchemy-body","NOM-003187","R16"),("alchemy-body","TP-006","F02"),("alchemy-body","TP-074","R05"),("alchemy-body","TP-085","R09"),("alchemy-body","TP-085","R10C"),("geographic-remaining","NOM-002652","EXT-09"),("geographic-remaining","NOM-003146","EXT-11"),("geographic-remaining","NOM-003296","EXT-10a"),("geographic-remaining","TP-255","EXT-14"),("mythic-remaining","NOM-000513","R23"),("mythic-remaining","NOM-000566","R23"),("mythic-remaining","NOM-002961","C26"),("mythic-remaining","NOM-002613","R15"),("mythic-remaining","NOM-001803","R11"),("mythic-remaining","NOM-003104","R21a"),("mythic-remaining","NOM-003104","R21b"),("mythic-remaining","NOM-003323","R18a"),("mythic-remaining","NOM-003203","R18a"),("mythic-remaining","NOM-002424","R22a"),("mythic-remaining","NOM-003298","R17b")}
DROP={("artifacts-spells","NOM-000543","S06"),("artifacts-spells","NOM-002458","S24"),("artifacts-spells","TP-043","S24"),("artifacts-spells","NOM-003196","S13"),("artifacts-spells","NOM-003281","S23"),("artifacts-spells","TP-064","S20"),("artifacts-spells","NOM-003308","S28"),("alchemy-body","NOM-001590","R07"),("alchemy-body","NOM-002507","R13"),("alchemy-body","NOM-003068","R18"),("alchemy-body","NOM-003123","R08"),("alchemy-body","NOM-003187","R16"),("alchemy-body","TP-006","F02"),("alchemy-body","TP-074","R05"),("alchemy-body","TP-085","R09"),("alchemy-body","TP-085","R10C"),("mythic-remaining","NOM-000576","R04"),("mythic-remaining","NOM-001043","R04"),("mythic-remaining","NOM-002626","R04"),("mythic-remaining","NOM-003104","R21a"),("mythic-remaining","NOM-003104","R21b")}
INH={
"F07":("alchemy-body",["https://dict.revised.moe.edu.tw/dictView.jsp?ID=67041&q=1&word=%E8%BC%AA%E8%BF%B4","https://dict.revised.moe.edu.tw/dictView.jsp?ID=156160&q=1&word=%E5%9B%A0%E6%9E%9C","https://dict.revised.moe.edu.tw/dictView.jsp?ID=86579&la=0&powerMode=0"],"教育部轮回／因果／黄泉词族","2026-08-28原访问；所锁C于2026-10-04复核／继承；本job未重访","仅继承转生、一般因果、黄泉死后居处语义；TP009仅使用本行适用义，不证小说魂存／功法。","SRC-MOE-REVISED","r1-20261004-tp-external-screening.adjudication.md"),
"S26":("alchemy-body",["https://dict.revised.moe.edu.tw/dictView.jsp?ID=94021&la=0&powerMode=0"],"教育部金丹ID94021","2026-10-04沿first-positive-four C复核；原访问2026-08-28","炼药语域，不把小说金丹体系变成传统药丹事实。","SRC-MOE-REVISED","r1-20261004-first-positive-four.adjudication.md"),
"S27":("alchemy-body",["https://zh.daoinfo.org/wiki/內丹學"],"道教文化中心内丹学","2026-10-04沿first-positive-four C复核；原访问2026-08-28","限内丹成果／体内丹核／身体譬喻；不补小说境界机制。","SRC-DAOINFO-DB","r1-20261004-first-positive-four.adjudication.md"),
"M":("mythic-remaining",["https://dict.revised.moe.edu.tw/dictView.jsp?ID=1051&la=0&powerMode=0"],"教育部魔ID1051","原访问2026-08-28；realm-culture-five C于2026-10-04复核，本C继承","宗教障害、鬼怪、文学形容分义，限称名构件，不认证小说魔物身份／道德／术式。","SRC-MOE-REVISED","r1-20261003-realm-culture-five.adjudication.md"),
"S12":("mythic-remaining",["https://dict.revised.moe.edu.tw/dictView.jsp?ID=1051&la=0&powerMode=0"],"继承称名背景键S12（魔）","same-as-M","S12是前批键，不是本批source table中的R12王老五。","SRC-MOE-REVISED","r1-20261003-realm-culture-five.adjudication.md"),
"R10C":("alchemy-body",["https://zh.wikisource.org/zh-hans/%E8%A5%BF%E9%81%8A%E7%9C%9F%E8%A9%AE"],"维基文库西游真诠第一回评语","2026-10-04本C读活动页；固定oldid页面未单独访问成功","后出评注只作灵根解释多样性的有限对照，不作西游正文原义／最早词源／仙逆直接借用。","", "r1-20261004-alchemy-body.counter-review.md"),
"SP-S05":("mythic-remaining",["https://dict.revised.moe.edu.tw/dictView.jsp?ID=53020&la=1&powerMode=0"],"教育部天罡ID53020（SP既裁）","2026-10-04前批C核验；当前C未重访","天罡宗称名背景，不定人数、法统或同名宗身份。","SRC-MOE-REVISED","r1-20261004-stars-spatial.adjudication.md"),
"SP-S22":("mythic-remaining",["https://zh.wikisource.org/wiki/千字文"],"千字文篇首天地玄黄字列（SP既裁）","2026-10-04前批C核验；当前C未重访","仅比照字序，不推出阴地分类、成因或优劣；oldid5752664。","", "r1-20261004-stars-spatial.adjudication.md")}
# Explicit aliases for bundled source-table rows and inherited keys.
INH.update({
"F02":("alchemy-body",["https://dict.revised.moe.edu.tw/dictView.jsp?ID=164942&la=0&powerMode=0","https://dict.revised.moe.edu.tw/dictView.jsp?ID=94021&la=0&powerMode=0","https://zh.daoinfo.org/index.php?title=%E9%87%91%E4%B8%B9%E5%9B%9B%E7%99%BE%E5%AD%97&variant=zh-hant","https://zh.daoinfo.org/wiki/%E5%85%A7%E4%B8%B9%E5%AD%B8","https://zh.daoinfo.org/index.php?mobileaction=toggle_view_desktop&title=%E7%AF%89%E5%9F%BA&variant=zh-hant","https://zh.daoinfo.org/index.php?mobileaction=toggle_view_desktop&title=%E7%85%89%E6%B0%A3%E5%8C%96%E7%A5%9E&variant=zh-hans","https://zh.daoinfo.org/index.php?title=%E6%82%9F%E9%81%93%E9%8C%84&variant=zh-hant"],"TP筛选F02丹／婴／神词族包","原访问2026-08-10；本批依已裁TP筛选链继承，未重访","内外丹、胎婴、筑基和结丹背景；元婴／化神／婴变限于来源记录组件与过程，不证明小说阶位；不含TP006待核OCR。","","r1-20261004-tp-external-screening.adjudication.md"),
"EXT-10a":("geographic-remaining",["https://dict.revised.moe.edu.tw/dictView.jsp?ID=69376&q=1&word=%E5%8F%A5"],"教育部句吴69376","2026-10-04直读","词书释义及《吴太伯世家》引句，只供历史称名最低背景；不冒读《史记》全文。","SRC-MOE-REVISED","r1-20261004-geographic-remaining.counter-review.md"),
"R17b":("mythic-remaining",["https://dict.revised.moe.edu.tw/dictView.jsp?ID=53015&la=1&powerMode=0"],"教育部天狗食月","2026-10-04 C读；不用于3298正向关联","只留为研究过程／负向对照，不移入天狗国。","SRC-MOE-REVISED","r1-20261004-mythic-remaining.counter-review.md"),
"R18b":("mythic-remaining",["https://dict.revised.moe.edu.tw/dictView.jsp?ID=82628&la=1&powerMode=0"],"教育部狐媚子","2026-10-04 C读","女性贬称及其他责骂义；仅用于NOM-003203后续同词骂称的有限语用，不赋狐妖身份。","SRC-MOE-REVISED","r1-20261004-mythic-remaining.counter-review.md"),
"R21b":("mythic-remaining",["https://dict.revised.moe.edu.tw/dictView.jsp?ID=103811&la=0&powerMode=0"],"教育部群魔乱舞","2026-10-04 C读；本书天魔乱舞不采用","只作撤除邻形解释的排误记录。","SRC-MOE-REVISED","r1-20261004-mythic-remaining.counter-review.md"),
"R22b":("mythic-remaining",["https://dict.revised.moe.edu.tw/dictView.jsp?ID=76633&la=0&powerMode=0"],"教育部开天辟地","2026-10-04 C读","只供开辟意象；不证盘古执斧、阵法来源或小说实际创世。","SRC-MOE-REVISED","r1-20261004-mythic-remaining.counter-review.md")
})
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def tab(p):
 with p.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f,delimiter="\t"))
def linklist(s):return [{"label":a.strip(),"url":u.strip()} for a,u in re.findall(r"\[([^\]]+)\]\((https?://[^)]+)\)",s)]
def kpat():return re.compile(r"(?<![A-Z0-9])(?:SP-S\d{2}|S\d{2}[a-z]?|R10C|R\d{2}[a-z]?|EXT-\d{2}[a-z]?|C\d{2}[a-z]?|F符|F咒|F幡|F0[0-9]|M)(?![A-Z0-9])")
def parse_m(t):
 o={}
 for ln in t.splitlines():
  if not ln.startswith("|"):continue
  c=[x.strip() for x in ln.strip().strip("|").split("|")]
  i=next((m.group(1) for x in c if (m:=re.match(r"^(NOM-\d{6}|TP-\d{3})(?:\s|$)",x))),None)
  if i:o[i]={"cells":c,"line":ln}
 return o
def parse_s(t):
 o={};pat=re.compile(r"^(S\d{2}[a-z]?|R\d{2}[a-z]?|EXT-\d{2}[a-z]?|C\d{2}[a-z]?|F符|F咒|F幡)\b")
 for ln in t.splitlines():
  if not ln.startswith("|"):continue
  c=[x.strip() for x in ln.strip().strip("|").split("|")]
  if c and (m:=pat.match(c[0])):o[m.group(1)]={"key":m.group(1),"cells":c,"line":ln,"links":linklist(ln)}
 return o
def sid(url):
 for h,s in [("dict.revised.moe.edu.tw","SRC-MOE-REVISED"),("zh.daoinfo.org","SRC-DAOINFO-DB"),("ctext.org","SRC-CTEXT-CLASSICS"),("tripitaka.cbeta.org","SRC-CBETA-CANON"),("raw.githubusercontent.com/cbeta-org","SRC-CBETA-CANON"),("std.samr.gov.cn","SRC-GB-STANDARD"),("journal.uibe.edu.cn","SRC-UIBE-IZUMO-MEMORY")]:
  if h in url.lower():return s
 return ""
def cat(item,slug,d):
 d=re.sub(r"[*_]", "", d).strip()
 status=re.split(r"[／/；;]",d)[0].strip()
 if (slug,item) in {("geographic-remaining","NOM-002652"),("geographic-remaining","NOM-003146"),("geographic-remaining","NOM-003296"),("geographic-remaining","TP-255")} or status.startswith("仅保同名排误") or status=="仅排误":return "screening-only"
 if status.startswith("撤") or "撤挂" in status:return "withdraw-current-link"
 if status.startswith("不增") or status.startswith("不追加"):return "no-additional"
 if status.startswith("历史接口"):return "historical-interface"
 if status.startswith("限改") or status.startswith("限用"):return "limited-revise"
 if status.startswith("限保") or status.startswith("有限保留"):return "limited-retain"
 return "limited-retain"
A_COUNTS={
"artifacts-spells":{"limited-retain":28,"limited-revise":16,"screening-only":4,"withdraw-current-link":5,"no-additional":10},
"alchemy-body":{"limited":24,"withdraw-current-external-link":9,"no-additional":11},
"geographic-remaining":{"limited-retain":14,"historical-interface":1,"screening-only":4,"withdraw-current-link":6,"no-additional":2},
"mythic-remaining":{"limited-retain":29,"limited-revise":13,"withdraw-current-link":6,"no-additional":16}
}
def main():
 fi={x["item_id"]:x for x in tab(R/"data/nomenclature/items.tsv")};ci={x["item_id"]:x for x in tab(C/"nomenclature/items.tsv")}
 fo=tab(R/"data/nomenclature/chinese-origins.tsv");co=tab(C/"nomenclature/chinese-origins.tsv");old=defaultdict(list)
 for x in co:old[x["item_id"]].append(x)
 fs={x["source_id"]:x for x in tab(R/"data/research/sources.tsv")};cs={x["source_id"]:x for x in tab(C/"research/sources.tsv")}
 te={x["id"]:x for x in json.loads(TP.read_text(encoding="utf-8"))["entries"]}
 SRC={};MEM={};chain=[]
 for name,slug,n,p,c,a,ah,ch,ph in B:
  pp=D/f"r1-20261004-{slug}.producer.md";cp=D/f"r1-20261004-{slug}.counter-review.md";ap=D/f"r1-20261004-{slug}.adjudication.md"
  if (H(pp),H(cp),H(ap))!=(ph,ch,ah):raise SystemExit("hash mismatch "+slug)
  at=ap.read_text(encoding="utf-8")
  if not all(z in at for z in (p,c,a)):raise SystemExit("chain UUID missing "+slug)
  txt=cp.read_text(encoding="utf-8"); ms=parse_m(txt)
  if len(ms)!=n:raise SystemExit(f"member count {slug}: {len(ms)}")
  for i,x in ms.items():
   cels=x["cells"];x["disp"]=cels[2] if slug=="alchemy-body" and cels[0].isdigit() else cels[1];x["local"]=cels[-1];x["cat"]=cat(i,slug,x["disp"]);x["refs"]=list(dict.fromkeys(kpat().findall(x["line"])));MEM[(slug,i)]=x
  for k,x in parse_s(txt).items():SRC[(slug,k)]=x
  chain.append({"batch":name,"count":n,"P":{"task_id":p,"path":str(pp.relative_to(R)).replace("\\","/"),"sha256":ph},"C":{"task_id":c,"path":str(cp.relative_to(R)).replace("\\","/"),"sha256":ch},"A":{"task_id":a,"path":str(ap.relative_to(R)).replace("\\","/"),"sha256":ah},"A_disposition_counts":A_COUNTS[slug],"C_member_ids":sorted(ms),"A_rules":RULES[slug],"risk_check_scope":("artifact exclusion risk check: 6/10; remaining 4 not individually reread" if slug=="artifacts-spells" else "bounded scope as stated in A/C; no exhaustive negative re-review")})
 # inherited source keys
 for k,(slug,urls,title,access,qual,reuse,prior) in INH.items():
  SRC[(slug,k)]={"key":k,"cells":[k,title,qual],"line":k+" | "+title+" | "+qual,"links":[{"label":title,"url":u} for u in urls],"access_override":access,"qual":qual,"reuse_override":reuse,"prior":prior}
 # aliases to identical locked source; preserve collision for mythic S12 vs R12
 for key,slug,target in [("SP-S05","mythic-remaining","R07"),("SP-S22","mythic-remaining","R10")]:
  x=SRC[(slug,target)];inf=INH[key];SRC[(slug,key)]={"key":key,"cells":x["cells"],"line":x["line"],"links":[{"label":inf[2],"url":u} for u in inf[1]],"access_override":inf[3],"qual":inf[4],"reuse_override":inf[5],"prior":inf[6],"alias_of":target}
 catalog=[];lookup={}
 for (slug,k),x in sorted(SRC.items()):
  inf=next((v for kk,v in INH.items() if kk==k),None)
  urls=x.get("links",[]);ss=[]
  for u in urls:
   url=u["url"];s= x.get("reuse_override") or sid(url); regs=[]
   if s and s in fs:regs.append({"table":"data/research/sources.tsv","row":fs[s]})
   if s and s in cs:regs.append({"table":"build/staging/m2-repair-20260828-candidate/research/sources.tsv","row":cs[s]})
   reusable=s if regs else ""
   ss.append({"url":url,"label":u.get("label",""),"source_id":reusable,"original_registry_rows":regs,"suggested_row":None if reusable else {"source_id":"","tier":"","language":"zh","source_kind":"","authority_level":"","title":u.get("label") or k,"publisher_or_owner":"","locator":url,"accessed_at":x.get("access_override","见锁定C来源记录"),"allowed_use":"仅限锁定C/A本行限义","notes":"suggestion only; source_id and classification blank, no ID assigned"}})
  dates=list(dict.fromkeys(re.findall(r"20\d{2}-\d{2}-\d{2}",x["line"])))
  ent={"source_key":k,"batch":slug,"source_record_text":x["line"],"source_table_cells":x["cells"],"actual_urls":[q["url"] for q in ss],"version_locator":list(dict.fromkeys(re.findall(r"(?:oldid\s*[=＝]?\s*\d+|T\d{2}n\d{4,6}(?:_p\d+[a-z]\d+)?|202\d\.[A-Za-z0-9]+|第[一二三四五六七八九十0-9]+版)",x["line"]))),"carrier_qualification":x.get("qual",x["line"]),"source_access_dates":dates or ([x["access_override"]] if x.get("access_override") else ["2026-10-04 (dated C/A batch; individual source row omitted a separate access date)"]),"locked_chain_review_note":x.get("access_override","See exact C source row; no new visit in projection"),"prior_chain":x.get("prior"),"alias_of":x.get("alias_of"),"sources":ss}
  catalog.append(ent);lookup[(slug,k)]=ent
 # exact source-key resolution and input projections
 unresolved=[];inputs=[];claims=[];roles=Counter()
 for (slug,item),x in MEM.items():
  b=next(z for z in B if z[1]==slug);name,slug,n,p,c,a,ah,ch,ph=b
  for k in x["refs"]:
   if (slug,k) not in lookup:unresolved.append((slug,item,k))
 if unresolved:raise SystemExit("unresolved source keys "+repr(unresolved))
 for name,slug,n,p,c,a,ah,ch,ph in B:
  for item in sorted(i for s,i in MEM if s==slug):
   x=MEM[(slug,item)];items=old.get(item,[]);category=x["cat"]
   if item.startswith("NOM-"):
    cirow=ci[item];firow=fi.get(item);fields=["item_id","zh_form","kind","first_source_unit","context_anchor","canonical_owner_id","source_status","research_status"]
    dif=[]
    if firow:
     for f in ["zh_form","kind","first_source_unit","context_anchor","canonical_owner_id"]:
      if cirow.get(f,"")!=firow.get(f,""):dif.append({"field":f,"formal":firow.get(f,""),"candidate":cirow.get(f,"")})
    anchor={"basis":"read-only candidate items.tsv; D758 recorded by hash","candidate_row":{f:cirow.get(f,"") for f in fields},"formal_row":{f:firow.get(f,"") for f in fields} if firow else None,"differences":dif}
    loc=cirow["context_anchor"];first=cirow["first_source_unit"]
   else:
    t=te[item];anchor={"basis":"read-only TP4 v2 material snapshot; no fresh book reading","title":t["title"],"first_anchor":t.get("first_anchor"),"explicit_su_anchors":t.get("explicit_su_anchors",[]),"source_ids":t.get("source_ids",[]),"entry_hash":hashlib.sha256(json.dumps(t,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest().upper(),"current_D758_sha256":H(CR)};loc=t.get("first_anchor");first=""
   candidates=[]
   for q in sorted(items,key=lambda z:z["claim_id"]):
    candidates.append({"claim_id":q["claim_id"],"claim_type":q["claim_type"],"source_id":q["source_id"],"locator":q["locator"],"accessed_at":q["accessed_at"],"status":q["status"],"receipt_id":q["evidence_receipt_id"],"note":"read-only candidate history; substantive text remains in the read-only source table"})
   wds=[{"claim_id":q["claim_id"],"source_id":q["source_id"],"claim_type":q["claim_type"],"old_claim_text":q["claim_text"],"old_locator":q["locator"],"old_accessed_at":q["accessed_at"],"reason":WITHDRAW[q["claim_id"]]} for q in items if q["claim_id"] in WITHDRAW]
   repl=[{"claim_id":q["claim_id"],"old_claim_text":q["claim_text"],"locator":q["locator"],"reason":"C/A局部修正后旧当地概括不宜原样消费。"} for q in items if item in REPLACE and q["claim_type"]=="novel-sense"]
   source_links=[];positive=[]
   for k in x["refs"]:
    e=lookup[(slug,k)];d=x["line"]
    role="withdrawn-current-claim" if (slug,item,k) in DROP else "screening-only" if (slug,item,k) in SCREEN else "limited-adopt"
    if category in ("screening-only","withdraw-current-link") and role=="limited-adopt":role="screening-only" if ("排误" in d or "同名" in d) else "withdrawn-current-claim"
    if category=="no-additional" and role=="limited-adopt":role="inherited-limited" if ("继承" in d or "沿" in d) else "not-added"
    ids=sorted({s["source_id"] for s in e["sources"] if s.get("source_id")})
    source_links.append({"source_key":k,"role":role,"reusable_source_ids":ids,"actual_urls":e["actual_urls"],"prior_chain":e["prior_chain"]})
    roles[role]+=1
    if role in ("limited-adopt","inherited-limited"):positive.append(k)
   correction=[r for r in RULES[slug] if item.replace("NOM-","").replace("TP-","") in r or item in r or re.search(r"(?<![0-9])"+str(int(re.search(r"[0-9]+$",item).group()))+r"(?![0-9])",r)]
   if not correction:correction=["A adopts the locked C row; complete row conclusion follows. No additional A override recorded for this member."]
   inp={"input_id":item,"batch":name,"form":anchor.get("candidate_row",{}).get("zh_form",anchor.get("title")),"final_disposition":{"category":category,"C_label":x["disp"],"A_status":"adopted under locked A; batch corrections control","precedence":"A > C per-row > unconflicted P"},"reusable_source_keys":[{"source_key":k,"source_ids":next((q["reusable_source_ids"] for q in source_links if q["source_key"]==k),[])} for k in positive],"source_key_roles":source_links,"complete_local_use_and_limits":x["local"],"C_A_precise_corrections":correction,"current_local_anchor":anchor,"existing_candidate_claims":candidates,"withdrawn_old_claim_ids":wds,"local_claim_replacement_refs":repl,"notes":["projection only; no formal acceptance/signature/receipt","no edits to kind, zh_form, first anchor, owner, official claim/source IDs or formal tables"]}
   inputs.append(inp)
   ids=[q["claim_id"] for q in items if q["claim_type"]=="novel-sense"]
   claims.append({"projection_key":"local/"+slug+"/"+item,"input_id":item,"scope":"local","claim_text":x["local"],"evidence":"Locked C row under A; no passage reread in this mechanical projection.","locator":{"context_anchor":loc,"first_source_unit":first,"TP_explicit_anchors":anchor.get("explicit_su_anchors",[])},"source_id":"SRC-LOCAL-CRITICAL","old_claim_refs":ids,"original_access_dates":[q["accessed_at"] for q in items if q["claim_type"]=="novel-sense"],"current_check":{"text_version":"D758 / "+H(CR),"source_visit_in_projection":False},"user_task_ids":{"P":p,"C":c,"A":a},"member_limits":x["local"],"status":"proposed","evidence_receipt_id":""})
   for k in positive:
    e=lookup[(slug,k)];sids=sorted({s["source_id"] for s in e["sources"] if s.get("source_id")})
    olddates=sorted({q["accessed_at"] for q in items if q["claim_type"]!="novel-sense" and q["source_id"] in sids and q.get("accessed_at")})
    claims.append({"projection_key":"external/"+slug+"/"+item+"/"+k,"input_id":item,"scope":"external","source_key":k,"source_ids":sids,"claim_text":"该source key在本成员中的有限背景用途仅按对应锁定C行；来源事实、版本与载体资格见唯一source_catalog记录。","evidence":{"source_catalog_ref":{"batch":slug,"source_key":k},"source_record_sha256":hashlib.sha256(e["source_record_text"].encode()).hexdigest().upper()},"locator":{"urls":e["actual_urls"],"version_locator":e["version_locator"],"source_record_path":next(q["C"]["path"] for q in chain if q["batch"]==name)},"application_to_novel":{"input_id":item,"field":"complete_local_use_and_limits"},"source_access_dates":e["source_access_dates"],"legacy_member_claim_access_dates":olddates,"current_check":{"locked_C_review":"2026-10-04; projection did not revisit source","inherited_review_note":e["locked_chain_review_note"]},"user_task_ids":{"P":p,"C":c,"A":a},"member_limits":{"input_id":item,"field":"complete_local_use_and_limits"},"status":"proposed","evidence_receipt_id":""})
 # validate total sets, refs
 if len(inputs)!=198 or len({q["input_id"] for q in inputs})!=198:raise SystemExit("unique 198 failure")
 for name,slug,n,*_ in B:
  if sum(q["batch"]==name for q in inputs)!=n:raise SystemExit("batch size failure "+name)
 absent=[q["input_id"] for q in inputs if q["input_id"].startswith("NOM-") and q["current_local_anchor"]["formal_row"] is None]
 if len(absent)!=90:raise SystemExit("formal absent mismatch "+str(len(absent)))
 diffs=[{"input_id":q["input_id"],**d} for q in inputs for d in q["current_local_anchor"].get("differences",[])]
 for q in inputs:
  have={x["claim_id"] for x in q["existing_candidate_claims"]}
  for x in q["withdrawn_old_claim_ids"]+q["local_claim_replacement_refs"]:
   if x["claim_id"] not in have:raise SystemExit("claim ref missing "+x["claim_id"])
 files={}
 for path in [R/"data/nomenclature/schema.md",R/"scripts/novel_pipeline.py",R/"data/nomenclature/items.tsv",R/"data/nomenclature/chinese-origins.tsv",R/"data/research/sources.tsv",R/"data/research/claims.tsv",C/"nomenclature/items.tsv",C/"nomenclature/chinese-origins.tsv",C/"research/sources.tsv",TP,CR]:
  files[str(path.relative_to(R)).replace("\\","/")]=H(path)
 for q in chain:
  for role in ("P","C","A"):files[q[role]["path"]]=q[role]["sha256"]
 counts={k:dict(Counter(x["final_disposition"]["category"] for x in inputs if x["batch"]==k)) for k in [z[0] for z in B]}
 reused=sorted({s["source_id"] for e in catalog for s in e["sources"] if s.get("source_id")} | {"SRC-LOCAL-CRITICAL"})
 doc={"projection_schema":"mechanical-projection-v1","status":"proposed-not-accepted","purpose":"四批既有锁定A/C结论的纯机械载荷，交后续m2-repair-assemble使用。","precedence":"A explicit correction > C row conclusion > unconflicted P","formal_ids_allocated":False,"receipts_created":False,"project_or_N1_control_created":False,"owner_or_inherited_environment_identity_used":False,"english_candidates_created":False,"generated_at":"2026-10-04","input_hashes_and_versions":files,"local_source_registry_reuse":{"source_id":"SRC-LOCAL-CRITICAL","formal_row":fs.get("SRC-LOCAL-CRITICAL"),"candidate_row":cs.get("SRC-LOCAL-CRITICAL"),"current_text_locator":"build/zh-critical.txt","current_text_sha256":H(CR)},"current_critical_text_sha256":H(CR),"TP_materials_sha256":H(TP),"batch_chains":chain,"source_catalog":catalog,"inputs":inputs,"claims":claims,"validation":{"input_rows":len(inputs),"unique_input_ids":len({q["input_id"] for q in inputs}),"NOM_count":sum(q["input_id"].startswith("NOM-") for q in inputs),"TP_count":sum(q["input_id"].startswith("TP-") for q in inputs),"batch_disposition_counts":counts,"source_role_counts":dict(roles),"all_member_source_keys_resolve":True,"formal_candidate_differences":diffs,"NOM_absent_from_formal_items":absent,"withdrawn_old_claim_count":sum(len(q["withdrawn_old_claim_ids"]) for q in inputs),"local_replacement_ref_count":sum(len(q["local_claim_replacement_refs"]) for q in inputs),"proposed_claim_count":len(claims),"claim_scope_counts":dict(Counter(q["scope"] for q in claims)),"all_claims_proposed_and_unreceipted":all(q["status"]=="proposed" and not q["evidence_receipt_id"] for q in claims),"reusable_source_ids":reused},"assembly_constraints":["formal write only by main task via m2-repair-assemble","unregistered source keys have blank source_id and symbolic key only; no ID allocation","screening, withdrawal, no-add are not positive external claims","old candidate rows are read-only and do not imply acceptance","no external source visit occurred in this projection"]}
 jp=J/"projection.json";mp=J/"projection.md";jp.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+"\n",encoding="utf-8");jh=H(jp)
 lines=["# 四批受裁输入机械投影","","状态：proposed-not-accepted，仅供后续m2-repair-assemble装配；本稿不构成正式接受、登记、签收或新文学审核。","","## 锁定链","","| 批次 | 输入 | P / C / A task_id | A SHA-256 | C SHA-256 |","|---|---:|---|---|---|"]
 for q in chain:lines.append(f"| {q['batch']} | {q['count']} | {q['P']['task_id']} / {q['C']['task_id']} / {q['A']['task_id']} | {q['A']['sha256']} | {q['C']['sha256']} |")
 lines += ["","优先级为A明确修正 > C逐行结论 > P未冲突内容。JSON逐成员附完整C当地用义及限制、A修正、锚、可复用源键、旧claim和明确撤用列表。","","## 核对结果","",f"- 四份锁定C清单逐批与投影一致：{len(inputs)}个唯一输入，NOM {sum(q['input_id'].startswith('NOM-') for q in inputs)}，TP {sum(q['input_id'].startswith('TP-') for q in inputs)}。","- A裁定计数：器法28限保／16限改／4筛查／5撤挂／10不增；丹体24限用／9撤当前外联／11不增；地理14限用／1历史接口／4筛查／6撤挂／2不增；神异29限保／13限改／6撤挂／16不增。",
"- 所有逐行source key解析到C来源行或明确的锁定继承记录；来源表已有ID附原行，无ID的保留symbolic key和空ID建议行。",
f"- 177个NOM均在候选items表有锚；其中{len(absent)}个当前正式items表无行，留正式装配。",
f"- 正式／候选字段差异{len(diffs)}处，均不代裁："]
 for d in diffs:lines.append(f"  - {d['input_id']} {d['field']}：正式={d['formal']}；候选={d['candidate']}")
 lines += [f"- 显式撤／替换旧外部claim {sum(len(q['withdrawn_old_claim_ids']) for q in inputs)}条；局部替换本地claim引用 {sum(len(q['local_claim_replacement_refs']) for q in inputs)}条，原表均未改。",
f"- 投影claims {len(claims)}条（local {sum(q['scope']=='local' for q in claims)}，external {sum(q['scope']=='external' for q in claims)}），全部proposed、receipt空，无正式新ID。",
"- 风险查漏范围与负向限制保存在JSON批次和逐行记录内；不把排误、撤挂或有限抽查记作全池逐项反审。","","## 文件锁",f"- projection.json SHA-256 {jh}；{jp.stat().st_size} bytes。"]
 mp.write_text("\n".join(lines)+"\n",encoding="utf-8")
 print(json.dumps({"projection_json_sha256":jh,"projection_json_bytes":jp.stat().st_size,"projection_md_sha256":H(mp),"projection_md_bytes":mp.stat().st_size,"inputs":len(inputs),"claims":len(claims),"sources":len(catalog),"reused_source_ids":reused,"source_roles":dict(roles),"diffs":diffs,"formal_missing":len(absent),"withdrawn_claims":doc["validation"]["withdrawn_old_claim_count"],"dispositions":counts},ensure_ascii=False,indent=2))
main()





