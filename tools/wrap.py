"""Lay out English for its box: the lint (batches.py) and the insertion use the same code, so what passes fits.

script/ stores plain English. A box that wraps by itself (docs/boxes.tsv, `self`) gets word-wrapped here; {br} forces
a break there. In the FIELDS groups {br} separates the fields of a fixed template instead.
"""
import re

import marker

BR = "{br}"
NAME = 12  # letters in the longest name, drawn as ASCII; lines are wrapped for it
WIDE_NAME = 24  # the same in Japanese letters: such a line may break inside a word, but must stay in the box
DIALOGUE_BYTES = 198
KEEP = {"card_flavor"}  # dormant development text, see docs/decisions.md D10

# group: (template, [(column, width) per field]); None: the first 20 bytes hold the deck name drawn over them
FIELDS = {
    "toggle": ("        /     ", [(2, 6), (10, 4)]),
    "status_count": ("                / ", [(0, 12)]),
    "slot_count": (" " * 26 + ": " + " " * 12, [(38, 2)]),
    "deck_format": (" " * 40, [(20, 20)]),
    "gallery_exit": (" " * 54, [(4, 26), (36, 6), (50, 4)]),
    "keyboard_tabs": (" " * 36, [(0, 9), (10, 9), (20, 5), (26, 5), (32, 4)]),
}
LIMITS = marker.budgets()
WRAPS = {line.split("\t")[0] for line in marker.BOXES.read_text("utf8").splitlines()
         if not line.startswith("#") and line.split("\t")[1:2] == ["self"]}


def budget(entry):
    """(group, letters per line, lines, bytes in the slot or None when the string is reached by pointer)."""
    g = marker.group(entry)
    if g is None:
        return None, 0, 0, 0
    width, rows = min(LIMITS[v] for v in marker.variants(entry, g))
    room = DIALOGUE_BYTES if g in ("dialogue", "profile_body", "portrait_body") else None if entry.get("ptr") else entry["max"]
    return g, width, rows, room


def size(text, name=NAME):
    """Letters on screen, a player's name at its longest."""
    return len(re.sub(r"\{(hero|navi)\}", "x" * name, text))


def wrap(text, width):
    """Word-wrapped lines; {br} breaks. Greedy, then narrowed while the line count holds, so no word is left alone."""
    out = []
    for part in text.split(BR):
        full = greedy(part, width)
        for narrow in range(width - 1, width // 2, -1):
            trial = greedy(part, narrow)
            if len(trial) > len(full) or any(size(x) > narrow for x in trial):
                break
            full = trial
        out += full
    return out


def greedy(text, width):
    lines, cur = [], ""
    for word in text.split(" "):
        trial = f"{cur} {word}" if cur else word
        if cur and size(trial) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def layout(entry, en):
    """The lines as the box shows them."""
    g, width, _, _ = budget(entry)
    if g in FIELDS or g not in WRAPS:
        return en.split(BR)
    return wrap(en, width)


def problems(entry, en):
    g, width, rows, room = budget(entry)
    if g is None:
        return []
    lines = layout(entry, en)
    if g in FIELDS:
        fields = FIELDS[g][1]
        if len(lines) != len(fields):
            return [f"{len(fields)} fields wanted, separated by {BR}"]
        return [f"field {t!r} is {len(t)} letters, limit {w}" for t, (_, w) in zip(lines, fields) if len(t) > w]
    out = [f"line {t!r} is {size(t)} letters, limit {width}" for t in lines if size(t) > width]
    if len(lines) > rows:
        out.append(f"{len(lines)} lines of {width}, limit {rows}")
    wide = [size(t, WIDE_NAME) for t in lines]
    drawn = sum(max(1, -(-n // width)) for n in wide)  # a line past the width goes on in the next row
    if len(lines) <= rows < drawn:
        out.append(f"{drawn} rows with a {WIDE_NAME // 2}-letter Japanese name, limit {rows}")
    used = sum(n + n % 2 for n in wide) + 2 * (len(lines) - 1)
    if room is not None and used > room:
        out.append(f"{used} bytes, slot holds {room}")
    return out
