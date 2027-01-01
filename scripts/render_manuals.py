"""Render both manuals with ReportLab. Supply regular and bold Unicode TrueType fonts."""
import argparse
from pathlib import Path
import re

from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1] / 'docs/install'


def render(lang):
    text = (ROOT / f'INSTALL_{lang}.md').read_text(encoding='utf-8')
    front, *pages = text.split('\n## ')
    title, label = front.strip().split('\n\n')
    title = title.removeprefix('# ')
    output = ROOT / f'Fluid-Juicy-SF2-Installation-{lang}.pdf'
    c = Canvas(str(output), pagesize=(595, 842), invariant=True)
    c.setTitle('Fluid Juicy SF2 | ' + title)
    c.setAuthor('RobCZart82')

    def line(x, y, value, size=11, font='Body', color='#183340'):
        c.setFillColor(color)
        c.setFont(font, size)
        if x + pdfmetrics.stringWidth(value, font, size) > 560:
            raise ValueError(f'Line overflow on page {c.getPageNumber()}: {value}')
        c.drawString(x, y, value)

    def finish():
        c.setStrokeColor('#b2ceca')
        c.line(40, 48, 555, 48)
        line(40, 28, label, 9)
        line(520, 28, f'{c.getPageNumber()} / {len(pages)+1}', 9)
        c.showPage()

    c.setFillColor('#102b35')
    c.rect(0, 564, 595, 278, fill=1, stroke=0)
    line(40, 768, 'VST3   /   STANDALONE                                      1.0.0', 13, 'Bold', '#70ddc9')
    line(40, 677, 'Fluid Juicy SF2', 45, 'Bold', '#ffffff')
    line(42, 627, title, 23, 'Body', '#70ddc9')
    line(40, 498, 'Tartalom' if lang == 'HU' else 'Contents', 20, 'Bold')
    for index, page in enumerate(pages, 2):
        y = 535 - index * 44
        line(40, y, str(index).zfill(2), 13, 'Bold', '#00736d')
        line(80, y, page.splitlines()[0], 14)
    finish()

    for page in pages:
        heading, *body = page.strip().splitlines()
        c.setFillColor('#102b35')
        c.rect(0, 736, 595, 106, fill=1, stroke=0)
        line(40, 802, 'FLUID JUICY SF2    /    ' + lang, 11, 'Bold', '#70ddc9')
        line(40, 760, heading, 21, 'Bold', '#ffffff')
        y = 722
        for item in filter(None, body):
            image = re.fullmatch(r'!\[.*?\]\((images/\w+.png)\)', item)
            if image:
                y -= 300
                c.drawImage(str(ROOT / image[1]), 40, y, 515, 300, preserveAspectRatio=True)
                continue
            sub = item.startswith('### ')
            font, size = ('Bold', 13) if sub else ('Body', 10.5)
            y -= 12 if sub else 5
            for part in simpleSplit(item.removeprefix('### '), font, size, 514):
                y -= 17 if sub else 14
                line(40, y, part, size, font, '#00736d' if sub else '#183340')
        if y < 62:
            raise ValueError(f'Page overflow: {heading} ({y})')
        finish()
    c.save()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('regular')
    parser.add_argument('bold')
    args = parser.parse_args()
    for name, path in [('Body', args.regular), ('Bold', args.bold)]:
        pdfmetrics.registerFont(TTFont(name, path))
    for language in ('EN', 'HU'):
        render(language)
