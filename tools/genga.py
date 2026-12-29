"""GFX-13: the designers' notes on the 204 concept-art sheets (GALLERY/GENGA.VDF), in English.

    python -X utf8 tools/genga.py view 64 65 ..    work/genga/view/NNN.png: the original at 2x, with a ruler in sheet pixels
    python -X utf8 tools/genga.py draw 64 65 ..    work/genga/out/NNN.png: the English at 2x, and what is wrong with the rows
    python -X utf8 tools/genga.py pair 64 65 ..    work/genga/pair/NNN.png: original left, English right, 1x
    python -X utf8 tools/genga.py check            every sheet listed, every row complete and readable (needs work/disc)

script/gfx/genga/*.tsv, one row per note:
    sheet  000..203
    cover  what to wipe, "x,y,w,h" or several joined by ";". Everything in it goes, so stop short of the drawing:
           take one rectangle per line of writing where a line of the art runs close. "=x,y,w,h" is a printed banner:
           it is refilled with its own colour
    text   "x,y,w,h" to set the English in, or "x,y,w,h,90" to run it downwards. Need not equal the cover
    size   largest letter size, 11 to 40 (it shrinks to fit, never below 11)
    jp     what the sheet says; {cut} where the edge of the scan cuts it, {?} where it can't be read
    en     the English; {br} forces a line break. "-" (and "-" for text and size) only wipes: scraps that say nothing, such as
           writing that shines through from the back of the page
A sheet without Japanese has one row with "-" in every column after the number.
apply(tree) edits an unpacked disc in place. A sheet is 640 x 480, 16 bits a pixel, behind 20 bytes of header.
"""
import csv
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import tim

ROOT = Path(__file__).resolve().parents[1]
TREE = ROOT / "work/disc/tree"
ROWS = ROOT / "script/gfx/genga"
FONT = ROOT / "fonts/LiberationSansNarrow-Bold.ttf"
WORK = ROOT / "work/genga"
SHEETS, SLOT, HEADER, W, H = 204, 616448, 20, 640, 480
FIELDS = ["sheet", "cover", "text", "size", "jp", "en"]
SMALLEST = 11
OVER = "English over the drawing"


def rows():
    """{sheet: [row]}; rows carry their file and line for messages."""
    out = {}
    for path in sorted(ROWS.glob("*.tsv")):
        with open(path, encoding="utf8", newline="") as f:
            for n, r in enumerate(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE), 2):
                r["at"] = f"{path.name}:{n}"
                out.setdefault(int(r["sheet"]), []).append(r)
    return out


def rects(text):
    return [tuple(map(int, part.split(","))) for part in text.lstrip("=").split(";")]


def faults(sheet, r):
    """What is wrong with a row before anything is drawn."""
    if None in r or None in r.values():
        return ["column count"]
    if r["cover"] == "-":
        return [] if all(r[k] == "-" for k in FIELDS[1:]) else ["a sheet without Japanese has '-' everywhere"]
    bad, wipe = [], r["en"] == "-"
    if wipe and (r["text"], r["size"]) != ("-", "-"):
        return ["a row that only wipes has '-' for text and size"]
    try:
        boxes = rects(r["cover"])
        text, size = ((0, 0, 1, 1), 11) if wipe else (tuple(map(int, r["text"].split(","))), int(r["size"]))
    except ValueError:
        return ["cover, text and size are numbers"]
    if any(len(b) != 4 for b in boxes) or len(text) not in (4, 5) or text[4:] not in ((), (90,)):
        return ["rectangles are x,y,w,h"]
    for x, y, w, h in boxes + [text[:4]]:
        if x < 0 or y < 0 or w < 1 or h < 1 or x + w > W or y + h > H:
            bad.append(f"{x},{y},{w},{h} leaves the sheet")
    if not SMALLEST <= size <= 40:
        bad.append("size is 11 to 40")
    if not r["jp"].strip() or not r["en"].strip():
        bad.append("empty jp or en")
    if any(not " " <= c <= "~" for c in r["en"]):
        bad.append("English is plain ASCII")
    return bad


def paper(img, boxes):
    """The sheet as it would be without the writing: covers filled in from the clean pixels around them. Other covers
    and pen strokes beside a cover don't count as clean."""
    known = np.ones((H, W))
    for x, y, w, h in boxes:
        known[y:y+h, x:x+w] = 0
    typical = np.asarray(Image.fromarray(img.astype(np.uint8)).filter(ImageFilter.MedianFilter(15)), float)
    stroke = Image.fromarray(((np.abs(img - typical).max(-1) > 24) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    known[np.asarray(stroke) > 0] = 0

    def fill(colour, weight):  # push-pull: average down until every cell knows something, then back up
        if min(weight.shape) <= 2 or weight.min() > 0:
            total = max(weight.sum(), 1e-6)
            mean = (colour * weight[..., None]).sum((0, 1)) / total
            return np.where(weight[..., None] > 0, colour, mean)
        h, w = weight.shape
        pad = ((0, h % 2), (0, w % 2))
        k = np.pad(weight, pad)
        c = np.pad(colour, (*pad, (0, 0))) * k[..., None]
        cells = k.reshape(k.shape[0] // 2, 2, k.shape[1] // 2, 2).sum((1, 3))
        sums = c.reshape(k.shape[0] // 2, 2, k.shape[1] // 2, 2, 3).sum((1, 3))
        low = fill(sums / np.maximum(cells, 1e-6)[..., None], np.minimum(cells, 1))
        up = np.stack([np.asarray(Image.fromarray(low[..., i].astype(np.float32)).resize(
            (k.shape[1], k.shape[0]), Image.BILINEAR)) for i in range(3)], -1)[:h, :w]
        return np.where(weight[..., None] > 0, colour, up)

    return fill(img, known)


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT), size)


def wrap(text, f, width):
    out = []
    for part in text.split("{br}"):
        line = ""
        for word in part.split(" "):
            longer = f"{line} {word}" if line else word
            if line and f.getlength(longer) > width:
                out.append(line)
                line = word
            else:
                line = longer
        out.append(line)
    return out


def lay_out(en, w, h, largest):
    """(size, lines, pitch, squeeze) of the largest letters that fit, narrowed only when 11 px is too wide; or None."""
    for squeeze in (1, .9, .8):
        for size in range(largest, SMALLEST - 1, -1):
            f = font(size)
            lines, pitch = wrap(en, f, w / squeeze), size + 1
            if len(lines) * pitch <= h + 1 and max(f.getlength(line) for line in lines) * squeeze <= w:
                return size, lines, pitch, squeeze
    return None


def draw(img, sheet_rows):
    """Wipe and write one sheet (float RGB, in place). Returns [(row, problem)]."""
    bad, inks = [], []
    if not sheet_rows:
        return bad
    source = img.copy()
    clean = paper(source, [b for r in sheet_rows for b in rects(r["cover"])])
    for r in sheet_rows:  # wipe everything first: a neighbour's cover may touch this row's English
        strokes = []
        for x, y, w, h in rects(r["cover"]):
            fill, part = clean[y:y+h, x:x+w], source[y:y+h, x:x+w]
            flat = r["cover"][0] == "="
            if flat:  # the panel's own colour: the commonest one inside
                colours, counts = np.unique(part.reshape(-1, 3), axis=0, return_counts=True)
                fill = np.broadcast_to(colours[counts.argmax()], part.shape)
            off = np.abs(part - fill).max(-1)
            mark = Image.fromarray(((off > 14) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
            wipe = (np.asarray(mark) > 0) | flat | (r["en"] == "-")
            img[y:y+h, x:x+w][wipe] = fill[wipe]  # the grain of clean paper stays
            strong = off > max(40, np.percentile(off, 97) * .6)
            strokes.append(part[strong])
        strokes = np.concatenate(strokes)
        inks.append(np.median(strokes, 0) if len(strokes) else None)
    for r, ink in zip(sheet_rows, inks):
        if r["en"] == "-":
            continue
        x, y, w, h, *turn = map(int, r["text"].split(","))
        if ink is None:
            bad.append((r, "no writing under the cover"))
            ink = np.zeros(3)
        fit = lay_out(r["en"], *((h, w) if turn else (w, h)), int(r["size"]))
        if not fit:
            bad.append((r, f"doesn't fit {w}x{h} at {SMALLEST} px"))
            continue
        size, lines, pitch, squeeze = fit
        across, down = (h, w) if turn else (w, h)
        m = Image.new("L", (int(across / squeeze + .99), down))
        d = ImageDraw.Draw(m)
        for i, line in enumerate(lines):
            d.text((0, i * pitch + round(size * .76)), line, fill=255, font=font(size), anchor="ls")
        if squeeze != 1:
            m = m.resize((across, down), Image.LANCZOS)
        if turn:
            m = m.transpose(Image.ROTATE_270)
        cover = np.asarray(m, float)[..., None] / 255
        back = img[y:y+h, x:x+w]
        tone, ground = ink.mean(), np.median(back.reshape(-1, 3), 0).mean()
        if abs(tone - ground) < 130:  # faint pencil: same hue, enough contrast to read at 11 px
            want = ground - 130 if ground > 127 else ground + 130
            ink = np.clip(ink + want - tone, 0, 255)
        busy = np.abs(back - np.median(back.reshape(-1, 3), 0)).max(-1)[np.asarray(m) > 60]
        if len(busy) and (busy > 70).mean() > .08:
            bad.append((r, f"{OVER} ({(busy > 70).mean():.0%} of the letters)"))
        img[y:y+h, x:x+w] = back * (1 - cover) + ink * cover
    return bad


def pixels(data, sheet):
    start = sheet * SLOT + HEADER
    return np.frombuffer(data, "<u2", W * H, start).reshape(H, W)


def redraw(raw, sheet_rows):
    """Raw 16-bit pixels in, (raw pixels, problems) out. Only pixels under a cover or a text box can change."""
    img = tim.rgb(raw).astype(float)
    todo = [r for r in sheet_rows if r["cover"] != "-"]
    bad = draw(img, todo)
    c = np.clip(np.round(img), 0, 255).astype(np.uint16) >> 3
    new = c[..., 0] | c[..., 1] << 5 | c[..., 2] << 10 | raw & 0x8000
    new = np.where((new & 0x7FFF == 0) & (raw != 0), new | 1, new)  # raw 0 is transparent
    out = raw.copy()
    for r in todo:
        for x, y, w, h in areas(r):
            out[y:y+h, x:x+w] = new[y:y+h, x:x+w]
    return out, bad


def areas(r):
    """The rectangles one row may change."""
    if r["cover"] == "-":
        return []
    return rects(r["cover"]) + ([] if r["en"] == "-" else [tuple(map(int, r["text"].split(",")))[:4]])


def one(job):
    """(sheet, new pixels or None, problems) of one sheet of an archive."""
    archive, sheet, sheet_rows = job
    if sheet_rows[0]["cover"] == "-":
        return sheet, None, []
    out, bad = redraw(pixels(np.memmap(archive, np.uint8, "r"), sheet), sheet_rows)
    return sheet, out.astype("<u2").tobytes(), bad


def every(archive, names):
    """one() for each sheet, several at a time."""
    table = rows()
    jobs = [(archive, n, table[n]) for n in names]
    if len(jobs) < 8:
        return list(map(one, jobs))
    with ProcessPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        return list(pool.map(one, jobs, chunksize=4))


def apply(tree, log=None):
    """Redraw GENGA.VDF, and 001.TIM, the loose copy of sheet 1. Returns the number of sheets changed."""
    archive = Path(tree) / "GALLERY/GENGA.VDF"
    done = [(sheet, new) for sheet, new, _ in every(archive, sorted(rows())) if new]
    with open(archive, "r+b") as f:
        for sheet, new in done:
            at = sheet * SLOT + HEADER
            f.seek(at)
            if log is not None:
                log.changes("GALLERY/GENGA.VDF", f.read(len(new)), new, f"GFX-13 sheet {sheet:03}", at)
                f.seek(at)
            f.write(new)
            if sheet == 1:
                f.seek(sheet * SLOT)
                copy = Path(tree) / "GALLERY/001.TIM"
                data = f.read(HEADER) + new
                if log is not None:
                    log.changes("GALLERY/001.TIM", copy.read_bytes(), data, "GFX-13 loose sheet 001")
                copy.write_bytes(data)
    return len(done)


def check(names=None):
    """(faults, warnings): a warning asks for a look at the picture."""
    table, bad, fine = rows(), [], []
    for sheet in names or range(SHEETS):
        if sheet not in table:
            bad.append(f"{sheet:03}: not in script/gfx/genga")
            continue
        wrong = [f"{sheet:03} {r['at']}: {f}" for r in table[sheet] for f in faults(sheet, r)]
        if len(table[sheet]) > 1 and any(r["cover"] == "-" for r in table[sheet]):
            wrong.append(f"{sheet:03}: '-' row beside others")
        bad += wrong
        if not wrong:
            fine.append(sheet)
    found = [(r, f"{sheet:03} {r['at']} {r['jp'][:20]}: {f}") for sheet, _, wrong in every(TREE / "GALLERY/GENGA.VDF", fine)
             for r, f in wrong]
    look = [f for _, f in found if OVER in f]
    return bad + [f for _, f in found if OVER not in f], look


def view(raw):
    """2x, with a ruler every 20 sheet pixels on all sides and a faint grid every 40."""
    im = Image.fromarray(tim.rgb(raw)).resize((W * 2, H * 2), Image.LANCZOS)
    out = Image.new("RGB", (W * 2 + 60, H * 2 + 40), (30, 30, 30))
    out.paste(im, (30, 20))
    d, f = ImageDraw.Draw(out, "RGBA"), ImageFont.truetype(str(FONT), 12)
    for x in range(0, W + 1, 20):
        for y in (4, H * 2 + 24):
            d.text((30 + x * 2 - 8, y), str(x), fill=(255, 220, 0), font=f)
        if x % 40 == 0:
            d.line((30 + x * 2, 20, 30 + x * 2, H * 2 + 20), fill=(255, 0, 255, 70))
    for y in range(0, H + 1, 20):
        for x in (4, W * 2 + 34):
            d.text((x, 14 + y * 2), str(y), fill=(255, 220, 0), font=f)
        if y % 40 == 0:
            d.line((30, 20 + y * 2, W * 2 + 30, 20 + y * 2), fill=(255, 0, 255, 70))
    return out


def main(argv):
    if not argv or argv[0] not in ("view", "draw", "pair", "check"):
        sys.exit(__doc__)
    data = np.memmap(TREE / "GALLERY/GENGA.VDF", np.uint8, "r")
    names = [int(a) for a in argv[1:]]
    if argv[0] == "view":
        for n in names:
            (WORK / "view").mkdir(parents=True, exist_ok=True)
            view(pixels(data, n)).save(WORK / f"view/{n:03}.png")
        return 0
    bad, look = check(names)
    print("\n".join(bad + look))
    print(f"genga: {len(bad)} faults" if bad else "genga ok")
    if argv[0] != "check":
        table = rows()
        (WORK / ("out" if argv[0] == "draw" else "pair")).mkdir(parents=True, exist_ok=True)
        for n in names:
            if n not in table or any(faults(n, r) for r in table[n]):
                continue
            raw = pixels(data, n)
            new = Image.fromarray(tim.rgb(redraw(raw, table[n])[0]))
            if argv[0] == "draw":
                new.resize((W * 2, H * 2), Image.LANCZOS).save(WORK / f"out/{n:03}.png")
            else:
                pair = Image.new("RGB", (W * 2 + 8, H), (255, 0, 255))
                pair.paste(Image.fromarray(tim.rgb(raw)), (0, 0))
                pair.paste(new, (W + 8, 0))
                pair.save(WORK / f"pair/{n:03}.png")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
