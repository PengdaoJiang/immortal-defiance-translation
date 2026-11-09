"""No-fetch local document rendering of this exact M6 scoped HTML, not browser QA.

Only the four existing HTML <i> nodes become real italic glyphs. No CSS layout
fidelity or HTML engine/browser conformance is claimed. This derivative is solely
version-bound pixel/font evidence for the four-use literary P/C/A successor.
"""
import argparse
import hashlib
import html
import json
import pathlib
import platform
import re
import socket
import subprocess
import sys
import urllib.request
from html.parser import HTMLParser

import fitz
import reportlab
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

AREA = pathlib.Path(__file__).resolve().parent
REPO = AREA.parents[4]
sys.path.insert(0, str(REPO / 'scripts/optimized_translation'))
import mainline_bridge as bridge
import v04_presentation as carrier
from scripts.translation_presentation import render_review


def sha(raw): return hashlib.sha256(raw).hexdigest()
def row(path):
    raw = path.read_bytes()
    return {'path': path.relative_to(AREA).as_posix(), 'bytes': len(raw), 'sha256': sha(raw)}
def denied_fetch(*args, **kwargs): raise RuntimeError('External resources/network disabled for offline review rendering')
# No external fetch mechanism is used; these guards also fail any accidental URL
# or network use rather than silently making a remote request.
socket.create_connection = denied_fetch
socket.socket = denied_fetch
urllib.request.urlopen = denied_fetch


class ExactReviewParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.paragraphs = []
        self.current = None
        self.italic = None
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        assert tag in {'html','head','meta','title','style','body','h1','header','br','section','h2','p','i'}
        assert not any(key in attrs for key in ('src','href','srcset','onclick'))
        if tag == 'p':
            assert self.current is None and set(attrs) == {'class','data-target'} and attrs['class'] == 'target-text'
            self.current = {'target': attrs['data-target'], 'text':'', 'runs':[]}
        if tag == 'i':
            assert self.current is not None and self.italic is None and set(attrs) == {'data-start','data-end'}
            self.italic = {'start':int(attrs['data-start']), 'end':int(attrs['data-end']), 'text':''}
            assert len(self.current['text']) == self.italic['start']
    def handle_data(self, text):
        if self.current is not None:
            self.current['text'] += text
            if self.italic is not None: self.italic['text'] += text
    def handle_endtag(self, tag):
        if tag == 'i':
            assert len(self.current['text']) == self.italic['end']
            self.current['runs'].append(self.italic)
            self.italic = None
        if tag == 'p':
            assert self.italic is None
            self.paragraphs.append(self.current)
            self.current = None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--font-dir', required=True, type=pathlib.Path,
                        help='directory with the four DejaVu fonts recorded in the review')
    args = parser.parse_args()
    html_path = AREA / 'candidate-v1/review.html'
    plan_path = AREA / 'candidate-v1/candidate-plan.json'
    unit_path = AREA / 'candidate-v1/payloads/translation/en/units/SU-000216.json'
    raw = html_path.read_bytes(); plan_raw = plan_path.read_bytes(); unit_raw = unit_path.read_bytes()
    assert sha(plan_raw) == '9fd1484b6281a559c49f1bb00cce61bf7614ff45f443b78b267dedd4aef3df7f'
    plan = bridge.strict_json(plan_raw); unit = bridge.strict_json(unit_raw)
    assert sha(unit_raw) == plan['final_SU216']['sha256'] == 'e172e166994e3d759c3975a314105dd05a0d69e7dcc9776d339df2580085841b'
    assert raw == render_review(unit, carrier.TARGET_IDS, sha(unit_raw))
    assert sha(raw) == plan['review_html']['sha256'] == 'cd58ad5d6128938b2ff0e459c2de22f443fad3c59b3d2f00da5f3b044188d495'
    assert b'i{font-style:italic}' in raw
    for identity in plan['implementation_files']:
        assert sha((REPO / identity['path']).read_bytes()) == identity['sha256']
    parser = ExactReviewParser(); parser.feed(raw.decode('utf-8')); parser.close()
    assert [p['target'] for p in parser.paragraphs] == list(carrier.TARGET_IDS)
    for parsed, (index, _, expected) in zip(parser.paragraphs, carrier.USES):
        assert parsed['text'] == unit['segments'][index]['en']
        assert parsed['runs'] == [{'start':start,'end':end,'text':text} for start,end,text in expected]
    font_paths = {'ReviewSerif':'DejaVuSerif.ttf', 'ReviewSerifItalic':'DejaVuSerif-Italic.ttf', 'ReviewSans':'DejaVuSans.ttf', 'ReviewSansBold':'DejaVuSans-Bold.ttf'}
    for name,path in font_paths.items(): pdfmetrics.registerFont(TTFont(name,str(args.font_dir / path)))
    pdfmetrics.registerFontFamily('ReviewSerif',normal='ReviewSerif',italic='ReviewSerifItalic',bold='ReviewSerif',boldItalic='ReviewSerifItalic')
    out = AREA / 'offline-visual-v2'; out.mkdir(exist_ok=False)
    pdf = out / 'review.pdf'
    page_width,page_height = 595.275590551,841.88976378
    document = canvas.Canvas(str(pdf),pagesize=(page_width,page_height),invariant=1,pageCompression=1)
    document.setTitle('M6 V04 exact four-use local document review')
    document.setAuthor('Codex local deterministic technical renderer')
    x,width,y = 48,page_width-96,page_height-48
    document.setFont('ReviewSansBold',18);document.drawString(x,y,'M6 V04: four title uses');y-=28
    document.setFont('ReviewSans',9)
    for line in ['Offline PDF review of exact generated HTML. Not browser/CSS or master validation.', 'Carrier: segment-presentation/v1', 'Selected unit SHA256: '+sha(unit_raw), 'HTML SHA256: '+sha(raw)]:
        document.drawString(x,y,line);y-=13
    y-=20
    style=ParagraphStyle('ReviewTarget',fontName='ReviewSerif',fontSize=14,leading=23,alignment=TA_LEFT,spaceAfter=0)
    boxes=[]
    for parsed in parser.paragraphs:
        document.setFont('ReviewSansBold',11);document.drawString(x,y,parsed['target']);y-=22
        chunks=[];position=0
        for run in parsed['runs']:
            chunks.append(html.escape(parsed['text'][position:run['start']],quote=True))
            chunks.append('<font name="ReviewSerifItalic">'+html.escape(run['text'],quote=True)+'</font>')
            position=run['end']
        chunks.append(html.escape(parsed['text'][position:],quote=True))
        paragraph=Paragraph(''.join(chunks),style)
        _,height=paragraph.wrap(width,y-48)
        assert y-height>70, 'bounded review must fit one page without clipping'
        paragraph.drawOn(document,x,y-height)
        boxes.append({'target':parsed['target'],'bbox':[x,page_height-y,x+width,page_height-y+height]})
        y-=height+34
    document.setFont('ReviewSans',9)
    document.drawString(x,45,'Only the exact HTML italic title nodes use the embedded real italic font. External fetching disabled.')
    document.showPage();document.save()
    pdf_doc=fitz.open(pdf);assert len(pdf_doc)==1
    page=pdf_doc[0];verified=[]
    for parsed,box in zip(parser.paragraphs,boxes):
        rect=fitz.Rect(box['bbox']);rect.y0-=3;rect.y1+=3
        text=page.get_textbox(rect)
        assert ' '.join(text.split()) == ' '.join(parsed['text'].split()), (text,parsed['text'])
        actual=[]
        for block in page.get_text('rawdict',clip=rect)['blocks']:
            for line in block.get('lines',[]):
                for span in line['spans']:
                    for char in span['chars']:
                        if not char['c'].isspace(): actual.append((char['c'],'Italic' in span['font']))
        expected=[]
        for offset,char in enumerate(parsed['text']):
            if not char.isspace(): expected.append((char,any(run['start']<=offset<run['end'] for run in parsed['runs'])))
        assert actual==expected, 'PDF glyph/font boundaries differ from exact HTML title spans'
        verified.append({'target':parsed['target'],'complete_text_normalized_equal':True,'non_whitespace_glyphs_and_italic_boundaries_equal':True,'italic_runs':parsed['runs'],'bbox':box['bbox'],'extracted_text':text})
    pdf_doc.close()
    process=subprocess.run(['pdftoppm','-r','140','-png','-singlefile',str(pdf),str(out/'review')],capture_output=True,text=True,check=True)
    version=subprocess.run(['pdftoppm','-v'],capture_output=True,text=True,check=True)
    result={'format':'offline-exact-HTML-four-use-document-review/v1','browser_or_CSS_validation':False,'master_or_publication':False,'external_fetching':'disabled; strict known HTML subset and network guards','inputs':[row(html_path),row(plan_path),row(unit_path)],'renderer':row(pathlib.Path(__file__)),'versions':{'python':platform.python_version(),'reportlab':reportlab.Version,'pymupdf':fitz.VersionBind,'poppler':(version.stderr or version.stdout).strip()},'fonts':[{ 'path':path,'sha256':sha((args.font_dir / path).read_bytes())} for path in font_paths.values()],'outputs':[row(pdf),row(out/'review.png')],'verified_paragraphs':verified,'pixel_inspection':'pending actual image view','new_literary_approval':False,'C_P1_closed':False}
    (out/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({key:result[key] for key in ['inputs','outputs','versions','browser_or_CSS_validation','new_literary_approval']}))


if __name__=='__main__':main()
