"""Rebuild from the verified original, independent of work/disc and build/."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402


def test_disc_identity():
    with TemporaryDirectory() as tmp:
        image = build.build_identity(Path(tmp))
        cue = image.with_suffix(".cue").read_text().split()
        assert cue == ["FILE", f'"{image.name}"', "BINARY", "TRACK", "01", "MODE2/2352",
                       "INDEX", "01", "00:00:00"]
        assert image.stat().st_size == build.ORIGINAL.stat().st_size
        with build.ORIGINAL.open("rb") as source, image.open("rb") as rebuilt:
            while block := source.read(1024 * 1024):
                actual = rebuilt.read(len(block))
                if actual != block:
                    first = next(i for i, pair in enumerate(zip(block, actual)) if pair[0] != pair[1])
                    offset = source.tell() - len(block) + first
                    raise AssertionError(f"Disc differs at byte {offset} (LBA {offset // build.SECTOR})")


def test_restore_rejects_other_directory_changes(tmp_path):
    with build.ORIGINAL.open("rb") as source:
        source.seek(23 * build.SECTOR)
        sector = source.read(build.SECTOR)
    # Omit LOGO.STR and change CARD.DAT's recorded length by one byte.
    altered = bytearray(sector[:236] + sector[294:2072] + bytes(58) + sector[2072:])
    altered[24 + 96 + 10] ^= 1
    image = tmp_path / "directory.bin"
    image.write_bytes(bytes(23 * build.SECTOR) + altered)
    with pytest.raises(ValueError, match="CHIM directory"):
        build.restore_logo_entry(image)
    assert image.read_bytes()[-build.SECTOR:] == altered
