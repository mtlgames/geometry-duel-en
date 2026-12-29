"""Starting points for the playtests: a savestate at the beginning of every chapter, on the English build.

    python -X utf8 tools/playtest.py [CHAPTER ..] [--jobs 10]      (0..34; none: all, about a minute)

Writes work/play/starts/cNN.sstate and a sheet of what each one shows after a few presses, work/play/starts/sheet.png.
Play from one, every battle won by ending the first turn (win.lua):

    python -X utf8 tools/skill.py play.py work/play/NAME --rom build/geometry_duel_en.cue --bios tools/bios/scph5500.bin
        --state work/play/starts/c12.sstate --script tools/debug/win.lua --wait 30

States belong to the build they were made on: run this again after every rebuild that changes the disc.
"""
import argparse
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor

import tour

OUT = tour.ROOT / "work/play/starts"
CHAPTERS = range(35)


def start(chapter):
    name = f"c{chapter:02}"
    log = tour.emulate(False, OUT / name, {"CHAPTER": chapter, "ADV_INIT": 0, "HERO": tour.fullwidth("Ride"),
                                           "NAVI": tour.fullwidth("Navi")},
                       ["--frames", 1500, "--state-out", OUT / f"{name}.sstate"], ["warp"])
    if "WARP " not in log:
        raise RuntimeError(f"{name}: the warp did not run")
    # A few presses on, without the debugger, as a playtester will.
    out = OUT / name / "look"
    subprocess.run([*tour.PY, "tools/skill.py", "emu.py", tour.EN, "--out", str(out), "--state-in",
                    str(OUT / f"{name}.sstate"), "--script", "tools/debug/win.lua", "--route-str",
                    "200 -;6 circle;200 -;6 circle;300 -", "--frames", "720"], cwd=tour.ROOT, check=True,
                   stdin=subprocess.DEVNULL, capture_output=True)
    shutil.copy(out / "final.png", OUT / f"{name}.png")
    return OUT / f"{name}.png"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("chapters", nargs="*", type=int)
    p.add_argument("--jobs", type=int, default=10)
    a = p.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(a.jobs) as pool:
        shots = list(pool.map(start, a.chapters or CHAPTERS))
    tour.sheets(shots, OUT / "sheet.png", "--div", "2", "--cols", "7", "--max", "35")
    print(f"{len(shots)} starts in {OUT}")


if __name__ == "__main__":
    main()
