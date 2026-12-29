"""Phase 7 check: is everything inserted, inside its box and nowhere else?

    python -X utf8 tools/phase7.py

- tools/check.py: dump hash, text lint (every line fits its box, control codes), tests
- a fresh build of the English disc
- on that disc: every string where the game reads it, no byte of any file changed outside the allowed ranges
  (graphics files are bounded by gfx.py's own rectangles), no file added, removed or resized
- docs/polish.md fully ticked
- the disc boots from cold

Exit 1 if any part fails.
"""
import struct
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import build
import extract
import insert
import marker

ROOT = build.ROOT
GRAPHICS = {"CHIM/TITLE.DAT", "CHIM/MNAME.TIM", "CHIM/KIOKU.DAT", "CHIM/TRADE.DAT", "ADV/BGMAIN.TIM",
            "ADV/BGMAIN2.TIM", "ADV/STIM.VDF", "ADV/BACK2.VDF", "DATA/TIMA/F_TIMAL1.TIM", "DATA/TIMA/F_TIMAL3.TIM",
            "DATA/TIMA/ICON.TIM", "GALLERY/GLYBG.TIM", "GALLERY/GENGA.VDF", "GALLERY/001.TIM"}
ENGINE = [(extract.EXE, 0x8001C288, 0x8001C290), (extract.EXE, 0x80021714, 0x80022114),
          (extract.EXE, insert.FREE[0], insert.FREE_END),
          ("BIN/ADV.BIN", 0x800C94F4, 0x800C94FC), ("BIN/ADV.BIN", 0x800CC298, 0x800CC29C),
          ("BIN/STFROL.BIN", 0x800C6E30, 0x800C6E38), ("BIN/STFROL.BIN", 0x800C6910, 0x800C6914),
          ("BIN/STFROL.BIN", 0x800C6D40, 0x800C6D44)]


def base(path):
    return insert.EXE_BASE if path == extract.EXE else insert.OVERLAY


def allowed():
    """{file: [(start, stop)]} in file offsets."""
    out = {}

    def add(path, start, stop):
        out.setdefault(path, []).append((start, stop))

    for path, start, stop in ENGINE:
        add(path, start - base(path), stop - base(path))
    for name, addr, _, _ in insert.WORDS:
        add(f"BIN/{name}.BIN", addr - insert.OVERLAY, addr - insert.OVERLAY + 4)
    for r, _ in insert.rows():
        path = marker.path_for(r)
        add(path, r["offset"], r["offset"] + r["max"] + 1)
        for at in r.get("ptr", []):
            add(path, at, at + 4)
    return out


def text_faults(new):
    """Every string where the game reads it: in its slot, or behind each of its pointers."""
    bad, files = [], {}
    exe = (new / extract.EXE).read_bytes()
    for r, g in insert.rows():
        path = marker.path_for(r)
        data = files.setdefault(path, (new / path).read_bytes())
        raw, start, size = insert.payload(r, g), r["offset"], r["max"] + 1
        if len(raw) < size:
            found = data[start:start+size] == raw.ljust(size, b"\0")
        else:
            targets = {struct.unpack_from("<I", data, at)[0] for at in r["ptr"]}
            at = targets.pop() - insert.EXE_BASE
            found = not targets and exe[at:at+len(raw)+1] == raw + b"\0"
        if not found:
            bad.append(f"{r['id']}: not on the disc")
    return bad


def write_faults(old, new):
    ranges, bad = allowed(), []
    names = {p.relative_to(old).as_posix() for p in old.rglob("*") if p.is_file()}
    if names != {p.relative_to(new).as_posix() for p in new.rglob("*") if p.is_file()}:
        return ["the disc's file list changed"]
    for name in sorted(names - {"CHIM/LOGO.STR"}):  # an alias of the disc's first 844 sectors, not a file
        a, b = (old / name).read_bytes(), (new / name).read_bytes()
        if len(a) != len(b):
            bad.append(f"{name}: size changed")
        elif a != b and name not in GRAPHICS:
            left = bytearray(b)
            for start, stop in ranges.get(name, []):
                left[start:stop] = a[start:stop]
            if left != a:
                first = next(i for i, (x, y) in enumerate(zip(a, left)) if x != y)
                bad.append(f"{name}: write outside the allowed ranges at {first:#x}")
    return bad


def disc_faults(image):
    if image.stat().st_size != build.ORIGINAL.stat().st_size:
        return ["the disc image changed size"]
    with TemporaryDirectory(dir=ROOT / "work") as a, TemporaryDirectory(dir=ROOT / "work") as b:
        build.unpack(Path(a))
        build.run_tool("dumpsxiso", "-x", "tree", image.with_suffix(".cue"), cwd=b)
        old, new = Path(a) / "tree", Path(b) / "tree"
        return write_faults(old, new) + text_faults(new)


def run(*args):
    return subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT, stdin=subprocess.DEVNULL).returncode


def main():
    if run("tools/check.py"):
        return 1
    image = build.build_english(ROOT / "build")
    bad = disc_faults(image)
    bad += [f"docs/polish.md: open note: {line[6:80]}"
            for line in (ROOT / "docs/polish.md").read_text("utf8").splitlines() if line.startswith("- [ ]")]
    if run("tools/skill.py", "emu.py", str(image.with_suffix(".cue")), "--out", "work/qa/smoke", "--route",
           "tools/routes/boot.txt", "--smoke"):
        bad.append("the disc does not boot")
    print("\n".join(bad[:40]) or f"phase 7 ok: {sum(1 for _ in insert.rows())} strings on the disc")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
