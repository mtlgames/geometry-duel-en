"""Japanese left in the built disc's program and script files (the release's jp_left step).

    python -X utf8 tools/leftover.py [build/geometry_duel_en.cue]

Scans the files as they are on the disc, unpacked from the image, for runs of two or more kana or kanji that read like
text. A run passes only for a reason that holds for its own string:
- moved: the string's English is elsewhere and every pointer to it was changed (phase7.text_faults), and no code
  builds the old address (tests/test_references.py);
- dormant: wrap.KEEP, the card commentaries nothing refers to (docs/decisions.md D10);
- keyboard: the letters of the name entry's Japanese pages;
- listed: docs/jp_kept.tsv names this very run (file, offset, text, what it is). Add a line only after reading the bytes
  around it.
Prints a count per reason. Exit 1 on any other run.
"""
import json
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import build
import extract
import insert
import marker
import phase7
import skill
import wrap

sys.path.append(skill.SCRIPTS)
import jp_left  # noqa: E402

# The game's file table ends here: a tool's readme and old tutorial drafts follow, which nothing can load
# (docs/re/text.md).
TAIL = {extract.DPK: 0x105800}
LIST = build.ROOT / "docs/jp_kept.tsv"


def spans():
    """{file: [(start, stop, reason, id)]} of every string that may still hold Japanese."""
    out = {}
    shipped = {r["id"]: g for r, g in insert.rows()}
    for r in (r for p in sorted((build.ROOT / "script").rglob("*.json")) for r in json.loads(p.read_text("utf8"))):
        g = shipped.get(r["id"])
        if g and phase7.moved(r, g):
            reason = "moved"
        elif r["box"] in wrap.KEEP:
            reason = "dormant"
        elif r["box"] == "keyboard_grid":
            reason = "keyboard"
        else:
            continue
        out.setdefault(marker.path_for(r), []).append((r["offset"], r["offset"] + r["max"] + 1, reason, r["id"]))
    return out


def main():
    image = Path(sys.argv[1] if sys.argv[1:] else build.ROOT / "build/geometry_duel_en.cue").resolve()
    counts, bad, known = Counter(), [], spans()
    listed = {tuple(line.split("\t")[:3]) for line in LIST.read_text("utf8").splitlines() if line[:1] not in ("", "#")}
    with TemporaryDirectory(dir=build.ROOT / "work") as tmp:
        build.run_tool("dumpsxiso", "-x", "tree", image, cwd=tmp)
        tree = Path(tmp) / "tree"
        paths = [extract.EXE, extract.DPK, *sorted(f"BIN/{p.name}" for p in (tree / "BIN").glob("*.BIN"))]
        for path in paths:
            data = (tree / path).read_bytes()
            for start, stop in jp_left.scan(data, jp_left.sjis_char, 0, len(data), 2):
                text = data[start:stop].decode("cp932", "replace")
                if not jp_left.text_like(text):
                    continue
                reason = "after the file table" if start >= TAIL.get(path, len(data)) else \
                    "listed" if (path, f"{start:#x}", text) in listed else \
                    next((why for a, b, why, _ in known.get(path, []) if a <= start and stop <= b), None)
                counts[reason or "LEFT"] += 1
                if not reason:
                    bad.append(f"{path}\t{start:#x}\t{text}")
    print("\n".join(bad[:100]))
    print("leftover: " + ", ".join(f"{n} {why}" for why, n in counts.most_common()))
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
