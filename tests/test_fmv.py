"""The movie text in script/fmv/: complete, printable, readable, in time, and in place on the real frames."""
import csv
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))
import fmv  # noqa: E402

FMV = ROOT / "script/fmv"
CAPTIONS = """title ch1 ch2 ch3 ch4 ch5 ch6 plant_type stock transfer energy attack_phase x_button dpad1 o_button1 o_button2 dpad2
    triangle_button flow_attack flow_defense flow_motion flow_switch attack defend deck editor owned editor_deck
    energy_plants actives""".split()
SCREENS = """badge_l badge_r badge_chart badge_box ticker ticker_chart plant1 plant2 menu_send menu_rest mouse beetle cmd_attack
    ability st_name st_skill st_text st_power fight_name deck_name selected list1a list1c list2a list2b list2c list3a
    list3b list3c list4a list4b list4c list5a list5c list6a list6b""".split()


def rows(name):
    with open(FMV / name, encoding="utf8", newline="") as f:
        table = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    assert table
    for r in table:
        assert None not in r and None not in r.values(), r
        assert r["jp"].strip() and r["en"].strip(), r
        assert all(" " <= c <= "~" for c in r["en"]), r
    return table


def test_subtitles():
    last = 0
    for r in rows("tutorial_subs.tsv"):
        start, end = float(r["start"]), float(r["end"])
        lines = r["en"].split("{br}")
        assert r["speaker"] == "Narrator", r  # one unseen voice; the credits name no part for it
        assert last <= start < end <= fmv.FRAMES / fmv.FPS, r
        assert end - start >= 1, r
        assert len(lines) <= 2 and max(map(len, lines)) <= 38, r
        assert sum(map(len, lines)) / (end - start) <= 20, r
        last = end


def test_every_label_is_listed():
    kinds = {r["name"].split(":")[0]: r["kind"] for r in fmv.rows()}
    assert sorted(n for n, k in kinds.items() if k == "caption") == sorted(CAPTIONS)
    assert sorted(n for n, k in kinds.items() if k != "caption") == sorted(SCREENS)


def test_labels_fit_and_never_collide():
    assert fmv.static_faults(fmv.rows()) == []


def edited(name, **changes):
    table = fmv.rows()
    next(r for r in table if r["name"] == name).update(changes)
    return table


def test_a_collision_is_caught():
    """The first version of the sheet showed the X button's label and the D-pad's together."""
    assert any("x_button and dpad1" in f for f in fmv.static_faults(edited("x_button", off=1694, last=1690)))


@pytest.mark.parametrize("name, changes", [("x_button", {"last": 1643}), ("o_button1", {"first": 1716})])
def test_a_label_without_its_button_is_caught(name, changes):
    """The D-pad's cover hid the X, then the O, while "Button" still stood beside it."""
    assert any(f"{name}: dpad1 covers its button" in f for f in fmv.static_faults(edited(name, **changes)))


@pytest.fixture(scope="module")
def movie():
    if not fmv.RAW.exists() and not fmv.STR.exists():
        pytest.skip("no unpacked disc")
    return fmv.movie()


def test_no_japanese_is_left(movie):
    assert len(movie) == fmv.FRAMES
    assert fmv.picture_faults(movie, fmv.rows()) == []


@pytest.mark.parametrize("name, changes, fault", [
    ("flow_defense", {"cover": "84,109,42,24"}, "ink outside the cover"),  # only the coloured word covered
    ("editor_deck", {"cover": "176,196,58,8"}, "ink outside the cover"),  # starts halfway down the letters
    ("attack_phase", {"off": 1560, "last": 1560}, "Japanese uncovered"),
    ("flow_switch", {"off": 2579, "last": 2579}, "English shows without its Japanese"),  # the chart is long gone
])
def test_the_picture_check_sees_a_bad_row(movie, name, changes, fault):
    table = [r for r in edited(name, **changes) if r["name"] == name]
    assert any(fault in f for f in fmv.picture_faults(movie, table))


def test_paint_leaves_the_rest_alone(movie):
    """Outside its covers, a painted frame is the original: arrows, rings and PLAYER A/B survive."""
    table = fmv.rows()
    for n in (650, 750, 1500, 1680, 2160, 2500, 2660, 3260, 3360, 3450):
        cover = np.any([fmv.covered(r) | fmv.text_area(r) for r in table if r["on"] <= n <= r["off"]], 0)
        same = (fmv.paint(movie[n], n, table) == movie[n]).all(-1)
        assert same[~cover].mean() > .995, n


def test_the_movie_review_gate():
    from review import movie_faults
    clean = "### Issues\n\n#### Critical\n\nNone.\n\n#### Important\n\nNone.\n\n#### Minor\n\nch3 - x\n\n### Assessment\n\nok"
    assert movie_faults("a", "a", clean) == []
    assert movie_faults("b", "a", clean)  # edited after the review
    assert movie_faults("a", "a", clean.replace("#### Important\n\nNone.", "#### Important\n\nst_power - ATT"))
    assert movie_faults("a", "a", "Approved")


def test_credits():
    table = rows("credits.tsv")
    ys = [int(r["y"]) for r in table]
    assert ys == sorted(ys)
    assert {r["place"] for r in table} == {"head", "role", "centre", "left", "right", "cast", "actor"}
    for r in table:
        assert len(r["en"]) <= (22 if r["place"] in ("left", "right", "cast", "actor") else 40), r
