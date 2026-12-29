"""Cold-boot marker scenes with optional extra input and renderer tracing."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
ROM = "build/marker/geometry_duel_en.cue"
SCENES = ("title_menu title_scenario_sub entry_hero entry_navi adv_ch01_opening "
          "adv_ch01_dialog adv_map adv_home adv_shop adv_center adv_pre_duel "
          "adv_gamble adv_choice3 adv_tutorial_menu adv_char_profiles fight_story "
          "fight_card_detail fight_pause_help memedit_main memedit_card_info "
          "memedit_rename saveload_save saveload_load trade_main gallery_grid versus_setup")


def suite():
    """Reproduce docs/boxes.tsv, including nested screens and opt-in fixtures."""
    command = [sys.executable, "-X", "utf8"]
    root = ROOT / "work/qa/marker"
    subprocess.run([*command, "tools/skill.py", "emu.py", ROM, "--out", root / "smoke",
                    "--route", "tools/routes/boot.txt", "--smoke"], cwd=ROOT, check=True)
    save = ["--sav", "work/saves/test_ch1_rich.mcd"]
    names = ["--var", "HERO='Floyd '", "--var", "NAVI='Sky '"]
    script = [*command, "tools/debug/measure.py"]
    subprocess.run([*script, *save, *names, "--shots", "1000,1120,1240,1380,1500,1650"],
                   cwd=ROOT, check=True)
    # Use the actual 24-byte mail header as the unread item in the fixture.
    header = next(line.split("\t")[3] for line in (ROOT / "work/qa/markers.tsv").read_text(
        "utf8").splitlines() if ":DPK_01001S_title\t" in line)
    stress = ["--var", "STRESS=1", "--var", f"MAIL='{header}'"]
    runs = [
        ("mail", "adv_home", "down circle", stress),
        ("probe", "adv_center adv_shop fight_story", "circle down down circle", stress),
        ("accept", "title_scenario_sub fight_story saveload_load trade_main versus_setup", "circle", names),
        ("back", "gallery_grid", "cross", names),
        ("look", "fight_story", "select", names),
        ("yes", "adv_tutorial_menu", "circle circle circle", names),
        ("deck", "memedit_main", "down down circle circle", names),
        ("pay", "adv_shop", "circle down down circle", names),
        ("preview", "fight_story", "select", ["--var", "PREVIEW=1"]),
        ("preload", "fight_story", "select", ["--var", "PREVIEW=2"]),
        ("latin", "entry_hero", "r1 r1 r1 circle", []),
        ("ruler", "memedit_card_info", "-", ["--var", "RULER=1"]),
    ]
    for folder, scenes, keys, flags in runs:
        subprocess.run([*script, "--out", root / folder, "--shots", "1320,1420,1520,1620,1750,1900",
                        "--frames", "2050", "--extra", keys, *save, *flags, *scenes.split()],
                       cwd=ROOT, check=True)
    subprocess.run([*script, "memedit_rename", "--out", root / "keyboard", "--frames", "2600",
                    "--extra", "r1 r1 r1 circle", "--shots", "1970,2080,2200,2350"],
                   cwd=ROOT, check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scenes", nargs="*", default=SCENES.split())
    p.add_argument("--rom", default=ROM)
    p.add_argument("--out", default="work/qa/marker")
    p.add_argument("--frames", type=int, default=1800)
    p.add_argument("--shots")
    p.add_argument("--extra", help="buttons after warp's own sequence, space-separated")
    p.add_argument("--sav")
    p.add_argument("--var", action="append", default=[])
    p.add_argument("--suite", action="store_true", help="run the complete marker proof tour")
    args = p.parse_args()
    if args.suite:
        suite()
        return 0

    def run(scene):
        dest = Path(args.out) / scene
        cmd = [sys.executable, "-X", "utf8", "tools/skill.py", "emu.py", args.rom,
               "--out", str(dest), "--debugger", "--script", "tools/debug/warp.lua",
               "--script", "tools/debug/draw.lua", "--var", f"SCENE='{scene}'",
               "--frames", str(args.frames), "--smoke"]
        if args.shots:
            cmd.extend(["--shots", args.shots])
        if args.sav:
            cmd.extend(["--sav", args.sav])
        if args.extra:
            cmd.extend(["--var", f"EXTRA='{args.extra}'"])
        for var in args.var:
            cmd.extend(["--var", var])
        proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, encoding="utf8")
        log = dest / "log.txt"
        if proc.returncode or not log.exists() or "WARP " not in log.read_text("utf8", errors="ignore"):
            print(scene, proc.stdout[-500:], proc.stderr[-500:])
            return False
        print(scene, "ok", flush=True)
        return True

    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(run, args.scenes))
    return int(not all(results))


if __name__ == "__main__":
    sys.exit(main())
