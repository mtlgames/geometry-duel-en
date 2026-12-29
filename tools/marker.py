"""Build a separate, in-place English stress disc and check measured windows."""
import argparse
import json
from pathlib import Path
import string
import subprocess
import sys
from tempfile import TemporaryDirectory

import build
import check_rom
import extract

ROOT = build.ROOT
OUT = ROOT / "build/marker"
QA = ROOT / "work/qa"
BOXES = ROOT / "docs/boxes.tsv"
TOOLS = ROOT / "tools"
ALPHABET = string.digits + string.ascii_uppercase + string.ascii_lowercase
TORTURE = "".join(map(chr, range(32, 127))) + "  Mix  Wm  ypqgj"


def font():
    data = bytearray()
    for line in (TOOLS / "latin.txt").read_text("ascii").splitlines():
        if line.startswith("##"):
            continue
        label, bits = line.split()
        glyph = bytes.fromhex(bits)
        code = len(data) // 16 + 32
        if label != ("." if code == 32 else chr(code)) or not 7 <= len(glyph) <= 9 or max(glyph) >= 32:
            raise ValueError(f"Invalid glyph for ASCII {code}: {line}")
        data.extend((b"\0" + glyph).ljust(16, b"\0"))
    if len(data) != 95 * 16:
        raise ValueError("Incomplete Latin font")
    return data


def engine(tree):
    exe = tree / extract.EXE
    original = exe.read_bytes()
    if original[0xca88:0xca90] != bytes.fromhex("c07e6224ffff4230"):
        raise ValueError("Unexpected renderer at 8001c288")
    raw = tree / "latin.raw"
    raw.write_bytes(font())
    subprocess.run([TOOLS / "armips/armips.exe", TOOLS / "halfwidth.asm", "-erroronwarning"],
                   cwd=tree, check=True)
    raw.unlink()
    patched = exe.read_bytes()
    if len(patched) != len(original) or patched[0xca88:0xca90] == original[0xca88:0xca90]:
        raise ValueError("Engine patch missing")
    for a, b in [(0, 0xca88), (0xca90, 0x11f14), (0x12914, len(original))]:
        if original[a:b] != patched[a:b]:
            raise ValueError("Unexpected engine write")


def group(r):
    name, _, addr = r["id"].partition("_")
    box = r["box"]
    if r["status"] == "data":
        return None
    if name == "DPK":
        return box
    pos = int(addr, 16) & 0xfffff
    if box == "save_slot":
        return "slot_count" if "煎餅" in r["jp"] else box
    if box in ("trade_menu", "versus_menu", "save_menu"):
        if "枚" in r["jp"]:
            return None  # overwritten slot buffers
        if pos >= {"TRADE": 0xc67a0, "VERSUS": 0xc679c, "SAVELOAD": 0xc6754}[name]:
            return name.lower() + "_message"
        if name == "VERSUS" and pos < 0xc66f0:
            return "versus_status"
        if name != "VERSUS" and pos < 0xc66b4:
            return "confirm"
    if box == "shop_menu":
        if pos == 0xc6e2c:
            return "shop_divider"
        if pos < 0xc6e2c:
            return "shop_total"
        if pos >= 0xc6e7c:
            return "shop_upgrade"
    if box == "title_menu" and pos < 0xc66d0:
        return "title_confirm" if pos < 0xc66b8 else "title_sub"
    if box == "deck_message" and pos < 0xc6788:
        return "deck_confirm"
    if box == "entry_prompt" and pos == 0xc6700:
        return "navi_prompt"
    if box == "battle_status" and pos == 0xc6dc0:
        return "status_count"
    if box == "deck_menu" and pos in (0xc6a0c, 0xc66f8):
        return "deck_back"
    if box == "deck_message" and pos in (0xc68a0, 0xc6928, 0xc6950):
        return "deck_format"
    if box == "battle_label":
        if pos in (0x6c658, 0x6c66d, 0x6c682, 0x6c754, 0x6c7e7):
            return "pause"
        if pos in (0x6c769, 0x6c7fc):
            return "toggle"
        if pos >= 0x6cad8:
            return "battle_command"
    if box == "battle_menu" and pos >= 0x6c99c:
        return "battle_selection"
    if box == "home" and pos == 0xc6bf4:
        return None
    return box


def rows():
    for path in sorted((ROOT / "script").rglob("*.json")):
        for r in json.loads(path.read_text("utf8")):
            g = group(r)
            if g:
                yield r, g


def budgets():
    result = {}
    for line in BOXES.read_text("utf8").splitlines():
        if not line or line.startswith("#"):
            continue
        g, wrap, width, shot, note = line.split("\t")
        if g in result:
            raise ValueError(f"Duplicate box {g}")
        result[g] = int(width), int(note.split()[0])
    return result


# The help viewer measures these even though we found no live consumer.
INACTIVE = {"card_flavor", "battle_type", "battle_label"}


def variants(r, g):
    """Export shared rows once per layout. Use the smallest budget at insertion."""
    yield g
    if g == "speaker":
        yield "story_speaker"
    if g == "dialogue":
        yield "portrait_body"
        if r["id"].lower().startswith("dpk_99000t_"):
            yield "profile_body"
    if g == "card_name":
        yield "fight_card"
        yield "deck_card"
    if g == "skill_effect":
        yield "fight_effect"
    if g == "skill_name":
        yield "fight_skill"
    if g == "keyboard_tabs" and r["id"].startswith("MEMEDIT"):
        yield "rename_tabs"
    if g in ("save_slot", "slot_count") and not r["id"].startswith("SAVELOAD"):
        yield r["id"].split("_")[0].lower() + "_slot"


def markers():
    limits = budgets()
    for i, (r, g) in enumerate(rows()):
        a, b = divmod(i, len(ALPHABET))
        tag = ALPHABET[a] + ALPHABET[b]
        width, height = min(limits[v] for v in variants(r, g))
        n = min(r["max"] & ~1, width * height)
        label = f"[{tag}]" if n >= 4 else tag
        text = (label + " The quick brown fox jumps over the lazy dog. " * 6)[:n]
        if n > 4:
            text = text[:-1] + "W"
        if r["id"] == "DPK_01001S_000":
            text = (label + TORTURE).ljust(n, "W")
        if r["id"] == "DPK_TU_805_000":
            text = label + "  {hero}and {navi}here! \r\n" + "W" * width
        if g == "pack_description":
            text = "\r\n".join(text[i:i+width-1] + "W" for i in range(0, n, width))
        if g == "slot_count":
            text = " " * 26 + tag[0] + ":" + " " * 10 + tag
        if g == "name_default" and n >= 6:
            text = label + "x "
        if g == "toggle":
            text = "  " + label + tag + "/ " + label
        if g == "battle_menu":
            text = " " + text + " "
        if g == "status_count":
            text = text + "    / "
        if g == "deck_format":
            text = " " * 20 + (label + " The quick brown fox")[:n-20]
            if n == 22:
                text = " " * 20 + tag
        if g == "gallery_exit":
            text = text[:30] + "      " + label + "          " + label
        yield r, g, tag, text


def path_for(r):
    name = r["id"].split("_")[0]
    return {"DPK": extract.DPK, "EXE": extract.EXE}.get(name, f"BIN/{name}.BIN")


def payload(text):
    return text.replace("{hero}", "※").replace("{navi}", "＃").encode("cp932")


def insert(tree):
    files = {}
    for r, g, tag, text in markers():
        path = tree / path_for(r)
        if path not in files:
            files[path] = bytearray(path.read_bytes())
        data = files[path]
        start, size = r["offset"], r["max"] + 1
        orig = extract.codec(r["box"]).encode(r["jp"])
        encoded = payload(text)
        if data[start:start+size] != orig.ljust(size, b"\0") or len(encoded) >= size or len(encoded) % 2:
            raise ValueError(f"Bad slot {r['id']}")
        data[start:start+size] = encoded.ljust(size, b"\0")
    for path, data in files.items():
        path.write_bytes(data)
    engine(tree)


def boxed(r, g, text, width):
    """(jp, text) for boxes.py: what the box draws of the Japanese and of a string of ours."""
    jp = r["jp"].replace("{br}", r"\n").replace("{hero}", "ライド").replace("{navi}", "ナビ")
    if g == "battle_menu":
        jp, text = jp.strip(), text.strip()
    if g == "status_count":
        jp, text = jp[:6], text[:12]
    if g in ("navi_prompt", "rename_prompt", "location"):
        # Original uploads only this prefix. Never trim English.
        jp = jp.encode("cp932")[:width].decode("cp932", "ignore")
    return jp, text


def export():
    QA.mkdir(parents=True, exist_ok=True)
    limits = budgets()
    with (QA / "markers.tsv").open("w", encoding="utf8", newline="\n") as out, \
            (QA / "inactive.tsv").open("w", encoding="utf8", newline="\n") as inactive:
        for r, g, tag, text in markers():
            if g in INACTIVE:
                print(tag, r["id"], g, sep="\t", file=inactive)
            width, height = limits[g]
            jp, text = boxed(r, g, text, width)
            text = text.replace("{hero}", "Floyd ").replace("{navi}", "Sky ")
            en = r"\n".join(line[i:i+width] for line in text.split("\r\n")
                            for i in range(0, len(line), width))
            if en.count(r"\n") >= height:
                raise ValueError(f"Too many lines: {r['id']}")
            for n, variant in enumerate(variants(r, g), 1):
                suffix = f"#{n}" if n > 1 else ""
                print(tag + ":" + r["id"] + suffix, variant, jp, en, sep="\t", file=out)


def verify():
    """Check the built disc, then the cold-boot images and the real font pixels."""
    from PIL import Image

    image = OUT / "geometry_duel_en.bin"
    proof = QA / "marker"
    if image.stat().st_size != build.ORIGINAL.stat().st_size:
        raise ValueError("Marker disc size changed")
    # Check every marked field against a fresh unpack of the actual disc.
    lines = {}
    with TemporaryDirectory(dir=ROOT / "work") as tmp:
        build.run_tool("dumpsxiso", "-x", "tree", image.with_suffix(".cue"), cwd=tmp)
        tree = Path(tmp) / "tree"
        files = {}
        for r, _, _, text in markers():
            path = path_for(r)
            if path not in files:
                files[path] = (tree / path).read_bytes()
            start, size = r["offset"], r["max"] + 1
            if files[path][start:start+size] != payload(text).ljust(size, b"\0"):
                raise ValueError(f"Marker missing from disc: {r['id']}")
            lines[r["id"]] = text
        if font() not in files[extract.EXE][0x11f14:0x12914]:
            raise ValueError("Missing font on disc")
    torture = lines["DPK_01001S_000"]
    if len(torture) != 168 or TORTURE not in torture:
        raise ValueError("Missing glyph test")
    log = (proof / "adv_tutorial_menu/log.txt").read_text("utf8")
    if b"Floyd and Sky here!".hex() not in log:
        raise ValueError("Player-name expansion missing")
    if "final frame 2612" not in (proof / "smoke/log.txt").read_text("utf8"):
        raise ValueError("Boot route incomplete")
    with Image.open(proof / "smoke/final.png") as title:
        if title.convert("L").getextrema()[1] < 200:
            raise ValueError("Blank smoke frame")
    glyphs = font()
    with Image.open(proof / "adv_ch01_opening/final.png") as shot:
        pixels = shot.convert("RGB").load()
        for i, ch in enumerate(torture):
            for y in range(9):
                bits = glyphs[(ord(ch)-32)*16+1+y]
                for x in range(6):
                    pixel = pixels[34 + (i%42)*6 + x, 172 + (i//42)*13 + y]
                    if (pixel[1] > 200) != bool(bits & (16 >> x)):
                        raise ValueError(f"Glyph mismatch at {i} ({ch!r}), {x},{y}")
    print(f"Verified {len(lines)} markers on disc and all 168 glyph positions in-game", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["build", "check", "export"])
    action = p.parse_args().action
    export()
    if action == "build":
        check_rom.check()
        with TemporaryDirectory(dir=ROOT / "work") as tmp:
            stage = Path(tmp)
            build.unpack(stage)
            insert(stage / "tree")
            print(build.repack(stage, OUT))
    if action == "check":
        verify()
        subprocess.run([sys.executable, "-X", "utf8", TOOLS / "skill.py", "boxes.py",
                        QA / "markers.tsv", BOXES], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
