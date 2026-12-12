"""The itch.io cover image of this game: metadata/itch_cover.png, 630x500, the size
itch.io recommends (it wants 315x250 at least, the same 1.26:1 shape). itch.io shows
it wherever it links to the project from elsewhere on the site.

The cart's box art (tools/make_boxart.py) laid out again for the wider picture, from
the same art: drawn at 158x125 in the game's own pixels, scaled up four times so every
pixel stays sharp, and a single output pixel trimmed off either side to make 630 wide.
No colour limit here: that is the CHGame menu's rule, not itch.io's.

    python tools/make_itch_cover.py            writes metadata/itch_cover.png

Needs Python 3 with Pillow, and the Impact font (Windows has it; elsewhere give it
with --font). Commit the PNG it writes: the release build does not run this."""
import argparse, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_boxart as art
from make_boxart import INK, keyed, skin, frame, outlined

ROOT = art.ROOT
W, H = 158, 125             # the picture in the game's pixels
SCALE = 4                   # 632x500, trimmed to 630x500, itch.io's recommended size
OUT = (630, 500)
MIN_SIZE = (315, 250)       # itch.io's smallest
FONT = art.IMPACT


class Cover:
    """the box art's Poster at the cover's size: a background, the sprites over it
    and the title over everything"""
    def __init__(self, bg):
        self.bg = Image.new("RGB", (W, H), bg)
        self.d = ImageDraw.Draw(self.bg)
        self.sprites = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        self.d_sprites = ImageDraw.Draw(self.sprites)
        self.top = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def rays(self, cx, cy, c1, c2, n=16):
        self.d.rectangle((0, 0, W - 1, H - 1), fill=c1)
        for i in range(0, n, 2):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            self.d.polygon([(cx, cy), (cx + 400 * math.cos(a0), cy + 400 * math.sin(a0)),
                            (cx + 400 * math.cos(a1), cy + 400 * math.sin(a1))], fill=c2)

    def sprite(self, im, x, y, scale=1, outline=None):
        im = outlined(im, outline, scale) if outline else im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        self.sprites.alpha_composite(im, (int(x), int(y)))

    def title(self, text, y, fill_top, fill_bottom, outline, shadow=None, width=150, max_size=40, x=None,
              bottom=None):
        """the title as on the box art, as wide as width at most and, given bottom,
        ending above that row; returns the row below it"""
        size = max_size
        while True:
            f = ImageFont.truetype(FONT, size)
            l, t, r, b = f.getbbox(text)
            low = y + (b - t) + 6 + (2 if shadow else 0)
            if (r - l <= width and (bottom is None or low <= bottom)) or size <= 8:
                break
            size -= 1
        w, h = r - l, b - t
        m = Image.new("L", (w + 8, h + 8), 0)
        dm = ImageDraw.Draw(m)
        dm.fontmode = "1"
        dm.text((4 - l, 4 - t), text, font=f, fill=255)
        x0 = (W - m.width) // 2 if x is None else x
        ring = m.filter(ImageFilter.MaxFilter(5))           # a 2-pixel outline
        if shadow:
            self.top.paste(Image.new("RGBA", m.size, shadow + (255,)), (x0 + 2, y + 2), ring)
        self.top.paste(Image.new("RGBA", m.size, outline + (255,)), (x0, y), ring)
        fill = Image.new("RGBA", m.size, fill_top + (255,))
        ImageDraw.Draw(fill).rectangle((0, 4 + h * 55 // 100, m.width, m.height), fill=fill_bottom + (255,))
        self.top.paste(fill, (x0, y), m)
        return y + h + 6 + (2 if shadow else 0)

    def render(self):
        im = self.bg.convert("RGBA")
        im.alpha_composite(self.sprites)
        im.alpha_composite(self.top)
        im = im.convert("RGB").resize((W * SCALE, H * SCALE), Image.NEAREST)
        dx, dy = (im.width - OUT[0]) // 2, (im.height - OUT[1]) // 2
        return im.crop((dx, dy, dx + OUT[0], dy + OUT[1]))


# ---------------------------------------------------------------- the picture

def cover():
    """the box art's board in the middle, a few pegs taken beside it"""
    bg, bg2, board, board2 = (24, 40, 140), (36, 60, 180), (10, 16, 60), (70, 100, 220)
    red, red2, hl, blue = (220, 36, 48), (120, 10, 20), (255, 200, 200), (60, 170, 255)
    p = Cover(bg)
    p.rays(W // 2, 80, bg, bg2, 24)
    cell = 12
    ox, oy = (W - 7 * cell) // 2, 37

    def peg(x, y, col):
        p.d.ellipse((x, y, x + 9, y + 9), fill=red2 if col == red else (20, 80, 180))
        p.d.ellipse((x, y, x + 8, y + 8), fill=col)
        p.d.rectangle((x + 2, y + 2, x + 3, y + 3), fill=hl if col == red else (255, 255, 255))
    holes = [(r, c) for r in range(7) for c in range(7) if not ((r < 2 or r > 4) and (c < 2 or c > 4))]
    for r, c in holes:
        x, y = ox + c * cell, oy + r * cell
        p.d.rectangle((x - 2, y - 2, x + cell + 1, y + cell + 1), fill=board2)
    for r, c in holes:
        x, y = ox + c * cell, oy + r * cell
        p.d.rectangle((x - 1, y - 1, x + cell, y + cell), fill=board)
    for r, c in holes:
        x, y = ox + c * cell + 1, oy + r * cell + 1
        if (r, c) in ((3, 3), (2, 4), (4, 1)):
            p.d.ellipse((x + 2, y + 2, x + 7, y + 7), fill=bg)
            continue
        peg(x, y, blue if (r, c) == (3, 1) else red)
    # the pegs already jumped, set aside in two rows either side of the board
    for k in range(3):
        peg(10 + (k % 2) * 12, 70 + k * 12, red)
        peg(W - 20 - (k % 2) * 12, 70 + k * 12, red)
    p.title("RUBIDO", 2, (255, 255, 255), (150, 190, 255), INK, None, width=130, max_size=40, bottom=33)
    return p.render()


def main():
    global FONT
    ap = argparse.ArgumentParser(description="the itch.io cover image of this game")
    ap.add_argument("--font", default=FONT, help="Impact's TTF file (default %(default)s)")
    a = ap.parse_args()
    if not os.path.isfile(a.font):
        sys.exit("no font %s: give Impact's TTF file with --font" % a.font)
    FONT = a.font
    im = cover()
    if im.width < MIN_SIZE[0] or im.height < MIN_SIZE[1]:
        sys.exit("cover is %dx%d, itch.io wants %dx%d at least" % (im.size + MIN_SIZE))
    out = os.path.join(ROOT, "metadata", "itch_cover.png")
    im.save(out, optimize=True)
    print("%s: %dx%d" % (os.path.relpath(out, ROOT), im.width, im.height))


if __name__ == "__main__":
    main()
