from pathlib import Path
import json, fitz
from prepare_inputs import JOB, ROOT, P, sha, record, write

assert not (JOB/'handoff-locks.json').exists(), 'frozen'
units=[json.loads(l) for l in (ROOT/'build/manifests/source-units.jsonl').read_text('utf-8-sig').splitlines()]
roman=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI']
rows=[]
for i,r in enumerate([u for u in units if 2013<=u['ordinal']<=2023]):
    assert r['title_zh'].endswith(f'（{i+1}）')
    rows.append({'anchor':r['source_unit_id']+'#heading','source_sha256':record(ROOT/'build/zh-critical.txt')['sha256'],'source_heading':r['heading_critical'],'source_heading_sha256':sha(r['heading_critical'].encode()),'source_suffix':f'（{i+1}）','selected_suffix':f'({roman[i]})','limit':'Suffix mapping only; A Fury to Lift the Crown remains inherited primary title. No chapter boundary or numbering change.'})
write('title-suffixes.json',{'scope':'NOM-001457 exact eleven suffixes; elaborates CN-004/CN-013, not a second governed payload','rows':rows})

pdf=P/'n2-contact/pregadio.pdf'
out=JOB/'pdf-check';out.mkdir(exist_ok=True)
doc=fitz.open(pdf)
parts=[]
for n in range(44,49):
    parts += [f'PDF {n}; expected printed page '+str({44:104,45:123,46:124,47:125,48:126}[n]),doc[n-1].get_text()]
    doc[n-1].get_pixmap(matrix=fitz.Matrix(1.2,1.2)).save(str(out/f'pregadio-pdf{n}.png'))
(out/'extracted-pages.txt').write_text('\n\n'.join(parts),encoding='utf-8')
write('external-local-contact.json',{'producer_task_id':'01a11652-5c23-7d73-b7ff-16949dd04e99','date':'2026-10-07','new_online_accesses':[],'local_reading':[{'key':'E01','source':record(pdf),'url':'https://www.goldenelixir.com/files/The_Taoist_Tradition_SAMPLE.pdf','original_access':'Original allusions P 2026-10-07; no change to its access history','current_level':'Local reread text of PDF44-48; visual inspection of PDF44 and PDF46; pages45/47/48 rendered but no separate visual-reading assertion','locators':{'44':104,'45':123,'46':124,'47':125,'48':126},'limit':'Correct locator and confirm existing xianren terminology comparison; no new religious conclusion'}],'inherited_access_attribution':'Old C online successes for E16/E19/E20 remain task 01a115fc-be35-7ab1-b0e9-11b6d1fc6264; old P index/failure history remains original P; see rework.md.'})
guard=[record(ROOT/f) for f in ['AGENTS.md','仙逆.txt','data/editorial/patches.json','data/governance/task-receipts.tsv','data/nomenclature/items.tsv','data/nomenclature/forms.tsv','data/editorial/m2-chinese-nomenclature-snapshot.json','build/zh-critical.txt']]
write('root-readonly-guard.json',{'purpose':'Final read-only equality check; no claim that hashing proves literary review','files':guard})
(JOB/'effective/README.md').write_text('''# 本地合成阅览件

三件由原P锁稿和replacement-payload.json中36项行替换生成，字节锁在effective-views.json。

原稿保留的“本P”、原访问日、实读数量、全包声明，均只指原作者01a115a4-fd1f-7822-9ec7-bed4fe7859a0，不是返修P的新访问或全量阅读。只有载荷new及rework.md里的新选择属于01a11652-5c23-7d73-b7ff-16949dd04e99。这里没有将整包改署给返修P。

原P/C/A一律留原锁，不以本地合成件替换历史。两项相邻功法接口提案只在精确载荷及可读差分中呈现，不产生445项合成件、不改邻包C。

准据顺序：本次八组取舍与精确载荷 → 本地合成阅览 → 原P未变文字及旧C适用意见；所有新文字仍需新独立C、适格A，整包其余采用状态没有改变。正式中文新形或源修复如安装，受影响英语须重新绑定真实字节。
''',encoding='utf-8')
print(json.dumps({'title_suffixes':len(rows),'pdf_text_pages':5,'pdf_visual_pages':[44,46],'new_online_accesses':0}))
