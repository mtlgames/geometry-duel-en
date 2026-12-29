"""Stress-disc contracts that do not require the QA tour or assembler."""
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import marker  # noqa: E402


def test_latin_glyphs():
    data = marker.font()
    assert len(data) == 95 * 16 and not any(data[:16])
    assert max(data) <= 31  # two 5-pixel glyphs and a gutter in 11 bits
    assert len({bytes(data[i:i+16]) for i in range(0, len(data), 16)}) == 95


def test_stress_disc_fields_and_display_groups():
    ids, tags, groups = set(), set(), Counter()
    inactive = Counter()
    for r, g, tag, text in marker.markers():
        key = r["id"]
        assert key not in ids and tag not in tags and tag in text, key
        ids.add(key)
        tags.add(tag)
        assert r["status"] != "data"
        data = marker.payload(text)
        assert len(data) % 2 == 0 and len(data) <= r["max"] and b"\0" not in data, key
        groups.update(marker.variants(r, g))
        if g in marker.INACTIVE:
            inactive[g] += 1
        if g == "slot_count":
            assert len(data) == 40 and data[:26] == b" " * 26 and data[28:38] == b" " * 10
        if g == "pack_description":
            assert [len(line) for line in data.split(b"\r\n")] == [26] * 4
        if g == "battle_menu":
            assert len(data) == 10 and data[0] == data[-1] == 32
        if g == "toggle":
            assert tag in text[2:8] and tag in text[10:14]
        if g == "deck_format":
            assert text.startswith(" " * 20)
    assert len(ids) == 2944
    assert "MEMEDIT_800C6A0C" in ids
    assert set(groups) == set(marker.budgets())
    assert inactive == {"card_flavor": 189, "battle_type": 4, "battle_label": 13}
    assert groups["dialogue"] == 1958 and groups["choice"] == 49


def test_ascii_and_name_probes():
    by_id = {r["id"]: text for r, _, _, text in marker.markers()}
    probe = by_id["DPK_01001S_000"]
    assert len(probe) == 42 * 4 and "  " in probe
    assert set(probe.encode("ascii")) == set(range(32, 127))
    mixed = marker.payload(by_id["DPK_TU_805_000"])
    assert "※".encode("cp932") in mixed and "＃".encode("cp932") in mixed
    assert all(len(line) % 2 == 0 for line in mixed.split(b"\r\n"))
