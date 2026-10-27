from recovery_audit import *
p='data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013.producer.json'
a='data/nomenclature/batches/attempts/M3-N2N4-20261011-ABILITIES.final-20261013-adjudication/adjudication.md'
d=obj(p);read(a);findings=[]
for n,fields in [(36,['en_forbidden']),(66,['en_forbidden']),(2695,['definition_or_scope','notes'])]:
    iid='NOM-'+str(n).zfill(6);i=next(i for i,r in enumerate(d['item_records']) if r['item_id']==iid);r=d['item_records'][i];owner=r['exact_current_projection']['promotion']['owner_rows'][0]
    findings.append({'item_id':iid,'source_A_path':a,'source_A_sha256':reads[a]['sha256'],'source_P_path':p,'source_P_sha256':reads[p]['sha256'],'pointer_prefix':f'/item_records/{i}/exact_current_projection/promotion/owner_rows/0','current_fields':{f:owner[f] for f in fields},'canonical_owner':r['exact_current_projection']['promotion']['owner_id'],'source_disposition':'rework-required by real A, not new literary finding by this verifier','consumer_status':'accurate E397 fields remain unrepaired in assigned all-scopes-v7; no successor was provided'})
out=JOB/'handoff-abilities-open-v1';out.mkdir(exist_ok=True)
(out/'findings.json').write_text(json.dumps({'task_id':'01a1344b-4629-7b92-9cc5-2f7a80b59fc5','findings':findings},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(out/'HANDOFF.md').write_text('''# ABILITIES真实A已裁三项：现行传递未闭合

核验身份01a1344b-4629-7b92-9cc5-2f7a80b59fc5。本件是准确当前接口定位，不是新文学A。E397 / F2D2 / 206E33尝试已被真实A裁为rework-required；旧ABILITIES稳定报告的168未变部分可以继续继承实际采用，不能据此宣称包接受。

当前准确E397及all-scopes-v7仍保旧字段：36 TERM0034的en_forbidden为magic arts; Fa Shu；66 TERM0053的en_forbidden为Ling Li; Spirit Force; Spiritual Power；2695 TERM1769的当前definition_or_scope/notes仍锁仿术三转。完整字段及nested pointer见findings.json。

源优先级是实际完整A的三项处分。36允许既裁体系总称magic arts，禁止不得无条件误伤；66不可裸禁同词大小写Spiritual Power；2695须区分仿诀可九转、仿九转≈真三转威力、当场练成三转与后来九转，不由后场九转推定已换真诀。M2 item.notes保历史，不修改它掩盖现行错误。

主任务已有同一原P窄返修安排。本核验不自选新字段，只请将实际原P后继送唯一出口精确物化，再按真实后继P/C/A和实际安装差分核验。未变168不重开，三处未落实即如实保持未闭合。没有修改正式文件、输入或任何冻结稿。
''',encoding='utf-8')
locks=[]
for f in out.iterdir():
    if f.name!='output-locks.json':locks.append({'path':f.relative_to(JOB).as_posix(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest().upper()})
(out/'output-locks.json').write_text(json.dumps({'task_id':'01a1344b-4629-7b92-9cc5-2f7a80b59fc5','files':locks,'state':'frozen ordinary local handoff; no acceptance'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('FROZEN',str(out));finish()
