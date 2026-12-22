"""Rasterize proof text from local font files and write PNGs without an image decoder."""
from freetype import Face, FT_LOAD_DEFAULT, FT_LOAD_RENDER, FT_PIXEL_MODE_GRAY
import png


def _rgb(color):
    return bytes.fromhex(color.removeprefix('#'))


class ProofFont:
    def __init__(self, path, size, *, variations=()):
        self.face = Face(str(path))
        if variations:
            self.face.set_var_design_coords(variations)
        self.face.set_pixel_sizes(0, size)

    def _load(self, char, flags):
        index = self.face.get_char_index(char)
        if not index:
            raise ValueError(f'Font has no glyph for {char!r}')
        self.face.load_glyph(index, flags)
        return self.face.glyph

    def glyphs(self, text):
        """Yield bitmaps at their baseline-relative positions for simple LTR specimens."""
        x = 0
        for char in text:
            glyph = self._load(char, FT_LOAD_RENDER)
            yield round(x / 65536) + glyph.bitmap_left, -glyph.bitmap_top, glyph.bitmap
            x += glyph.linearHoriAdvance

    def text_width(self, text):
        width = sum(self._load(char, FT_LOAD_DEFAULT).linearHoriAdvance for char in text)
        return round(width / 65536)


class Canvas:
    def __init__(self, width, height, background=None):
        self.width, self.height = width, height
        self.channels = 1 if background is None else 3
        fill = b'\x00' if background is None else _rgb(background)
        self.rows = [bytearray(fill * width) for _ in range(height)]

    def pixel(self, x, y):
        """Read a grayscale sample for raster regression tests."""
        return self.rows[y][x]

    def ink(self):
        return sum(map(sum, self.rows))

    def rectangle(self, x0, y0, x1, y1, color):
        """Fill an inclusive RGB rectangle inside the canvas."""
        span = _rgb(color) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            self.rows[y][3 * x0:3 * (x1 + 1)] = span

    def text(self, x, baseline, text, font, color=None):
        fill = b'\xff' if color is None else _rgb(color)
        if len(fill) != self.channels:
            raise ValueError('Text color must match the canvas mode')
        for dx, dy, bitmap in font.glyphs(text):
            if not bitmap.width or not bitmap.rows:
                continue
            if bitmap.pixel_mode != FT_PIXEL_MODE_GRAY or bitmap.pitch < bitmap.width:
                raise ValueError('Expected a top-down FreeType grayscale bitmap')
            left, top = x + dx, baseline + dy
            mask = bytes(bitmap.buffer)
            for y in range(max(0, top), min(self.height, top + bitmap.rows)):
                row = self.rows[y]
                start = (y - top) * bitmap.pitch
                for tx in range(max(0, left), min(self.width, left + bitmap.width)):
                    alpha = mask[start + tx - left]
                    if not alpha:
                        continue
                    i = tx * self.channels
                    if alpha == 255:
                        row[i:i + self.channels] = fill
                    else:
                        for c, value in enumerate(fill):
                            row[i + c] = (value * alpha + row[i + c] * (255 - alpha) + 127) // 255

    def save(self, path):
        with path.open('wb') as stream:
            png.Writer(self.width, self.height, greyscale=self.channels == 1).write(stream, self.rows)
