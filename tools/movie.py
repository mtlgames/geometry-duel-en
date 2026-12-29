"""Build the movie data tools/movie.asm draws at run time, from script/fmv/.

The player decodes in 24-bit colour, so nothing can be drawn over it with sprites: movie.asm paints each 16-pixel
strip before it is uploaded. The data block sits after that code in the executable's free block.

    header  u16 records, credits, record offset, credit offset, colour set offset, 0; u32 font address;
            u32 frame fetched; u32 frame shown
    record  u16 on, off, x; u8 y, kind; u16 arg; u8 height, colour set       kind 0 rectangle (arg = width),
                                                                                  1 bitmap, 2 text (arg = string)
    credit  u16 row in the scroll, x, string
    colours 12 bytes a set: (R, G, B, alpha) for pixel levels 1, 2, 3; rectangles and text use level 3
    bitmap  u8 width, height; rows of 2-bit pixels, 4 to a byte, leftmost in the high bits
Offsets are from the start of the block.
"""
import csv
import struct

import numpy as np

import fmv
import gfx

LIMIT = 0x800178C0
HEADER = 24
TUTORIAL_SUBS = fmv.ROOT / "script/fmv/tutorial_subs.tsv"
CREDITS = fmv.ROOT / "script/fmv/credits.tsv"
LETTER = 6  # the game font, one byte a letter
SUB_ROWS = {1: (221,), 2: (215, 227)}  # below the picture, which is black from row 210
COLUMNS = {"left": 88, "right": 232, "cast": 88, "actor": 232,  # credit lines are centred on these
           "centre": 160, "head": 160, "role": 160}


def sheet(path):
    with open(path, encoding="utf8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def colour_set(ink, glow=None):
    """(R, G, B, alpha) for levels 1..3. Alpha 255 means opaque."""
    if glow is None:
        return bytes([*ink, 85, *ink, 170, *ink, 255])
    mid = [(a + b) // 2 for a, b in zip(ink, glow)]
    return bytes([*glow, 180, *mid, 255, *ink, 255])


def bitmap(r, text, x, y):
    """(x, y, packed bytes, is title) of a run of a label's English."""
    cover = fmv.stencil(r["font"], text, x, y)
    levels = np.rint(cover * 3).astype(np.uint8)
    if r["font"] == "title":
        glow = np.clip(gfx.blur(cover, 1.6) * 2, 0, .9)
        levels = np.select([cover > .66, cover > .25, glow > .35], [3, 2, 1], 0).astype(np.uint8)
    ys, xs = np.nonzero(levels)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    cut = levels[y0:y1, x0:x1]
    h, w = cut.shape
    if w > 255 or h > 255:
        raise ValueError(f"{r['name']}: label too large")
    padded = np.zeros((h, (w + 3) // 4 * 4), np.uint8)
    padded[:, :w] = cut
    packed = padded[:, 0::4] << 6 | padded[:, 1::4] << 4 | padded[:, 2::4] << 2 | padded[:, 3::4]
    return int(x0), int(y0), bytes([w, h]) + packed.tobytes()


def rectangles(mask):
    """The mask as (x, y, width, height), equal runs of neighbouring rows merged."""
    out, open_runs = [], {}
    for y in range(mask.shape[0] + 1):
        runs = []
        if y < mask.shape[0]:
            edges = np.flatnonzero(np.diff(np.concatenate(([0], mask[y].view(np.int8), [0]))))
            runs = [(int(a), int(b - a)) for a, b in zip(edges[::2], edges[1::2])]
        for run in list(open_runs):
            if run not in runs or y - open_runs[run] == 255:
                top = open_runs.pop(run)
                out.append((run[0], top, run[1], y - top))
        for run in runs:
            open_runs.setdefault(run, y)
    return out


def block(font_address):
    """The data block's bytes."""
    table = fmv.rows()
    records, colours, blobs = [], {}, {}

    def colour(data):
        return colours.setdefault(data, len(colours))

    def blob(data):
        return blobs.setdefault(data, len(blobs))

    for r in table:  # every cover goes down before any English
        if r["on"] <= r["off"]:
            ink = colour(colour_set(fmv.rgb(r["fill"])))
            for x, y, w, h in rectangles(fmv.covered(r)):
                records.append((r["on"], r["off"], x, y, 0, ("w", w), h, ink))
    for r in table:
        for text, x, y, ink in fmv.words(r):
            bx, by, data = bitmap(r, text, x, y)
            glow = (16, 16, 200) if r["font"] == "title" else None
            records.append((r["first"], r["last"], bx, by, 1, ("blob", blob(data)), 0, colour(colour_set(ink, glow))))
    white = colour(colour_set((255, 255, 255)))
    for r in sheet(TUTORIAL_SUBS):
        lines = r["en"].split("{br}")
        on = round(float(r["start"]) * fmv.FPS)
        off = min(round(float(r["end"]) * fmv.FPS) - 1, fmv.FRAMES - 1)
        for line, y in zip(lines, SUB_ROWS[len(lines)], strict=True):
            if len(line) * LETTER > fmv.W:
                raise ValueError(f"Subtitle too wide: {line}")
            x = (fmv.W - len(line) * LETTER) // 2
            records.append((on, off, x, y, 2, ("blob", blob(line.encode("ascii") + b"\0")), 0, white))

    credits = []
    for r in sheet(CREDITS):
        width = len(r["en"]) * LETTER
        x = COLUMNS[r["place"]] - width // 2
        if not 0 <= x <= fmv.W - width:
            raise ValueError(f"Credit leaves the screen: {r['en']}")
        credits.append((int(r["y"]), x, blob(r["en"].encode("ascii") + b"\0")))

    record_at = HEADER
    credit_at = record_at + 12 * len(records)
    colour_at = credit_at + 6 * len(credits)
    at, offsets = colour_at + 12 * len(colours), []
    for data in blobs:
        offsets.append(at)
        at += len(data)
    out = bytearray(struct.pack("<6H3I", len(records), len(credits), record_at, credit_at, colour_at, 0,
                                font_address, 0, 0))
    for on, off, x, y, kind, (what, value), h, ink in records:
        arg = offsets[value] if what == "blob" else value
        out += struct.pack("<3H2BH2B", on, off, x, y, kind, arg, h, ink)
    for y, x, value in credits:
        out += struct.pack("<3H", y, x, offsets[value])
    out += b"".join(colours) + b"".join(blobs)
    return bytes(out)
