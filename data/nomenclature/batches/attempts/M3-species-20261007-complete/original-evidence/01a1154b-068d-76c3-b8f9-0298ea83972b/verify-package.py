"""Local evidence/coverage verification only; never writes root, old job or receipts."""
import hashlib,json,pathlib,re,sys,collections
ROOT=pathlib.Path('.')
JOB=pathlib.Path(__file__).resolve().parent
OLD=ROOT/'build/cli-construction/m3-materials-species-complete-producer-20261007-ac/job-02'
TASK='01a1154b-068d-76c3-b8f9-0298ea83972b'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rows(p):return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines()]
checks=[]
def ck(name,ok,detail=None):checks.append({'check':name,'passed':bool(ok),'detail':detail})
first=rows(JOB/'stdout.jsonl')[0]
ck('real thread.started identity',first=={'type':'thread.started','thread_id':TASK})
original={'species-production.md':'0675DAA0D930A61DE68C9A5A44572EE26EA183FA0EECF186445315A24001674A','naming-decisions.md':'51B40B013E0ADB7330A8D54D8421CFC72ACD8DA14CC26B8BE75898F049CEC984','english-evidence.md':'A86EF6A52ED0E2BB4BD3EF527CD0907A0AF775F65C8F98046AC5FF3B787236FB','use-map.jsonl':'995A23B3A08C94F1EC8424823656F019C5E2BA980D8A50F26A676F5903899FDD'}
for name,digest in original.items():ck('inherited unchanged '+name,sha(OLD/name)==digest)
locks=json.loads((OLD/'inputs/input-locks.json').read_text(encoding='utf-8'))
for r in locks:ck('fixed input '+r['path'],sha(ROOT/r['path'])==r['sha256'])
items=json.loads((OLD/'inputs/items.json').read_text(encoding='utf-8'))
forms=json.loads((OLD/'inputs/forms.json').read_text(encoding='utf-8'))
tableids=re.findall(r'^\| (NOM-\d{6}) ',(OLD/'naming-decisions.md').read_text(encoding='utf-8'),re.M)
ck('106-item N3 exact set',len(tableids)==106 and len(set(tableids))==106 and set(tableids)=={r['item_id'] for r in items})
formids=re.findall(r'^\| (\d{6}) ',(JOB/'naming-decisions-final.md').read_text(encoding='utf-8'),re.M)
ck('25 forms exact set',len(formids)==25 and {'FORM-'+x for x in formids}=={r['form_id'] for r in forms})
oldmap=rows(OLD/'use-map.jsonl');newmap=rows(JOB/'use-map.jsonl');supp=rows(JOB/'supplement-use-map.jsonl');ctx=rows(JOB/'context-use-map.jsonl')
oldseen={r['anchor'] for r in oldmap};newseen={r['anchor'] for r in newmap};suppseen={r['anchor'] for r in supp};ctxseen={r['anchor'] for r in ctx}
nav=rows(OLD/'inputs/lexical-hits.jsonl');navseen={r['anchor'] for r in nav}
ck('canonical/form navigation fully linked',not(navseen-(oldseen|newseen)),{'unlinked':sorted(navseen-(oldseen|newseen))})
ck('new sequential anchors unique and noninherited',len(newmap)==len(newseen) and not(newseen&oldseen))
counts={}
for name in ['supplement-beasts.jsonl','supplement-plants-spirits.jsonl','supplement-headings-paratext.jsonl']:
    n=rows(JOB/name);s=[r for r in supp if r['navigation']==name]
    ck(name+' complete recorded sequence',[r['index'] for r in s]==list(range(len(n))) and all(r['anchor']==n[r['index']]['anchor'] for r in s))
    counts[name]={'paragraphs_or_headings':len(n),'characters':sum(len(r['text']) for r in n)}
ck('supplement new anchors unique',len(suppseen)==len(supp) and not(suppseen&(oldseen|newseen)))
source={r['paragraph_id']:r for r in rows(ROOT/'build/manifests/paragraphs.jsonl')}
source.update({r['paragraph_id']:r for r in rows(ROOT/'build/manifests/paratext.jsonl')})
valid=set(source)|{r['source_unit_id']+'#heading' for r in rows(ROOT/'build/manifests/source-units.jsonl')}
ck('all anchors resolve to fixed source',not((oldseen|newseen|suppseen|ctxseen)-valid))
ck('context critical hashes',all(r['critical_sha256']==source[r['anchor']]['critical_sha256'] for r in ctx))
for name in counts:
    n=rows(JOB/name)
    headings={r['source_unit_id']+'#heading':r['heading_critical'] for r in rows(ROOT/'build/manifests/source-units.jsonl')}
    ck(name+' full source text',all(r['text']==(headings[r['anchor']] if r['anchor'].endswith('#heading') else source[r['anchor']]['zh_critical']) for r in n))
report={'producer_task_id':TASK,'inherited_producer_task_id':'01a11480-8300-72c0-8663-34fd066c3cb8','literary_acceptance':'not asserted; independent bilingual C and distinct A still required','checks':checks,'all_mechanical_checks_pass':all(x['passed'] for x in checks),'counts':{'items':len(items),'forms':len(forms),'canonical_navigation':len(nav),'inherited_unique_anchors':len(oldseen),'current_sequential_new_anchors':len(newseen),'supplementary':counts,'current_context_displayed_anchors':len(ctxseen),'context_additional_unique_beyond_all_maps':len(ctxseen-(oldseen|newseen|suppseen)),'current_new_unique_anchors':len((newseen|suppseen|ctxseen)-oldseen),'combined_unique_anchors':len(oldseen|newseen|suppseen|ctxseen)},'limitations':'Counts record fully displayed/assessed anchors, including exclusions, headings and overlap-deduplicated contexts; they are not a count of true naming uses or an automated proof of literary completeness.'}
dest=JOB/'verification.json'
if '--check-only' not in sys.argv:
    if dest.exists():raise SystemExit('refuse overwrite existing verification; use --check-only')
    dest.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'passed':report['all_mechanical_checks_pass'],'failed':[x for x in checks if not x['passed']],'counts':report['counts']},ensure_ascii=False,indent=2))
if not report['all_mechanical_checks_pass']:sys.exit(1)
