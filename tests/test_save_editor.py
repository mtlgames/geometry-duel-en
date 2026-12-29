"""Unit tests for the Phase 2 Geometry Duel save editor (tools/debug/save.py)."""
from __future__ import annotations

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/debug"))
import save  # noqa: E402


def _make_synthetic_mcd() -> bytes:
    """Build a minimal valid 128 KB PS1 memory card containing a 4-block BISLPS-01575GMD-DATA file."""
    mcd = bytearray(save.MCD_SIZE)
    mcd[0:2] = b"MC"
    mcd[0x7F] = 0x0E

    # Allocate blocks 1..4 to BISLPS-01575GMD-DATA
    for i, blk in enumerate((1, 2, 3, 4)):
        ent = bytearray(128)
        ent[0] = 0x51 if i == 0 else (0x53 if i == 3 else 0x52)
        if i == 0:
            struct.pack_into("<I", ent, 4, save.FILE_SIZE)
            ent[0x0A : 0x0A + len(save.SAVE_FILENAME)] = save.SAVE_FILENAME
        nxt = 0xFFFF if i == 3 else blk  # 0-based index of next block (blk is 1-based, so blk = next 0-based)
        struct.pack_into("<H", ent, 8, nxt)
        xor = 0
        for b in ent[:0x7F]:
            xor ^= b
        ent[0x7F] = xor
        mcd[blk * 128 : (blk + 1) * 128] = ent

    # Minimal valid save payload in slot 0
    buf = bytearray(save.FILE_SIZE)
    buf[0:4] = b"SC\x13\x04"
    so = save.SLOT_OFFS[0]
    struct.pack_into("<HHI", buf, so + save.OFF_HP, 15, 18, 150)
    struct.pack_into("<I", buf, so + save.OFF_ADV_INIT, 1)
    save.write_fixed_str(buf, so + save.OFF_HERO_NAME, 26, "ライド")
    save.write_fixed_str(buf, so + save.OFF_NAVI_NAME, 26, "ナビ")
    struct.pack_into("<H", buf, so + save.OFF_GMS + 2, 5)
    save.fix_slot_header_and_checksums(buf, 0)
    return bytes(save.inject_save_file(bytes(mcd), [1, 2, 3, 4], bytes(buf)))


def test_save_roundtrip_and_checksums(tmp_path: Path):
    src = tmp_path / "base.mcd"
    dst = tmp_path / "edited.mcd"
    src.write_bytes(_make_synthetic_mcd())

    rc = save.main([
        "edit", str(src), str(dst),
        "--slot", "0",
        "--hp", "99",
        "--memory", "50",
        "--money", "99999",
        "--all-gms", "3",
        "--clear-count", "2",
        "--chapter", "15",
        "--hero", "テスト",
        "--navi", "ナビ子",
        "--deck-name", "0", "カスタム",
    ])
    assert rc == 0

    _, buf = save.extract_save_file(dst.read_bytes())
    info = save.verify_slot(buf, 0)
    assert info["occupied"] == 1
    assert info["checksum_ok"] is True
    assert info["hp"] == 99
    assert info["memory"] == 50
    assert info["money"] == 99999
    assert info["actual_gms"] == 204 * 3
    assert info["hdr_gms"] == 204 * 3
    assert info["clear_cnt"] == 2
    assert info["chapter"] == 15
    assert info["hero"] == "テスト"
    assert info["navi"] == "ナビ子"
    assert info["deck_names"][0] == "カスタム"


def test_base_save_fixture_if_present():
    base = ROOT / "work/saves/base.mcd"
    if not base.exists():
        return
    _, buf = save.extract_save_file(base.read_bytes())
    info = save.verify_slot(buf, 0)
    assert info["occupied"] == 1
    assert info["checksum_ok"] is True
    assert info["actual_gms"] == info["hdr_gms"]
