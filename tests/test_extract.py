"""Coverage and byte identity against a fresh extraction of the hashed disc."""
import json
import re
import struct
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import extract as x  # noqa: E402


@pytest.fixture(scope="module")
def original():
    x.check_rom.check()
    with TemporaryDirectory() as tmp:
        x.build.unpack(Path(tmp))
        tree = Path(tmp) / "tree"
        blobs = {p.stem: p.read_bytes() for p in (tree / "BIN").glob("*.BIN")}
        blobs["EXE"] = (tree / x.EXE).read_bytes()
        blobs["DPK"] = (tree / x.DPK).read_bytes()
        return blobs, x.extract(tree)


def test_script_matches_dump(original):
    _, files = original
    assert len(files) == 342
    ids = set()
    for key, rows in files.items():
        saved = json.loads((ROOT / "script" / f"{key}.json").read_text(encoding="utf-8"))
        assert len(saved) == len(rows) > 0
        for actual, fresh in zip(saved, rows, strict=True):
            assert actual["id"] not in ids
            ids.add(actual["id"])
            assert isinstance(actual["en"], str)
            for field in ("id", "offset", "max", "jp", "ptr", "speaker"):
                assert actual.get(field) == fresh.get(field), (key, field)
            if fresh["status"] == "data":
                assert actual["status"] == "data" and actual["notes"]
    assert len(ids) == 2999


# Counts and payload bytes, excluding NULs and padding. Count each physical
# copy even when the game uses identical labels in multiple overlays.
EXPECTED = {
    "EXE": (572, 37277), "ADV": (174, 3728), "ENTRY": (20, 7360),
    "FIGHT": (32, 904), "GALLERY": (1, 54), "MEMEDIT": (52, 7976),
    "SAVELOAD": (41, 1102), "STFROL": (0, 0), "TITLE": (13, 180),
    "TRADE": (45, 1194), "VERSUS": (37, 940), "DPK": (2012, 102258),
}


def rows_for(files, name):
    if name == "DPK":
        return [r for k, rows in files.items() if k.startswith("dpk/") for r in rows]
    return files.get(name, [])


@pytest.mark.parametrize("name", EXPECTED)
def test_original_roundtrip_and_coverage(original, name):
    blobs, files = original
    blob = blobs[name]
    rows = rows_for(files, name)
    mask = bytearray(len(blob))
    previous_end = total = 0
    for r in sorted(rows, key=lambda r: r["offset"]):
        start = r["offset"]
        end = start + r["max"] + 1
        assert previous_end <= start < end <= len(blob), r["id"]
        previous_end = end
        slot = blob[start:end]
        raw = slot[:slot.index(0)]
        table = x.codec(r["box"])
        assert table.decode(raw, length=len(raw)) == (r["jp"], len(raw))
        assert table.encode(r["jp"]) == raw
        assert raw.ljust(len(slot), b"\0") == slot
        # Cross-check with the platform codec so [XX] escapes cannot hide
        # valid Japanese or an unexpectedly truncated control.
        expected = raw.decode("cp932").replace("\r\n", "{br}")
        if r["box"] == "dialogue":
            expected = expected.replace("※", "{hero}").replace("＃", "{navi}")
        assert r["jp"] == expected, r["id"]
        total += len(raw)
        mask[start:start + len(raw)] = b"\1" * len(raw)
    assert (len(rows), total) == EXPECTED[name]

    base = 0xF800 if name == "EXE" else 0xC6690
    # Every nonzero byte in each pool must be text, including lone symbols.
    for start, end, _ in x.POOLS.get(name, []):
        for p in range(start - base, end - base):
            assert not blob[p] or mask[p], (name, hex(p + base))

    # Independently sweep the entire image of each binary and live DPK
    # sectors, including gaps, code and structures. The exceptions are
    # diagnostics, and two copies of a glyph index table in the EXE.
    excluded = {
        "EXE": [(0x10158, 0x1018C), (0x19EA8, 0x1A580), (0x89000, 0x89200)],
        "ADV": [(0xC6870, 0xC68A0), (0xC68B0, 0xC68E8), (0xC6970, 0xC69A4),
                (0xC6B7C, 0xC6BAC), (0xC7994, 0xC79D8), (0xC7A60, 0xC7A8C),
                (0xC7CE0, 0xC7DEC)],
    }
    probe = blob[:523 * 2048] if name == "DPK" else blob
    kana = rb"(?:\x82[\x9f-\xf1]|\x83[\x40-\x7e\x80-\x96]){3,}"
    for m in re.finditer(kana, probe):
        if not all(mask[m.start():m.end()]):
            assert any(a <= m.start() + base and m.end() + base <= b
                       for a, b in excluded.get(name, [])), (name, hex(m.start() + base))
    for word in ("戻る", "ライド", "ナビ", "デッキ", "マリエ", "サラ", "ミサキ", "イズル", "ゾフィ",
                 "トニー", "キーベ", "ドーナン"):
        for m in re.finditer(re.escape(word.encode("cp932")), probe):
            assert all(mask[m.start():m.end()]), (name, word, hex(m.start() + base))


def test_dpk_every_slot(original):
    blobs, files = original
    archive = blobs["DPK"]
    next_sector = 0
    counts = Counter()
    for i in range(332):
        sector, size, filename = struct.unpack_from("<II16s", blobs["ADV"], 0x18E78 + 24 * i)
        assert sector == next_sector
        next_sector += (size + 2047) // 2048
        assert (size - 36) % 314 == 0
        start = sector * 2048
        scene = filename.split(b".")[0].decode("ascii")
        rows = files[f"dpk/{scene}"]
        slots = {start: ("event_title", 24)}
        for p in range(start + 36, start + size, 314):
            counts["records"] += 1
            counts["links"] += bool(archive[p + 0xCC])
            slots[p + 4] = ("dialogue", 199)
            for off in (0xD8, 0xED, 0x102):
                slots[p + off] = ("choice", 20)
        assert {r["offset"]: (r["box"], r["max"]) for r in rows} == {
            p: info for p, info in slots.items() if any(archive[p:p + info[1] + 1])
        }
        for row in rows:
            counts[row["box"]] += 1
            counts.update(re.findall(r"\{\w+\}", row["jp"]))
    assert next_sector == 523
    assert counts == {"records": 2017, "links": 134, "event_title": 5, "dialogue": 1958,
                      "choice": 49, "{hero}": 17, "{navi}": 5, "{br}": 1854}


def test_pointer_targets_and_fixed_tables(original):
    blobs, files = original
    for name, rows in files.items():
        if name.startswith("dpk/"):
            continue
        base = 0x8000F800 if name == "EXE" else 0x800C6690
        for row in rows:
            for p in row.get("ptr", []):
                assert struct.unpack_from("<I", blobs[name], p)[0] == base + row["offset"]
    exe = files["EXE"]
    ptrs = {p + 0xF800 for r in exe for p in r.get("ptr", [])}
    assert len(ptrs) == 1010
    for a, b in [(0x5905C, 0x59070), (0x6C004, 0x6C328), (0x6CB04, 0x6CE34)]:
        assert set(range(a, b, 4)) <= ptrs
    for i in range(281):
        assert {0x6CE38 + i * 12, 0x6CE3C + i * 12} <= ptrs
    assert set(range(0x74B9C, 0x74C30, 4)) <= ptrs
    assert sum(0x6C658 <= r["offset"] + 0xF800 < 0x6CB04 for r in exe) == 38
    for i in range(27):
        assert {0xDC597 + i * 398, 0xDC674 + i * 398} <= {
            r["offset"] + 0xC6690 for r in files["ADV"]}
    for name in ("ENTRY", "MEMEDIT"):
        assert sum(r["box"] == "keyboard_grid" and r["status"] == "data"
                   for r in files[name]) == 6


def test_dump_preserves_translation(tmp_path):
    existing = tmp_path / "EXE.json"
    existing.write_text('[{"en":"Mine"}]', encoding="utf-8")
    with pytest.raises(FileExistsError):
        x.dump({"EXE": []}, tmp_path)
    assert json.loads(existing.read_text()) == [{"en": "Mine"}]
