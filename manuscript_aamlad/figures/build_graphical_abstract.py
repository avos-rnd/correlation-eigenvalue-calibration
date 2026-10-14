"""Build the compact, vector graphical abstract used in the AAMLAD paper."""

from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


HERE = Path(__file__).resolve().parent
FONT_DIR = Path('/usr/share/fonts/truetype/dejavu')
pdfmetrics.registerFont(TTFont('DVS', str(FONT_DIR / 'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('DVS-Bold', str(FONT_DIR / 'DejaVuSans-Bold.ttf')))

INK = '#172433'
MUTED = '#526174'
BLUE = '#1e5da8'
BLUE_PALE = '#eef5fc'
ORANGE = '#bd522c'
ORANGE_PALE = '#fff2eb'
BORDER = '#d4dce5'


def text(c, x, y, value, size=10, color=INK, bold=False):
    c.setFillColor(color)
    c.setFont('DVS-Bold' if bold else 'DVS', size)
    c.drawString(x, y, value)


def box(c, x, y, w, h, fill, stroke=BORDER, radius=9):
    c.setFillColor(fill)
    c.setStrokeColor(stroke)
    c.setLineWidth(0.8)
    c.roundRect(x, y, w, h, radius, fill=1, stroke=1)


def arrow(c, x, top, bottom, color=MUTED):
    c.setStrokeColor(color)
    c.setLineWidth(1.5)
    c.line(x, top, x, bottom + 5)
    p = c.beginPath()
    p.moveTo(x - 4, bottom + 9)
    p.lineTo(x, bottom + 3)
    p.lineTo(x + 4, bottom + 9)
    c.drawPath(p, stroke=1)


def rate_bar(c, x, y, proportion, fill):
    c.setFillColor('#d9e1e9')
    c.roundRect(x, y, 158, 10, 5, fill=1, stroke=0)
    c.setFillColor(fill)
    c.roundRect(x, y, max(4, 158 * proportion), 10, 5, fill=1, stroke=0)
    c.setStrokeColor(INK)
    c.setLineWidth(0.7)
    c.line(x + 158, y - 3, x + 158, y + 13)


def main():
    out = HERE / 'fig_graphical_abstract.pdf'
    c = canvas.Canvas(str(out), pagesize=(440, 246), pageCompression=1)
    c.setTitle('Calibrating a correlation PCA threshold')
    c.setFillColor('#ffffff')
    c.rect(0, 0, 440, 246, fill=1, stroke=0)

    text(c, 20, 225, 'Does the first PCA component exceed noise?', 13.3, bold=True)
    box(c, 20, 177, 400, 35, '#f2f5f8', '#f2f5f8')
    text(c, 33, 190, 'Data', 10, bold=True)
    text(c, 89, 190, '→', 13, MUTED)
    text(c, 114, 190, 'correlation matrix', 10, bold=True)
    text(c, 251, 190, '→', 13, MUTED)
    text(c, 278, 190, 'largest eigenvalue λ₁', 9.6, bold=True)

    arrow(c, 115, 177, 160, ORANGE)
    arrow(c, 325, 177, 160, BLUE)

    box(c, 20, 65, 195, 94, ORANGE_PALE, '#efc7b5')
    text(c, 31, 140, 'UNCHANGED COVARIANCE RULE', 9.6, ORANGE, True)
    text(c, 31, 121, 'Too strict on rank correlations', 9.8, INK)
    text(c, 31, 101, 'Observed: at most 0.165%', 9.8, ORANGE, True)
    rate_bar(c, 31, 84, 0.165, ORANGE)
    text(c, 31, 71, '0%', 9, MUTED)
    text(c, 163, 71, 'target 1%', 9, MUTED)

    box(c, 225, 65, 195, 94, BLUE_PALE, '#b7d3ee')
    text(c, 236, 140, 'CORRELATION-CALIBRATED RULE', 9.6, BLUE, True)
    text(c, 236, 121, 'n_eff = w (1 + 3.581 / K)', 10.3, INK, True)
    text(c, 236, 101, 'Median observed: about 1%', 9.8, BLUE, True)
    rate_bar(c, 236, 84, 1, BLUE)
    text(c, 236, 71, '0%', 9, MUTED)
    text(c, 368, 71, 'target 1%', 9, MUTED)

    box(c, 20, 11, 400, 41, INK, INK)
    text(c, 33, 34, 'A deterministic threshold for the tested null settings.', 10, '#ffffff', True)
    text(c, 33, 19, 'New margins or serial dependence still need a null check.', 9.3, '#dce8f5')
    c.showPage()
    c.save()
    print(out)


if __name__ == '__main__':
    main()
