"""The bytes insert.py writes: pairs for the renderer, line breaks, fixed layouts."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import insert  # noqa: E402
import movie  # noqa: E402
import wrap  # noqa: E402


def test_every_string_is_pairs_and_fits_its_slot_or_has_a_pointer():
    for r, g in insert.rows():
        raw = insert.payload(r, g)
        assert len(raw) % 2 == 0, r["id"]
        assert 0 not in raw, r["id"]
        assert len(raw) <= r["max"] or r.get("ptr"), r["id"]
        for line in raw.split(b"\r\n"):
            assert len(line) % 2 == 0, r["id"]


@pytest.mark.parametrize("first, breaks", [("x" * 20, 0), ("x" * 19, 0), ("x" * 18, 1)])
def test_a_full_row_breaks_itself(first, breaks):
    entry = {"id": "EXE_800189F0", "box": "skill_effect", "jp": "a", "en": first + "{br}end", "max": 64, "ptr": [0],
             "status": "done"}
    assert wrap.budget(entry)[0] == "skill_effect"
    assert insert.payload(entry, "skill_effect").count(b"\r\n") == breaks


def test_save_slot_labels_keep_the_length_that_sizes_their_bar():
    slots = [(r, insert.payload(r, g)) for r, g in insert.rows() if g == "save_slot"]
    assert len(slots) == 4
    for r, raw in slots:
        assert len(raw) == len(r["jp"].encode("cp932")), r["id"]


def test_shop_messages_end_before_the_picture_of_the_item():
    for r, g in insert.rows():
        if g == "shopkeeper":
            assert len(r["en"]) <= 27, r["id"]


def test_labels_are_centred_where_the_japanese_fills_the_button():
    raw = {r["id"]: insert.payload(r, g) for r, g in insert.rows() if g in ("gamble", "tutorial")}
    assert raw["ADV_800C7B2C"] == b"  Test Fight  "
    assert raw["ADV_800C7A14"] == b"   See My GMs   "


def test_two_byte_letters_start_on_a_pair():
    assert insert.line_bytes("a○", "t") == b"a " + "○".encode("cp932")
    assert insert.line_bytes("a {hero}", "t") == b"a " + "※".encode("cp932")
    assert insert.line_bytes("ab {hero}", "t") == b"ab " + "※".encode("cp932")


def test_a_japanese_name_of_full_length_stays_in_the_box():
    entry = {"id": "DPK_X_000", "box": "dialogue", "jp": "a", "max": 199, "status": "done"}
    line = "x" * 25 + " {hero} "
    assert not wrap.problems(entry, "{br}".join([line] * 2))
    assert wrap.problems(entry, "{br}".join([line] * 3))


def test_cover_rectangles_cover_the_mask_exactly():
    mask = np.zeros((240, 320), bool)
    mask[3:9, 5:40] = True
    mask[5:7, 10:12] = False
    again = np.zeros_like(mask)
    for x, y, w, h in movie.rectangles(mask):
        assert not again[y:y+h, x:x+w].any()
        again[y:y+h, x:x+w] = True
    assert (again == mask).all()
