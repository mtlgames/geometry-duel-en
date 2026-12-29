"""The tutorial movie's Japanese, covered and rewritten over the decoded picture (CHIM/TUTO.STR, 320 x 240, 15 fps).

    python -X utf8 tools/fmv.py check               every rule below, on the real frames (decodes the movie once)
    python -X utf8 tools/fmv.py sheet OUT.png FRAME ..   original left, English right, for each frame

script/fmv/tutorial_captions.tsv: the burned-in captions and the filmed game screens, one row per label:
    name    unique; rows named "x:1", "x:2" are the same label in turn
    kind    caption (drawn by the editors), ui (part of the filmed screen), wipe (dark leftovers behind the phase chart:
            covered, no English)
    on off  first and last frame of the cover: every frame that shows any of the Japanese, fades included
    first last  frames of the English, inside on..off; two labels in the same place never show together
    cover   "x,y,w,h", several joined by ";"
    fill    colour of the cover
    hole    what the cover must leave alone: "x,y,w,h", or a ring "cx,cy,rx,ry,thickness"; joined by ";"; or "-"
    font    title, label, badge, narrow, small or ui (the patch's own 5 x 7 letters)
    ink     colour of the English; "a+b" gives the first word its own
    at      "x,y" of the top left corner, or "cX,Y" to centre on X
    key ref the colour of the Japanese and a frame that shows it fully, for the check
Covers go down first, then the English. paint() is the reference for the run-time version in STFROL.BIN.
"""
import csv
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
CAPTIONS = ROOT / "script/fmv/tutorial_captions.tsv"
STR = ROOT / "work/disc/tree/CHIM/TUTO.STR"
RAW = ROOT / "work/fmv/tuto.rgb"
W, H, FRAMES, FPS = 320, 240, 3525, 15
FONTS = {"title": ("LiberationSans-Bold.ttf", 17), "label": ("LiberationSans-Bold.ttf", 15),
         "badge": ("RussoOne-Regular.ttf", 14), "narrow": ("LiberationSansNarrow-Bold.ttf", 11),
         "small": ("LiberationSansNarrow-Bold.ttf", 9)}
KEYS = ("white", "red", "green", "blue", "orange", "cyan", "dark", "-")
# The button drawn beside each "Button" label: x, y, w, h
ICONS = {"x_button": (80, 146, 24, 24), "o_button1": (121, 131, 24, 24), "o_button2": (37, 112, 24, 24),
         "triangle_button": (121, 56, 24, 24)}


def rows():
    with open(CAPTIONS, encoding="utf8", newline="") as f:
        table = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    for r in table:
        assert None not in r and None not in r.values(), r
        for k in ("on", "off", "first", "last", "ref"):
            r[k] = int(r[k])
    return table


def shapes(text):
    return [] if text == "-" else [tuple(map(int, part.split(","))) for part in text.split(";")]


def rgb(text):
    return tuple(bytes.fromhex(text))


def hole(r):
    """Pixels the cover leaves alone."""
    out = np.zeros((H, W), bool)
    y, x = np.mgrid[:H, :W]
    for s in shapes(r["hole"]):
        if len(s) == 4:
            out[s[1]:s[1]+s[3], s[0]:s[0]+s[2]] = True
        else:
            cx, cy, rx, ry, t = s
            outer = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1
            inner = ((x - cx) / (rx - t)) ** 2 + ((y - cy) / (ry - t)) ** 2 < 1
            out |= outer & ~inner
    return out


def covered(r):
    out = np.zeros((H, W), bool)
    for x, y, w, h in shapes(r["cover"]):
        out[y:y+h, x:x+w] = True
    return out & ~hole(r)


@lru_cache(None)
def letters(font):
    return ImageFont.truetype(str(ROOT / "fonts" / FONTS[font][0]), FONTS[font][1])


def words(r):
    """[(text, x, y, colour)] of a row's English, one per colour run."""
    if r["kind"] == "wipe":
        return []
    colours, centred = r["ink"].split("+"), r["at"][0] == "c"
    left, top = map(int, r["at"].lstrip("c").split(","))
    size = (lambda t: 6 * len(t) - 1) if r["font"] == "ui" else letters(r["font"]).getlength
    pitch = 10 if r["font"] == "ui" else FONTS[r["font"]][1] + 4
    out = []
    for i, line in enumerate(r["en"].split("{br}")):
        x = left - size(line) / 2 if centred else left
        parts = [line] if len(colours) == 1 else [line.split(" ", 1)[0] + " ", line.split(" ", 1)[1]]
        for part, colour in zip(parts, colours):
            out.append((part, round(x), top + i * pitch, rgb(colour)))
            x += size(part) + (r["font"] == "ui")
    return out


@lru_cache(None)
def stencil(font, text, x, y):
    """Coverage 0..1 of a run of text on the whole frame."""
    if font == "ui":
        import gfx
        return gfx.pixel_text((W, H), text, (x, y))
    m = Image.new("L", (W, H))
    f = letters(font)
    ImageDraw.Draw(m).text((x, y + round(f.size * .74)), text, fill=255, font=f, anchor="ls")
    return np.asarray(m, float) / 255


def text_area(r):
    out = np.zeros((H, W), bool)
    for text, x, y, _ in words(r):
        out |= stencil(r["font"], text, x, y) > .2
    return out


def paint(frame, number, table):
    """The frame as the patched movie shows it."""
    img = np.asarray(frame, float).copy()
    for r in table:
        if r["on"] <= number <= r["off"]:
            img[covered(r)] = rgb(r["fill"])
    for r in table:
        if not r["first"] <= number <= r["last"]:
            continue
        for text, x, y, colour in words(r):
            m = stencil(r["font"], text, x, y)[..., None]
            if r["font"] == "title":
                import gfx
                glow = np.clip(gfx.blur(m[..., 0], 1.6) * 2, 0, .9)[..., None]
                img = img * (1 - glow) + np.array((16, 16, 200.)) * glow
            img = img * (1 - m) + np.array(colour, float) * m
    return img.astype(np.uint8)


# --- the original frames ---

def movie():
    """Every frame, decoded once into work/fmv/. The .STR on the disc tree is 2,336-byte sectors: ffmpeg wants 2,352."""
    if not RAW.exists() or RAW.stat().st_size != FRAMES * W * H * 3:
        RAW.parent.mkdir(parents=True, exist_ok=True)
        body = np.fromfile(STR, np.uint8).reshape(-1, 2336)
        full = np.zeros((len(body), 2352), np.uint8)
        full[:, 1:11], full[:, 15], full[:, 16:] = 255, 2, body
        wide = RAW.with_suffix(".str")
        full.tofile(wide)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "psxstr", "-i", str(wide), "-vf", f"fps={FPS}", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", str(RAW)], check=True, stdin=subprocess.DEVNULL)
    return np.memmap(RAW, np.uint8, "r").reshape(-1, H, W, 3)


def score(p, key):
    """How much a pixel looks like the ink of a label."""
    p = np.asarray(p, np.float32)
    r, g, b = p[..., 0], p[..., 1], p[..., 2]
    return {"white": lambda: p.min(-1), "red": lambda: r - np.maximum(g, b), "green": lambda: g - np.maximum(r, b),
            "blue": lambda: b - np.maximum(r, g), "orange": lambda: np.minimum(r - g, g - b) * 2,
            "cyan": lambda: np.minimum(g, b) - r * .5, "dark": lambda: 255 - p.max(-1)}[key]()


def seen(v, r, numbers):
    """Which of these frames show the row's Japanese: the ink pattern of its reference frame, even faintly."""
    x, y, w, h = bounds(r)
    keep = covered(r)[y:y+h, x:x+w]
    ref = score(v[r["ref"], y:y+h, x:x+w], r["key"])[keep]
    ref = ref - ref.mean()
    clip = score(v[numbers, y:y+h, x:x+w], r["key"])[:, keep]
    clip = clip - clip.mean(1, keepdims=True)
    amount = clip @ ref / (ref @ ref)
    match = amount * np.sqrt(ref @ ref) / np.maximum(np.sqrt((clip * clip).sum(1)), 1e-3)
    return (match > .6) & (amount > .12)


def bounds(r):
    ys, xs = np.where(covered(r))
    return xs.min(), ys.min(), xs.max() - xs.min() + 1, ys.max() - ys.min() + 1


def static_faults(table):
    """Rules that need no picture."""
    bad = []
    if len({r["name"] for r in table}) != len(table):
        bad.append("names repeat")
    for r in table:
        def say(text):
            bad.append(f"{r['name']}: {text}")
        if not 0 <= r["on"] <= r["first"] <= r["last"] <= r["off"] < FRAMES:
            say("frames out of order")
        if r["kind"] not in ("caption", "ui", "wipe") or r["key"] not in KEYS or r["font"] not in (*FONTS, "ui", "-"):
            say("unknown kind, key or font")
        for s in shapes(r["cover"]):
            if s[0] < 0 or s[1] < 0 or s[0] + s[2] > W or s[1] + s[3] > H:
                say("cover leaves the picture")
        if (r["kind"] == "wipe") != (r["en"] == "-"):
            say("only a wipe has no English")
        if any(not " " <= c <= "~" for c in r["en"]):
            say("English is plain ASCII")
        area = text_area(r) & ~hole(r)  # a letter may touch a ring it stands in
        if (area & ~covered(r)).any():
            ys, xs = np.where(area & ~covered(r))
            say(f"English outside its cover, x {xs.min()}..{xs.max()} y {ys.min()}..{ys.max()}")
    for i, a in enumerate(table):
        for b in table[i+1:]:
            if a["first"] <= b["last"] and b["first"] <= a["last"] and "wipe" not in (a["kind"], b["kind"]):
                ax, ay, aw, ah = bounds(a)
                bx, by, bw, bh = bounds(b)
                if ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah and (
                        (text_area(a) & covered(b)).any() or (text_area(b) & covered(a)).any()):
                    bad.append(f"{a['name']} and {b['name']}: both on screen in the same place, frames "
                               f"{max(a['first'], b['first'])}..{min(a['last'], b['last'])}")
    for a in table:
        if a["name"] in ICONS:
            x, y, w, h = ICONS[a["name"]]
            for b in table:
                if a["first"] <= b["off"] and b["on"] <= a["last"] and covered(b)[y:y+h, x:x+w].mean() > .1:
                    bad.append(f"{a['name']}: {b['name']} covers its button, frames "
                               f"{max(a['first'], b['on'])}..{min(a['last'], b['off'])}")
    return bad


def picture_faults(v, table):
    """Rules checked on the decoded movie: covers reach every glyph and last as long as the Japanese does."""
    groups = {}
    for r in table:
        groups.setdefault(r["name"].split(":")[0], []).append(r)

    def one(group):
        bad = []
        for r in group:
            if r["kind"] != "caption":  # the filmed screen is full of white detail: read `sheet` for those
                continue
            inside = covered(r)
            level = score(v[r["ref"]], r["key"])
            ink = level[inside][level[inside] > level[inside].max() * .5]
            near = np.zeros_like(inside)  # the 2 px around the cover
            near[2:-2, 2:-2] = np.any([np.roll(inside, (dy, dx), (0, 1))[2:-2, 2:-2]
                                       for dy in range(-2, 3) for dx in range(-2, 3)], 0)
            left = near & ~inside & ~hole(r) & (level > np.median(ink) * .7)
            if left.sum() > 2:
                ys, xs = np.where(left)
                bad.append(f"{r['name']}: ink outside the cover in frame {r['ref']}, x {xs.min()}..{xs.max()} "
                           f"y {ys.min()}..{ys.max()} ({left.sum()} px)")
        r = group[0]
        if r["key"] != "-":
            shown = np.zeros(FRAMES, bool)
            for g in group:
                shown[g["on"]:g["off"]+1] = True
            edge = np.zeros(FRAMES, bool)
            for g in group:
                edge[max(0, g["on"]-30):g["off"]+31] = True
            numbers = np.where((edge | (np.arange(FRAMES) % 6 == 0)) & ~shown)[0]
            late = numbers[seen(v, r, numbers)]
            if len(late):
                bad.append(f"{r['name']}: Japanese uncovered in frames {', '.join(map(str, late[:12]))} ({len(late)})")
            for g in group:
                middle = np.arange(g["first"], g["last"] + 1, 5)
                if len(group) == 1 and not seen(v, r, middle).mean() > .8:
                    bad.append(f"{g['name']}: English shows without its Japanese")
        return bad

    with ThreadPoolExecutor(8) as pool:
        return [line for part in pool.map(one, groups.values()) for line in part]


PAIRS = """The movie text of the game.
1) The narrated tutorial: subtitles of 2 lines, 38 letters each. The id is seconds, then [speaker].
2) The labels on its picture: burned-in captions (caption) and the filmed game screens (ui), drawn where the Japanese was, so they are short.
   The ids give frames, 15 a second. "ticker" is a help line scrolling through a window of 7 letters: a short instruction stands for the
   whole Japanese sentence (O and /\\ are the circle and triangle buttons). Badges are one letter, as on the game's own icons.
3) The staff credits, Western name order. The id is the y position.
Judge accuracy, terms against the glossary, natural English, and whether narrator and labels agree when they are on screen together."""


def pairs():
    """Everything the movies say, for a reviewer."""
    def sheet(name):
        with open(CAPTIONS.with_name(name), encoding="utf8", newline="") as f:
            return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))

    out, done = [PAIRS, "\n## Subtitles"], set()
    out += [f"{r['start']}-{r['end']} [{r['speaker']}]\n  JP {r['jp']}\n  EN {r['en']}" for r in sheet("tutorial_subs.tsv")]
    out.append("\n## Labels on the picture")
    for r in rows():
        key = r["name"].split(":")[0], r["jp"], r["en"]
        if r["kind"] != "wipe" and key not in done:
            done.add(key)
            out.append(f"{r['name']} ({r['kind']}, frames {r['first']}-{r['last']}, second {r['first'] // FPS})\n"
                       f"  JP {r['jp']}\n  EN {r['en']}")
    out.append("\n## Credits")
    out += [f"{r['y']} {r['place']}\n  JP {r['jp']}\n  EN {r['en']}" for r in sheet("credits.tsv")]
    return "\n".join(out) + "\n"


def main(argv):
    table = rows()
    if argv[:1] == ["check"]:
        bad = static_faults(table) + picture_faults(movie(), table)
        print("\n".join(bad) or f"tutorial movie ok: {len(table)} labels")
        return int(bool(bad))
    if argv[:1] != ["sheet"] or len(argv) < 3:
        sys.exit(__doc__)
    v, numbers = movie(), [int(a) for a in argv[2:]]
    out = Image.new("RGB", (W * 4 + 6, (H * 2 + 14) * len(numbers)))
    d = ImageDraw.Draw(out)
    for i, n in enumerate(numbers):
        y = i * (H * 2 + 14)
        d.text((3, y + 1), str(n), fill=(255, 255, 0))
        for x, im in ((0, np.asarray(v[n])), (W * 2 + 6, paint(v[n], n, table))):
            out.paste(Image.fromarray(im).resize((W * 2, H * 2), Image.LANCZOS), (x, y + 14))
    out.save(argv[1])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
