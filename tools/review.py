"""Independent text reviews by the review agent, several at a time.

    python -X utf8 tools/review.py batch b001 b002 ...      work/review/bNNN.txt (pairs) -> work/review/bNNN.md
    python -X utf8 tools/review.py story [chapter ...]      work/qa/story/chapters/*.txt -> work/qa/story/reports/*.md
                                                            (no name: every chapter without a verdict)
    python -X utf8 tools/review.py movie                    script/fmv/ -> work/review/fmv.md

Each reviewer gets its brief, the glossary, the style reference and the synopsis in the prompt: it can't run anything.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parent.parent
AGENT = "codex"
JOBS = 7  # they wait on the network, not on this machine


def review(kind, name):
    if kind != "story":
        brief, text, out = "reviewer-brief", ROOT / f"work/review/{name}.txt", ROOT / f"work/review/{name}.md"
    else:
        brief = "story-reviewer-brief"
        text, out = ROOT / f"work/qa/story/chapters/{name}.txt", ROOT / f"work/qa/story/reports/{name}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    parts = [ROOT / f"docs/{brief}.md", ROOT / "glossary.md", ROOT / "docs/style-reference.md", ROOT / "docs/synopsis.md",
             text]
    prompt = "\n\n".join(f"<<<<< {p.name} >>>>>\n{p.read_text('utf8')}" for p in parts)
    run = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/review_agent.py"), AGENT, "--out",
                          str(out)], input=prompt.encode(), capture_output=True, cwd=ROOT)
    lines = out.read_text("utf8").strip().splitlines() if out.exists() else []
    print(f"{name}: exit {run.returncode}, {lines[-1][:160] if lines else run.stderr.decode(errors='replace')[-300:]}",
          flush=True)
    return run.returncode


def main(args):
    kind, names = args[0], args[1:]
    if kind == "batch":
        for name in names:
            subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/batches.py"), "pairs", name, "--out",
                            f"work/review/{name}.txt"], check=True, cwd=ROOT)
    elif kind == "movie":
        import fmv
        names = ["fmv"]
        (ROOT / "work/review/fmv.txt").write_text(fmv.pairs(), "utf8", newline="\n")
    elif not names:
        done = {p.stem for p in (ROOT / "work/qa/story/verdicts").glob("*.tsv")}
        names = [p.stem for p in sorted((ROOT / "work/qa/story/chapters").glob("*.txt")) if p.stem not in done]
    with ThreadPoolExecutor(JOBS) as pool:
        return int(any(list(pool.map(lambda n: review(kind, n), names))))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
