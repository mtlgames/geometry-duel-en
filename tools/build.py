"""Rebuild Geometry Duel from a fresh disc extraction with mkpsxiso 2.30."""
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import check_rom

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "rom" / "Geometry Duel (Japan).bin"
TOOLS = ROOT / "tools/mkpsxiso/mkpsxiso-2.30-win64"
SECTOR = 2352


def run_tool(name, *args, cwd):
    exe = TOOLS / f"{name}.exe"
    if not exe.is_file():
        raise FileNotFoundError(f"{exe} missing. Run python tools/skill.py fetch_emu.py mkpsxiso --version 2.30")
    result = subprocess.run([exe, *args], cwd=cwd, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode:
        print(result.stdout.decode(errors="replace"))
        result.check_returncode()


def restore_logo_entry(image):
    """Preserve the LBA-zero alias omitted by mkpsxiso, including Mode 2 EDC/ECC."""
    offset = 23 * SECTOR  # CHIM directory
    with ORIGINAL.open("rb") as source, image.open("r+b") as target:
        source.seek(offset)
        original = source.read(SECTOR)
        target.seek(offset)
        rebuilt = target.read(SECTOR)
        if rebuilt == original:
            return

        # The 58-byte LOGO.STR;1 record starts 212 bytes into the user data.
        # Only restore the sector if *every other* directory entry is unchanged.
        entry = 24 + 212
        end = 24 + 2048
        omitted = original[:entry] + original[entry + 58:end] + bytes(58)
        if len(rebuilt) != SECTOR or rebuilt[:end] != omitted:
            raise ValueError("CHIM directory changed beyond the missing LOGO.STR entry at LBA 23")
        target.seek(offset)
        target.write(original)


def unpack(stage):
    # Relative paths keep layout.xml tied to this build's tree.
    run_tool("dumpsxiso", "-x", "tree", "-s", "layout.xml", ORIGINAL.with_suffix(".cue"), cwd=stage)


def repack(stage, output):
    output.mkdir(parents=True, exist_ok=True)
    image = output.resolve() / "geometry_duel_en.bin"
    run_tool("mkpsxiso", "-y", "-o", image, "-c", image.with_suffix(".cue"), "layout.xml", cwd=stage)
    restore_logo_entry(image)
    return image


def build_identity(output):
    check_rom.check()
    work = ROOT / "work"
    work.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=work) as tmp:
        stage = Path(tmp)
        unpack(stage)
        return repack(stage, output)


def build_english(output, log=None):
    """The patch's disc: engine, text and graphics on a fresh unpack. `log` (writes.Log) receives every write."""
    import gfx
    import insert

    check_rom.check()
    work = ROOT / "work"
    work.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=work) as tmp:
        stage = Path(tmp)
        unpack(stage)
        insert.apply(stage / "tree", log)
        gfx.apply(stage / "tree", log)
        image = repack(stage, output)
        insert.export(stage / "tree", output)
        return image


if __name__ == "__main__":
    image = build_english(ROOT / "build")
    print(f"Built {image.with_suffix('.cue')} and {image.name} ({image.stat().st_size:,} bytes)")
