"""Helper to drive tools/debug/strview.lua on any DPK records or SLPS_015.75 string addresses.

Usage:
    # Show records 0..4 of 01001S.DPK and 36109W.DPK inside the game's real dialogue box:
    python -X utf8 tools/debug/strview.py --out work/qa/strview_demo \\
        --dpk 01001S:0-3 --dpk 36109W:0-2 --addr 0x80010144 --sheet
"""
from __future__ import annotations

import argparse
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ADV_BIN = ROOT / "work/disc/tree/BIN/ADV.BIN"
DPK_VDF = ROOT / "work/disc/tree/ADV/DPK.VDF"
ADV_BASE = 0x800C6690
DPK_FAT_ADDR = 0x800DF508


def load_dpk_index() -> dict[str, tuple[int, int]]:
    adv = ADV_BIN.read_bytes()
    off = DPK_FAT_ADDR - ADV_BASE
    index: dict[str, tuple[int, int]] = {}
    while True:
        sec, sz = struct.unpack_from("<II", adv, off)
        name = adv[off + 8 : off + 24].split(b"\x00", 1)[0].decode("ascii", "replace")
        if not name:
            break
        index[name.upper()] = (sec, sz)
        off += 24
    return index


def get_dpk_records(dpk_name: str, rec_spec: str, index: dict[str, tuple[int, int]], vdf: bytes) -> list[tuple[str, int, str]]:
    key = dpk_name.upper()
    if not key.endswith(".DPK"):
        key += ".DPK"
    if key not in index:
        raise ValueError(f"Unknown DPK: {key}")
    sec, sz = index[key]
    raw = vdf[sec * 2048 : sec * 2048 + sz]
    nrec = (sz - 36) // 314
    indices: list[int] = []
    if rec_spec == "all":
        indices = list(range(nrec))
    else:
        for part in rec_spec.split(","):
            if "-" in part:
                lo, hi = part.split("-", 1)
                indices.extend(range(int(lo), min(int(hi) + 1, nrec)))
            else:
                idx = int(part)
                if 0 <= idx < nrec:
                    indices.append(idx)
    out = []
    base = key[:-4]
    for idx in indices:
        rec = raw[36 + idx * 314 : 36 + (idx + 1) * 314]
        spk = rec[0]
        txt = rec[4:204].split(b"\x00", 1)[0]
        if not txt:
            continue
        out.append((f"DPK_{base}_{idx:03d}", spk, txt.hex()))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", default=str(ROOT / "rom/Geometry Duel (Japan).cue"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--dpk", action="append", default=[], help="DPK_NAME:INDICES (e.g. 01001S:0-4 or 01001S:all)")
    ap.add_argument("--addr", action="append", default=[], help="Resident RAM string hex address (e.g. 0x80010144)")
    ap.add_argument("--tsv", help="Existing LIST TSV (id<TAB>speaker<TAB>hex_or_@addr)")
    ap.add_argument("--frames", type=int, default=0, help="Frame cap (0 = auto)")
    ap.add_argument("--sheet", action="store_true")
    a = ap.parse_args(argv)

    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    list_path = Path(a.tsv) if a.tsv else out_dir / "list.tsv"

    rows: list[tuple[str, int, str]] = []
    if not a.tsv:
        if a.dpk:
            index = load_dpk_index()
            vdf = DPK_VDF.read_bytes()
            for spec in a.dpk:
                name, recs = spec.split(":", 1) if ":" in spec else (spec, "all")
                rows.extend(get_dpk_records(name, recs, index, vdf))
        for addr in a.addr:
            val = int(addr, 16)
            rows.append((f"RAM_{val:08X}", 1, f"@0x{val:08X}"))
        if not rows:
            sys.exit("strview.py: specify at least one --dpk, --addr, or --tsv")
        with open(list_path, "w", encoding="utf-8", newline="\n") as f:
            for sid, spk, payload in rows:
                f.write(f"{sid}\t{spk}\t{payload}\n")
    else:
        rows = [ln.split("\t") for ln in list_path.read_text(encoding="utf-8").splitlines() if ln and not ln.startswith("#")]

    frames = a.frames or (1400 + len(rows) * 40)
    cmd = [
        sys.executable, "-X", "utf8", str(ROOT / "tools/skill.py"), "emu.py",
        a.rom, "--out", str(out_dir), "--debugger",
        "--script", str(ROOT / "tools/debug/strview.lua"),
        "--var", f"LIST={list_path.resolve().as_posix()!r}",
        "--frames", str(frames), "--smoke",
    ]
    if a.sheet:
        cmd.append("--sheet")
    r = subprocess.run(cmd, cwd=ROOT)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
