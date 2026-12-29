"""Phase 7 check: is everything inserted, inside its box and nowhere else?

    python -X utf8 tools/phase7.py

- tools/check.py: dump hash, text lint (every line fits its box, control codes), tests
- a fresh build of the English disc, which logs every write with the bytes it replaces (writes.py)
- on that disc: every string where the game reads it and no other pointer touched; every changed byte covered by a
  logged write (romdiff.py); code and text writes inside the allowed ranges; graphics files equal to the redraws of a
  fresh original, which change something in every row and nothing outside its rectangles; no file added, removed or
  resized
- docs/polish.md fully ticked
- the disc boots from cold

Exit 1 if any part fails.
"""
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

import build
import extract
import genga
import gfx
import insert
import marker
import romdiff
import writes

ROOT = build.ROOT
# Every row of the graphics survey (docs/re/graphics.md) and the file it redraws. GFX-13 is one row per sheet.
REDRAWS = {"GFX-01_title": "CHIM/TITLE.DAT", "GFX-02_name_entry": "ADV/BGMAIN.TIM",
           "GFX-02_name_entry_copy": "ADV/STIM.VDF", "GFX-03_navi_entry": "ADV/BGMAIN2.TIM",
           "GFX-04_deck_name": "CHIM/MNAME.TIM", "GFX-05_deck_icons": "CHIM/KIOKU.DAT",
           "GFX-06_trade_icons": "CHIM/TRADE.DAT", "GFX-07_battle_icons": "DATA/TIMA/F_TIMAL3.TIM",
           "GFX-07_gallery_icons": "DATA/TIMA/ICON.TIM", "GFX-08_phases": "DATA/TIMA/F_TIMAL1.TIM",
           "GFX-09_gallery": "GALLERY/GLYBG.TIM", "GFX-10_memory": "ADV/BACK2.VDF", "GFX-11_flow": "ADV/BACK2.VDF",
           "GFX-12_status": "ADV/BACK2.VDF"}
SHEETS, COPY = "GALLERY/GENGA.VDF", "GALLERY/001.TIM"
GRAPHICS = {*REDRAWS.values(), SHEETS, COPY}
ENGINE = [(extract.EXE, 0x8001C288, 0x8001C290), (extract.EXE, 0x80021714, 0x80022114),
          (extract.EXE, insert.FREE[0], insert.FREE_END),
          ("BIN/ADV.BIN", 0x800C94F4, 0x800C94FC), ("BIN/ADV.BIN", 0x800C9148, 0x800C914C),
          ("BIN/ADV.BIN", 0x800CC298, 0x800CC29C),
          ("BIN/MEMEDIT.BIN", 0x800CA9E0, 0x800CA9E4), ("BIN/MEMEDIT.BIN", 0x800CAA14, 0x800CAA18),
          ("BIN/STFROL.BIN", 0x800C6E30, 0x800C6E38), ("BIN/STFROL.BIN", 0x800C6910, 0x800C6914),
          ("BIN/STFROL.BIN", 0x800C6D40, 0x800C6D44)]


def base(path):
    return insert.EXE_BASE if path == extract.EXE else insert.OVERLAY


def moved(r, g):
    return len(insert.payload(r, g)) > r["max"]


def allowed():
    """{file: [(start, stop)]} in file offsets, for code and text. A string that stays may change its slot only, one
    that moved its pointers only."""
    out = {}

    def add(path, start, stop):
        out.setdefault(path, []).append((start, stop))

    for path, start, stop in ENGINE:
        add(path, start - base(path), stop - base(path))
    for name, addr, _, _ in insert.WORDS:
        add(f"BIN/{name}.BIN", addr - insert.OVERLAY, addr - insert.OVERLAY + 4)
    for r, g in insert.rows():
        path = marker.path_for(r)
        if moved(r, g):
            for at in r["ptr"]:
                add(path, at, at + 4)
        else:
            add(path, r["offset"], r["offset"] + r["max"] + 1)
    return out


def text_faults(new):
    """Every string where the game reads it: in its slot with its pointers as they were, or behind each of them."""
    bad, files = [], {}
    exe = (new / extract.EXE).read_bytes()
    for r, g in insert.rows():
        path = marker.path_for(r)
        data = files.setdefault(path, (new / path).read_bytes())
        raw, start, size = insert.payload(r, g), r["offset"], r["max"] + 1
        targets = {struct.unpack_from("<I", data, at)[0] for at in r.get("ptr", [])}
        if moved(r, g):
            at = targets.pop() - insert.EXE_BASE
            found = not targets and exe[at:at+len(raw)+1] == raw + b"\0"
        else:
            found = data[start:start+size] == raw.ljust(size, b"\0")
            if targets and targets != {int(r["id"].split("_")[-1], 16)}:
                bad.append(f"{r['id']}: a pointer to it changed")
        if not found:
            bad.append(f"{r['id']}: not on the disc")
    return bad


def expected_redraws(tree):
    """Redraw an unpacked original in place. Returns [(row, file, offset of the pixels, width, bpp, rectangles)]."""
    areas = []

    def report(row, before, after, rects, path, t):
        areas.append((row, path, t.pos, t.w, t.bpp, rects))

    gfx.redraw(tree, report)
    genga.apply(tree)
    for sheet, rows in sorted(genga.rows().items()):
        rects = [a for r in rows for a in genga.areas(r)]
        if rects:
            areas.append((f"GFX-13 sheet {sheet:03}", SHEETS, sheet * genga.SLOT + genga.HEADER, genga.W, 16, rects))
            if sheet == 1:
                areas.append(("GFX-13 loose sheet 001", COPY, genga.HEADER, genga.W, 16, rects))
    return areas


def bits(width, bpp, rects):
    """The bits that hold the pixels of these rectangles, counted from the image's first pixel."""
    mask = np.zeros(max(y + h for _, y, _, h in rects) * (width * bpp // 8), np.uint8)
    for x, y, w, h in rects:
        rows = np.arange(y, y + h)[:, None] * (width * bpp // 8)
        xs = np.arange(x, x + w)
        if bpp == 4:
            np.bitwise_or.at(mask, rows + xs // 2, np.where(xs % 2, 0xF0, 0x0F).astype(np.uint8)[None])
        else:
            for byte in range(bpp // 8):
                mask[rows + xs * (bpp // 8) + byte] = 0xFF
    return mask


def graphics_faults(old, new, want, areas):
    """`new` must be `want`, and `want` may differ from `old` in the rectangles of `areas` only, in every one."""
    files, masks, bad = {}, {}, []

    def read(tree, path):
        if (tree, path) not in files:
            files[tree, path] = np.fromfile(tree / path, np.uint8)
        return files[tree, path]

    done = {(row, path) for row, path, *_ in areas}
    bad += [f"{row}: {path} is not redrawn" for row, path in REDRAWS.items() if (row, path) not in done]
    for row, path, pos, width, bpp, rects in areas:
        a, b = read(old, path), read(want, path)
        mask = bits(width, bpp, rects)
        here = slice(pos, pos + len(mask))
        if not ((a[here] ^ b[here]) & mask).any():
            bad.append(f"{row}: the redraw changes nothing")
        masks.setdefault(path, np.zeros(len(a), np.uint8))[here] |= mask
    for path in sorted(GRAPHICS):
        a, b, c = read(old, path), read(new, path), read(want, path)
        outside = np.flatnonzero((a ^ c) & ~masks.get(path, np.zeros(len(a), np.uint8)))
        if outside.size:
            bad.append(f"{path}: the redraw writes outside its rectangles at {outside[0]:#x}")
        differ = np.flatnonzero(b != c)
        if differ.size:
            bad.append(f"{path}: not the expected redraws at {differ[0]:#x}")
    return bad


def disc_files(tree):
    # LOGO.STR is an alias of the disc's first 844 sectors, not a file
    return {p.relative_to(tree).as_posix() for p in tree.rglob("*") if p.is_file()} - {"CHIM/LOGO.STR"}


def write_faults(old, new, want, areas):
    names = disc_files(old)
    if names != disc_files(new):
        return ["the disc's file list changed"]
    resized = [f"{n}: size changed" for n in sorted(names) if (old / n).stat().st_size != (new / n).stat().st_size]
    if resized:
        return resized
    ranges, bad = allowed(), []
    for name in sorted(names - GRAPHICS):
        a, b = (old / name).read_bytes(), (new / name).read_bytes()
        if a != b:
            left = bytearray(b)
            for start, stop in ranges.get(name, []):
                left[start:stop] = a[start:stop]
            if left != a:
                first = next(i for i, (x, y) in enumerate(zip(a, left)) if x != y)
                bad.append(f"{name}: write outside the allowed ranges at {first:#x}")
    return bad + graphics_faults(old, new, want, areas)


def log_faults(old, new, log):
    """romdiff.py over every file: each write finds its original bytes, survives, overlaps no other, and no byte
    changed without one."""
    names = disc_files(old)
    bad = [f"{name}: written, but not on the disc" for name in log if name not in names]
    for name in sorted(names):
        a, b = (old / name).read_bytes(), (new / name).read_bytes()
        if a != b or name in log:
            bad += [f"{name}: {e}"[:200] for e in romdiff.check(a, b, [], log.get(name, []))[0][:5]]
    return bad


def disc_faults(image, log):
    if image.stat().st_size != build.ORIGINAL.stat().st_size:
        return ["the disc image changed size"]
    with TemporaryDirectory(dir=ROOT / "work") as a, TemporaryDirectory(dir=ROOT / "work") as b, \
            TemporaryDirectory(dir=ROOT / "work") as c:
        build.unpack(Path(a))
        build.unpack(Path(c))
        build.run_tool("dumpsxiso", "-x", "tree", image.with_suffix(".cue"), cwd=b)
        old, new, want = (Path(d) / "tree" for d in (a, b, c))
        areas = expected_redraws(want)
        return write_faults(old, new, want, areas) + text_faults(new) + log_faults(old, new, log)


def run(*args):
    return subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT, stdin=subprocess.DEVNULL).returncode


def main():
    if run("tools/check.py"):
        return 1
    log = writes.Log()
    image = build.build_english(ROOT / "build", log)
    bad = disc_faults(image, log)
    bad += [f"docs/polish.md: open note: {line[6:80]}"
            for line in (ROOT / "docs/polish.md").read_text("utf8").splitlines() if line.startswith("- [ ]")]
    if run("tools/skill.py", "emu.py", str(image.with_suffix(".cue")), "--out", "work/qa/smoke", "--route",
           "tools/routes/boot.txt", "--smoke"):
        bad.append("the disc does not boot")
    print("\n".join(bad[:40]) or f"phase 7 ok: {sum(1 for _ in insert.rows())} strings on the disc, "
                                 f"{sum(map(len, log.values())):,} logged writes")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
