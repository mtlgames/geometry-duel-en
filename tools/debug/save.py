"""Save editor for Geometry Duel (PS1, SLPS-01575) .mcd memory cards.

Starts from a game-written .mcd containing BISLPS-01575GMD-DATA, edits fields inside
any of the 3 save slots (0..2), recomputes the slot header GM count + both slot payload
checksums (sum_u8 @ +0x27bc, xor_u8 @ +0x27bd), and writes a valid 128 KB PS1 .mcd.

Usage:
    python -X utf8 tools/debug/save.py info work/saves/base.mcd
    python -X utf8 tools/debug/save.py edit work/saves/base.mcd work/saves/test_full.mcd \\
        --slot 0 --money 99999 --hp 99 --memory 50 --all-gms 5 --clear-count 2 \\
        --hero "ライド" --navi "ナビ" --deck-name 0 "デッキ１"
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

SAVE_FILENAME = b"BISLPS-01575GMD-DATA"
MCD_SIZE = 131072
BLOCK_SIZE = 8192
FILE_SIZE = 0x8000  # 4 blocks

HEADER_OFFS = (0x0200, 0x021D, 0x023A)
SLOT_OFFS = (0x0257, 0x2A15, 0x51D3)
SLOT_SIZE = 0x27BE
CKSUM_LEN = 0x27BB
SUM_OFF = 0x27BC
XOR_OFF = 0x27BD

# Offsets inside a slot payload (see save_layout.md)
OFF_HP = 0x0000          # u16
OFF_MEMORY = 0x0002      # u16
OFF_MONEY = 0x0004       # u32
OFF_GMS = 0x0008         # 204 x u16
OFF_HERO_NAME = 0x01A4   # 26 bytes
OFF_NAVI_NAME = 0x01BE   # 26 bytes
OFF_CHAPTER = 0x01D8     # u32 (0..34)
OFF_CLEAR_CNT = 0x01DC   # u16
OFF_DPK_NAME = 0x01DF    # 9 bytes
OFF_FIGHT_NO = 0x01E8    # u16
OFF_PLACE_ID = 0x01EA    # u16
OFF_EV_REM = 0x01EC      # u16
OFF_DPK_FLAG = 0x01EE    # u8
OFF_ADV_MODE = 0x01F0    # u32
OFF_ADV_INIT = 0x1F86    # u32
OFF_DECKS = 0x1F8A       # 5 x 99 x (u16 gm_id, u16 cnt)
OFF_CUR_DECK = 0x2746    # u16
OFF_DECK_NAMES = 0x2748  # 5 x 22 bytes


def find_save_blocks(mcd: bytes) -> list[int]:
    """Return the ordered list of 1-based block indices (1..15) holding BISLPS-01575GMD-DATA."""
    if len(mcd) != MCD_SIZE or mcd[:2] != b"MC":
        raise ValueError("Not a valid 128 KB PS1 .mcd memory card")
    first = None
    for idx in range(1, 16):
        ent = mcd[idx * 128 : (idx + 1) * 128]
        state = ent[0]
        fname = ent[0x0A:0x1E].split(b"\x00", 1)[0]
        if state == 0x51 and fname == SAVE_FILENAME:
            first = idx
            break
    if first is None:
        raise ValueError(f"{SAVE_FILENAME.decode()} not found on memory card")
    blocks = []
    cur = first
    while True:
        blocks.append(cur)
        ent = mcd[cur * 128 : (cur + 1) * 128]
        nxt = struct.unpack_from("<H", ent, 8)[0]
        if nxt == 0xFFFF:
            break
        cur = nxt + 1
        if len(blocks) > 15:
            raise ValueError("Corrupt memory card block chain")
    if len(blocks) != 4:
        raise ValueError(f"Expected 4 blocks for {SAVE_FILENAME.decode()}, got {len(blocks)}")
    return blocks


def extract_save_file(mcd: bytes) -> tuple[list[int], bytearray]:
    blocks = find_save_blocks(mcd)
    buf = bytearray()
    for b in blocks:
        buf.extend(mcd[b * BLOCK_SIZE : (b + 1) * BLOCK_SIZE])
    return blocks, buf


def inject_save_file(mcd: bytes, blocks: list[int], buf: bytes) -> bytearray:
    if len(buf) != FILE_SIZE:
        raise ValueError(f"Save file must be {FILE_SIZE} bytes, got {len(buf)}")
    out = bytearray(mcd)
    for i, b in enumerate(blocks):
        out[b * BLOCK_SIZE : (b + 1) * BLOCK_SIZE] = buf[i * BLOCK_SIZE : (i + 1) * BLOCK_SIZE]
    return out


def compute_checksums(slot_data: bytes) -> tuple[int, int]:
    """Return (sum_u8, xor_u8) over slot_data[0:0x27bb]."""
    chunk = slot_data[:CKSUM_LEN]
    s = sum(chunk) & 0xFF
    x = 0
    for b in chunk:
        x ^= b
    return s, x


def verify_slot(buf: bytes, slot: int) -> dict:
    ho = HEADER_OFFS[slot]
    so = SLOT_OFFS[slot]
    hdr = buf[ho : ho + 0x1D]
    dat = buf[so : so + SLOT_SIZE]
    occupied = hdr[0x1B]
    hdr_gms = struct.unpack_from(">H", hdr, 0x19)[0]
    exp_sum, exp_xor = compute_checksums(dat)
    got_sum, got_xor = dat[SUM_OFF], dat[XOR_OFF]
    hp, mem, money = struct.unpack_from("<HHI", dat, OFF_HP)
    gms = struct.unpack_from("<204H", dat, OFF_GMS)
    hero = dat[OFF_HERO_NAME : OFF_HERO_NAME + 26].split(b"\x00", 1)[0].decode("cp932", "replace")
    navi = dat[OFF_NAVI_NAME : OFF_NAVI_NAME + 26].split(b"\x00", 1)[0].decode("cp932", "replace")
    chapter, clear_cnt = struct.unpack_from("<IH", dat, OFF_CHAPTER)
    dpk = dat[OFF_DPK_NAME : OFF_DPK_NAME + 9].split(b"\x00", 1)[0].decode("ascii", "replace")
    fight_no, place_id, ev_rem = struct.unpack_from("<HHH", dat, OFF_FIGHT_NO)
    adv_mode = struct.unpack_from("<I", dat, OFF_ADV_MODE)[0]
    adv_init = struct.unpack_from("<I", dat, OFF_ADV_INIT)[0]
    cur_deck = struct.unpack_from("<H", dat, OFF_CUR_DECK)[0]
    deck_names = [
        dat[OFF_DECK_NAMES + i * 22 : OFF_DECK_NAMES + (i + 1) * 22].split(b"\x00", 1)[0].decode("cp932", "replace")
        for i in range(5)
    ]
    return {
        "slot": slot,
        "occupied": occupied,
        "checksum_ok": (exp_sum == got_sum and exp_xor == got_xor),
        "sum": (got_sum, exp_sum),
        "xor": (got_xor, exp_xor),
        "hdr_gms": hdr_gms,
        "actual_gms": sum(gms),
        "hp": hp,
        "memory": mem,
        "money": money,
        "hero": hero,
        "navi": navi,
        "chapter": chapter,
        "clear_cnt": clear_cnt,
        "dpk": dpk,
        "fight_no": fight_no,
        "place_id": place_id,
        "ev_rem": ev_rem,
        "adv_mode": adv_mode,
        "adv_init": adv_init,
        "cur_deck": cur_deck,
        "deck_names": deck_names,
    }


def fix_slot_header_and_checksums(buf: bytearray, slot: int) -> None:
    ho = HEADER_OFFS[slot]
    so = SLOT_OFFS[slot]
    dat = buf[so : so + SLOT_SIZE]
    adv_init = struct.unpack_from("<I", dat, OFF_ADV_INIT)[0]

    # Build 25-byte display label padded with fullwidth space (0x81 0x40), matching SAVELOAD.BIN@0x800c97d0
    label = bytearray(b"\x81\x40" * 12 + b"\x00")
    if adv_init == 0:
        src = "シナリオ開始前データ　　　".encode("cp932")[:24]
        label[: len(src)] = src
        total_gms = 0
    else:
        hero = dat[OFF_HERO_NAME : OFF_HERO_NAME + 24].split(b"\x00", 1)[0]
        label[: len(hero)] = hero
        gms = struct.unpack_from("<204H", dat, OFF_GMS)
        total_gms = sum(gms) & 0xFFFF

    buf[ho : ho + 0x19] = label[:0x19]
    struct.pack_into(">H", buf, ho + 0x19, total_gms)
    buf[ho + 0x1B] = 1  # occupied
    buf[ho + 0x1C] = 0

    s, x = compute_checksums(bytes(buf[so : so + SLOT_SIZE]))
    buf[so + SUM_OFF] = s
    buf[so + XOR_OFF] = x


def write_fixed_str(buf: bytearray, off: int, maxlen: int, text: str, encoding: str = "cp932") -> None:
    raw = text.encode(encoding)
    if len(raw) >= maxlen:
        raise ValueError(f"String {text!r} ({len(raw)} B) exceeds field limit {maxlen - 1} B")
    buf[off : off + maxlen] = b"\x00" * maxlen
    buf[off : off + len(raw)] = raw


def cmd_info(args: argparse.Namespace) -> int:
    mcd = Path(args.mcd).read_bytes()
    blocks, buf = extract_save_file(mcd)
    print(f"File: {args.mcd}  blocks={blocks}")
    for slot in range(3):
        info = verify_slot(buf, slot)
        if not info["occupied"]:
            print(f"  Slot {slot}: [empty]")
            continue
        print(
            f"  Slot {slot}: ok={info['checksum_ok']} hero={info['hero']!r} navi={info['navi']!r} "
            f"ch={info['chapter']} adv_init={info['adv_init']} mode={info['adv_mode']} "
            f"hp={info['hp']} mem={info['memory']} money={info['money']} "
            f"gms={info['actual_gms']} (hdr={info['hdr_gms']}) clear={info['clear_cnt']} "
            f"dpk={info['dpk']!r} fight={info['fight_no']} deck={info['cur_deck']} "
            f"decks={info['deck_names']}"
        )
    return 0


def cmd_edit(args: argparse.Namespace) -> int:
    mcd = Path(args.src).read_bytes()
    blocks, buf = extract_save_file(mcd)
    slot = args.slot
    so = SLOT_OFFS[slot]

    if args.copy_from is not None:
        src_so = SLOT_OFFS[args.copy_from]
        buf[so : so + SLOT_SIZE] = buf[src_so : src_so + SLOT_SIZE]

    if args.hp is not None:
        struct.pack_into("<H", buf, so + OFF_HP, args.hp)
    if args.memory is not None:
        struct.pack_into("<H", buf, so + OFF_MEMORY, args.memory)
    if args.money is not None:
        struct.pack_into("<I", buf, so + OFF_MONEY, args.money)
    if args.all_gms is not None:
        for i in range(204):
            struct.pack_into("<H", buf, so + OFF_GMS + i * 2, args.all_gms)
    if args.gm:
        for spec in args.gm:
            gid_s, cnt_s = spec.split("=")
            gid, cnt = int(gid_s), int(cnt_s)
            if not (0 <= gid < 204):
                raise ValueError(f"GM index out of range: {gid}")
            struct.pack_into("<H", buf, so + OFF_GMS + gid * 2, cnt)
    if args.hero is not None:
        write_fixed_str(buf, so + OFF_HERO_NAME, 26, args.hero)
    if args.navi is not None:
        write_fixed_str(buf, so + OFF_NAVI_NAME, 26, args.navi)
    if args.chapter is not None:
        struct.pack_into("<I", buf, so + OFF_CHAPTER, args.chapter)
    if args.clear_count is not None:
        struct.pack_into("<H", buf, so + OFF_CLEAR_CNT, args.clear_count)
    if args.dpk is not None:
        write_fixed_str(buf, so + OFF_DPK_NAME, 9, args.dpk, encoding="ascii")
    if args.fight_no is not None:
        struct.pack_into("<H", buf, so + OFF_FIGHT_NO, args.fight_no)
    if args.place_id is not None:
        struct.pack_into("<H", buf, so + OFF_PLACE_ID, args.place_id)
    if args.adv_mode is not None:
        struct.pack_into("<I", buf, so + OFF_ADV_MODE, args.adv_mode)
    if args.adv_init is not None:
        struct.pack_into("<I", buf, so + OFF_ADV_INIT, args.adv_init)
    if args.cur_deck is not None:
        struct.pack_into("<H", buf, so + OFF_CUR_DECK, args.cur_deck)
    if args.deck_name:
        for idx_s, name in args.deck_name:
            idx = int(idx_s)
            if not (0 <= idx < 5):
                raise ValueError(f"Deck index out of range: {idx}")
            write_fixed_str(buf, so + OFF_DECK_NAMES + idx * 22, 22, name)

    fix_slot_header_and_checksums(buf, slot)
    out = inject_save_file(mcd, blocks, bytes(buf))
    Path(args.dst).parent.mkdir(parents=True, exist_ok=True)
    Path(args.dst).write_bytes(out)
    info = verify_slot(buf, slot)
    print(f"Wrote {args.dst} (slot {slot}, ok={info['checksum_ok']}, gms={info['actual_gms']}, money={info['money']}, hero={info['hero']!r})")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_info = sub.add_parser("info", help="Inspect slots and checksums in a .mcd")
    p_info.add_argument("mcd")
    p_info.set_defaults(fn=cmd_info)

    p_edit = sub.add_parser("edit", help="Edit a save slot and fix checksums")
    p_edit.add_argument("src", help="Base game-written .mcd")
    p_edit.add_argument("dst", help="Output .mcd")
    p_edit.add_argument("--slot", type=int, default=0, choices=[0, 1, 2])
    p_edit.add_argument("--copy-from", type=int, choices=[0, 1, 2], help="Copy another slot first")
    p_edit.add_argument("--hp", type=int)
    p_edit.add_argument("--memory", type=int)
    p_edit.add_argument("--money", type=int)
    p_edit.add_argument("--all-gms", type=int, help="Set owned count for all 204 GMs")
    p_edit.add_argument("--gm", action="append", help="Set one GM count: ID=COUNT")
    p_edit.add_argument("--hero", help="Hero name (Shift-JIS)")
    p_edit.add_argument("--navi", help="Navigator name (Shift-JIS)")
    p_edit.add_argument("--chapter", type=int, help="Chapter index (0..34)")
    p_edit.add_argument("--clear-count", type=int, help="Game clear count (>=2 unlocks Character Profiles)")
    p_edit.add_argument("--dpk", help="DPK base name (e.g. 01001H)")
    p_edit.add_argument("--fight-no", type=int)
    p_edit.add_argument("--place-id", type=int)
    p_edit.add_argument("--adv-mode", type=int)
    p_edit.add_argument("--adv-init", type=int, choices=[0, 1])
    p_edit.add_argument("--cur-deck", type=int, choices=[0, 1, 2, 3, 4])
    p_edit.add_argument("--deck-name", nargs=2, action="append", metavar=("IDX", "NAME"))
    p_edit.set_defaults(fn=cmd_edit)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
