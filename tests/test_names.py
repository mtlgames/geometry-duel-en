"""names.asm, assembled and run: both player names drawn as ASCII, two-byte letters always on a pair."""
import faulthandler
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from capstone import CS_ARCH_MIPS, CS_MODE_LITTLE_ENDIAN, CS_MODE_MIPS32, Cs
from unicorn import UC_ARCH_MIPS, UC_HOOK_CODE, UC_MODE_LITTLE_ENDIAN, UC_MODE_MIPS32, Uc
from unicorn import mips_const as mips

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build  # noqa: E402

EXE_BASE, OVERLAY = 0x8000F800, 0x800C6690
ROUTINE, SPEAKER = 0x80021E00, 0x80011E00
DRAW, RETURN = 0x8001C0F0, 0x80001000
HERO, NAVI, RECORD, STRIDE = 0x800BF24C, 0x800BF266, 0x800E2668, 0x13A
DECK_OVERLAY = []  # the patched MEMEDIT.BIN, filled by code()


@pytest.fixture(scope="module", autouse=True)
def quiet():
    """Unicorn handles access violations of its own on Windows; faulthandler would print a trace for each."""
    was = faulthandler.is_enabled()
    faulthandler.disable()
    yield
    if was:
        faulthandler.enable()


@pytest.fixture(scope="module")
def code():
    """(patched ADV.BIN, patched EXE, {label: address})."""
    (build.ROOT / "work").mkdir(exist_ok=True)
    with TemporaryDirectory(dir=build.ROOT / "work") as tmp:
        stage = Path(tmp)
        build.unpack(stage)
        tree = stage / "tree"
        subprocess.run([build.ROOT / "tools/armips/armips.exe", build.ROOT / "tools/names.asm", "-erroronwarning",
                        "-sym", stage / "sym"], cwd=tree, check=True)
        subprocess.run([build.ROOT / "tools/armips/armips.exe", build.ROOT / "tools/deck.asm", "-erroronwarning",
                        "-sym", stage / "sym2"], cwd=tree, check=True)
        labels = dict(line.split()[::-1] for sym in ("sym", "sym2") for line in (stage / sym).read_text().splitlines()
                      if line.strip()[:2] == "80")
        DECK_OVERLAY.append((tree / "BIN/MEMEDIT.BIN").read_bytes())
        return (tree / "BIN/ADV.BIN").read_bytes(), (tree / "SLPS_015.75").read_bytes(), \
            {k.lower(): int(v, 16) for k, v in labels.items()}


def machine(code, hero, navi):
    adv, exe, _ = code
    uc = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN)
    uc.mem_map(0, 0x200000)
    uc.mem_write(EXE_BASE + 0x800 & 0x1FFFFF, exe[0x800:])
    uc.mem_write(OVERLAY & 0x1FFFFF, adv)
    uc.mem_write(HERO & 0x1FFFFF, hero.encode("cp932") + b"\0")
    uc.mem_write(NAVI & 0x1FFFFF, navi.encode("cp932") + b"\0")
    return uc


def run(uc, start, stop, **regs):
    for name, value in regs.items():
        uc.reg_write(getattr(mips, f"UC_MIPS_REG_{name.upper()}"), value)
    uc.reg_write(mips.UC_MIPS_REG_SP, 0x801F0000)
    uc.reg_write(mips.UC_MIPS_REG_RA, RETURN)
    reached = []

    def arrived(uc, *_):
        reached.append(True)
        uc.emu_stop()

    uc.hook_add(UC_HOOK_CODE, arrived, begin=stop, end=stop)
    uc.emu_start(start, stop + 0x100, count=100_000)
    assert reached


def cstring(uc, address):
    return bytes(uc.mem_read(address & 0x1FFFFF, 256)).split(b"\0")[0]


def dialogue(code, text, hero, navi, records=1):
    """The record as the game leaves it, through both of ADV's calls."""
    uc = machine(code, hero, navi)
    for i in range(records):
        uc.mem_write(RECORD + i * STRIDE & 0x1FFFFF, text.encode("cp932") + b"\0")
    # From the first call's set-up to the instruction after the second call.
    uc.reg_write(mips.UC_MIPS_REG_S1, 0x801E0000)
    uc.mem_write(0x801E08BC & 0x1FFFFF, records.to_bytes(4, "little"))
    run(uc, 0x800C9128, 0x800C9150)
    out = [cstring(uc, RECORD + i * STRIDE) for i in range(records)]
    assert len(set(out)) == 1
    return out[0]


def tag(code, name):
    uc = machine(code, "", name)
    run(uc, 0x800CC298, DRAW, a0=NAVI, a1=0x1234)
    assert uc.reg_read(mips.UC_MIPS_REG_RA) == 0x800CC2A0 and uc.reg_read(mips.UC_MIPS_REG_A1) == 0x1234
    return cstring(uc, uc.reg_read(mips.UC_MIPS_REG_A0))


def pairs_are_whole(line):
    """No pair the renderer reads is half a two-byte letter."""
    assert len(line) % 2 == 0, line
    for i in range(0, len(line), 2):
        a, b = line[i], line[i+1]
        assert (a >= 0x81) or (a < 0x81 and b < 0x81), line


def shown(line):
    return line.decode("cp932").rstrip(" ")


NAMES = [("Ａあ", "Ａあ"), ("Ａ！", "Ａ！"), ("あ", "あ"), ("Ｆｌｏｙｄ", "Floyd"), ("Ａ　Ｂ", "A B"),
         ("ａ０！Ｚあｂ！", "a0！Ｚあｂ！"),("ＡＢＣＤＥＦＧＨＩＪＫＬ", "ABCDEFGHIJKL"),
         ("ＡＢＣＤＥＦＧＨＩＪＫ！", "ABCDEFGHIJ" "Ｋ！"), ("あいうえおかきくけこさし", "あいうえおかきくけこさし"),
         ("＃", "＃"), ("Ａ＃Ｂ", "Ａ＃B"), ("※", "※"), ("Ａ※", "Ａ※")]


@pytest.mark.parametrize("name, drawn", NAMES)
def test_hero_in_a_line(code, name, drawn):
    out = dialogue(code, "※-san, ", name, "Ｎａｖｉ")
    pairs_are_whole(out)
    assert shown(out) == f"{drawn}-san,"


@pytest.mark.parametrize("name, drawn", NAMES)
def test_speaker_tag(code, name, drawn):
    out = tag(code, name)
    pairs_are_whole(out)
    assert shown(out) == ("Ａ　B" if name == "Ａ　Ｂ" else drawn)  # the tag keeps the ideographic space


def test_both_names_in_two_lines_of_every_record(code):
    out = dialogue(code, "※ and ＃!\r\n＃, ※?  ", "Ａ＃Ｂ", "※ｘ", records=3)
    first, second = out.split(b"\r\n")
    pairs_are_whole(first)
    pairs_are_whole(second)
    assert shown(first) == "Ａ＃B and ※x!"
    assert shown(second) == "※x, A＃B?"  # the A lands on an odd column, so it stays ASCII


def test_two_byte_letter_after_an_odd_name(code):
    out = dialogue(code, "※○ ※a○ ", "Ａ", "")
    pairs_are_whole(out)
    assert shown(out).replace(" ○", "○") == "Ａ○ Aa○"


def deck(code, call, name):
    """The 20 bytes one of the rename screen's two patched calls leaves, and the byte after them."""
    uc = machine(code, "", "")
    uc.mem_write(OVERLAY & 0x1FFFFF, DECK_OVERLAY[-1])
    source, target = 0x801E0000, 0x801E0100
    uc.mem_write(source & 0x1FFFFF, name.ljust(22, b"\0"))
    uc.mem_write(target & 0x1FFFFF, b"\0" * 20 + b"\x55" if call == 0x800CAA14 else b"\0" * 21)
    run(uc, call, call + 8, a0=source, a1=target)
    return bytes(uc.mem_read(target & 0x1FFFFF, 21))


@pytest.mark.parametrize("stored, edited", [
    (b"Deck 5", "Ｄｅｃｋ　５"), (b"AZaz09", "ＡＺａｚ０９"), (b"Fire ", "Ｆｉｒｅ"), (b"", ""),
    ("デッキ１".encode("cp932"), "デッキ１"), ("Ｗ".encode("cp932") * 10, "Ｗ" * 10), (b"ABCDEFGHIJ", "ＡＢＣＤＥＦＧＨＩＪ")])
def test_deck_name_is_edited_in_two_byte_letters(code, stored, edited):
    assert deck(code, 0x800CA9E0, stored).split(b"\0")[0] == edited.encode("cp932")


@pytest.mark.parametrize("edited, stored", [
    ("Ｄｅｃｋ　５", b"Deck 5"), ("Ｆｉｒｅ１", b"Fire1 "), ("ＡＺａｚ０９", b"AZaz09"), ("", b""),
    ("デッキ１", "デッキ１".encode("cp932")), ("Ａ！", "Ａ！".encode("cp932")), ("Ｗ" * 10, b"W" * 10),
    ("Ｗ" * 9 + "あ", ("Ｗ" * 9 + "あ").encode("cp932"))])
def test_deck_name_is_stored_as_ascii_when_it_can_be(code, edited, stored):
    out = deck(code, 0x800CAA14, edited.encode("cp932"))
    assert out == stored.ljust(20, b"\0") + b"\x55"  # all 20 bytes written, none after them


def test_no_load_is_used_in_its_delay_slot(code):
    """The emulator above has no load delay; the console does."""
    _, exe, labels = code
    cs = Cs(CS_ARCH_MIPS, CS_MODE_MIPS32 | CS_MODE_LITTLE_ENDIAN)
    cs.detail = True
    ins = []
    for start, stop in ((ROUTINE, labels["aligned"] + 8), (SPEAKER, labels["tag"]),
                        (labels["widen"], labels["n_clear"] + 24)):
        part = list(cs.disasm(exe[start - EXE_BASE:stop - EXE_BASE], start))
        assert len(part) == (stop - start) // 4
        ins += part
    for load, after in zip(ins, ins[1:]):
        if load.mnemonic in ("lbu", "lb", "lhu", "lh", "lw"):
            # Stores, branches and jumps read their first operand; everything else writes it.
            reads = after.operands if after.mnemonic.startswith(("sb", "sh", "sw", "b", "j")) else after.operands[1:]
            used = [o.reg if o.type == 1 else o.mem.base for o in reads if o.type in (1, 3)]
            assert load.operands[0].reg not in used, f"{load.address:#x}: {after.mnemonic} {after.op_str}"
