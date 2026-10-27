from pathlib import Path
import json, hashlib, fitz
JOB=Path(__file__).resolve().parent
ROOT=Path('.')
BASE=ROOT/'build/cli-construction/m3-final-natural-producers-20261007-bp/job-01/n2-contact'
assert not (JOB/'handoff-locks.json').exists()
out=JOB/'pdf-check'; out.mkdir(exist_ok=True)
spec=[('E01','pregadio.pdf',[44,45,46,47,48],[44,46]),('E03','legge-zhuangzi.pdf',[30,73],[]),('E11','owen-high-tang.pdf',[24,25],[24])]
contacts=[]
for key,name,pages,visual in spec:
    p=BASE/name; b=p.read_bytes(); doc=fitz.open(p)
    texts=[]
    for n in pages:
        texts.append(f'{key} PDF page {n}\n'+doc[n-1].get_text())
        if n in visual: doc[n-1].get_pixmap(matrix=fitz.Matrix(1.25,1.25)).save(out/f'{key}-pdf{n}.png')
    (out/f'{key}-text.txt').write_text('\n\n'.join(texts),encoding='utf-8')
    contacts.append({'key':key,'source_path':p.relative_to(ROOT).as_posix(),'source_sha256':hashlib.sha256(b).hexdigest().upper(),'pdf_pages':pages,'images_generated':visual,'access_date':'2026-10-07','level':'local re-extraction from locked original P download; no new online access; reading is separately reported'})
(JOB/'external-contact.json').write_text(json.dumps(contacts,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(contacts,ensure_ascii=False))
