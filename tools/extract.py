"""Dump Geometry Duel's script and UI from a fresh unpack of the original disc."""
import argparse
import json
import re
import struct
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import build
import check_rom
from tbl import Table

EXE = "SLPS_015.75"
DPK = "ADV/DPK.VDF"
OVERLAY = 0xC6690
FAT = 0xDF508 - OVERLAY


def japanese(dialogue=False):
    """Build the Thingy table from CP932. Only dialogue expands player names."""
    lines = ["0D0A={br}", r"20=\s"]
    lines.extend(f"{c:02X}={chr(c)}" for c in range(33, 127))
    for high in (*range(0x81, 0xA0), *range(0xE0, 0xF0)):
        for low in range(0x40, 0xFD):
            code = bytes([high, low])
            try:
                char = code.decode("cp932")
            except UnicodeDecodeError:
                continue
            if dialogue:
                char = {"※": "{hero}", "＃": "{navi}"}.get(char, char)
            lines.append(f"{code.hex()}={char}")
    return Table(lines)


JP = japanese()
DIALOGUE = japanese(True)


def codec(box):
    return DIALOGUE if box == "dialogue" else JP


# Half-open ranges of word-aligned C strings, in RAM minus 0x80000000.
# Gaps include jump tables, paths, printf diagnostics and nonzero linker fill.
POOLS = {
    "EXE": [
        (0x10000, 0x1003C, "deck_default"),
        (0x1034C, 0x178C0, "card_flavor"),
        (0x17B44, 0x189F0, "card_name"),
        (0x189F0, 0x1994C, "skill"),
        (0x1994C, 0x19BCC, "controls"),
        (0x19BCC, 0x19BFC, "battle_type"),
        (0x1B054, 0x1B078, "hex_table"),
    ],
    "ADV": [
        (0xC692C, 0xC6939, "name_default"),
        (0xC6BF4, 0xC6C60, "home"),
        (0xC6CA8, 0xC6E08, "shopkeeper"),
        (0xC6E08, 0xC6E5C, "shop_menu"),
        (0xC6E7C, 0xC6EB4, "shop_menu"),
        (0xC73DC, 0xC7588, "location"),
        (0xC7588, 0xC7818, "speaker"),
        (0xC7898, 0xC78DC, "center"),
        (0xC798C, 0xC7994, "win_loss"),
        (0xC7A00, 0xC7A60, "gamble"),
        (0xC7AE8, 0xC7B1C, "pre_duel"),
        (0xC7B1C, 0xC7B48, "tutorial"),
    ],
    "ENTRY": [
        (0xC66B8, 0xC66E0, "keyboard_tabs"),
        (0xC66E0, 0xC6728, "entry_prompt"),
        (0xC6748, 0xC67E8, "entry_menu"),
        (0xC67E8, 0xC83BC, "keyboard_grid"),
    ],
    "FIGHT": [
        (0xC69E8, 0xC6DA2, "battle_help"),
        (0xC6DA4, 0xC6DD3, "battle_status"),
    ],
    "GALLERY": [(0xC6718, 0xC674F, "gallery_exit")],
    "MEMEDIT": [
        (0xC6690, 0xC6700, "deck_menu"),
        (0xC6700, 0xC6778, "deck_digits"),
        (0xC6778, 0xC69A0, "deck_message"),
        (0xC69B8, 0xC69F4, "deck_default"),
        (0xC6A0C, 0xC6A14, "deck_menu"),
        (0xC6A6C, 0xC6A84, "deck_message"),
        (0xC6AA0, 0xC6AD8, "deck_message"),
        (0xC6AD8, 0xC86AB, "keyboard_grid"),
        (0xC86AC, 0xC86D4, "keyboard_tabs"),
        (0xC86D4, 0xC86F8, "rename_prompt"),
    ],
    "SAVELOAD": [
        (0xC66A8, 0xC6A8C, "save_menu"),
        (0xC6AE4, 0xC6AE8, "zero"),
        (0xC6B00, 0xC6B44, "card_header"),
        (0xC6B44, 0xC6BE0, "save_slot"),
    ],
    "TITLE": [
        (0xC66A4, 0xC6740, "title_menu"),
        (0xC6750, 0xC6790, "title_prompt"),
    ],
    "TRADE": [
        (0xC66A4, 0xC6B80, "trade_menu"),
        (0xC6BC8, 0xC6C24, "save_slot"),
        (0xC6C24, 0xC6C28, "zero"),
    ],
    "VERSUS": [
        (0xC66A4, 0xC6A70, "versus_menu"),
        (0xC6AA0, 0xC6AF8, "save_slot"),
        (0xC6AF8, 0xC6AFC, "zero"),
    ],
}

# Start, count, stride. Keep unused entries in the layout, out of translation.
INLINE = {
    "EXE": [
        (0x6C658, 21, 21, "battle_label"),
        (0x6C814, 11, 49, "battle_menu"),
        (0x6CA30, 8, 21, "battle_command"),
        (0x6CAD8, 2, 21, "battle_label"),
    ],
    "ENTRY": [(0xCE3B0, 2, 25, "name_default")],
}

DATA = {
    "hex_table": "Psy-Q fullwidth hex lookup",
    "keyboard_grid": "Character picker table, adapt with the input engine",
    "deck_digits": "Padded digit sequence",
    "zero": "Fullwidth numeric template",
    "card_header": "BIOS SC title, copied as 64 bytes of padded CP932",
}


def binary_slots(name, blob, base):
    skill_names = set()
    if name == "EXE":
        for addr in range(0x6CE38, 0x6DB60, 12):
            skill_names.add(struct.unpack_from("<I", blob, addr - base)[0] - 0x80000000)
    for start, stop, box in POOLS[name]:
        pos = start
        while pos < stop:
            end = base + blob.index(0, pos - base, stop - base)
            # Do not count alignment as writable space. Some gaps have their
            # own pointers to an empty C string, others contain garbage.
            if end > pos:
                kind = box
                if box == "skill":
                    kind = "skill_name" if pos in skill_names else "skill_effect"
                yield pos, end - pos + 1, kind
            pos = (end + 4) & ~3
    for start, count, size, box in INLINE.get(name, []):
        for i in range(count):
            yield start + i * size, size, box
    if name == "ADV":
        for i in range(27):
            record = 0xDC590 + 398 * i
            yield record + 7, 19, "pack_name"
            yield record + 228, 170, "pack_description"


def entry(raw, key, offset, box, lang, speaker=""):
    payload, nul, pad = raw.partition(b"\0")
    if not nul or any(pad):
        raise ValueError(f"{key}: invalid field boundary or nonzero padding")
    if not payload:
        return None
    table = codec(box)
    jp, used = table.decode(payload, length=len(payload))
    if used != len(payload) or table.encode(jp) != payload:
        raise ValueError(f"{key}: failed roundtrip")
    reason = DATA.get(box)
    if key == "EXE_8006C7BD" or jp == "００００００":
        reason = "Fullwidth digits for numeric display"
    if not jp.strip():
        reason = "Blank spacing or clear buffer"
    return {
        "id": key, "offset": offset, "max": len(raw) - 1, "box": box,
        "speaker": speaker, "jp": jp, lang: "",
        "status": "data" if reason else "todo", "notes": reason or "",
    }


def binary(name, blob, lang):
    # EXE file offset 0x800 maps to RAM 0x80010000.
    base = 0x10000 - 0x800 if name == "EXE" else OVERLAY
    pointers = defaultdict(list)
    # Search at every byte. In the EXE the load header, instruction pairs
    # and bitmap font all produce spurious hits (even word-aligned ones).
    for m in re.finditer(rb"(?=(...\x80))", blob, re.DOTALL):
        where = base + m.start()
        if name == "EXE" and not (0x5905C <= where < 0x59070 or where >= 0x6BCD0):
            continue
        target = int.from_bytes(m[1], "little") - 0x80000000
        if base <= target < base + len(blob):
            pointers[target].append(m.start())
    rows = []
    for addr, size, box in binary_slots(name, blob, base):
        off = addr - base
        key = f"{name}_80{addr:06X}"
        row = entry(blob[off:off + size], key, off, box, lang)
        if not row:
            continue
        if addr in pointers:
            row["ptr"] = pointers[addr]
        rows.append(row)
    return rows


def scenes(adv, vdf, speakers, lang):
    for i in range(332):
        sector, size, filename = struct.unpack_from("<II16s", adv, FAT + i * 24)
        filename = filename.partition(b"\0")[0].decode("ascii")
        if not re.fullmatch(r"[A-Za-z0-9_]+\.DPK", filename) or size < 36 or (size - 36) % 314:
            raise ValueError(f"Invalid DPK entry {i}: {filename}, {size}")
        scene = filename[:-4]
        start = sector * 2048
        rows = []

        def field(pos, length, suffix, box, speaker=""):
            row = entry(vdf[pos:pos + length], f"DPK_{scene}_{suffix}", pos, box, lang, speaker)
            if row:
                rows.append(row)

        field(start, 25, "title", "event_title")
        for index, pos in enumerate(range(start + 36, start + size, 314)):
            speaker_addr = struct.unpack_from("<I", adv, 0xDB9E8 - OVERLAY + vdf[pos] * 16)[0]
            speaker = speakers[speaker_addr]
            # +0xcc starts a link ID, even if the next few bytes look empty.
            field(pos + 4, 200, f"{index:03d}", "dialogue", speaker)
            for choice in range(3):
                field(pos + 216 + choice * 21, 21, f"{index:03d}_c{choice + 1}", "choice")
        yield f"dpk/{scene}", rows


def extract(tree, lang="en"):
    if not re.fullmatch("[a-z]{2}", lang) or lang in {"id", "jp"}:
        raise ValueError("Expected a two-letter target field distinct from id and jp")
    files = {}
    for name in POOLS:
        path = EXE if name == "EXE" else f"BIN/{name}.BIN"
        files[name] = binary(name, (tree / path).read_bytes(), lang)
    speakers = {0x80000000 + OVERLAY + r["offset"]: r["jp"] for r in files["ADV"]}
    for key, rows in scenes((tree / "BIN/ADV.BIN").read_bytes(), (tree / DPK).read_bytes(), speakers, lang):
        if key in files:
            raise ValueError(f"duplicate {key}")
        files[key] = rows
    return files


def dump(files, out):
    for key, rows in files.items():
        path = out / f"{key}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8", newline="\n") as f:
            json.dump(rows, f, indent=1, ensure_ascii=False)
            f.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=build.ROOT / "script")
    parser.add_argument("--lang", default="en")
    args = parser.parse_args()
    if any(args.out.rglob("*.json")):
        parser.error(f"{args.out} already contains JSON. Choose an empty --out to preserve translations.")
    check_rom.check()
    with TemporaryDirectory() as tmp:
        build.unpack(Path(tmp))
        files = extract(Path(tmp) / "tree", args.lang)
    dump(files, args.out)
    print(f"{len(files)} files, {sum(map(len, files.values()))} entries in {args.out}")


if __name__ == "__main__":
    main()
