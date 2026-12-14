"""Book layout (A5, play style "NAME. text", speakers page).

Usage: python book.py transcript.txt book.pdf
Inputs: voices.json and speakers.json in the current folder, $CONF, predictions.py in $LOCAL
"""
import html, json, os, re, sys
from reportlab.lib.pagesizes import A5
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

F = "/usr/share/fonts/truetype/dejavu/"
for n, f in [("S", "DejaVuSerif.ttf"), ("SB", "DejaVuSerif-Bold.ttf"), ("SI", "DejaVuSerif-Italic.ttf")]:
    pdfmetrics.registerFont(TTFont(n, F + f))
src, dst = sys.argv[1:3]
CONF = json.load(open(os.environ.get("CONF", "conf/speakers.json"), encoding="utf-8"))
head, body = open(src, encoding="utf-8").read().split("\n\n", 1)
meta = dict(l.split(" : ", 1) for l in head.splitlines())
text = " ".join(re.sub(r"^\[[\d:]+\]\s*", "", l) for l in body.splitlines() if l.strip())
# a "- " at the start of a turn marks a change of speaker in the subtitles
turns = [t.strip() for t in re.split(r"(?:^|\s)- (?=[A-Z\"'(])", text) if t.strip()]
assert len(turns) > 100 and sum(map(len, turns)) > 0.95 * len(text)

P = ParagraphStyle("p", fontName="S", fontSize=10, leading=14.5, alignment=TA_JUSTIFY, firstLineIndent=14)
T = ParagraphStyle("t", fontName="SB", fontSize=20, leading=26, alignment=TA_CENTER)
M = ParagraphStyle("m", fontName="SI", fontSize=10, leading=15, alignment=TA_CENTER)
title = meta["Title"].replace(" | ", " — ")
story = [Spacer(1, 4 * cm), Paragraph(html.escape(title), T), Spacer(1, 1 * cm),
         Paragraph(html.escape("Transcribed and edited by " + CONF["editor"]), M), PageBreak()]

V = json.load(open("voices.json", encoding="utf-8"))
assert len(V) == len(turns) and all(v["text"][:15] == t[:15] for v, t in zip(V, turns))
NAMES = {}
for k, (n, margin, duration) in json.load(open("speakers.json")).items():
    if (duration >= 2 and margin > 0.10) or margin > 0.15:
        NAMES[int(k)] = n
NAMES.update({int(k): v for k, v in CONF["anchors"].items()})
sys.path.insert(0, os.environ.get("LOCAL", "local"))
from predictions import CLEAR_VOICE
FULL = {n.split()[0]: n for n, _ in CONF["roles"]}
for i, n in CLEAR_VOICE.items():
    NAMES.setdefault(i, FULL[n])
# turns whose speaker is only guessed from context stay unnamed ("— Yeah.")

ROLES = CONF["roles"]
H = ParagraphStyle("h", parent=T, fontSize=14, leading=18, spaceAfter=12)
L = ParagraphStyle("l", parent=P, firstLineIndent=0, spaceAfter=4, alignment=0)
story += [Paragraph("Speakers", H)] + [Paragraph(f"<font name='SB'>{html.escape(n)}</font> — {html.escape(r)}", L) for n, r in ROLES]
story += [PageBreak()]


def speaker(i):
    return f"<font name='SB'>{html.escape(NAMES[i].upper())}.</font> " if i in NAMES else "— "


story += [Paragraph(speaker(i) + html.escape(t), P) for i, t in enumerate(turns)]


def page(c, d):
    if d.page == 1:
        return
    c.setFont("SI", 8); c.drawCentredString(A5[0] / 2, A5[1] - 1.2 * cm, title)
    c.setFont("S", 9); c.drawCentredString(A5[0] / 2, 1.1 * cm, str(d.page))


SimpleDocTemplate(dst, pagesize=A5, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.8 * cm,
                  bottomMargin=1.8 * cm, title=title, author=CONF["editor"]).build(story, onFirstPage=page, onLaterPages=page)
print(len(turns), "turns,", len(NAMES), "named")
