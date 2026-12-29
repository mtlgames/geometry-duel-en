"""Redraw the Japanese text stored as pixels (docs/re/graphics.md), one function per row of that survey.

    python -X utf8 tools/gfx.py               work/gfx/out/<row>.png (English) and work/gfx/jp/<row>.png
    python -X utf8 tools/gfx.py disc OUT      the original disc with only these redraws, for emulator shots

The concept-art notes (GFX-13) are in genga.py. apply(tree) puts both into an unpacked disc. Sizes, palettes and headers never change. Only fonts in fonts/ are used.
"""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import build
import check_rom
import genga
import tim

ROOT = build.ROOT
FONTS = ROOT / "fonts"
ADV = 0x800C6690
BACK2_FAT = 0x800E2008
STIM_FAT = 0x800E1DF4


# --- drawing helpers. A canvas is a float RGB array; rectangles are x, y, w, h ---

def mask(size, text, font, px, at, track=0, xscale=1.0, smooth=True):
    """Coverage 0..1 of text whose box starts at `at`."""
    f = ImageFont.truetype(str(FONTS / font), px)
    wide = Image.new("L", (int(size[0] / xscale) + 8, size[1]))
    d = ImageDraw.Draw(wide)
    d.fontmode = "L" if smooth else "1"
    x = 0
    for ch in text:
        d.text((x, at[1]), ch, fill=255, font=f)
        x += f.getlength(ch) + track
    if xscale != 1:
        wide = wide.resize((int(wide.width * xscale), size[1]), Image.LANCZOS)
    out = Image.new("L", size)
    out.paste(wide, (at[0], 0))
    return np.asarray(out, float) / 255


def text_width(text, font, px, track=0, xscale=1.0):
    f = ImageFont.truetype(str(FONTS / font), px)
    return (sum(f.getlength(c) for c in text) + track * (len(text) - 1)) * xscale


def blend(img, cover, colour):
    img[:] = img * (1 - cover[..., None]) + np.array(colour, float) * cover[..., None]


def blur(cover, radius):
    im = Image.fromarray((np.clip(cover, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(im, float) / 255


def shift(cover, dx, dy):
    return np.roll(np.roll(cover, dy, 0), dx, 1)


def streak_fill(img, rect, left=None, right=None, grain=True):
    """Rebuild a brushed or evenly shaded strip row by row, from one clean column range to another. Either (start,
    stop) may be left out: the strip then keeps the other one's colour."""
    x, y, w, h = rect
    ends = [img[y:y+h, slice(*(r or left or right))] for r in (left, right)]
    a, b = (e.mean(1, keepdims=True) for e in ends)
    steps = np.linspace(0, 1, w)[None, :, None]
    fill = a * (1 - steps) + b * steps
    if grain:
        noise = np.concatenate([ends[0] - a, ends[1] - b], 1)
        pick = np.random.default_rng(x * 1000 + y).integers(0, noise.shape[1], (h, w))
        fill = fill + noise[np.arange(h)[:, None], pick]
    img[y:y+h, x:x+w] = fill


def nearest(img, colours):
    """Palette index of the closest colour per pixel."""
    flat = np.clip(img, 0, 255).reshape(-1, 1, 3)
    pal = np.asarray(colours, float)[None]
    out = np.concatenate([((part - pal) ** 2).sum(-1).argmin(1) for part in np.array_split(flat, 64)])
    return out.reshape(img.shape[:2])


def commit(t, img, rects):
    """Write the canvas back, inside the rectangles only. The semi-transparency bit of a pixel is kept."""
    if t.bpp == 16:
        c = np.clip(np.round(img), 0, 255).astype(np.uint16) >> 3
        new = c[..., 0] | c[..., 1] << 5 | c[..., 2] << 10 | t.px & 0x8000
        new = np.where((new & 0x7FFF == 0) & (t.px != 0), new | 1, new)  # raw 0 is transparent
    else:
        new = nearest(img, tim.rgb(t.cluts[0]))
    for x, y, w, h in rects:
        t.px[y:y+h, x:x+w] = new[y:y+h, x:x+w]


def canvas(t):
    return np.asarray(t.image(), float).copy()


# --- one function per survey row: each edits a Tim and returns the rectangles it may change ---

def title(left, right):
    """GFX-01: drop the katakana under the English logo; the grid behind it is the mirrored upper half."""
    img = np.concatenate([canvas(left), canvas(right)], 1)
    rects = [(80, 121, 164, 32)]
    axis = 186  # the blue diamond spans y 23..163
    source = img.copy()
    for row in range(129, 153):
        img[row, 80:244] = source[axis - row, 80:244]
    # Above that the mirror shows the logo's glow. Only the last kana's tail reaches so high: take the left side.
    for row in range(121, 126):
        img[row, 224:244] = source[row, 320-224:320-244:-1]
    # Between them, carry the crossing grid lines (5 across, 3 down) from the clean row above to the one below.
    cols = np.arange(80, 244)
    for row in range(126, 129):
        up, down = round((row - 125) * 5 / 3), round((129 - row) * 5 / 3)
        img[row, cols] = np.maximum(np.minimum(img[125, cols - up], img[129, cols + down]),
                                    np.minimum(img[125, cols + up], img[129, cols - down]))
    commit(left, img[:, :256], [(80, 121, 164, 32)])
    return rects


WALL = 102  # wallpaper period in pixels
LEGEND = [("Enter", 84), ("Delete", 107), ("Done", 130)]


def legend(t, paper=None):
    """GFX-02/03/04: the button legend beside the name-entry keyboard."""
    img, rects = canvas(t), []
    clear = t.px[0, 0] if len(np.unique(t.px)) < 60 else None
    source = img.copy() if paper is None else paper
    at = WALL if paper is None else 0
    for text, y in LEGEND:
        rect = (291, y, 26, 14)
        x, _, w, h = rect
        if clear is not None:
            img[y:y+h, x:x+w] = 0
        else:  # the G O S wallpaper repeats every 102 px
            img[y:y+h, x:x+w] = source[y:y+h, x-at:x-at+w]
        m = mask((t.w, t.h), text, "LiberationSansNarrow-Bold.ttf", 11, (x, y + 1), xscale=min(1, 26 / text_width(
            text, "LiberationSansNarrow-Bold.ttf", 11)))
        if clear is None:
            blend(img, shift(m, 1, 1) * .8, (8, 12, 20))
        blend(img, np.clip(m * 1.25, 0, 1), (232, 236, 236))
        rects.append(rect)
    commit(t, img, rects)
    if clear is not None:
        for x, y, w, h in rects:
            part = t.px[y:y+h, x:x+w]
            part[img[y:y+h, x:x+w].sum(-1) < 90] = clear
    return rects


def icon(t):
    """GFX-07: the sixth battle icon still shows 運 (fate); give it the F the game drew for the fifth."""
    x = 80 + 12 * 4
    t.px[32:56, x+12:x+24] = t.px[32:56, x:x+12]
    return [(x + 12, 32, 12, 24)]


def deck_icons(t, letters):
    """GFX-05/06: 攻 防 機 機 回 運 as the same letters, in this sheet's own colours."""
    ink = nearest(np.full((1, 1, 3), 255.0), tim.rgb(t.cluts[0]))[0, 0]
    rects = []
    for i, letter in enumerate("ADSSRF"):
        for row in (0, 1):
            x, y = 80 + 12 * i, 32 + 12 * row
            cell = t.px[y+1:y+11, x+1:x+11]
            tones = np.bincount(cell[cell != ink])
            paper = tones.argmax()
            cell[:] = paper
            cell[letters[letter]] = ink
            rects.append((x + 1, y + 1, 10, 10))
    return rects


def letter_masks(battle):
    """White pixels of the battle icons A D S R F, 10 x 10 each."""
    shot = canvas(battle)
    return {c: shot[33:43, 81+12*i:91+12*i].min(-1) > 200 for i, c in enumerate("ADSRF")}


PHASES = [("MOTION PHASE", 80), ("ATTACK PHASE", 112), ("DEFENSE PHASE", 128),
          ("ATTACK PHASE", 184), ("DEFENSE PHASE", 204), ("MOTION PHASE", 224)]


def phases(t):
    """GFX-08: the turn banners, typed out 16 px at a time over the whole 160 px of a row. The round badges beside the
    life bars show the first 16 px of rows 112 (attack) and 128 (defence), so a row's initial stands in that cell
    alone."""
    rects, font, px = [], "RussoOne-Regular.ttf", 19
    for text, y in PHASES:
        tall = 16 + (y >= 184)  # the lower rows have one more line of shadow
        ink = np.zeros((t.h, t.w), bool)
        for part, left, room in ((text[0], 8, 15), (text[1:], 24, 142)):
            scale = min(1, room / text_width(part, font, px, track=1))
            m = mask((t.w, t.h), part, font, px, (30, y - 5), smooth=False, track=1, xscale=scale) > .45
            cols = np.where(m.any(0))[0]
            wide = cols[-1] - cols[0] + 1
            assert wide <= room, (part, wide, room)
            ink |= shift(m, left + ((room - wide) // 2 if left == 8 else 0) - cols[0], 0)
        ink[:y] = ink[y+15:] = False
        shade = shift(ink, 1, 1) & ~ink
        t.px[y:y+tall, 8:168] = 0
        t.px[shade] = 12
        t.px[ink] = 11
        rects.append((8, y, 160, tall))
    return rects


def gallery(t):
    """GFX-09: button legend of the GM gallery."""
    img = canvas(t)
    rects = [(221, 180, 63, 15), (171, 195, 25, 16), (220, 208, 88, 18)]
    for r, a, b in zip(rects, ((194, 204), (160, 170), (194, 204)), ((286, 300), (209, 214), (309, 318))):
        streak_fill(img, r, a, b)
    size, font = (t.w, t.h), "LiberationSans-Bold.ttf"
    for text, x, y in (("Status", 223, 181), ("Art", 175, 195), ("Exit Gallery", 223, 209)):
        m = mask(size, text, font, 13, (x, y))
        blend(img, blur(shift(m, 1, 2), 1) * .75, (30, 44, 44))
        blend(img, np.clip(m * 1.2, 0, 1), (255, 255, 255))
    commit(t, img, rects)
    return rects


def slide_memory(t):
    """GFX-10: tutorial slide, the glowing word over the deck."""
    img = canvas(t)
    rect = (130, 17, 44, 20)
    x, y, w, h = rect
    # The bar is a vertical gradient: its clean first columns give every row.
    img[y:y+h, x:x+w] = img[y:y+h, 130:132].mean(1, keepdims=True)
    font, px = "LiberationSans-BoldItalic.ttf", 15
    scale = 33 / text_width("DECK", font, px)
    m = mask((t.w, t.h), "DECK", font, px, (136, 18), xscale=scale)
    blend(img, np.clip(blur(m, 2.2) * 2.2, 0, .95), (24, 228, 236))
    blend(img, np.clip(m * 1.2, 0, 1), (232, 255, 240))
    commit(t, img, [rect])
    return [rect]


def slide_flow(t):
    """GFX-11: tutorial slide, the order of the three phases."""
    img = canvas(t)
    rects = [(86, 36, 110, 16), (60, 76, 158, 16), (72, 116, 136, 16), (250, 60, 66, 18)]
    font = "LiberationSans-BoldItalic.ttf"
    for (text, middle, y), r in zip((("Main Phase", 138, 36), ("Intercept Phase", 138, 76), ("Motion Phase", 138, 116),
                                     ("Switch sides", 284, 61)), rects):
        strip = {60: (None, (218, 221)), 250: (None, (316, 320)), 72: ((66, 71), (209, 214)), 86: ((80, 85), (197, 210))}
        streak_fill(img, r, *strip[r[0]], grain=r[0] == 250)
        px = 11 if r[0] == 250 else 14
        scale = min(1, 60 / text_width(text, font, px)) if r[0] == 250 else 1
        m = mask((t.w, t.h), text, font, px, (round(middle - text_width(text, font, px, xscale=scale) / 2), y), xscale=scale)
        blend(img, blur(shift(m, 1, 1), .7) * .8, (40, 40, 48))
        blend(img, np.clip(m * 1.2, 0, 1), (255, 255, 255))
    commit(t, img, rects)
    return rects


GAME_FONT = {}


def pixel_text(size, text, at):
    """The patch's own 5 x 7 letters, as the dialogue draws them."""
    if not GAME_FONT:
        for line in (ROOT / "tools/latin.txt").read_text("ascii").splitlines():
            if not line.startswith("##"):
                label, bits = line.split()
                GAME_FONT[label] = bytes.fromhex(bits)
        GAME_FONT[" "] = bytes(7)
    m = np.zeros((size[1], size[0]))
    for i, ch in enumerate(text):
        for y, bits in enumerate(GAME_FONT[ch]):
            for x in range(5):
                if bits & 16 >> x:
                    m[at[1] + y, at[0] + 6 * i + x] = 1
    return m


def slide_status(t):
    """GFX-12: tutorial slide, the status window mock-up."""
    img, size = canvas(t), (t.w, t.h)
    rects = [(66, 57, 82, 12), (172, 99, 38, 12), (28, 136, 188, 26), (235, 134, 70, 47)]
    for r in rects[:3]:
        streak_fill(img, r, None, (r[0] + r[2], r[0] + r[2] + 3), grain=False)
    for text, x, y in (("Assault Craft", 67, 59), ("Usable", 173, 101), ("Attack", 29, 138),
                       ("Attacks 1 enemy for 1 damage.", 29, 151)):
        m = pixel_text(size, text, (x, y))
        blend(img, np.clip(blur(m, 1.2) * .9, 0, .5), (150, 110, 130))
        blend(img, m, (255, 236, 214))
    x, y, w, h = rects[3]
    img[y+1:y+h-1, x+1:x+w-2] = (74, 33, 0)
    for i, text in enumerate(("R Repair", "A Attack", "D Defend", "F Fate", "S Special")):
        m = pixel_text(size, text, (x + 6, y + 2 + 9 * i))
        blend(img, np.clip(blur(m, 1) * .8, 0, .45), (170, 110, 30))
        blend(img, m, (255, 222, 140))
    boxes = [(26, 118, "R"), (39, 118, "A"), (86, 118, "F")]
    boxes += [(237 + 13 * i, 117, c) for i, c in enumerate("RADFS")]
    for bx, by, letter in boxes:
        cell = (bx + 1, by + 1, 10, 10)
        rects.append(cell)
        x, y, w, h = cell
        paper = np.median(img[y:y+h, x:x+w].reshape(-1, 3)[img[y:y+h, x:x+w].reshape(-1, 3).min(-1) < 150], 0)
        img[y:y+h, x:x+w] = paper
        img[y:y+h, x:x+w][SLIDE_LETTERS[letter]] = (248, 248, 248)
    commit(t, img, rects)
    return rects


SLIDE_LETTERS = {}


# --- files ---

def fat(tree, table):
    """{name: (offset, size)} of a VDF directory in ADV.BIN."""
    d, pos, out = (tree / "BIN/ADV.BIN").read_bytes(), table - ADV, {}
    while d[pos + 8]:
        name = d[pos+8:pos+24].split(b"\0")[0].decode()
        out[name] = int.from_bytes(d[pos:pos+4], "little") * 2048, int.from_bytes(d[pos+4:pos+8], "little")
        pos += 24
    return out


def apply(tree, log=None):
    """Every redraw, into an unpacked disc."""
    redraw(tree, log=log)
    genga.apply(tree, log)


def redraw(tree, report=None, log=None):
    """GFX-01..12. report(row, before, after, rects, file, tim) sees each image."""
    tree = Path(tree)
    files = {}

    def tims(path):
        if path not in files:
            files[path] = bytearray((tree / path).read_bytes())
        return tim.read_all(files[path])

    def saved(row, t, before, rects):
        path = next(p for p, d in files.items() if d is t.data)
        was = bytes(t.data[t.pos:t.end])
        t.save()
        if log is not None:
            log.changes(path, was, bytes(t.data[t.pos:t.end]), row, t.pos)
        if report:
            report(row, before, t.image(), rects, path, t)

    def one(row, t, draw, *args):
        before = t.image()
        saved(row, t, before, draw(t, *args))

    battle = tims("DATA/TIMA/F_TIMAL3.TIM")[0]
    letters = letter_masks(battle)
    SLIDE_LETTERS.update(letters)

    logo = tims("CHIM/TITLE.DAT")
    before = logo[4].image()
    saved("GFX-01_title", logo[4], before, title(logo[4], logo[5]))
    wallpaper = tims("ADV/BGMAIN.TIM")[0]
    plain = canvas(wallpaper)
    for _, y in LEGEND:
        plain[y:y+14, 291:317] = plain[y:y+14, 291-WALL:317-WALL]
    one("GFX-02_name_entry", wallpaper, legend)
    one("GFX-03_navi_entry", tims("ADV/BGMAIN2.TIM")[0], legend, plain)  # her shoulder covers the other copy
    one("GFX-04_deck_name", tims("CHIM/MNAME.TIM")[0], legend)
    one("GFX-05_deck_icons", tims("CHIM/KIOKU.DAT")[16], deck_icons, letters)
    one("GFX-06_trade_icons", tims("CHIM/TRADE.DAT")[16], deck_icons, letters)
    one("GFX-07_battle_icons", battle, icon)
    one("GFX-07_gallery_icons", tims("DATA/TIMA/ICON.TIM")[0], icon)
    one("GFX-08_phases", tims("DATA/TIMA/F_TIMAL1.TIM")[3], phases)
    one("GFX-09_gallery", tims("GALLERY/GLYBG.TIM")[0], gallery)

    for table, path, rows in ((STIM_FAT, "ADV/STIM.VDF", (("BGMAIN.TIM", "GFX-02_name_entry_copy", legend),)),
                              (BACK2_FAT, "ADV/BACK2.VDF", (("B_54.TIM", "GFX-10_memory", slide_memory),
                                                            ("B_55.TIM", "GFX-11_flow", slide_flow),
                                                            ("B_72.TIM", "GFX-12_status", slide_status)))):
        directory = fat(tree, table)
        files[path] = bytearray((tree / path).read_bytes())
        for name, row, draw in rows:
            one(row, tim.Tim(files[path], directory[name][0]), draw)
    for path, data in files.items():
        if len(data) != (tree / path).stat().st_size:
            raise ValueError(f"{path} changed size")
        (tree / path).write_bytes(data)


def export(tree):
    bad = []
    for d in ("work/gfx/out", "work/gfx/jp"):
        (ROOT / d).mkdir(parents=True, exist_ok=True)

    def report(row, before, after, rects, *_):
        before.save(ROOT / f"work/gfx/jp/{row}.png")
        after.save(ROOT / f"work/gfx/out/{row}.png")
        a, b = np.asarray(before), np.asarray(after)
        diff = (a != b).any(-1)
        if not diff.any():
            bad.append(f"{row}: nothing redrawn")
        for x, y, w, h in rects:
            diff[y:y+h, x:x+w] = False
        if diff.any():
            bad.append(f"{row}: {diff.sum()} pixels changed outside the rectangles")

    redraw(tree, report)
    return bad


def main(argv):
    check_rom.check()
    with TemporaryDirectory(dir=ROOT / "work") as tmp:
        stage = Path(tmp)
        build.unpack(stage)
        if argv[:1] == ["disc"]:
            apply(stage / "tree")
            print(build.repack(stage, Path(argv[1])))
            return 0
        bad = export(stage / "tree")
    print("\n".join(bad) or "graphics ok")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
