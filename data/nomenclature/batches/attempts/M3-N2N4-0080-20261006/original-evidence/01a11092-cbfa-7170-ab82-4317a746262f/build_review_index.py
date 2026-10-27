"""Render the C's expressly authored dispositions as an item/case index. Not adjudication."""
import review_audit as a
import csv,json,collections

def nom(n):return f'NOM-{n:06}'
F={
 'R01':[199,2042,2064,2159,3072,451,336,554],
 'R02':[436,725,220,676,454,224,226,1032,1026],
 'R03':[725,1451,1452,1026,1032,1407,969,3194,1098,3326,220],
 'R04':[676], 'R05':[224,226,915,85,676], 'R06':[955]
}
cases=[
 ('R01-ZHOU',[199],['SU-000111-P0027','SU-000115-P0047','SU-000115-P0049'],
  'P override: 周师姐 -> Senior Sister; local older/other Zhou exclusions remain.',
  'Senior Sister Zhou; preserve Zhou Ziwei? / Zhou Zihong in the correction, without retroactive full-name disclosure.'),
 ('R01-LIU',[2042],['SU-000041-P0034','SU-000048-P0029','SU-000048-P0030'],
  'Liu Feng plus instruction to carry senior-brother relation; no chosen English title.',
  'Select Senior Brother Liu / Senior Brother Liu Feng; wider phrase boundary, actual possessive only in the water-screen phrase.'),
 ('R01-ZHOU-PENG',[2064],['SU-000044-P0014','SU-000056-P0023'],
  'Canonical Zhou Peng, local relationship instruction, no title string.',
  'Select an explicit leading-disciple title, e.g. Eldest Senior Brother; no full personal name or transfer to other sects.'),
 ('R01-CHEN',[2159],['SU-000266-P0037','SU-000266-P0040'],
  'Chen Huan is the candidate; inherited exact referent decision is not an English rendering of 水墨门少门主 or 欢儿.',
  "Choose title phrase with the sect-name interface and Huan'er; no early Chen Huan substitution."),
 ('R01-ANCESTOR',[3072],['SU-001820-P0016','SU-001820-P0017'],
  'Luo Yunhai candidate plus preserve-title instruction; 10 positive form rows.',
  'Ninth Ancestor, then Ninth Ancestor Luo Yunhai when actually named; one output for nested span.'),
 ('R01-LV',[451],['SU-000318-P0024','SU-000319-P0011'],
  'LF-0012 only asks to retain relationship without expanding full name.',
  'Junior Brother Lü and I for the whole two-person phrase; Junior Brother Lü for vocative, preserving first person.'),
 ('R01-YUE',[336],['SU-000200-P0051'],
  'LF-0014 only says preserve vocative shape.',
  'Junior Sister Yueyue… Senior Sister… within the self-correction; do not insert Luo Yue or duplicate the title.'),
 ('R01-HUANG',[554],['SU-000509-P0054','SU-000509-P0063','SU-000887-P0024','SU-001563-P0058','SU-001564-P0021'],
  'Huang Long + separate local title is P explanatory text, not selected title English.',
  'Select local 真人/上仙/掌门 English with bounded terminology interfaces; add no title to plain 黄龙 in the manifestation passage.'),
 ('R02-ZHOU',[436],['SU-001096-P0035','SU-001038-P0002'],
  'Brother Zhou for both self-reference and requested form of address.',
  "For self-reference choose a clause such as Your Brother Zhou is no use—I can't help you; keep Brother Zhou for calls/address."),
 ('R02-LI',[725],['SU-000844-P0049','SU-000844-P0051','SU-000758-P0001'],
  'Brother Li plus only five listed anchors; no concrete second-person/absent-person split.',
  'With your talent, Brother Li, a breakthrough is only a matter of time; absent-person reflection remains third-person referential.'),
 ('R02-XU',[220],['SU-001319-P0008','SU-001380-P0017','SU-001556-P0036','SU-001956-P0032'],
  'Grandpa Xu / Little Xu (syntax may use your Grandpa Xu or Grandpa Xu here); all82 summarized as self-address/servility.',
  'Separate followers naming him, plea to him, princely vocative, and another speaker’s inner mockery from Xu’s own boast.'),
 ('R02-PING',[676],['SU-000675-P0034','SU-000689-P0034','SU-001578-P0033'],
  "Ping'er selected with a father-son-address description, without self-reference English choice.",
  "Choose actual first-person syntax where he names himself; keep Ping'er in others’ calls. R04 is an exception to referent mapping."),
 ('R02-RU',[454],['SU-000389-P0034','SU-000390-P0048','SU-000342-P0064'],
  "Ru'er for 茹儿 and 小茹儿; generic intimacy instruction.",
  "I'm a monster… / Uncle, am I only a body for Sister Wan'er to wake in? exemplify the needed self voice; little Ru'er may retain 小 in actual calling."),
 ('R02-WAN',[224,226],['SU-000144-P0026','SU-000393-P0045'],
  "Wan'er unit repeated for self-reference; source voice described but no first-person English selected.",
  'Choose I/my clauses for the speaker’s self-reference; Li Muwan speaking from Zhou Ru’s body must remain distinct from Zhou Ru.'),
 ('R02-JIN',[1026,1032],['SU-001930-P0047','SU-001956-P0032','SU-001932-P0025'],
  'Jinbiaozi unit across self-boast, inner speech and third-person pursuit.',
  'A chosen self-boast such as I, Jinbiaozi…; keep third-person pursuit and inner speech locally distinct.'),
 ('R03-JIN',[1026,1032,1407],['SU-001930-P0028','SU-001934-P0010','SU-001992-P0020','SU-001992-P0021','SU-001992-P0030','SU-001380-P0017','SU-001380-P0018'],
  'Great Immortal Jin and Jinbiaozi chosen; no Great Immortal Jinbiao / 小彪子 / 金彪 adaptation. 1992P20/P21 listed as if 金彪子.',
  'P must choose derivative titles and shortenings, e.g. Great Immortal Jinbiao / Little Biao / Jinbiao; preserve rejected diminutive and speaker beliefs. Jin is not a surname.'),
 ('R03-QIANMEI',[969,3194],['SU-001150-P0048','SU-001151-P0005','SU-001155-P0060','SU-001155-P0061'],
  'Li Qianmei candidate; no bound short Qianmei or full phrase for the forbidden intimate name.',
  'Bind Qianmei and choose self/addressee syntax; You have no right to call me Qianmei preserves the naming conflict.'),
 ('R03-SONG',[1451,1452],['SU-002033-P0022','SU-002043-P0041','SU-002045-P0049'],
  'Venerable Song is explicitly chosen only against 2036P11; same-stem other local uses need binding.',
  'Reuse Venerable Song for all14 tokens/12 read paragraphs; relation syntax follows actual addressee or third-person descent. Mere missing row is not a new naming rejection.'),
 ('R03-SONG-UNCLE',[3326],['SU-001128-P0049','SU-001130-P0023','SU-001131-P0018'],
  'Song Wude candidate only; no 宋叔 short-form choice.',
  'Uncle Song as local familiar address/reference, not asserted blood kinship.'),
 ('R03-ZHONG',[1098],['SU-001318-P0006','SU-001349-P0012'],
  'Zhong Dahong candidate only; comic 小钟/小洪 fragments lack English.',
  'Zhong as in Little Zhong, Hong as in Little Hong as an explicit option; no invented character etymology.'),
 ('R03-XU',[220],['SU-000569-P0039','SU-000584-P0052','SU-000591-P0034'],
  'Grandpa Xu / Little Xu set misses 许哥哥 and conditional 虎立国.',
  'Preserve Grandpa-to-Brother Xu correction, counterfactual voice, and Hu Liguo as conditional joke rather than a new registered name.'),
 ('R04-PING-BOUNDARY',[676],['SU-001594-P0033','SU-001594-P0034','SU-001594-P0035','SU-001594-P0037','SU-001594-P0038'],
  "P explicitly assigns 1594P35 平儿 -> Ping'er to Wang Ping.",
  'Remove positive Wang Ping mapping; preserve source graph and uncertain local father/son referent. Do not silently emend 平 or create a Wang Lin alias.'),
 ('R05-MU-SPEAKER',[224,226,915,85,676],['SU-001251-P0001','SU-001251-P0003','SU-001251-P0004','SU-001251-P0005'],
  'WANER-111/112 and P: keep speaker unnamed, do not backfill Liu Mei or Mu Bingmei.',
  'Mu Bingmei is already named; Liu Mei and Wang Ping’s mother are her subsequent self-identification. Retain this disclosure distinction.'),
 ('R06-LV-ROUTE',[955],['SU-001132-P0027','SU-001132-P0038','SU-001152-P0055','SU-001236-P0019','SU-001237-P0008','SU-001499-P0041'],
  'All52 NOM-000955 g1 rows are direct-person-name-use; P prose merely says to separate original/borrower.',
  'Retain Lü Zihao spelling, partition actual historical referent versus name borrowing/attributed guesses and route alias uses only to NOM-000956/Wang Lin interface. No acceptance of that package.'),
]

ps=a.corpus();readset=set()
for p in (a.JOB/'read-packets').glob('*.jsonl'):
    readset.update(r['anchor'] for r in a.rows(p) if not r.get('not_paragraph'))
missing=sorted({k for c in cases for k in c[2]}-readset)
if missing:
    print('CASE PARAGRAPHS NEED FULL READING',missing)
    raise SystemExit(2)
proj=a.rows(a.JOB/'english-output-audit.jsonl');ix=collections.defaultdict(list)
for r in proj:ix[(r['item_id'],r['anchor'])].append(r)
records=[]
for key,nums,anchors,p_en,c_choice in cases:
    ids=list(map(nom,nums));records.append({'case_id':key,'finding':key[:3],'item_ids':ids,
      'original_critical_paragraphs':[{'anchor':k,'critical_sha256':ps[k]['critical_sha256'],'text':ps[k]['zh_critical']} for k in anchors],
      'P_actual_choice_or_instruction':p_en,'related_actual_audit_rows':[z for i in ids for k in anchors for z in ix[(i,k)]],
      'C_recommendation_not_a_P_output':c_choice,'full_reasoning':'counter-review.md, '+key[:3]+' section',
      'scope_limit':'Only identified use class / exact anchors and the corresponding bounded family in the readable review; no new formal forms or acceptance.'})
(a.JOB/'review-cases.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in records),encoding='utf-8')

n3={r['item_id']:r for r in a.rows(a.ROOT/'build/cli-construction/m3-han-names-naming-20261006-c/job-01/naming.jsonl')}
base_extra={224:'Wan’er keeps the affectionate proper form; relational words stay outside it.',
 650:'Mei’er matches all four teacher-address body uses and its heading; no Little Eyebrow gloss.',
 1032:'Jinbiaozi keeps the whole Daohao, not a Jin surname or translated animal image.',
 1407:'Great Immortal Jin has bounded professional word-family support and preserves audience veneration; Jin is not a surname.',
 1452:'Great Heavenly Venerable Song Tian keeps title/name boundary; external usage supports a component only, not hierarchy.'}
itemrows=[]
for p in a.D:
    i=p['item_id'];num=int(i.split('-')[1]);fs=[k for k,v in F.items() if num in v]
    cs=[r['case_id'] for r in records if i in r['item_ids']]
    itemrows.append({'item_id':i,'source_surface':p['item_surface_zh'],'P_selected_english':p['producer_selected_english'],
      'C_base_selection':'support-with-stated-limits; not accepted',
      'C_base_reason':base_extra.get(num,'Accepted Chinese surname/given structure and the selected ordinary untoned Pinyin spelling are supported; no semantic gloss, invented biography, or individual audio certainty.'),
      'C_local_use_disposition':'bounded-rework-or-interface: '+','.join(fs) if fs else 'retain unaffected P choices and actual inherited reading limits; no newly identified local rework',
      'C_cases':';'.join(cs),'C_first_anchor_read':n3[i]['actual_body_anchor']['paragraph_id'] if i in n3 else 'see reading-scope / appellation paragraphs',
      'P_use_binding':json.dumps(p['whole_book_use_binding'],ensure_ascii=False),
      'P_pronunciation_residual':json.dumps(p.get('pronunciation_review',{}),ensure_ascii=False),
      'P_source_ids':';'.join(p['n2_sources']),
      'limit':'C literary opinion for frozen P, not a formal receipt, adjudication, item acceptance, or proof of zero omissions.'})
with (a.JOB/'item-review.tsv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(itemrows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(itemrows)
assert len(itemrows)==280 and {r['item_id'] for r in itemrows}==set(a.BY)
print(json.dumps({'item_rows':len(itemrows),'case_rows':len(records),'bounded_rework_or_interface_items':sum(bool(r['C_cases']) for r in itemrows),'unaffected_items':sum(not r['C_cases'] for r in itemrows)},ensure_ascii=False))
