"""Render glyph-only proofs with FreeType; no fallback fonts."""
from pathlib import Path

from draw import WEIGHTS
from raster import Canvas, ProofFont

ROOT = Path(__file__).resolve().parents[1]
PAPER = '#faf8f2'
INK = '#172426'


def proof_font(style, size):
    return ProofFont(ROOT / f'fonts/ConfiniumMono-{style}.ttf', size)


def main(out=ROOT / 'specimen'):
    out.mkdir(exist_ok=True)
    image = Canvas(1500, 690, PAPER)
    for row, style in enumerate(['Thin', 'Book', 'Bold']):
        image.text(110, 180 + row * 220, 'HO0Qgyces', proof_font(style, 200), INK)
    image.save(out / 'overview.png')
    for style in WEIGHTS.values():
        image = Canvas(1600, 1000, PAPER)
        y = 55
        for size in [14, 18, 32, 96, 180]:
            font = proof_font(style, size)
            lines = ['O0O0 00OO OQ0Q', 'gygy cyc egg', 'ce s es cec ses'] if size < 180 else ['HO0Qgyces']
            for text in lines:
                image.text(40, y, text, font, INK)
                y += round(size * 1.127) + 18
            y += 20
        image.save(out / f'{style}.png')
    print('Rendered overview and seven size proofs using only Confinium Mono.')


if __name__ == '__main__':
    main()
