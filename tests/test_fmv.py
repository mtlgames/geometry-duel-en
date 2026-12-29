"""The movie text in script/fmv/: complete, printable, readable and in time."""
import csv
from pathlib import Path

FMV = Path(__file__).resolve().parents[1] / "script/fmv"
FPS, FRAMES = 15, 3525  # TUTO.STR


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
        assert last <= start < end <= FRAMES / FPS, r
        assert end - start >= 1, r
        assert len(lines) <= 2 and max(map(len, lines)) <= 38, r
        assert sum(map(len, lines)) / (end - start) <= 20, r
        last = end


def test_captions():
    names = set()
    for r in rows("tutorial_captions.tsv"):
        assert 0 <= int(r["first"]) < int(r["last"]) < FRAMES, r
        x, y, w, h = (int(r[k]) for k in "xywh")
        assert x >= 0 and y >= 0 and x + w <= 320 and y + h <= 240, r
        names.add(r["name"])
    assert len(names) == 30


def test_credits():
    table = rows("credits.tsv")
    ys = [int(r["y"]) for r in table]
    assert ys == sorted(ys)
    assert {r["place"] for r in table} == {"head", "role", "centre", "left", "right", "cast", "actor"}
    for r in table:
        assert len(r["en"]) <= (22 if r["place"] in ("left", "right", "cast", "actor") else 40), r
