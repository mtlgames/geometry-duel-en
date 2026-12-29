"""Phase 8 tour: every script line and every menu on the built disc, from cold boots, with text coverage and sheets.

    python -X utf8 tools/tour.py [NAME ..] [--jp] [--jobs 5] [--list]

NAME is a run below, or dpk01..dpk12 (the story scripts, tools/debug/play_dpk.lua); none means all. --jp tours the
original disc into work/qa/tour_jp, the reference beside each sheet. Each run writes
    work/qa/frames[_jp]/<run>/     its screenshots and draw log (one folder per part)
    work/qa/tour[_jp]/<run>.png    contact sheets for the reviewers, _2, _3.. (dialogue: text boxes at 2x)
    work/qa/cover/<run>/log.txt    the strings it showed, for textcover.py (English only)
Exit 1 if a run fails, a script is not played to its end or (full English tour) a string was never shown.
The whole tour takes about a minute and a half per disc; run --jp in a second shell at the same time.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import extract
import insert

ROOT = Path(__file__).resolve().parents[1]
QA = ROOT / "work/qa"
EN, JP = "build/geometry_duel_en.cue", "rom/Geometry Duel (Japan).cue"
PY = [sys.executable, "-X", "utf8"]
OVERLAYS = "TITLE ENTRY ADV FIGHT MEMEDIT SAVELOAD TRADE GALLERY VERSUS STFROL".split()
BLOCKS = 12
BOX = "20,140,284,92"  # speaker tag and the four dialogue rows
PANEL = "80,40,152,176"  # the status panel in the gallery
RICH, LONG, MIXED = (f"work/saves/{n}.mcd" for n in ("test_ch1_rich", "stress_long", "stress_mixed"))
# Cold boot > Scenario > Continue > slot 1 > Yes: the home menu
CONTINUE = "1400 -;8 start;350 -;8 start;350 -;8 start;90 -;8 circle;90 -;8 down;40 -;8 circle;450 -;8 circle;120 -;" \
           "8 circle;450 -;8 circle;450 -"
END_PHASES = "start circle -150 circle -150 " * 16  # end each phase: the opponent plays


def first(count, step):
    """Parts that start further and further into a swapped group."""
    return [{"FIRST": n} for n in range(0, count, step)]


# run: (warp scene, keys after it, options). Every key is followed by a shot. Options: var (Lua globals of warp.lua,
# draw.lua, swap.lua), swap (groups of strings that take turns in the box, see swaps()), parts (one boot per dict of
# extra globals), sav (memory card), pick (only the shots after this key), route (no warp: a route from power-on, shot
# after each pause), every/frames (shots at a fixed pace / at these frames), sheet (sheet.py arguments)
RUNS = {
    "title_menu": ("title_menu", "down down down down down down", {}),
    "title_start": ("title_scenario_sub", "circle right left cross", {"sav": RICH}),
    "entry_hero": ("entry_hero", "r1 r1 r1 r1 start", {}),
    "entry_navi": ("entry_navi", "start circle -200", {}),
    "map": ("adv_map", "right", {"swap": "ADV.location", "parts": first(24, 2)}),
    "home": ("adv_home", "down down down down down", {}),
    "mail": ("adv_home", "down circle", {"var": {"STRESS": 1}, "mail": True}),
    "shop": ("adv_shop", "down down circle cross", {}),
    "shop_stock": ("adv_shop", "down down down down down down down", {"parts": [{"STOCK": f"{n}-{n + 6}"}
                                                                                for n in (0, 7, 14, 20)]}),
    "shop_buy": ("adv_shop", "circle down down circle", {"var": {"STRESS": 1}}),
    "shop_open": ("adv_shop", "right right down down circle circle circle -200", {}),
    "shop_lines": ("adv_shop", "down up down up down up down up down up down up", {"swap": "ADV.shopkeeper@800CC230"}),
    "shop_upgrades": ("adv_shop", "right down right down circle -200", {"var": {"STOCK": "8-9"}}),
    "center_names": ("adv_center", "circle", {"var": {"STRESS": 1}, "swap": "ADV.speaker", "parts": first(44, 4)}),
    "pre_duel_menu": ("adv_pre_duel", "down", {"swap": "ADV.pre_duel", "parts": first(3, 1)}),
    "center": ("adv_center", "circle down down circle", {"var": {"STRESS": 1}}),
    "pre_duel": ("adv_pre_duel", "down down down", {}),
    "gamble": ("adv_gamble", "down circle", {}),
    "tutorial_menu": ("adv_tutorial_menu", "down down circle circle circle", {}),
    "profiles": ("adv_char_profiles", "", {}),
    "fight": ("fight_story", "circle circle circle circle -100 circle circle circle circle -200 circle circle circle "
                             "circle -200 start circle -200 circle circle circle -200", {}),
    "fight_banners": ("fight_story", END_PHASES, {"frames": [960, 984, 1368, 3192, 3216, 3264, 7392, 7416, 8136]}),
    "fight_win": ("fight_story", "start circle -300 circle -300 circle -300 circle -300", {"var": {"WIN": 1}}),
    "fight_lose": ("fight_story", "start up up up up right circle -300 circle -300 circle -300", {}),
    "fight_boss": ("fight_final_boss", "circle circle cross triangle", {}),
    "fight_detail": ("fight_card_detail", "down down", {}),
    "fight_pause": ("fight_pause_help", "down down down right down circle", {}),
    "fight_controls": ("fight_story", "select select select select select select", {"swap": "EXE.controls"}),
    "fight_status": ("fight_story", "circle down down circle", {"var": {"STRESS": 1}, "sav": RICH}),
    "fight_help": ("fight_story", "-60 " * 32, {"swap": "FIGHT.battle_help", "var": {"HELP": 180},
                                                "parts": first(30, 10), "sheet": ["--crop", "0,150,320,90", "--zoom", "2",
                                                                                  "--cols", "1", "--max", "8"]}),
    "deck_edit": ("memedit_main", "circle circle triangle square start", {}),
    "deck_copy": ("memedit_main", "down circle circle down circle circle", {}),
    "deck_reset": ("memedit_main", "down down circle circle right circle", {}),
    "deck_rename": ("memedit_rename", "r1 r1 circle start", {}),
    "deck_messages": ("memedit_main", "down down circle circle cross circle cross circle cross circle",
                      {"swap": "MEMEDIT.deck_message", "parts": first(16, 4)}),
    "save": ("saveload_save", "circle circle circle", {"sav": RICH}),
    "save_new": ("saveload_save", "circle circle circle circle -400 circle -300", {"var": {"ADV_INIT": 0}}),
    "load": ("saveload_load", "circle circle circle", {"sav": RICH}),
    "save_messages": ("saveload_load", "circle circle circle", {"sav": RICH, "swap": "SAVELOAD.saveload_message",
                                                                "parts": first(28, 6)}),
    "trade": ("trade_main", "circle circle circle", {"sav": RICH}),
    "trade_messages": ("trade_main", "circle circle circle circle", {"sav": RICH, "swap": "TRADE.trade_message",
                                                                     "parts": first(32, 5)}),
    "versus": ("versus_setup", "circle circle circle", {"sav": RICH}),
    "versus_messages": ("versus_setup", "circle circle circle circle",
                        {"sav": RICH, "swap": "VERSUS.versus_message", "parts": first(24, 5)}),
    "gallery": ("gallery_grid", "right down cross", {}),
    "gallery_art": ("gallery_art", "cross right square -240 cross right right square -240 cross down square -240", {}),
    "cards": ("gallery_grid", "triangle cross " * 48, {"var": {"CARDS": 1, "GAP": 30}, "parts": first(281, 48),
                                                       "pick": "triangle",
                                                       "sheet": ["--crop", PANEL, "--zoom", "2", "--cols", "5",
                                                                 "--max", "20"]}),
    "labels": ("gallery_grid", "triangle cross " * 18, {"swap": "EXE.battle_type+battle_label@8001F8B0", "pick": "triangle",
                                                        "sheet": ["--crop", PANEL, "--zoom", "2", "--cols", "5"]}),
    "movie_tutorial": ("stfrol_tutorial_fmv", "", {"every": 120, "length": 15000}),
    "movie_credits": ("stfrol_credits", "", {"every": 150, "length": 9000}),
    # Stress saves: 12 wide letters, full slots, the largest numbers; Japanese, mixed and one-letter names
    "long_load": ("saveload_load", "circle circle", {"sav": LONG}),
    "long_save": ("saveload_save", "circle circle circle", {"sav": LONG}),
    "long_trade": ("trade_main", "circle circle circle", {"sav": LONG}),
    "long_versus": ("versus_setup", "circle circle circle", {"sav": LONG}),
    "long_deck": (None, "", {"sav": LONG, "route": "8 down;45 -;8 down;45 -;8 circle;500 -;8 circle;120 -;8 circle;"
                             "200 -;8 triangle;100 -;8 cross;100 -;8 cross;150 -;8 cross;150 -;8 down;45 -;8 circle;"
                             "100 -;8 circle;100 -;8 down;45 -;8 circle;150 -"}),
    "mixed_deck": (None, "", {"sav": MIXED, "route": "8 down;45 -;8 down;45 -;8 circle;500 -;8 down;45 -;8 down;45 -;"
                              "8 circle;100 -;8 circle;150 -;8 cross;100 -;8 cross;100 -;8 down;45 -;8 circle;100 -;"
                              "8 circle;300 -"}),
    "mixed_load": ("saveload_load", "circle circle", {"sav": MIXED}),
}
NAMES = {"names_long": ("ＷＷＷＷＷＷＷＷＷＷＷＷ", "ＭＭＭＭＭＭＭＭＭＭＭＭ"), "names_jp": ("ライド", "ナビ"),
         "names_mixed": ("Ａあ漢ｂ１", "ｉ")}


def fullwidth(text):
    return insert.fullwidth(text).encode("cp932")


def scripts():
    """The 332 DPK scripts in disc order, split into blocks of about the same number of records, then the scripts that
    use a player's name with each of NAMES."""
    size, named = {}, []
    for path in sorted((ROOT / "script/dpk").glob("*.json")):
        rows = json.loads(path.read_text("utf8"))
        size[path.stem] = len(rows) + 4  # loading a script costs about 4 records
        named += [path.stem] * any("{hero}" in r["en"] or "{navi}" in r["en"] for r in rows)
    share, out, total = sum(size.values()) / BLOCKS, [[]], 0
    for name, n in size.items():
        if total >= share * len(out) and len(out) < BLOCKS:
            out.append([])
        out[-1].append(name)
        total += n
    return {f"dpk{i:02}": block for i, block in enumerate(out, 1)} | {name: named for name in NAMES}


def lua(value):
    if isinstance(value, bytes):
        return '"' + "".join(f"\\{b:03}" for b in value) + '"'
    return str(value) if isinstance(value, int) else f'"{value}"'


def emulate(jp, dest, names, extra, scripts=()):
    if dest.exists():
        shutil.rmtree(dest)
    cmd = [*PY, "tools/skill.py", "emu.py", JP if jp else EN, "--out", str(dest), "--debugger", *map(str, extra)]
    for script in scripts:
        cmd += ["--script", f"tools/debug/{script}.lua"]
    for name, value in names.items():
        cmd += ["--var", f"{name}={lua(value)}"]
    p = subprocess.run(cmd, cwd=ROOT, stdin=subprocess.DEVNULL, capture_output=True, encoding="utf8", errors="replace")
    if p.returncode:
        raise RuntimeError(f"emu.py exit {p.returncode}: {(p.stdout + p.stderr)[-400:]}")
    return (dest / "log.txt").read_text("utf8", errors="replace")


def sheets(files, out, *args):
    for old in out.parent.glob(f"{out.stem}*.png"):
        if re.fullmatch(re.escape(out.stem) + r"(_\d+)?", old.stem):
            old.unlink()
    if not files:
        raise RuntimeError("no screenshots")
    # sheet.py names tiles by file name only, so the parts of a run are passed as they are, in order
    subprocess.run([*PY, "tools/skill.py", "sheet.py", *map(str, files), "--out", str(out), *args], cwd=ROOT, check=True,
                   stdin=subprocess.DEVNULL, capture_output=True)


def swaps(spec, jp):
    """'FIGHT.battle_help EXE.pause+toggle@800D0DFC': swap.lua's address lists, one group of strings per word; @ is a
    call of the renderer whose every string is replaced."""
    places, out = {}, []
    if not jp:
        places = dict(line.split("\t") for line in (ROOT / "build/strings.tsv").read_text("utf8").splitlines())
    for word in spec.split():
        word, _, site = word.partition("@")
        name, groups = word.split(".")
        ids = [r["id"] for r, g in insert.rows() if g in groups.split("+") and r["id"].startswith(name + "_")]
        if not ids:
            raise ValueError(f"no strings in {word}")
        addrs = [i.split("_")[1] if jp else f"{int(places[i], 16) & 0xFFFFFFFF:X}" for i in ids]
        out.append(",".join(addrs + ["@" + site] * bool(site)))
    return ";".join(out)


def mails(jp):
    return [{"MAIL": r["jp"].encode("cp932") if jp else insert.payload(r, g)}
            for r, g in insert.rows() if g == "event_title"]


class Text:
    """Which strings a draw log shows: by address, or by content when the game drew a copy."""

    def __init__(self):
        rows = [line.split("\t") for line in (ROOT / "build/strings.tsv").read_text("utf8").splitlines()]
        self.key = {i: k for i, k in rows}
        self.keys = {k for _, k in rows}
        self.content, self.inside = {}, {}
        self.labels = {(g, insert.payload(r, g).strip()): self.key[r["id"]] for r, g in insert.rows()
                       if r["id"].startswith("SAVELOAD_") and g == "save_slot"}
        for r, g in insert.rows():
            name = r["id"].split("_")[0]
            if g in ("win_loss", "shop_divider", "shop_upgrade"):  # drawn in one line with the digits around them
                self.inside[insert.payload(r, g).strip()] = self.key[r["id"]]
            if g == "event_title" or name != "DPK":
                self.content.setdefault(("ADV" if name == "DPK" else name, insert.payload(r, g)[:40].strip()),
                                        set()).add(self.key[r["id"]])

    def drawn(self, log):
        found, name = set(), None
        for line in log.splitlines():
            if line.startswith("OVL "):
                name = OVERLAYS[int(line.split()[1])]
            elif line.startswith("DRAW ") and name:
                f = line.split()
                addr, raw = int(f[3], 16) | 0x80000000, bytes.fromhex(f[6]) if len(f) > 6 else b""
                near = {n for n in ("EXE", name) if n in extract.POOLS}
                found |= {f"{insert.key(n, addr):X}" for n in near} & self.keys
                if name == "ADV" and re.search(rb"\x82[\x4f-\x58]", raw):
                    found |= {k for part, k in self.inside.items() if part in raw}
                if raw[26:28] == b": " and raw[38:40] == b"GM":  # a save slot: name and count drawn into the template
                    found |= {self.key[r["id"]] for r, g in insert.rows()
                              if g == "slot_count" and r["id"].startswith(name + "_")}
                if name == "SAVELOAD":  # the label of a save made before the scenario comes back from the card, padded
                    found |= {k for (n, part), k in self.labels.items() if raw.startswith(part)}
                for n in near:
                    found |= self.content.get((n, raw[:40].strip()), set())
        return found


def play(name, block, jp, text):
    """Play whole scripts. Returns (strings shown)."""
    dest = QA / f"frames{'_jp' * jp}" / name
    hero, navi = map(fullwidth, NAMES.get(name, ("ライド", "ナビ") if jp else ("Ride", "Navi")))
    log = emulate(jp, dest, {"LIST": ",".join(block), "HERO": hero, "NAVI": navi}, ["--frames", 60000],
                  ["play_dpk", "draw"])
    if "PLAY_DONE" not in log:
        raise RuntimeError(f"stopped before the end: {log.splitlines()[-1]}")
    shots = [f"{s}_{int(n):03}" for s, n in re.findall(r"^REC (\S+) (\d+)", log, re.M)]
    if name in NAMES:
        named = {r["id"] for r, _ in insert.rows() if "{hero}" in r["en"] or "{navi}" in r["en"]}
        shots = [s for s in shots if f"DPK_{s}" in named]
    sheets([dest / f"{s}.png" for s in shots], QA / f"tour{'_jp' * jp}" / f"{name}.png",
           "--crop", BOX, "--zoom", "2", "--cols", "2", "--max", "12")
    if not text:
        return set(shots)
    ids = [f"DPK_{s}{tail}" for s in shots for tail in ("", "_c1", "_c2", "_c3")]
    return {text.key[i] for i in ids if i in text.key} | text.drawn(log)


def tour(name, jp, text):
    """One run of RUNS, all its parts. Returns the strings shown."""
    scene, keys, opt = RUNS[name]
    parts = mails(jp) if opt.get("mail") else opt.get("parts", [{}])
    files, shown = [], set()
    for i, part in enumerate(parts):
        dest = QA / f"frames{'_jp' * jp}" / name / f"p{i}"
        names = {"HERO": fullwidth("ライド" if jp else "Ride"), "NAVI": fullwidth("ナビ" if jp else "Navi"),
                 **opt.get("var", {}), **part}
        extra = ["--sav", opt["sav"]] if "sav" in opt else []
        if "swap" in opt:
            names["SWAP"] = swaps(opt["swap"], jp)
        if "route" in opt:
            steps = [s.split() for s in f"{CONTINUE};{opt['route']}".split(";")]
            at, shots = 0, []
            for n, buttons in steps:
                at += int(n)
                shots += [at - 2] * (buttons == "-")
            shots = shots[-1 - opt["route"].count("-"):]
            extra += ["--route-str", f"{CONTINUE};{opt['route']}", "--shots", ",".join(map(str, shots))]
            pattern, used = "f*.png", ["draw"]
        else:
            names["SCENE"], used = scene, ["warp", "swap", "draw"]
            if "every" in opt or "frames" in opt:
                names["EXTRA"] = keys or "-"
                pace = ["--shot-every", opt["every"]] if "every" in opt else \
                    ["--shots", ",".join(map(str, opt["frames"]))]
                extra += [*pace, "--frames", opt.get("length") or max(opt["frames"]) + 10]
                pattern = "f*.png"
            else:
                names |= {"SHOOT": 1, "EXTRA": keys or "-"}
                extra += ["--frames", 40000]  # SHOOT stops the run after the last key
                pattern = f"k*{opt.get('pick', '')}.png"
        log = emulate(jp, dest, names, extra, used)
        if scene and "WARP " not in log:
            raise RuntimeError("the warp did not run")
        files += sorted(dest.glob(pattern))
        if text:
            shown |= text.drawn(log)
    sheets(files, QA / f"tour{'_jp' * jp}" / f"{name}.png",
           *opt.get("sheet", ["--zoom", "2", "--cols", "1", "--max", "3"]))  # legible beside its Japanese twin
    return shown


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("names", nargs="*")
    p.add_argument("--jp", action="store_true")
    p.add_argument("--jobs", type=int, default=5)
    p.add_argument("--list", action="store_true")
    a = p.parse_args()
    blocks = scripts()
    names = a.names or [*blocks, *RUNS]
    if a.list:
        print("\n".join(names))
        return 0
    unknown = [n for n in names if n not in RUNS and n not in blocks]
    if unknown:
        p.error(f"unknown runs: {unknown}")
    text = None if a.jp else Text()
    (QA / f"tour{'_jp' * a.jp}").mkdir(parents=True, exist_ok=True)

    def run(name):
        try:
            shown = play(name, blocks[name], a.jp, text) if name in blocks else tour(name, a.jp, text)
        except (RuntimeError, ValueError, subprocess.CalledProcessError) as e:
            print(f"{name}: FAILED {e}", flush=True)
            return False
        if text:
            cover = QA / "cover" / name
            cover.mkdir(parents=True, exist_ok=True)
            (cover / "log.txt").write_text("".join(f"TEXT {k}\n" for k in sorted(shown)), "utf8")
            shutil.copy(ROOT / "build/strings.tsv", cover)
        print(f"{name}: ok, {len(shown)} shown", flush=True)
        return True

    with ThreadPoolExecutor(a.jobs) as pool:
        good = all(list(pool.map(run, names)))
    if text and not a.names:
        good &= not subprocess.run([*PY, "tools/skill.py", "textcover.py", "work/qa/cover", "build/strings.tsv",
                                    "--waive", "docs/text_unshown.tsv"], cwd=ROOT).returncode
    return int(not good)


if __name__ == "__main__":
    sys.exit(main())
