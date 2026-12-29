"""Phase 6 check: is the translation complete and reviewed?

    python -X utf8 tools/phase6.py

- batches.py lint: every Japanese line has English that passes the text checks
- the movie sheets in script/fmv/ (tests/test_fmv.py), and the tutorial's labels on its decoded frames (fmv.py check)
- the movie text's independent review read the current text and has no Critical or Important finding (review.py movie-ok)
- gfx.py: every graphics-text row redraws inside its own rectangles
- genga.py: every concept-art sheet has its notes in English, or is listed as having none
- the story pass: chapters regenerated from script/, each with a current ok/fixed verdict

Exit 1 if any part fails.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
STORY = "work/qa/story"
PARTS = {
    "text": [["tools/batches.py", "lint"]],
    "movies": [["tools/fmv.py", "check"], ["-m", "pytest", "-q", "tests/test_fmv.py"]],
    "movie review": [["tools/review.py", "movie-ok"]],
    "graphics": [["tools/gfx.py"]],
    "concept art": [["tools/genga.py", "check"]],
    "story pass": [["tools/batches.py", "chapters"],
                   [str(Path(SKILL) / "scripts/qa_gate.py"), "check", f"{STORY}/manifest.tsv", f"{STORY}/verdicts"]],
}


def run(part):
    out = []
    for step in PARTS[part]:
        r = subprocess.run([sys.executable, "-X", "utf8", *step], cwd=ROOT, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        out.append((r.stdout + r.stderr).strip()[-1500:])
        if r.returncode:
            return part, False, "\n".join(out)
    return part, True, "\n".join(out)


def main():
    with ThreadPoolExecutor(len(PARTS)) as pool:
        results = list(pool.map(run, PARTS))
    for part, ok, out in results:
        print(f"== {part}: {'ok' if ok else 'FAILED'}\n{out}")
    return int(not all(ok for _, ok, _ in results))


if __name__ == "__main__":
    sys.exit(main())
