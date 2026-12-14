"""Simple text PDF of a transcript, with its [mm:ss] time markers in bold.

Usage: python transcript_pdf.py transcript.txt transcript.pdf
"""
import html, re, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", F + "DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("DVB", F + "DejaVuSans-Bold.ttf"))
addMapping("DV", 0, 0, "DV"); addMapping("DV", 1, 0, "DVB")
src, dst = sys.argv[1:3]
lines = open(src, encoding="utf-8").read().splitlines()
body = ParagraphStyle("b", fontName="DV", fontSize=10.5, leading=15, spaceAfter=6)
meta = ParagraphStyle("m", parent=body, fontSize=9.5, leading=13, spaceAfter=1, textColor="#444444")
h = ParagraphStyle("h", fontName="DVB", fontSize=16, leading=20, spaceAfter=10)
title = lines[0].split(" : ", 1)[1]
story = [Paragraph(html.escape(title), h)]
i = 1
while i < len(lines) and lines[i].strip():
    story.append(Paragraph(html.escape(lines[i]), meta)); i += 1
story.append(Spacer(1, 10))
for l in lines[i:]:
    if not l.strip():
        continue
    m = re.match(r"(\[[\d:]+\])\s*(.*)", l)
    story.append(Paragraph(f"<b>{m.group(1)}</b> {html.escape(m.group(2))}" if m else html.escape(l), body))


def foot(c, d):
    c.setFont("DV", 8); c.drawCentredString(A4[0] / 2, 1.2 * cm, f"{title} — page {d.page}")


SimpleDocTemplate(dst, pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm, topMargin=2 * cm,
                  bottomMargin=2 * cm, title=title).build(story, onFirstPage=foot, onLaterPages=foot)
