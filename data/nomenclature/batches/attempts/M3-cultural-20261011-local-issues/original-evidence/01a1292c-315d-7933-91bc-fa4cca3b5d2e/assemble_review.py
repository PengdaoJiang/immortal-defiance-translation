"""Assemble this C's already-written literary decisions; read-only outside JOB.
Counts/hashes do not produce acceptance. Never run producer scripts or edit old bytes.
"""
import csv, json, re, sys
from collections import Counter
from review_tools import ROOT,JOB,DIRS,sha,js,corpus
ME='01a1292c-315d-7933-91bc-fa4cca3b5d2e'
OLD='01a1169e-ffe6-77e3-954b-a7ee374feb7e'
DATE='2026-10-11'
def writej(name,data):
    (JOB/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def nid(n):return f'NOM-{n:06d}'
GROUPS={
'U1':[6,15,197,198,210,420,540,582,590,919,974,1567,1776,2242,2470,2557,2579,2588,2679,2717,2748,2780,2782,2835,3053,3055,3151,3353],
'U2':[8,12,13,20,62,209,214,319,354,372,379,382,388,402,428,441,465,501,545,589,593,594,729,923,1300,1635,1636,1790,1976,1987,2001,2053,2072,2113,2164,2165,2166,2167,2274,2329,2428,2721,3094,3217],
'U3':[136,536,565,2010],
'U4':[94,141,216,221,445,492,604,1669,2054,2617,2648,2658,2800,2833,3301,3357],
'U5':[49,144,296,369,401,411,422,448,461,538,595,614,857,2138,2157,2306,2673,3101],
'U6':[80,105,309,350,578,1074,1767,1802,1886,1887,2028,2031,2055,2061,2148,2149,2162,2196,2772,2776,3223,3225,3227,3229,3231],
'U7':[205,678,727,1040,1145,1311,1820,1998,2295,2907,3222],
'U8':[93,112,122,140,333,348,351,394,410,485,511,526,1073,1255,2197,2251,2434,2939,2944,2983,3089,3354],
'U9':[301,491,515,1702,1754,2258,2407,2429,2513,2514,2569,2750,3199,3201,3215],
'U10':[482,553,1049,1263,2038,2222,2587,2642,2678,2997,3021,3168,3176,3177,3179,3338],
'U11':[1985,1988,1989,1990,2035,2037],
'U12':[409]}
# Multiple memberships below deliberately represent shared source-family background.
EXT={
'E1':[6,8,12,13,15,20,197,198,214,372,441,465,540,582,590,974,1567,1776,2242,2470,2557,2579,2588,2780,2782,2835,3151,3353,3357],
'E2':[8,49,94,140,141,144,216,221,296,401,411,422,445,448,461,492,538,595,604,614,857,1635,1636,1669,2054,2061,2113,2138,2157,2306,2617,2648,2658,2673,2800,2833,3101],
'E3':[80,309,350,578,1074,1767,1802,1886,1887,2028,2031,2055,2148,2149,2162,2196,2772,2776,3223,3225,3227,3229,3231],
'E4':[93,122,333,394,410,526,923,1073,2251],
'E5':[105,3021,3053,3055],
'E6':[112,369,1255],
'E7':[348,351,485,511,2197,2434,2679,2717,2939,2944,2983,3089,3354],
'E8':[301,491,515,1702,1754,2258,2407,2429,2513,2514,2569,2750,3199,3201,3215],
'E9':[62,136,197,205,209,210,319,382,388,409,420,501,536,545,565,589,593,594,678,727,729,919,1040,1145,1300,1311,1790,1820,1985,1988,1989,1990,1998,2010,2035,2164,2165,2166,2167,2274,2295,2329,2428,2679,2717,2721,2748,2907,3094,3168,3176,3177,3179,3222]}
EXTRA={
15:'我直接复核1921P22—24，旧C的R1成立：P22回顾不能/P23现时九道或计真身三十六道，须局部返修；其余词根及用法支持。',
62:'我直接复核024与266原文，支持CU非自愿散功边界；2046比喻沿已读组合，不能恢复必须主动的限制。',
136:'我支持当前古魔根，并要求U3在同一生死逆动后续链完整落实；不是所有魔道改根，整术另归技巧包。',
210:'我直接复核1202P24—27，不新增疯癫Origin；本包Origin可支持，他包Essence改动仍待各自链。',
221:'我直接核魂/神/肉和1924思绪对照，并新核Golden Elixir正文；original不抹第二/第三真实元神，跨包范围见U4。',
409:'我直接核2033P49—51，错锚确为P50而非P51；支持词形及保源序数，只要求Q1定位更正。',
511:'我直接核628/631/636，支持CU的被祭弟子受事关系；王林推断与吸剑原因未知保留。',
536:'我新读1782P18的非古魔明示和1418代魂条件，古魔qi/soul可随根，邪念凝魔不得随换。',
565:'同古魔身份已明者才随Ancient Demon；来源未明、一般邪念仍按该处声音，不由同一个魔字自动归族。',
604:'我支持second original spirit作为真实复数体系的成员，不以original误解成唯一/正品；独立元神和魂仍分。',
919:'611诗信/载体与后出的初本源揭示分开；Primordial Beginning属本包构形，不由元神专业原初义推导同物。',
1073:'支持Other Shore及P锁定岸喻比较；本次PDF访问只得壳页，未复核全文，明确继承旧有限证据而非补报成功。',
3229:'本次新核SEP的three potencies/天地主体；支持Three Powers为有义据的文学选择，不伪称来源逐字用Powers。'
}

def build():
    identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
    assert identity=={'type':'thread.started','thread_id':ME}
    idx=list(csv.DictReader((DIRS['CU']/'item-index.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
    expected={r['item_id'] for r in idx}
    uses={}
    for u,ns in GROUPS.items():
        for n in ns:
            assert nid(n) not in uses,n
            uses[nid(n)]=u
    assert set(uses)==expected,{'missing':sorted(expected-set(uses)),'extra':sorted(set(uses)-expected)}
    da={}
    for line_no,line in enumerate((DIRS['DA']/'item-judgments.md').read_text(encoding='utf-8-sig').splitlines(),1):
        m=re.match(r'^\| (NOM-\d+) \| (.*?) \| (.*?) \|$',line)
        if m:da[m[1]]={'line':line_no,'decision':m[2],'reason':m[3]}
    assert set(da)==expected and len(da)==206
    rows=[]
    md=['# 206项后继 C 的逐项意见','',f'日期{DATE}；当前C `{ME}`；完整责任见 review.md。',
        '',f'“继承理由”各行原文来自旧C `{OLD}` 的 item-judgments.md（具体行锁见TSV），保真实旧署名。我已逐项读其理由，并读该项完整锁定P及实际用法后重新作出本行处分；支持表示我同意这段理由及原有限定，不表示旧C已完结或任何A接受。当前补充/用法/外源列是本人意见。',
        '', '当前可支持204项，1项词形支持但定位更正，1项仅局部解释返修。外源E组是各项支持、小说适用、翻译价值和限度的共同论证，不是整名认证。',
        '', '| ID／中文 | 当前C处分 | 继承理由（旧DA真实署名） | 当前C补充及必要共享意见 |', '|---|---|---|---|']
    for r in idx:
        k=r['item_id'];n=int(k[4:]);old=da[k]
        decision='局部解释返修；其余支持' if n==15 else ('词形支持；定位更正' if n==409 else '支持原组合及限定')
        es=[e for e,ns in EXT.items() if n in ns] or ['E0']
        extra=EXTRA.get(n,'我同意上述当地义、声源/条件、词形与误联想处分；完整用法及外源限度依下列专节。')
        cr=f"{extra} use-review.md {uses[k]}；external-review.md {'/'.join(es)}。"
        md.append(f"| {k} {r['zh_form']} | {decision} | {old['reason']} | {cr} |")
        rows.append({'item_id':k,'zh_form':r['zh_form'],'C_disposition':decision,'use_opinion':uses[k],
          'external_opinion':';'.join(es),'current_C_reason':cr,'old_C_task_id':OLD,'old_C_reason':old['reason'],
          'old_C_locator':(DIRS['DA']/'item-judgments.md').relative_to(ROOT).as_posix()+':'+str(old['line']),
          'current_C_task_id':ME,**{x:r[x] for x in ['source_path','source_line','section_start','section_end','source_anchor','chinese_input','use_locator','n2_locator','current_override','current_usage','literal_navigation','combination_rule']}})
    (JOB/'item-review.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
    with (JOB/'item-decisions.tsv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
    read_evidence()
    lock_inputs()
    print('assembled',len(rows),dict(Counter(r['C_disposition'] for r in rows)))

def read_evidence():
    cc={a:t for _,a,t in corpus()};events=[];anchors=set()
    # Snapshot only already-completed outputs. Never freeze the rolling host log.
    for line in (JOB/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines():
        e=json.loads(line);it=e.get('item',{})
        if e.get('type')!='item.completed' or it.get('type')!='command_execution':continue
        out=it.get('aggregated_output','');mentioned=set(re.findall(r'(?:SU-\d{6}-P\d{4}|PT-\d{6}-P\d{4}|SU-\d{6}#heading)',out))
        exact=sorted(a for a in mentioned if a in cc and a+' '+cc[a] in out)
        if exact:
            anchors.update(exact);events.append({'event_id':it['id'],'command':it['command'],'complete_source_text_exactly_present':exact,'truncation_marker':bool(re.search(r'tokens truncated|Warning: truncated output',out,re.I))})
    writej('reading-evidence.json',{'C':ME,'date':DATE,'method':'Exact anchor + full current zh_critical within completed current host command output; confirms displayed bytes, not mental reading, whole novel reading or acceptance. Snapshot excludes later host outputs. No host file modified.',
       'count':len(anchors),'source_anchors':sorted(anchors),'events':events})

def lock_inputs():
    paths=[]
    paths.extend(ROOT/r['path'] for r in js(DIRS['CU']/'input-locks.json')['inputs'])
    paths.extend(DIRS['CU']/r['path'] for r in js(DIRS['CU']/'handoff-locks.json')['outputs'])
    paths.extend([DIRS['CU']/'handoff-locks.json',DIRS['DA']/'item-judgments.md',DIRS['DA']/'stdout.jsonl',DIRS['DA']/'prompt.txt',ROOT/'docs/workflow/history/pause-20261007-2215.md',ROOT/'data/governance/schema.md'])
    paths=sorted(set(paths))
    writej('input-locks.json',{'counter_reviewer_task_id':ME,'producer_task_id':'01a11670-4c74-7da1-9579-3be75e0a4013','date':DATE,
      'reading_limit':'Hash binding includes navigation, governance and inherited source manifests; hashing a file does not assert full literary reading of it. Actual reading scope in reading-scope.md.',
      'CU_host_request_drift':'CU request.json differs from its historic input-locks; its current bytes are bound here as host metadata only. All 10 mandatory literary files and formal source versions unchanged.',
      'source_binding':js(DIRS['CU']/'handoff-locks.json')['source_binding'],
      'inputs':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in paths]})

if __name__=='__main__':
    if (JOB/'handoff-locks.json').exists():raise SystemExit('Frozen: no further mutation allowed')
    build()
