"""The one-command check (the pre-commit hook runs it): the dump's hash, then every test. Later phases add steps here.

    python -X utf8 tools/check.py

Exit 1 if any step fails.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEPS = [["tools/check_rom.py"], ["tools/batches.py", "lint"], ["-m", "pytest", "-q", "-rs", "tests"]]


def main():
    failed = []
    for step in STEPS:
        print("==", " ".join(step), flush=True)
        if subprocess.run([sys.executable, "-X", "utf8", *step], cwd=ROOT, stdin=subprocess.DEVNULL).returncode:
            failed.append(" ".join(step))
    print("check: " + (f"FAILED ({'; '.join(failed)})" if failed else "ok"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
