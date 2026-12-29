"""Put the English into an unpacked disc tree: engine patches, then text. build.py calls apply(tree).

Text goes back into its own slot when it fits. A longer string with a pointer moves to the card-commentary block
(0x8001034C..0x800178C0, never shown: docs/decisions.md D10), which stays resident under every overlay. The top of
that block, from 0x80012000, holds the movie painter (movie.asm) and its data (movie.py); the speaker-tag routine
(names.asm) sits just under it. Every write goes into a writes.Log.
"""
import json
import struct
import subprocess

import extract
import marker
import movie
import wrap
import writes

ROOT = marker.ROOT
EXE_BASE = 0x8000F800
OVERLAY = 0x800C6690
FREE = (0x8001034C, 0x80011C00)  # the string pool
DECK = (0x80011C00, 0x80011E00)  # deck.asm
SPEAKER = (0x80011E00, 0x80012000)  # names.asm's speaker routine
FREE_END = 0x800178C0  # end of the commentary block
ROW = {"dialogue": 42, "skill_effect": 20}  # a line this long fills its rows: the renderer breaks it by itself
NAMES = {"{hero}": "※", "{navi}": "＃"}
IDEOGRAPHIC = "\u3000"

# The name entry keeps the cursor at the end of the default name, counted in two-byte letters.
ENTRY_HERO_CURSOR = 0x800CE3E4  # .data word, 3 for ライド
ENTRY_NAVI_CURSOR = 0x800CD810  # addiu v1, zero, 2 for ナビ
# Both keyboards keep their page in a register that starts at 0 (hiragana); page 3 is ABC.
WORDS = [("ENTRY", ENTRY_HERO_CURSOR, 3, 4),
         ("ENTRY", ENTRY_NAVI_CURSOR, 0x24030002, 0x24030004),
         ("ENTRY", 0x800C8630, 0x00008021, 0x24100003),  # move s0, zero
         ("MEMEDIT", 0x800D04E8, 0x00008821, 0x24110003)]  # move s1, zero


def rows():
    """(entry, group) for every string the English build replaces."""
    for r, g in marker.rows():
        if r["status"] != "data" and r.get("en") and g not in wrap.KEEP:
            yield r, g


def fullwidth(text):
    return "".join(chr(ord(c) + 0xFEE0) if "!" <= c <= "~" else c for c in text)


def line_bytes(text, where):
    """One screen line in CP932. The renderer reads pairs, so a two-byte letter must start on an even byte. A player's
    name needs no padding: names.asm aligns the line once the name is in."""
    for name, code in NAMES.items():
        text = text.replace(name, code)
    data = bytearray()
    for ch in text:
        code = ch.encode("cp932")
        if len(code) == 2 and len(data) % 2 and ch not in NAMES.values():
            data += b" "
        data += code
    if any(b < 0x20 for b in data):
        raise ValueError(f"{where}: control character in {text!r}")
    return bytes(data)


def even(data):
    return data + b" " * (len(data) % 2)


def payload(r, g):
    """The bytes of one string, without its NUL."""
    en = r["en"]
    if g in wrap.FIELDS:
        template, fields = wrap.FIELDS[g]
        data = bytearray(template.encode("cp932"))
        for text, (col, width) in zip(wrap.layout(r, en), fields, strict=True):
            raw = line_bytes(text, r["id"])
            if len(raw) > width:
                raise ValueError(f"{r['id']}: {text!r} is wider than {width}")
            data[col:col+len(raw)] = raw
        return even(bytes(data))
    lines = wrap.layout(r, en)
    if g == "name_default" and r["id"].startswith("ENTRY"):
        return line_bytes(fullwidth(en), r["id"])  # edited one letter at a time on the name entry
    if g == "battle_menu":
        lines = [en.center(10)]  # the eight letters inside the button, one blank each side
    elif r["jp"].startswith(IDEOGRAPHIC) and len(lines) == 1:
        # keep the Japanese line's visual centre
        lead = len(r["jp"]) - len(r["jp"].lstrip(IDEOGRAPHIC))
        core = len(r["jp"].strip(IDEOGRAPHIC).encode("cp932"))
        pad = max(0, 2 * lead + (core - len(lines[0])) // 2)
        if not r.get("ptr"):
            pad = min(pad, (r["max"] & ~1) - len(lines[0]))
        lines = [" " * pad + lines[0]]
    if (g, r["max"]) in (("gamble", 16), ("tutorial", 14)):
        lines = [lines[0].center(r["max"])]  # the Japanese fills these buttons
    if g == "save_slot":
        # The slot's bar is as wide as its string, and the count follows a label of the full name field.
        lines = [lines[0].ljust(len(r["jp"].encode("cp932")))]
    out = bytearray()
    for i, text in enumerate(lines):
        raw = even(line_bytes(text, r["id"]))
        out += raw
        named = any(n in text for n in NAMES)
        if i + 1 < len(lines) and (named or len(raw) != ROW.get(g)):
            out += b"\r\n"
    return bytes(out)


class Pool:
    """NUL-terminated strings in the free block, word aligned, equal strings stored once."""

    def __init__(self):
        self.at, self.seen = FREE[0], {}
        self.data = bytearray(FREE[1] - FREE[0])

    def add(self, raw):
        if raw not in self.seen:
            end = self.at + len(raw) + 1
            if end > FREE[1]:
                raise ValueError("Relocated strings overflow the free block")
            self.data[self.at-FREE[0]:end-FREE[0]] = raw + b"\0"
            self.seen[raw], self.at = self.at, (end + 3) & ~3
        return self.seen[raw]


def text(tree, log):
    files, pool, moved = {}, Pool(), {}

    def load(path):
        if path not in files:
            files[path] = bytearray((tree / path).read_bytes())
        return files[path]

    for r, g in rows():
        data = load(marker.path_for(r))
        raw = payload(r, g)
        start, size = r["offset"], r["max"] + 1
        orig = extract.codec(r["box"]).encode(r["jp"])
        if data[start:start+size] != orig.ljust(size, b"\0"):
            raise ValueError(f"{r['id']}: the disc does not hold the extracted Japanese")
        if len(raw) < size:
            log.put(marker.path_for(r), data, start, raw.ljust(size, b"\0"), r["id"])
        elif r.get("ptr"):
            moved[r["id"]] = r, raw
        else:
            raise ValueError(f"{r['id']}: {len(raw)} bytes for a slot of {r['max']} and no pointer")

    exe = load(extract.EXE)
    targets = {}
    for key, (r, raw) in moved.items():
        name, _, addr = key.partition("_")
        old, new = int(addr, 16), pool.add(raw)
        targets[name, old] = new
        data = load(marker.path_for(r))
        for at in r["ptr"]:
            if struct.unpack_from("<I", data, at)[0] != old:
                raise ValueError(f"{key}: no pointer at {at:#x}")
            log.put(marker.path_for(r), data, at, struct.pack("<I", new), f"{key} pointer")
    # An overlay may not point at an executable string: extract.py lists same-file pointers only.
    exe_strings = {old for name, old in targets if name == "EXE"}
    for name in extract.POOLS:
        if name == "EXE":
            continue
        blob = load(f"BIN/{name}.BIN")
        for (word,) in struct.iter_unpack("<I", blob[:len(blob) & ~3]):
            if word in exe_strings:
                raise ValueError(f"{name}.BIN points at moved string {word:#x}")
    log.put(extract.EXE, exe, FREE[0] - EXE_BASE, pool.data, "string pool")

    for name, addr, was, now in WORDS:
        data, at = load(f"BIN/{name}.BIN"), addr - OVERLAY
        if struct.unpack_from("<I", data, at)[0] != was:
            raise ValueError(f"Unexpected word at {name} {addr:#x}")
        log.put(f"BIN/{name}.BIN", data, at, struct.pack("<I", now), f"{name} word {addr:#x}")

    for path, data in files.items():
        (tree / path).write_bytes(data)
    print(f"text: {sum(1 for _ in rows())} strings, {len(moved)} moved, "
          f"{pool.at - FREE[0]:,} of {FREE[1] - FREE[0]:,} bytes of the free block used", flush=True)


def patched(log, tree, path, before, ranges, by):
    """Log what an assembler run changed in its ranges (file offsets); anything else it changed is an error."""
    after = (tree / path).read_bytes()
    rest = bytearray(after)
    for a, b in ranges:
        rest[a:b] = before[a:b]
        log.changes(path, before[a:b], after[a:b], by, a)
    if rest != before:
        raise ValueError(f"{by} wrote outside its ranges in {path}")


def engine(tree, log):
    original = (tree / extract.EXE).read_bytes()
    marker.engine(tree)  # paired 6 px letters, bounds checked
    patched(log, tree, extract.EXE, original,
            [(a - EXE_BASE, b - EXE_BASE) for a, b in ((0x8001C288, 0x8001C290), (0x80021714, 0x80021E00))],
            "halfwidth.asm")
    for source, exe, overlay, hooks in (
            ("names.asm", (SPEAKER, (0x80021E00, 0x80022114)), "BIN/ADV.BIN",
             ((0x800C94F4, 8), (0x800C9148, 4), (0x800CC298, 4))),
            ("deck.asm", (DECK,), "BIN/MEMEDIT.BIN", ((0x800CA9E0, 4), (0x800CAA14, 4)))):
        before = {p: (tree / p).read_bytes() for p in (extract.EXE, overlay)}
        subprocess.run([marker.TOOLS / "armips/armips.exe", marker.TOOLS / source, "-erroronwarning"],
                       cwd=tree, check=True)
        patched(log, tree, extract.EXE, before[extract.EXE], [(a - EXE_BASE, b - EXE_BASE) for a, b in exe], source)
        patched(log, tree, overlay, before[overlay], [(a - OVERLAY, a - OVERLAY + n) for a, n in hooks], source)


def movies(tree, log):
    """English on the tutorial and credits movies (movie.asm)."""
    exe = tree / extract.EXE
    stfrol = tree / "BIN/STFROL.BIN"
    before = exe.read_bytes(), stfrol.read_bytes()
    font = before[0].find(marker.font())
    if font < 0:
        raise ValueError("The engine's font is missing: run engine() first")
    data = tree / "movie.bin"
    data.write_bytes(movie.block(EXE_BASE + font))
    size = data.stat().st_size
    subprocess.run([marker.TOOLS / "armips/armips.exe", marker.TOOLS / "movie.asm", "-erroronwarning"],
                   cwd=tree, check=True)
    data.unlink()
    for path, old, ranges in ((extract.EXE, before[0], [(0x80012000 - EXE_BASE, FREE_END - EXE_BASE)]),
                              ("BIN/STFROL.BIN", before[1],
                               [(a - OVERLAY, a - OVERLAY + n)
                                for a, n in ((0x800C6E30, 8), (0x800C6910, 4), (0x800C6D40, 4))])):
        patched(log, tree, path, old, ranges, "movie.asm")
    print(f"movies: {size:,} bytes of data, {movie.LIMIT - 0x80012600 - size:,} free", flush=True)


def key(name, addr):
    """One number per place in memory, for textcover.py. The overlays share an address, so they get a prefix; DPK
    strings use their disc offset."""
    prefix = {"EXE": 0, "DPK": 0xD}.get(name)
    if prefix is None:
        prefix = 0x10 + sorted(extract.POOLS).index(name)
    return prefix << 32 | addr


def export(tree, out):
    """Of a finished tree: strings.tsv (id, key of the place the game reads it), text.tsv (id, group, jp, en) and
    lines.tsv (the same for boxes.py: once per box the string is drawn in, broken into the lines drawn there)."""
    places, texts, lines, files = [], ["id\tgroup\tjp\ten"], [], {}
    for r, g in rows():
        name = r["id"].split("_")[0]
        drawn, parts = payload(r, g).decode("cp932"), wrap.layout(r, r["en"])
        if g in wrap.FIELDS:
            if g in wrap.WRAPS:  # one template over two rows, broken by the box
                width = wrap.LIMITS[g][0]
                drawn = "\n".join(drawn[i:i+width] for i in range(0, len(drawn), width))
        elif len(parts) > 1:
            drawn = "\n".join(parts)
        for code in (*NAMES, *NAMES.values()):
            drawn = drawn.replace(code, "x" * wrap.NAME)
        for n, box in enumerate(marker.variants(r, g), 1):
            jp, en = marker.boxed(r, box, drawn, wrap.LIMITS[box][0])
            lines.append("\t".join((r["id"] + f"#{n}" * (n > 1), box, jp, en.rstrip(" ").replace("\n", r"\n"))))
        if name == "DPK":
            at = key(name, r["offset"])
        elif len(payload(r, g)) > r["max"]:
            path = marker.path_for(r)
            data = files.setdefault(path, (tree / path).read_bytes())
            at = struct.unpack_from("<I", data, r["ptr"][0])[0]  # moved into the executable
        else:
            at = key(name, int(r["id"].split("_")[1], 16))
        places.append(f"{r['id']}\t{at:X}")
        texts.append("\t".join((r["id"], g, r["jp"], r["en"])))
    (out / "strings.tsv").write_text("\n".join(places) + "\n", "utf8")
    (out / "text.tsv").write_text("\n".join(texts) + "\n", "utf8")
    (out / "lines.tsv").write_text("\n".join(lines) + "\n", "utf8")


def apply(tree, log=None):
    log = writes.Log() if log is None else log
    engine(tree, log)
    text(tree, log)
    movies(tree, log)
