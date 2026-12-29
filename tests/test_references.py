"""The original's code against what the build moves and patches: nothing still builds the address of a moved string, and
nothing jumps into the middle of a hook or into the code the patches replace."""
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build  # noqa: E402
import extract  # noqa: E402
import insert  # noqa: E402
import phase7  # noqa: E402

REACH = 16  # instructions between lui and the low half
DEAD = range(0x80021714, 0x80022250)  # the debug function under the patches, never called: docs/re/memory-map.md


@pytest.fixture(scope="module")
def files():
    """{name: (base address, original bytes)} of the executable and every overlay."""
    (build.ROOT / "work").mkdir(exist_ok=True)
    with TemporaryDirectory(dir=build.ROOT / "work") as tmp:
        build.unpack(Path(tmp))
        tree = Path(tmp) / "tree"
        out = {p.stem: (insert.OVERLAY, p.read_bytes()) for p in sorted((tree / "BIN").glob("*.BIN"))}
        return out | {"EXE": (insert.EXE_BASE, (tree / extract.EXE).read_bytes())}


def words(data):
    return struct.unpack(f"<{len(data) // 4}I", data[:len(data) & ~3])


def built_addresses(data):
    """{address: [file offset of the lui]} for lui + addiu/ori/load/store pairs."""
    code, out = words(data), {}
    for i, w in enumerate(code):
        if w >> 26 != 0x0F:
            continue
        reg, high = w >> 16 & 31, (w & 0xFFFF) << 16
        for x in code[i+1:i+1+REACH]:
            op = x >> 26
            if x >> 21 & 31 == reg and (op == 0x09 or op == 0x0D or 0x20 <= op <= 0x2E):
                low = x & 0xFFFF
                out.setdefault(high + (low if op == 0x0D else low - (low >> 15 << 16)), []).append(i * 4)
            if (x >> 11 & 31 if op == 0 else x >> 16 & 31 if 8 <= op <= 0x26 else None) == reg:
                break  # the register holds something else from here
    return out


def jumps(base, data):
    """(from, to) of every branch, j and jal."""
    for i, w in enumerate(words(data)):
        op, at = w >> 26, base + i * 4
        if op in (2, 3):
            yield at, (at + 4) & 0xF0000000 | (w & 0x3FFFFFF) << 2
        elif op in (1, 4, 5, 6, 7):
            yield at, at + 4 + (((w & 0xFFFF) ^ 0x8000) - 0x8000) * 4


def test_the_scan_finds_a_known_pair(files):
    assert 0x800E3A40 in built_addresses(files["MEMEDIT"][1])  # lui 0x800E, addiu 0x3A40 at 0x800D0618


def test_no_code_builds_the_address_of_a_moved_string(files):
    built = {name: built_addresses(data) for name, (_, data) in files.items()}
    bad = []
    for r, g in insert.rows():
        if not phase7.moved(r, g):
            continue
        name, addr = r["id"].split("_")[0], int(r["id"].split("_")[-1], 16)
        for reader in files if name == "EXE" else (name,):
            bad += [f"{r['id']}: {reader} {files[reader][0] + at:#x}" for at in built[reader].get(addr, [])]
    assert not bad


def test_no_jump_lands_inside_a_patched_span(files):
    spans = {}
    for path, start, stop in phase7.ENGINE:
        spans.setdefault("EXE" if path == extract.EXE else Path(path).stem, []).append((start, stop))
    bad = []
    for name, ranges in spans.items():
        for reader in files if name == "EXE" else (name,):
            for at, to in jumps(*files[reader]):
                for start, stop in ranges:
                    if start < to < stop and not (reader == name and (start <= at < stop or at in DEAD and to in DEAD)):
                        bad.append(f"{reader} {at:#x} -> {to:#x} in {start:#x}..{stop:#x}")
    assert not bad
