"""Render the site's favicon and Open Graph banner from our own outlines."""
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

from raster import Canvas, ProofFont
from variable_repertoire import BINARY, GRID

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
PAPER = '#1a1b26'
INK = '#c0caf5'
ACCENT = '#7aa2f7'


def favicon():
    with TTFont(GRID) as font:
        glyphs = font.getGlyphSet()
        pen = SVGPathPen(glyphs)
        glyphs[font.getBestCmap()[ord('C')]].draw(pen)
    (ASSETS / 'favicon.svg').write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="13" fill="{PAPER}"/>
  <path d="{pen.getCommands()}" transform="translate(10 54) scale(.055 -.055)" fill="{INK}"/>
</svg>
''', encoding='utf-8')


def banner(path=ASSETS / 'social-banner.png'):
    image = Canvas(1200, 630, PAPER)
    image.rectangle(48, 48, 1151, 581, '#555e80')
    image.rectangle(49, 49, 1150, 580, '#1f2335')
    for x in range(76, 1151, 32):
        image.rectangle(x, 49, x, 580, '#292e42')
    for y in range(64, 581, 32):
        image.rectangle(49, y, 1150, y, '#292e42')
    image.rectangle(76, 146, 198, 148, ACCENT)

    bold = ProofFont(GRID, 88)
    mono = ProofFont(BINARY, 88, variations=(300,))
    info = ProofFont(BINARY, 28)
    title = 'Confinium '
    image.text(76, 338, title, bold, INK)
    image.text(76 + bold.text_width(title), 338, 'Mono', mono, ACCENT)
    image.text(76, 412, 'An original geometric monospace.', info, INK)
    image.text(76, 520, 'VARIABLE WEIGHTS   /   800-UNIT CELL', info, ACCENT)
    image.save(path)


if __name__ == '__main__':
    favicon()
    banner()
