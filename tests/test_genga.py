"""The concept-art notes (script/gfx/genga): every sheet listed, every row sound. Drawing them all is `genga.py check`."""
import sys
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import genga  # noqa: E402


def test_every_sheet_is_listed():
    table = genga.rows()
    assert sorted(table) == list(range(genga.SHEETS))
    assert [(r["at"], f) for n, rs in table.items() for r in rs for f in genga.faults(n, r)] == []
    assert all(len(rs) == 1 for rs in table.values() if rs[0]["cover"] == "-")


def row(**changes):
    return {"sheet": "0", "cover": "10,10,60,20", "text": "10,10,80,20", "size": "14", "jp": "x", "en": "Front", "at": "t:1", **changes}


def paper():
    img = np.full((genga.H, genga.W), 0x7FFF, np.uint16)
    img[14:26, 14:60:4] = 0x0421  # strokes to replace
    img[100:110, 100:110] = 0x001F  # part of the drawing
    return img


def test_only_covers_and_text_change():
    out, bad = genga.redraw(paper(), [row()])
    assert bad == []
    changed = out != paper()
    assert changed.any()
    changed[10:30, 10:90] = False
    assert not changed.any()


def test_a_row_that_only_wipes():
    out, bad = genga.redraw(paper(), [row(cover="=10,10,60,20", text="-", size="-", en="-")])
    assert bad == [] and (out[10:30, 10:70] == 0x7FFF).all()
    assert genga.faults(0, row(en="-"))  # text and size must be "-" too
