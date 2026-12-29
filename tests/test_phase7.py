"""The disc check must refuse what it is there to catch. Runs on unpacked trees, the build's two apply steps only."""
import shutil
import struct
import sys
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build  # noqa: E402
import gfx  # noqa: E402
import insert  # noqa: E402
import phase7  # noqa: E402
import writes  # noqa: E402


@pytest.fixture(scope="module")
def disc():
    """(original tree, patched tree, expected redraws tree, redraw areas, write log)."""
    (build.ROOT / "work").mkdir(exist_ok=True)
    with TemporaryDirectory(dir=build.ROOT / "work") as tmp:
        build.unpack(Path(tmp))
        old = Path(tmp) / "tree"
        new, want = Path(tmp) / "new", Path(tmp) / "want"
        shutil.copytree(old, new)
        shutil.copytree(old, want)
        log = writes.Log()
        insert.apply(new, log)
        gfx.apply(new, log)
        yield old, new, want, phase7.expected_redraws(want), log


@contextmanager
def changed(path, edit):
    was = path.read_bytes()
    data = bytearray(was)
    edit(data)
    path.write_bytes(data)
    try:
        yield
    finally:
        path.write_bytes(was)


def flip(at):
    def edit(data):
        data[at] ^= 1
    return edit


def faults(disc):
    old, new, want, areas, log = disc
    return phase7.write_faults(old, new, want, areas), phase7.text_faults(new), phase7.log_faults(old, new, log)


def test_the_build_passes(disc):
    assert faults(disc) == ([], [], [])


@pytest.mark.parametrize("name", ["CHIM/TITLE.DAT", "GALLERY/GENGA.VDF"])
def test_a_corrupted_header(disc, name):
    with changed(disc[1] / name, flip(0)):
        written, _, logged = faults(disc)
    assert any(name in f for f in written) and any(name in f for f in logged)


@pytest.mark.parametrize("name", ["CHIM/TITLE.DAT", "ADV/BACK2.VDF", "GALLERY/GENGA.VDF"])
def test_a_redraw_left_off_the_disc(disc, name):
    original = (disc[0] / name).read_bytes()

    def omit(data):
        data[:] = original

    with changed(disc[1] / name, omit):
        written, _, logged = faults(disc)
    assert any(name in f for f in written) and any(name in f for f in logged)


def test_a_redraw_the_code_skips(disc):
    old, new, want, areas, _ = disc
    fewer = [a for a in areas if a[0] != "GFX-10_memory"]
    assert any("GFX-10_memory" in f for f in phase7.graphics_faults(old, new, want, fewer))


def test_a_redraw_that_does_nothing(disc):
    old, new, _, areas, _ = disc
    assert any("changes nothing" in f for f in phase7.graphics_faults(old, new, old, areas))


def test_a_redirected_pointer(disc):
    """"2P Master" stays in its slot: its pointer must not move to "Fly Eater"."""
    def redirect(data):
        assert struct.unpack_from("<I", data, 0x5D630)[0] == 0x80017B44
        struct.pack_into("<I", data, 0x5D630, 0x80017B68)

    with changed(disc[1] / "SLPS_015.75", redirect):
        written, text, logged = faults(disc)
    assert written and text and logged


def test_a_write_over_another(disc):
    old, new, _, _, log = disc
    entry = log["SLPS_015.75"][0]
    log["SLPS_015.75"].append(entry)
    try:
        assert any("overlaps" in f for f in phase7.log_faults(old, new, log))
    finally:
        log["SLPS_015.75"].pop()
